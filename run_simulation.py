"""
Script simple para ejecutar simulaciones y ver metricas facilmente.

USO:
    python run_simulation.py                  # Simulacion basica
    python run_simulation.py --topology tree  # Especificar topologia
    python run_simulation.py --nodes 20       # Cambiar numero de nodos
    python run_simulation.py --time 100       # Cambiar duracion
"""

import sys
from pathlib import Path
import argparse

# Agregar src al path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from environment.network import NetworkEnvironment, NetworkConfig
from environment.topology import TopologyType


def print_header(title):
    """Imprime un encabezado formateado."""
    print("\n" + "="*70)
    print(f"  {title}")
    print("="*70)


def print_metrics_summary(env):
    """Imprime un resumen visual de las metricas."""
    print_header("RESUMEN DE METRICAS")
    
    # Calcular totales
    total_sent = sum(n.packets_sent for n in env.nodes)
    total_received = sum(n.packets_received for n in env.nodes)
    total_forwarded = sum(n.packets_forwarded for n in env.nodes)
    total_dropped = sum(n.packets_dropped for n in env.nodes)
    
    delivery_ratio = (total_received / total_sent * 100) if total_sent > 0 else 0
    
    # Calcular TMR promedio
    total_delay = sum(n.total_delay for n in env.nodes)
    tmr = total_delay / total_received if total_received > 0 else 0
    
    print(f"\n  Duracion de simulacion:  {env.config.simulation_time}s")
    print(f"  Topologia:               {env.config.topology_type.value}")
    print(f"  Nodos totales:           {len(env.nodes)}")
    print(f"  Rango de transmision:    {env.config.transmission_range}m")
    print()
    print(f"  {'METRICA':<30} {'VALOR':>15}")
    print(f"  {'-'*30} {'-'*15}")
    print(f"  {'Paquetes generados':<30} {total_sent:>15}")
    print(f"  {'Paquetes recibidos':<30} {total_received:>15}")
    print(f"  {'Paquetes reenviados':<30} {total_forwarded:>15}")
    print(f"  {'Paquetes descartados':<30} {total_dropped:>15}")
    print()
    print(f"  {'Delivery Ratio':<30} {delivery_ratio:>14.2f}%")
    print(f"  {'TMR (delay promedio)':<30} {tmr:>13.4f}s")
    print()


def print_top_nodes(env):
    """Imprime los nodos con mas actividad."""
    print_header("TOP 5 NODOS MAS ACTIVOS")
    
    # Ordenar por forwarding
    nodes_by_forward = sorted(env.nodes, key=lambda n: n.packets_forwarded, reverse=True)
    
    print(f"\n  {'NODO':<8} {'ROL':<5} {'ENVIADOS':>10} {'RECIBIDOS':>10} {'FORWARDED':>12} {'DROPPED':>10}")
    print(f"  {'-'*8} {'-'*5} {'-'*10} {'-'*10} {'-'*12} {'-'*10}")
    
    for node in nodes_by_forward[:5]:
        print(f"  {node.id:<8} {node.role.value:<5} {node.packets_sent:>10} "
              f"{node.packets_received:>10} {node.packets_forwarded:>12} {node.packets_dropped:>10}")
    print()


def print_network_health(env):
    """Imprime indicadores de salud de la red."""
    print_header("SALUD DE LA RED")
    
    if len(env.nodes) == 0:
        print("\n  Error: No hay nodos en la red!")
        return
    
    total_sent = sum(n.packets_sent for n in env.nodes)
    total_received = sum(n.packets_received for n in env.nodes)
    total_dropped = sum(n.packets_dropped for n in env.nodes)
    
    delivery_ratio = (total_received / total_sent * 100) if total_sent > 0 else 0
    drop_ratio = (total_dropped / total_sent * 100) if total_sent > 0 else 0
    
    print()
    # Indicador de delivery
    if delivery_ratio >= 80:
        status = "EXCELENTE"
        icon = "[+++]"
    elif delivery_ratio >= 60:
        status = "BUENA"
        icon = "[++ ]"
    elif delivery_ratio >= 40:
        status = "REGULAR"
        icon = "[+  ]"
    else:
        status = "POBRE"
        icon = "[   ]"
    
    print(f"  Entrega de paquetes:  {icon} {status} ({delivery_ratio:.1f}%)")
    
    # Indicador de perdidas
    if drop_ratio <= 5:
        status = "EXCELENTE"
        icon = "[+++]"
    elif drop_ratio <= 15:
        status = "ACEPTABLE"
        icon = "[++ ]"
    elif drop_ratio <= 30:
        status = "ALTA"
        icon = "[+  ]"
    else:
        status = "CRITICA"
        icon = "[   ]"
    
    print(f"  Perdida de paquetes:  {icon} {status} ({drop_ratio:.1f}%)")
    
    # Conectividad
    avg_neighbors = sum(len(n.neighbors) for n in env.nodes) / len(env.nodes)
    if avg_neighbors >= 5:
        status = "ALTA"
        icon = "[+++]"
    elif avg_neighbors >= 3:
        status = "MEDIA"
        icon = "[++ ]"
    else:
        status = "BAJA"
        icon = "[+  ]"
    
    print(f"  Conectividad:         {icon} {status} ({avg_neighbors:.1f} vecinos promedio)")
    print()


