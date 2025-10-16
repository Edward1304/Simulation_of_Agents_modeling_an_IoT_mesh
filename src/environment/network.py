"""
NetworkEnvironment: Entorno de simulación para la red mesh.

Gestiona:
- Tiempo de simulación (SimPy)
- Creación y configuración de nodos
- Generación de tráfico
- Recolección de métricas
- Eventos de falla y reconfiguración
"""

import simpy
from typing import List, Dict, Optional
from dataclasses import dataclass

from agents.node_agent import NodeAgent
from agents.roles import NodeRole
from .topology import TopologyGenerator, TopologyType


@dataclass
class NetworkConfig:
    """Configuración de la red."""
    num_nodes: int = 10
    topology_type: TopologyType = TopologyType.DISTANCE_BASED
    simulation_time: float = 100.0
    transmission_range: float = 200.0
    area_size: tuple = (1000, 1000)
    
    # Distribución de roles
    num_border_routers: int = 1
    num_leaders: int = 1
    num_routers: int = 3
    # El resto serán End Devices
    
    # Parámetros de tráfico
    packet_generation_rate: float = 0.5  # paquetes por segundo
    packet_generation_start: float = 5.0  # inicio de generación
    packet_generation_end: float = 90.0  # fin de generación


class NetworkEnvironment:
    """
    Entorno de simulación de la red mesh.
    
    RESPONSABILIDADES:
    - Crear y configurar nodos con roles específicos
    - Establecer topología de red
    - Generar tráfico de prueba
    - Ejecutar simulación
    - Recolectar y reportar métricas
    """
    
    def __init__(self, config: NetworkConfig):
        self.config = config
        self.env = simpy.Environment()
        self.nodes: List[NodeAgent] = []
        self.nodes_by_id: Dict[str, NodeAgent] = {}
        
        # Métricas globales
        self.total_packets_generated = 0
        self.total_packets_delivered = 0
        self.simulation_logs = []
        
        # Auto-setup cuando se crea el entorno
        self.setup()
        
    def setup(self):
        """
        Configura el entorno de simulación.
        
        PSEUDOCÓDIGO:
        1. Generar posiciones para los nodos
        2. Crear nodos con roles asignados
        3. Establecer topología de red
        4. Configurar tablas de enrutamiento básicas
        5. Programar eventos de generación de tráfico
        """
        print("=== SETTING UP NETWORK ENVIRONMENT ===")
        
        # 1. Generar posiciones
        positions = TopologyGenerator.generate_positions(
            self.config.num_nodes,
            self.config.area_size
        )
        
        # 2. Crear nodos con roles
        self._create_nodes(positions)
        
        # 3. Establecer topología
        self._setup_topology(positions)
        
        # 4. Configurar enrutamiento básico
        self._setup_routing()
        
        # 5. Programar generación de tráfico
        self._schedule_traffic()
        
        print("=== SETUP COMPLETE ===\n")
    
    def _create_nodes(self, positions: List[tuple]):
        """
        Crea los nodos con roles asignados.
        
        PSEUDOCÓDIGO:
        - Primero crear Border Routers
        - Luego Leaders
        - Luego Routers
        - El resto como End Devices
        """
        roles_to_assign = []
        
        # Asignar roles según configuración
        roles_to_assign.extend([NodeRole.BORDER_ROUTER] * self.config.num_border_routers)
        roles_to_assign.extend([NodeRole.LEADER] * self.config.num_leaders)
        roles_to_assign.extend([NodeRole.ROUTER] * self.config.num_routers)
        
        # Resto son End Devices
        num_end_devices = self.config.num_nodes - len(roles_to_assign)
        roles_to_assign.extend([NodeRole.END_DEVICE] * num_end_devices)
        
        # Crear nodos
        for i in range(self.config.num_nodes):
            node_id = f"N{i:02d}"
            role = roles_to_assign[i] if i < len(roles_to_assign) else NodeRole.END_DEVICE
            
            node = NodeAgent(
                node_id=node_id,
                role=role,
                env=self.env,
                position=positions[i],
                transmission_range=self.config.transmission_range
            )
            
            self.nodes.append(node)
            self.nodes_by_id[node_id] = node
        
        print(f"Created {len(self.nodes)} nodes:")
        for node in self.nodes:
            print(f"  - {node.id}: {node.role.value} at position {node.position}")
    
    def _setup_topology(self, positions: List[tuple]):
        """
        Establece la topología de red.
        
        PSEUDOCÓDIGO:
        - Según topology_type, generar conexiones
        - Aplicar conexiones a los nodos
        - Mostrar información de topología
        """
        print(f"\nSetting up {self.config.topology_type.value} topology...")
        
        if self.config.topology_type == TopologyType.FULL_MESH:
            connections = TopologyGenerator.create_full_mesh(self.nodes)
        elif self.config.topology_type == TopologyType.TREE:
            connections = TopologyGenerator.create_tree_topology(self.nodes)
        elif self.config.topology_type == TopologyType.RANDOM:
            connections = TopologyGenerator.create_random_topology(self.nodes)
        elif self.config.topology_type == TopologyType.DISTANCE_BASED:
            connections = TopologyGenerator.create_distance_based_topology(
                self.nodes,
                positions,
                self.config.transmission_range
            )
        else:
            connections = []
        
        TopologyGenerator.apply_topology(self.nodes, connections)
        TopologyGenerator.print_topology_info(self.nodes)
    
    def _setup_routing(self):
        """
        Configura tablas de enrutamiento básicas usando algoritmo mejorado.
        
        ESTRATEGIA:
        1. BR puede recibir paquetes de cualquiera (es el destino final)
        2. Leader reenvía solo hacia BR
        3. Routers/ED envían hacia Leader o BR (el más cercano en hops)
        
        Esto previene loops: ED→R→L→BR (camino único ascendente)
        """
        # Encontrar BR y Leaders
        border_routers = [n for n in self.nodes if n.role == NodeRole.BORDER_ROUTER]
        leaders = [n for n in self.nodes if n.role == NodeRole.LEADER]
        
        if not border_routers:
            print("WARNING: No Border Router found in network!")
            return
        
        br = border_routers[0]  # Asumimos 1 BR por simplicidad
        
        # 1. BR no necesita routing table (es destino final)
        
        # 2. Leaders envían todo hacia BR si es vecino directo
        for leader in leaders:
            if br in leader.neighbors:
                # Ruta directa hacia BR
                for target in self.nodes:
                    if target.id != leader.id:
                        leader.update_routing_table(target.id, br.id)
            else:
                # Buscar Router que esté más cerca del BR
                for neighbor in leader.neighbors:
                    if neighbor.role == NodeRole.ROUTER and br in neighbor.neighbors:
                        for target in self.nodes:
                            if target.id != leader.id:
                                leader.update_routing_table(target.id, neighbor.id)
                        break
        
        # 3. Routers y End Devices: enviar hacia Leader o BR (el más cercano)
        for node in self.nodes:
            if node.role in [NodeRole.ROUTER, NodeRole.END_DEVICE]:
                target_node = None
                
                # Prioridad 1: BR directo
                if br in node.neighbors:
                    target_node = br
                # Prioridad 2: Leader directo
                elif leaders and leaders[0] in node.neighbors:
                    target_node = leaders[0]
                # Prioridad 3: Cualquier Router/Leader
                else:
                    for neighbor in node.neighbors:
                        if neighbor.role in [NodeRole.LEADER, NodeRole.ROUTER, NodeRole.BORDER_ROUTER]:
                            target_node = neighbor
                            break
                
                # Establecer rutas hacia ese target
                if target_node:
                    for target in self.nodes:
                        if target.id != node.id:
                            node.update_routing_table(target.id, target_node.id)
        
        print("Routing tables configured.")
    
    def _schedule_traffic(self):
        """
        Programa la generación de tráfico durante la simulación.
        
        PSEUDOCÓDIGO:
        - Cada End Device genera paquetes periódicamente
        - Destino aleatorio entre todos los nodos
        - Intervalos de tiempo según packet_generation_rate
        """
        # Obtener End Devices y Routers (que también pueden generar datos)
        data_generators = [
            n for n in self.nodes 
            if n.capabilities.get("can_generate_data", False)
        ]
        
        for node in data_generators:
            self.env.process(self._traffic_generator(node))
    
    def _traffic_generator(self, node: NodeAgent):
        """
        Proceso generador de tráfico para un nodo.
        
        PSEUDOCÓDIGO:
        - Esperar hasta packet_generation_start
        - Mientras simulation_time < packet_generation_end:
            * Elegir destino aleatorio
            * Generar paquete con datos
            * Enviar paquete
            * Esperar intervalo aleatorio
        """
        # Esperar inicio
        yield self.env.timeout(self.config.packet_generation_start)
        
        while self.env.now < self.config.packet_generation_end:
            # Elegir destino aleatorio (diferente al origen)
            possible_destinations = [n for n in self.nodes if n.id != node.id]
            if possible_destinations:
                destination = possible_destinations[
                    int(self.env.now * 7 + int(node.id[1:])) % len(possible_destinations)
                ]
                
                # Generar y enviar paquete
                data = {
                    "sensor_reading": self.env.now * 10,
                    "temperature": 20 + (self.env.now % 10)
                }
                node.send_packet(destination.id, data)
                self.total_packets_generated += 1
            
            # Esperar intervalo aleatorio
            interval = 1.0 / self.config.packet_generation_rate
            yield self.env.timeout(interval)
    
    def run(self):
        """
        Ejecuta la simulación.
        
        PSEUDOCÓDIGO:
        - Iniciar simulación SimPy
        - Ejecutar hasta simulation_time
        - Recolectar métricas finales
        """
        print(f"=== STARTING SIMULATION (duration: {self.config.simulation_time}s) ===\n")
        
        try:
            self.env.run(until=self.config.simulation_time)
        except Exception as e:
            print(f"Simulation error: {e}")
        
        print(f"\n=== SIMULATION COMPLETE (time: {self.env.now:.2f}s) ===\n")
    
    def get_network_metrics(self) -> dict:
        """
        Recolecta y retorna métricas de toda la red.
        
        Returns:
            Diccionario con métricas globales y por nodo
        """
        node_metrics = [node.get_metrics() for node in self.nodes]
        
        total_received = sum(m["packets_received"] for m in node_metrics)
        total_sent = sum(m["packets_sent"] for m in node_metrics)
        total_forwarded = sum(m["packets_forwarded"] for m in node_metrics)
        total_dropped = sum(m["packets_dropped"] for m in node_metrics)
        
        # Calcular TMR global
        total_delays = [m["total_delay"] for m in node_metrics]
        total_receptions = [m["packets_received"] for m in node_metrics]
        
        global_tmr = sum(total_delays) / sum(total_receptions) if sum(total_receptions) > 0 else 0
        
        return {
            "simulation_time": self.env.now,
            "total_nodes": len(self.nodes),
            "total_packets_generated": self.total_packets_generated,
            "total_packets_sent": total_sent,
            "total_packets_received": total_received,
            "total_packets_forwarded": total_forwarded,
            "total_packets_dropped": total_dropped,
            "delivery_ratio": total_received / total_sent if total_sent > 0 else 0,
            "global_tmr": global_tmr,
            "node_metrics": node_metrics
        }
    
    def print_metrics(self):
        """Imprime las métricas de la simulación."""
        metrics = self.get_network_metrics()
        
        print("\n" + "="*60)
        print("NETWORK METRICS SUMMARY")
        print("="*60)
        print(f"Simulation Time: {metrics['simulation_time']:.2f}s")
        print(f"Total Nodes: {metrics['total_nodes']}")
        print(f"Packets Generated: {metrics['total_packets_generated']}")
        print(f"Packets Sent: {metrics['total_packets_sent']}")
        print(f"Packets Received: {metrics['total_packets_received']}")
        print(f"Packets Forwarded: {metrics['total_packets_forwarded']}")
        print(f"Packets Dropped: {metrics['total_packets_dropped']}")
        print(f"Delivery Ratio: {metrics['delivery_ratio']:.2%}")
        print(f"Global TMR (Avg Delay): {metrics['global_tmr']:.4f}s")
        print("="*60)
        
        print("\nPER-NODE METRICS:")
        print("-"*60)
        for node_metric in metrics['node_metrics']:
            print(f"{node_metric['node_id']} ({node_metric['role']}):")
            print(f"  Sent: {node_metric['packets_sent']}, "
                  f"Received: {node_metric['packets_received']}, "
                  f"Forwarded: {node_metric['packets_forwarded']}, "
                  f"Dropped: {node_metric['packets_dropped']}")
            print(f"  Avg Delay: {node_metric['avg_delay']:.4f}s")
        print("="*60 + "\n")
