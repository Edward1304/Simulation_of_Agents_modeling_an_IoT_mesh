"""
Módulo para calcular y registrar delays de comunicación.

Métricas incluidas:
- Delay end-to-end
- Delay por salto
- Delay de procesamiento
- Delay de transmisión
"""

from typing import List, Dict
from dataclasses import dataclass


@dataclass
class DelayMetric:
    """Métrica de delay para un paquete."""
    packet_id: str
    source_id: str
    destination_id: str
    timestamp_created: float
    timestamp_received: float
    total_delay: float
    hop_count: int
    route: List[str]
    
    @property
    def delay_per_hop(self) -> float:
        """Retorna el delay promedio por salto."""
        return self.total_delay / self.hop_count if self.hop_count > 0 else 0


class DelayCalculator:
    """Calculadora de métricas de delay."""
    
    def __init__(self):
        self.delay_records: List[DelayMetric] = []
    
    def record_packet(
        self,
        packet_id: str,
        source_id: str,
        destination_id: str,
        timestamp_created: float,
        timestamp_received: float,
        hop_count: int,
        route: List[str]
    ):
        """
        Registra una métrica de delay para un paquete.
        
        PSEUDOCÓDIGO:
        - Calcular total_delay = timestamp_received - timestamp_created
        - Crear DelayMetric
        - Agregar a lista de registros
        """
        total_delay = timestamp_received - timestamp_created
        
        metric = DelayMetric(
            packet_id=packet_id,
            source_id=source_id,
            destination_id=destination_id,
            timestamp_created=timestamp_created,
            timestamp_received=timestamp_received,
            total_delay=total_delay,
            hop_count=hop_count,
            route=route
        )
        
        self.delay_records.append(metric)
    
    def get_average_delay(self) -> float:
        """Retorna el delay promedio de todos los paquetes."""
        if not self.delay_records:
            return 0.0
        
        total = sum(record.total_delay for record in self.delay_records)
        return total / len(self.delay_records)
    
    def get_average_delay_by_source(self) -> Dict[str, float]:
        """Retorna el delay promedio agrupado por nodo fuente."""
        delays_by_source: Dict[str, List[float]] = {}
        
        for record in self.delay_records:
            if record.source_id not in delays_by_source:
                delays_by_source[record.source_id] = []
            delays_by_source[record.source_id].append(record.total_delay)
        
        averages = {}
        for source_id, delays in delays_by_source.items():
            averages[source_id] = sum(delays) / len(delays) if delays else 0.0
        
        return averages
    
    def get_average_delay_by_hop_count(self) -> Dict[int, float]:
        """Retorna el delay promedio agrupado por número de saltos."""
        delays_by_hops: Dict[int, List[float]] = {}
        
        for record in self.delay_records:
            if record.hop_count not in delays_by_hops:
                delays_by_hops[record.hop_count] = []
            delays_by_hops[record.hop_count].append(record.total_delay)
        
        averages = {}
        for hop_count, delays in delays_by_hops.items():
            averages[hop_count] = sum(delays) / len(delays) if delays else 0.0
        
        return averages
    
    def get_percentile_delay(self, percentile: float = 95.0) -> float:
        """
        Retorna el delay en un percentil específico.
        
        Args:
            percentile: Percentil deseado (0-100)
        """
        if not self.delay_records:
            return 0.0
        
        delays = sorted([record.total_delay for record in self.delay_records])
        index = int((percentile / 100) * len(delays))
        return delays[min(index, len(delays) - 1)]
    
    def print_summary(self):
        """Imprime un resumen de las métricas de delay."""
        if not self.delay_records:
            print("No delay records available.")
            return
        
        avg_delay = self.get_average_delay()
        p95_delay = self.get_percentile_delay(95)
        p99_delay = self.get_percentile_delay(99)
        
        print("\n" + "="*60)
        print("DELAY METRICS SUMMARY")
        print("="*60)
        print(f"Total Packets: {len(self.delay_records)}")
        print(f"Average Delay: {avg_delay:.4f}s")
        print(f"P95 Delay: {p95_delay:.4f}s")
        print(f"P99 Delay: {p99_delay:.4f}s")
        
        print("\nAverage Delay by Hop Count:")
        for hop_count, avg in sorted(self.get_average_delay_by_hop_count().items()):
            print(f"  {hop_count} hops: {avg:.4f}s")
        
        print("="*60 + "\n")
