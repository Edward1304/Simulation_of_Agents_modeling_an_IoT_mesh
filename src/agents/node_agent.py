"""
Implementación del agente autónomo NodeAgent.

Cada nodo actúa como un agente independiente con capacidad de:
- Enviar y recibir paquetes
- Tomar decisiones locales de enrutamiento
- Cambiar de rol dinámicamente
- Calcular métricas de comunicación
"""

import simpy
from typing import List, Optional, Dict, Any
from dataclasses import dataclass, field
from collections import deque
import random

from .roles import NodeRole, NodeState, RoleCapabilities


@dataclass
class Packet:
    """Representa un paquete de datos en la red."""
    packet_id: str
    source_id: str
    destination_id: str
    data: Any
    timestamp_created: float
    timestamp_sent: Optional[float] = None
    timestamp_received: Optional[float] = None
    hop_count: int = 0
    route: List[str] = field(default_factory=list)
    priority: int = 1  # 1=low, 5=high
    ttl: int = 20  # Time-To-Live: máximo de saltos permitidos
    
    def add_hop(self, node_id: str):
        """Agrega un salto a la ruta del paquete."""
        self.route.append(node_id)
        self.hop_count += 1
        self.ttl -= 1  # Decrementar TTL en cada salto


class NodeAgent:
    """
    Agente autónomo que representa un nodo ESP32-C6 en la red mesh.
    
    Atributos:
        id: Identificador único del nodo
        role: Rol actual del nodo (ED, R, L, BR)
        neighbors: Lista de nodos vecinos alcanzables
        buffer: Cola de paquetes pendientes de procesar
        state: Estado actual del nodo
        processing_delay: Tiempo que tarda en procesar un paquete
        env: Entorno de simulación SimPy
    """
    
    def __init__(
        self,
        node_id: str,
        role: NodeRole,
        env: simpy.Environment,
        position: tuple = (0, 0),
        transmission_range: float = 100.0
    ):
        self.id = node_id
        self.role = role
        self.env = env
        self.position = position
        self.transmission_range = transmission_range
        
        # Capacidades según el rol
        self.capabilities = RoleCapabilities.get_capabilities(role)
        self.processing_delay = self.capabilities.get("processing_delay", 0.001)
        self.max_buffer_size = self.capabilities.get("max_buffer_size", 10)
        
        # Estado y vecinos
        self.state = NodeState.IDLE
        self.neighbors: List['NodeAgent'] = []
        self.buffer: deque = deque(maxlen=self.max_buffer_size)
        
        # Tabla de enrutamiento simple (destination -> next_hop)
        self.routing_table: Dict[str, str] = {}
        
        # Métricas
        self.packets_sent = 0
        self.packets_received = 0
        self.packets_forwarded = 0
        self.packets_dropped = 0
        self.total_delay = 0.0
        
        # Recursos SimPy
        self.packet_queue = simpy.Store(env)
        
        # Iniciar procesos del agente
        self.process = env.process(self.run())
    
    def run(self):
        """
        Proceso principal del agente.
        Loop infinito que procesa eventos y paquetes.
        """
        while True:
            # PSEUDOCÓDIGO DEL FLUJO PRINCIPAL:
            #
            # 1. Esperar por un paquete en la cola
            # 2. Cambiar estado a PROCESSING
            # 3. Simular delay de procesamiento
            # 4. Decidir acción según rol:
            #    - Si es destino -> recibir paquete
            #    - Si es intermediario -> reenviar paquete
            #    - Si buffer lleno -> descartar paquete
            # 5. Actualizar métricas
            # 6. Volver a estado IDLE
            
            # Esperar por un paquete
            packet = yield self.packet_queue.get()
            
            self.state = NodeState.PROCESSING
            
            # Simular delay de procesamiento
            yield self.env.timeout(self.processing_delay)
            
            # Procesar el paquete
            self._process_packet(packet)
            
            self.state = NodeState.IDLE
    
    def _process_packet(self, packet: Packet):
        """
        Procesa un paquete recibido según el rol del nodo.
        
        PSEUDOCÓDIGO:
        - Si soy el destino:
            * Marcar timestamp de recepción
            * Incrementar packets_received
            * Calcular delay total
            * Log del evento
        
        - Si NO soy el destino:
            * Si puedo rutear (Router, Leader, BR):
                - Buscar siguiente salto en routing_table
                - Si no existe ruta, usar broadcast o descubrir
                - Reenviar paquete al siguiente nodo
                - Incrementar packets_forwarded
            * Si NO puedo rutear (End Device):
                - Descartar paquete
                - Incrementar packets_dropped
        """
        if packet.destination_id == self.id:
            # Soy el destino
            packet.timestamp_received = self.env.now
            self.packets_received += 1
            delay = packet.timestamp_received - packet.timestamp_created
            self.total_delay += delay
            print(f"[{self.env.now:.4f}] {self.id} ({self.role.value}) RECEIVED packet {packet.packet_id} | Delay: {delay:.4f}s | Hops: {packet.hop_count}")
        else:
            # Soy intermediario
            if self.capabilities.get("can_route", False):
                self._forward_packet(packet)
            else:
                # No puedo rutear, descartar
                self.packets_dropped += 1
                print(f"[{self.env.now:.4f}] {self.id} ({self.role.value}) DROPPED packet {packet.packet_id} (cannot route)")
    
    def _forward_packet(self, packet: Packet):
        """
        Reenvía un paquete hacia el siguiente salto.
        
        PSEUDOCÓDIGO:
        - Verificar TTL antes de forward
        - Si TTL <= 0, descartar paquete (loop prevention)
        - Buscar next_hop en routing_table
        - Si no existe:
            * Usar heurística: enviar al vecino más cercano al destino
            * O enviar hacia el Leader/BR
        - Agregar este nodo a la ruta del paquete
        - Enviar al siguiente nodo
        - Incrementar packets_forwarded
        """
        # Verificar TTL para prevenir loops infinitos
        if packet.ttl <= 0:
            self.packets_dropped += 1
            print(f"[{self.env.now:.4f}] {self.id} ({self.role.value}) DROPPED packet {packet.packet_id} (TTL expired)")
            return
        
        # Verificar si ya estuve en la ruta (loop detection adicional)
        if self.id in packet.route:
            self.packets_dropped += 1
            print(f"[{self.env.now:.4f}] {self.id} ({self.role.value}) DROPPED packet {packet.packet_id} (loop detected)")
            return
        
        next_hop = self._get_next_hop(packet.destination_id)
        
        if next_hop:
            packet.add_hop(self.id)
            self.packets_forwarded += 1
            next_hop.receive_packet(packet)
            print(f"[{self.env.now:.4f}] {self.id} ({self.role.value}) FORWARDED packet {packet.packet_id} to {next_hop.id}")
        else:
            # No hay ruta disponible
            self.packets_dropped += 1
            print(f"[{self.env.now:.4f}] {self.id} ({self.role.value}) DROPPED packet {packet.packet_id} (no route)")
    
    def _get_next_hop(self, destination_id: str) -> Optional['NodeAgent']:
        """
        Determina el siguiente salto para llegar a un destino.
        
        PSEUDOCÓDIGO:
        - Si existe en routing_table, devolver ese nodo
        - Si no:
            * Si soy Leader/BR, buscar en vecinos
            * Si soy Router, enviar hacia Leader/BR
            * Usar algoritmo simple: vecino más cercano
        """
        # Implementación simple: buscar en vecinos
        if destination_id in self.routing_table:
            next_hop_id = self.routing_table[destination_id]
            return next((n for n in self.neighbors if n.id == next_hop_id), None)
        
        # Heurística simple: enviar a un Router, Leader o BR disponible
        for neighbor in self.neighbors:
            if neighbor.role in [NodeRole.LEADER, NodeRole.BORDER_ROUTER, NodeRole.ROUTER]:
                return neighbor
        
        # Si no hay nada mejor, elegir vecino aleatorio
        if self.neighbors:
            return random.choice(self.neighbors)
        
        return None
    
    def send_packet(self, destination_id: str, data: Any, priority: int = 1):
        """
        Crea y envía un nuevo paquete.
        
        Solo disponible para nodos que pueden generar datos.
        """
        if not self.capabilities.get("can_generate_data", False):
            print(f"[{self.env.now:.4f}] {self.id} ({self.role.value}) CANNOT generate data")
            return
        
        packet = Packet(
            packet_id=f"PKT-{self.id}-{self.packets_sent}",
            source_id=self.id,
            destination_id=destination_id,
            data=data,
            timestamp_created=self.env.now,
            priority=priority
        )
        
        packet.add_hop(self.id)
        self.packets_sent += 1
        
        # Enviar al siguiente salto
        next_hop = self._get_next_hop(destination_id)
        if next_hop:
            next_hop.receive_packet(packet)
            print(f"[{self.env.now:.4f}] {self.id} ({self.role.value}) SENT packet {packet.packet_id} to {next_hop.id}")
        else:
            self.packets_dropped += 1
            print(f"[{self.env.now:.4f}] {self.id} ({self.role.value}) DROPPED packet {packet.packet_id} (no neighbors)")
    
    def receive_packet(self, packet: Packet):
        """
        Recibe un paquete de otro nodo y lo pone en la cola de procesamiento.
        """
        packet.timestamp_sent = self.env.now
        self.packet_queue.put(packet)
    
    def add_neighbor(self, neighbor: 'NodeAgent'):
        """Agrega un vecino a la lista de nodos alcanzables."""
        if neighbor not in self.neighbors and neighbor.id != self.id:
            self.neighbors.append(neighbor)
    
    def update_routing_table(self, destination: str, next_hop: str):
        """Actualiza la tabla de enrutamiento."""
        self.routing_table[destination] = next_hop
    
    def change_role(self, new_role: NodeRole):
        """
        Cambia el rol del nodo dinámicamente.
        
        PSEUDOCÓDIGO:
        - Verificar si la promoción es válida
        - Actualizar capacidades según el nuevo rol
        - Notificar a vecinos del cambio
        - Actualizar routing tables
        """
        if RoleCapabilities.can_promote_to(self.role, new_role):
            old_role = self.role
            self.role = new_role
            self.capabilities = RoleCapabilities.get_capabilities(new_role)
            self.processing_delay = self.capabilities.get("processing_delay", 0.001)
            self.max_buffer_size = self.capabilities.get("max_buffer_size", 10)
            print(f"[{self.env.now:.4f}] {self.id} ROLE CHANGED: {old_role.value} -> {new_role.value}")
        else:
            print(f"[{self.env.now:.4f}] {self.id} CANNOT change from {self.role.value} to {new_role.value}")
    
    def get_metrics(self) -> dict:
        """Retorna las métricas del nodo."""
        avg_delay = self.total_delay / self.packets_received if self.packets_received > 0 else 0
        
        return {
            "node_id": self.id,
            "role": self.role.value,
            "packets_sent": self.packets_sent,
            "packets_received": self.packets_received,
            "packets_forwarded": self.packets_forwarded,
            "packets_dropped": self.packets_dropped,
            "avg_delay": avg_delay,
            "total_delay": self.total_delay
        }
    
    def __repr__(self):
        return f"NodeAgent(id={self.id}, role={self.role.value}, neighbors={len(self.neighbors)})"