def run_simulation(topology='full_mesh', nodes=10, time=50, rate=0.2,
                   num_br=1, num_l=1, num_r=3):
    """Ejecuta una simulacion con los parametros especificados."""
    
    print_header(f"SIMULACION DE RED MESH IoT")
    
    # Calcular End Devices automaticamente
    num_ed = nodes - num_br - num_l - num_r
    
    # Validar que los numeros sean coherentes
    if num_ed < 0:
        print(f"\n  ERROR: Configuracion invalida!")
        print(f"  BR({num_br}) + L({num_l}) + R({num_r}) = {num_br+num_l+num_r} > Total nodos({nodes})")
        print(f"  Reduce el numero de BR/L/R o aumenta --nodes")
        sys.exit(1)
    if num_br < 1:
        print("\n  ERROR: Se requiere al menos 1 Border Router (--br 1)")
        sys.exit(1)
    if num_l < 1:
        print("\n  ERROR: Se requiere al menos 1 Leader (--l 1)")
        sys.exit(1)
    
    print(f"\n  Configuracion:")
    print(f"    - Topologia: {topology}")
    print(f"    - Nodos totales: {nodes}")
    print(f"      * Border Routers (BR): {num_br}")
    print(f"      * Leaders (L):         {num_l}")
    print(f"      * Routers (R):         {num_r}")
    print(f"      * End Devices (ED):    {num_ed}")
    print(f"    - Duracion: {time}s")
    print(f"    - Tasa de generacion: {rate} pkt/s")
    
    # Mapear string a enum
    topology_map = {
        'full_mesh': TopologyType.FULL_MESH,
        'tree': TopologyType.TREE,
        'random': TopologyType.RANDOM,
        'distance': TopologyType.DISTANCE_BASED
    }
    
    topology_type = topology_map.get(topology.lower(), TopologyType.FULL_MESH)
    
    # Crear configuracion
    config = NetworkConfig(
        num_nodes=nodes,
        num_border_routers=num_br,
        num_leaders=num_l,
        num_routers=num_r,
        topology_type=topology_type,
        simulation_time=float(time),
        packet_generation_rate=rate,
        transmission_range=300.0,
        area_size=(1000, 1000)
    )
    
    # Crear y ejecutar simulacion
    print("\n  Inicializando red...")
    env = NetworkEnvironment(config)
    
    print("  Ejecutando simulacion (esto puede tardar unos segundos)...")
    env.run()
    
    # Mostrar metricas
    print_metrics_summary(env)
    print_top_nodes(env)
    print_network_health(env)
    
    print_header("SIMULACION COMPLETADA")
    print()
    
    return env


def main():
    """Funcion principal."""
    parser = argparse.ArgumentParser(
        description='Ejecuta simulacion de red mesh IoT',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Ejemplos de uso:
  python run_simulation.py
  python run_simulation.py --topology tree --nodes 20
  python run_simulation.py --topology distance --time 100 --rate 0.5
  python run_simulation.py --nodes 15 --br 2 --l 2 --r 5
  python run_simulation.py --topology tree --nodes 20 --br 1 --l 2 --r 7
  
Topologias disponibles:
  full_mesh  - Todos conectados con todos
  tree       - Estructura jerarquica
  random     - Conexiones aleatorias
  distance   - Basada en distancia fisica
        """
    )
    
    parser.add_argument('--topology', '-t', 
                       choices=['full_mesh', 'tree', 'random', 'distance'],
                       default='full_mesh',
                       help='Tipo de topologia (default: full_mesh)')
    
    parser.add_argument('--nodes', '-n', 
                       type=int, 
                       default=10,
                       help='Numero de nodos (default: 10)')
    
    parser.add_argument('--time', '-T', 
                       type=float, 
                       default=50.0,
                       help='Duracion de simulacion en segundos (default: 50)')
    
    parser.add_argument('--rate', '-r', 
                       type=float, 
                       default=0.2,
                       help='Tasa de generacion de paquetes por nodo (default: 0.2)')
    
    parser.add_argument('--br', 
                       type=int, 
                       default=1,
                       help='Numero de Border Routers (default: 1)')
    
    parser.add_argument('--l', '--leaders',
                       type=int, 
                       default=1,
                       dest='leaders',
                       help='Numero de Leaders (default: 1)')
    
    parser.add_argument('--r', '--routers',
                       type=int, 
                       default=3,
                       dest='routers',
                       help='Numero de Routers (default: 3)')
    
    args = parser.parse_args()
    
    try:
        run_simulation(
            topology=args.topology,
            nodes=args.nodes,
            time=args.time,
            rate=args.rate,
            num_br=args.br,
            num_l=args.leaders,
            num_r=args.routers
        )
    except KeyboardInterrupt:
        print("\n\nSimulacion interrumpida por el usuario.")
        sys.exit(1)
    except Exception as e:
        print(f"\n\nError durante la simulacion: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
