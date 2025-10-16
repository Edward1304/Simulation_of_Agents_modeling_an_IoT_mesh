"""
Script simple para probar la simulación con diferentes configuraciones.
"""

import sys
from pathlib import Path

# Configurar encoding para Windows
if sys.platform == "win32":
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# Agregar src al path
sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from environment.network import NetworkEnvironment, NetworkConfig
from environment.topology import TopologyType

print("="*70)
print("PRUEBA SIMPLE DE SIMULACION")
print("="*70 + "\n")

# Prueba 1: Red pequeña con topología FULL_MESH
print("\nPRUEBA 1: Full Mesh (10 nodos)")
print("-"*70)

config1 = NetworkConfig(
    num_nodes=10,
    topology_type=TopologyType.FULL_MESH,
    simulation_time=50.0,
    transmission_range=300.0,
    
    # Distribución de roles
    num_border_routers=1,
    num_leaders=1,
    num_routers=3,
    
    # Tráfico reducido para evitar congestión
    packet_generation_rate=0.2,  # Reducido de 0.5 a 0.2
    packet_generation_start=5.0,
    packet_generation_end=45.0
)

network1 = NetworkEnvironment(config1)
network1.setup()
network1.run()
network1.print_metrics()

print("\n" + "="*70)
print("Prueba completada con exito!")
print("="*70)
