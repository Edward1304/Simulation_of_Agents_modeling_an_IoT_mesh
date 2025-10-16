"""
Script principal para ejecutar la simulación de red IoT Mesh.

FLUJO PRINCIPAL:
1. Cargar configuración
2. Crear entorno de red
3. Configurar nodos y topología
4. Ejecutar simulación
5. Recolectar y mostrar métricas
6. Exportar resultados
"""

import sys
from pathlib import Path

# Agregar src al path para imports
sys.path.insert(0, str(Path(__file__).parent))

from environment.network import NetworkEnvironment, NetworkConfig
from environment.topology import TopologyType
from metrics.logger import SimulationLogger
from metrics.tmr import TMRCalculator
from metrics.delay import DelayCalculator


def main():
    """
    Función principal de la simulación.
    
    PSEUDOCÓDIGO:
    
    1. Configuración
       - Definir número de nodos
       - Definir distribución de roles
       - Definir tipo de topología
       - Definir parámetros de tráfico
    
    2. Inicialización
       - Crear NetworkEnvironment
       - Configurar nodos con roles
       - Establecer topología
       - Configurar enrutamiento básico
    
    3. Ejecución
       - Iniciar generación de tráfico
       - Ejecutar simulación durante tiempo definido
       - Capturar eventos y métricas
    
    4. Análisis
       - Calcular TMR global y por nodo
       - Calcular latencias
       - Calcular tasa de entrega
       - Analizar número de saltos
    
    5. Reportes
       - Mostrar métricas en consola
       - Exportar logs a JSON/CSV
       - Generar gráficas (opcional)
    """
    
    print("="*70)
    print("IoT MESH NETWORK SIMULATION")
    print("Multi-protocol Mesh Network based on ESP32-C6")
    print("="*70 + "\n")
    
    # ===== 1. CONFIGURACIÓN =====
    config = NetworkConfig(
        num_nodes=10,
        topology_type=TopologyType.DISTANCE_BASED,
        simulation_time=100.0,
        transmission_range=300.0,
        area_size=(1000, 1000),
        
        # Distribución de roles
        num_border_routers=1,
        num_leaders=1,
        num_routers=3,
        # El resto (5 nodos) serán End Devices
        
        # Parámetros de tráfico
        packet_generation_rate=0.5,  # 0.5 paquetes/segundo por nodo
        packet_generation_start=5.0,
        packet_generation_end=90.0
    )
    
    print("Configuration:")
    print(f"  - Total nodes: {config.num_nodes}")
    print(f"  - Border Routers: {config.num_border_routers}")
    print(f"  - Leaders: {config.num_leaders}")
    print(f"  - Routers: {config.num_routers}")
    print(f"  - End Devices: {config.num_nodes - config.num_border_routers - config.num_leaders - config.num_routers}")
    print(f"  - Topology: {config.topology_type.value}")
    print(f"  - Transmission range: {config.transmission_range}m")
    print(f"  - Simulation time: {config.simulation_time}s")
    print(f"  - Packet generation rate: {config.packet_generation_rate} pkt/s\n")
    
    # ===== 2. INICIALIZACIÓN =====
    network = NetworkEnvironment(config)
    network.setup()
    
    # ===== 3. EJECUCIÓN =====
    network.run()
    
    # ===== 4. ANÁLISIS =====
    network.print_metrics()
    
    # ===== 5. REPORTES =====
    print("\n" + "="*70)
    print("SIMULATION COMPLETED SUCCESSFULLY")
    print("="*70 + "\n")
    
    print("Next steps for extending this simulation:")
    print("  1. Implement dynamic role changes (leader election)")
    print("  2. Add node failure scenarios")
    print("  3. Implement more sophisticated routing algorithms")
    print("  4. Add energy consumption models")
    print("  5. Integrate game theory for strategy optimization")
    print("  6. Add evolutionary algorithms for network adaptation")
    print("  7. Implement Quality of Service (QoS) mechanisms")
    print("  8. Add visualization of network topology and packet flow")
    

if __name__ == "__main__":
    """
    PUNTO DE ENTRADA DE LA SIMULACIÓN
    
    Para ejecutar:
        python src/main.py
    
    O si SimPy no está instalado:
        pip install simpy
        python src/main.py
    
    EXTENSIONES FUTURAS:
    
    - Teoría de Juegos:
        * Modelar estrategias de cooperación vs competencia
        * Implementar replicadores dinámicos
        * Estudiar equilibrios de Nash en enrutamiento
    
    - Optimización Adaptativa:
        * Algoritmos genéticos para configuración de red
        * Aprendizaje por refuerzo para selección de rutas
        * Optimización multi-objetivo (latencia, energía, confiabilidad)
    
    - Autorreconfiguración:
        * Detección de fallos de nodos
        * Elección dinámica de líder
        * Balanceo de carga automático
    
    - Métricas Avanzadas:
        * Throughput por nodo y global
        * Fairness en el acceso al canal
        * Análisis de cuellos de botella
        * Impacto de la topología en el rendimiento
    """
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nSimulation interrupted by user.")
    except Exception as e:
        print(f"\n\nERROR: {e}")
        import traceback
        traceback.print_exc()
