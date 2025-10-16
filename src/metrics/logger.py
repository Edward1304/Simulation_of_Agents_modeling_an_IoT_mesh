"""
Sistema de logging para la simulación de red mesh.

Registra eventos como:
- Envío de paquetes
- Recepción de paquetes
- Reenvío de paquetes
- Paquetes descartados
- Cambios de rol
- Fallos de nodos
"""

import json
from datetime import datetime
from typing import List, Dict, Any, Optional
from dataclasses import dataclass, asdict
from enum import Enum


class EventType(Enum):
    """Tipos de eventos registrables."""
    PACKET_SENT = "packet_sent"
    PACKET_RECEIVED = "packet_received"
    PACKET_FORWARDED = "packet_forwarded"
    PACKET_DROPPED = "packet_dropped"
    NODE_ROLE_CHANGED = "node_role_changed"
    NODE_FAILED = "node_failed"
    NODE_RECOVERED = "node_recovered"
    TOPOLOGY_CHANGED = "topology_changed"
    ROUTE_DISCOVERED = "route_discovered"


@dataclass
class SimulationEvent:
    """Evento de simulación."""
    timestamp: float
    event_type: EventType
    node_id: str
    description: str
    data: Optional[Dict[str, Any]] = None
    
    def to_dict(self) -> dict:
        """Convierte el evento a diccionario."""
        return {
            "timestamp": self.timestamp,
            "event_type": self.event_type.value,
            "node_id": self.node_id,
            "description": self.description,
            "data": self.data
        }


class SimulationLogger:
    """Logger para eventos de simulación."""
    
    def __init__(self):
        self.events: List[SimulationEvent] = []
        self.start_time = datetime.now()
    
    def log_event(
        self,
        timestamp: float,
        event_type: EventType,
        node_id: str,
        description: str,
        data: Optional[Dict[str, Any]] = None
    ):
        """
        Registra un evento de simulación.
        
        PSEUDOCÓDIGO:
        - Crear SimulationEvent con los parámetros
        - Agregar a lista de eventos
        - Opcionalmente imprimir en consola
        """
        event = SimulationEvent(
            timestamp=timestamp,
            event_type=event_type,
            node_id=node_id,
            description=description,
            data=data
        )
        
        self.events.append(event)
    
    def log_packet_sent(self, timestamp: float, node_id: str, packet_id: str, destination: str):
        """Registra el envío de un paquete."""
        self.log_event(
            timestamp=timestamp,
            event_type=EventType.PACKET_SENT,
            node_id=node_id,
            description=f"Sent packet {packet_id} to {destination}",
            data={"packet_id": packet_id, "destination": destination}
        )
    
    def log_packet_received(self, timestamp: float, node_id: str, packet_id: str, source: str, delay: float):
        """Registra la recepción de un paquete."""
        self.log_event(
            timestamp=timestamp,
            event_type=EventType.PACKET_RECEIVED,
            node_id=node_id,
            description=f"Received packet {packet_id} from {source}",
            data={"packet_id": packet_id, "source": source, "delay": delay}
        )
    
    def log_packet_forwarded(self, timestamp: float, node_id: str, packet_id: str, next_hop: str):
        """Registra el reenvío de un paquete."""
        self.log_event(
            timestamp=timestamp,
            event_type=EventType.PACKET_FORWARDED,
            node_id=node_id,
            description=f"Forwarded packet {packet_id} to {next_hop}",
            data={"packet_id": packet_id, "next_hop": next_hop}
        )
    
    def log_packet_dropped(self, timestamp: float, node_id: str, packet_id: str, reason: str):
        """Registra el descarte de un paquete."""
        self.log_event(
            timestamp=timestamp,
            event_type=EventType.PACKET_DROPPED,
            node_id=node_id,
            description=f"Dropped packet {packet_id}: {reason}",
            data={"packet_id": packet_id, "reason": reason}
        )
    
    def log_role_change(self, timestamp: float, node_id: str, old_role: str, new_role: str):
        """Registra un cambio de rol."""
        self.log_event(
            timestamp=timestamp,
            event_type=EventType.NODE_ROLE_CHANGED,
            node_id=node_id,
            description=f"Role changed from {old_role} to {new_role}",
            data={"old_role": old_role, "new_role": new_role}
        )
    
    def get_events_by_type(self, event_type: EventType) -> List[SimulationEvent]:
        """Retorna todos los eventos de un tipo específico."""
        return [e for e in self.events if e.event_type == event_type]
    
    def get_events_by_node(self, node_id: str) -> List[SimulationEvent]:
        """Retorna todos los eventos de un nodo específico."""
        return [e for e in self.events if e.node_id == node_id]
    
    def get_event_count_by_type(self) -> Dict[str, int]:
        """Retorna el conteo de eventos por tipo."""
        counts: Dict[str, int] = {}
        for event in self.events:
            event_type_str = event.event_type.value
            counts[event_type_str] = counts.get(event_type_str, 0) + 1
        return counts
    
    def export_to_json(self, filename: str):
        """
        Exporta los eventos a un archivo JSON.
        
        Args:
            filename: Ruta del archivo de salida
        """
        events_data = [event.to_dict() for event in self.events]
        
        output = {
            "simulation_start": self.start_time.isoformat(),
            "total_events": len(self.events),
            "events": events_data
        }
        
        with open(filename, 'w') as f:
            json.dump(output, f, indent=2)
        
        print(f"Events exported to {filename}")
    
    def export_to_csv(self, filename: str):
        """
        Exporta los eventos a un archivo CSV.
        
        Args:
            filename: Ruta del archivo de salida
        """
        import csv
        
        with open(filename, 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(["Timestamp", "Event Type", "Node ID", "Description", "Data"])
            
            for event in self.events:
                writer.writerow([
                    event.timestamp,
                    event.event_type.value,
                    event.node_id,
                    event.description,
                    json.dumps(event.data) if event.data else ""
                ])
        
        print(f"Events exported to {filename}")
    
    def print_summary(self):
        """Imprime un resumen de los eventos registrados."""
        print("\n" + "="*60)
        print("EVENT LOG SUMMARY")
        print("="*60)
        print(f"Total Events: {len(self.events)}")
        
        print("\nEvent Count by Type:")
        for event_type, count in sorted(self.get_event_count_by_type().items()):
            print(f"  {event_type}: {count}")
        
        print("="*60 + "\n")
    
    def print_recent_events(self, n: int = 10):
        """Imprime los últimos N eventos."""
        print(f"\n=== LAST {n} EVENTS ===")
        for event in self.events[-n:]:
            print(f"[{event.timestamp:.4f}] {event.node_id} - {event.event_type.value}: {event.description}")
        print("="*60 + "\n")
