"""
Cálculo del Tiempo Medio de Recepción (TMR) para la red mesh.

TMR = tiempo promedio que tarda un paquete en llegar desde el origen hasta el destino.

Incluye:
- TMR global de la red
- TMR por nodo
- TMR por par origen-destino
"""

from typing import Dict, List, Tuple
from dataclasses import dataclass


@dataclass
class TMRRecord:
    """Registro de tiempo de recepción para un paquete."""
    packet_id: str
    source_id: str
    destination_id: str
    reception_time: float  # Tiempo desde creación hasta recepción


class TMRCalculator:
    """Calculadora del Tiempo Medio de Recepción (TMR)."""
    
    def __init__(self):
        self.records: List[TMRRecord] = []
    
    def record_reception(
        self,
        packet_id: str,
        source_id: str,
        destination_id: str,
        timestamp_created: float,
        timestamp_received: float
    ):
        """
        Registra la recepción de un paquete.
        
        PSEUDOCÓDIGO:
        - Calcular reception_time = timestamp_received - timestamp_created
        - Crear TMRRecord
        - Agregar a lista
        """
        reception_time = timestamp_received - timestamp_created
        
        record = TMRRecord(
            packet_id=packet_id,
            source_id=source_id,
            destination_id=destination_id,
            reception_time=reception_time
        )
        
        self.records.append(record)
    
    def get_global_tmr(self) -> float:
        """
        Calcula el TMR global de la red.
        
        TMR_global = (Σ reception_time) / N
        donde N = número total de paquetes recibidos
        """
        if not self.records:
            return 0.0
        
        total_time = sum(record.reception_time for record in self.records)
        return total_time / len(self.records)
    
    def get_tmr_by_node(self) -> Dict[str, float]:
        """
        Calcula el TMR por nodo destino.
        
        Returns:
            Diccionario {node_id: TMR}
        """
        records_by_node: Dict[str, List[float]] = {}
        
        for record in self.records:
            if record.destination_id not in records_by_node:
                records_by_node[record.destination_id] = []
            records_by_node[record.destination_id].append(record.reception_time)
        
        tmr_by_node = {}
        for node_id, times in records_by_node.items():
            tmr_by_node[node_id] = sum(times) / len(times) if times else 0.0
        
        return tmr_by_node
    
    def get_tmr_by_source(self) -> Dict[str, float]:
        """
        Calcula el TMR por nodo origen.
        
        Returns:
            Diccionario {node_id: TMR}
        """
        records_by_source: Dict[str, List[float]] = {}
        
        for record in self.records:
            if record.source_id not in records_by_source:
                records_by_source[record.source_id] = []
            records_by_source[record.source_id].append(record.reception_time)
        
        tmr_by_source = {}
        for node_id, times in records_by_source.items():
            tmr_by_source[node_id] = sum(times) / len(times) if times else 0.0
        
        return tmr_by_source
    
    def get_tmr_by_pair(self) -> Dict[Tuple[str, str], float]:
        """
        Calcula el TMR por par origen-destino.
        
        Returns:
            Diccionario {(source_id, dest_id): TMR}
        """
        records_by_pair: Dict[Tuple[str, str], List[float]] = {}
        
        for record in self.records:
            pair = (record.source_id, record.destination_id)
            if pair not in records_by_pair:
                records_by_pair[pair] = []
            records_by_pair[pair].append(record.reception_time)
        
        tmr_by_pair = {}
        for pair, times in records_by_pair.items():
            tmr_by_pair[pair] = sum(times) / len(times) if times else 0.0
        
        return tmr_by_pair
    
    def get_min_max_tmr(self) -> Tuple[float, float]:
        """Retorna el TMR mínimo y máximo."""
        if not self.records:
            return (0.0, 0.0)
        
        times = [record.reception_time for record in self.records]
        return (min(times), max(times))
    
    def get_tmr_statistics(self) -> dict:
        """Retorna estadísticas completas del TMR."""
        if not self.records:
            return {
                "global_tmr": 0.0,
                "min_tmr": 0.0,
                "max_tmr": 0.0,
                "std_dev": 0.0,
                "total_packets": 0
            }
        
        times = [record.reception_time for record in self.records]
        mean = sum(times) / len(times)
        variance = sum((t - mean) ** 2 for t in times) / len(times)
        std_dev = variance ** 0.5
        
        return {
            "global_tmr": mean,
            "min_tmr": min(times),
            "max_tmr": max(times),
            "std_dev": std_dev,
            "total_packets": len(times)
        }
    
    def print_summary(self):
        """Imprime un resumen de las métricas TMR."""
        if not self.records:
            print("No TMR records available.")
            return
        
        stats = self.get_tmr_statistics()
        
        print("\n" + "="*60)
        print("TMR (Tiempo Medio de Recepción) SUMMARY")
        print("="*60)
        print(f"Total Packets Received: {stats['total_packets']}")
        print(f"Global TMR: {stats['global_tmr']:.4f}s")
        print(f"Min TMR: {stats['min_tmr']:.4f}s")
        print(f"Max TMR: {stats['max_tmr']:.4f}s")
        print(f"Std Deviation: {stats['std_dev']:.4f}s")
        
        print("\nTMR by Destination Node:")
        for node_id, tmr in sorted(self.get_tmr_by_node().items()):
            print(f"  {node_id}: {tmr:.4f}s")
        
        print("\nTMR by Source Node:")
        for node_id, tmr in sorted(self.get_tmr_by_source().items()):
            print(f"  {node_id}: {tmr:.4f}s")
        
        print("="*60 + "\n")
