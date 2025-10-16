"""
Script para comparar diferentes topologias de red.

Ejecuta simulaciones con multiples topologias y compara resultados.

USO:
    python compare_topologies.py                    # Comparacion basica
    python compare_topologies.py --nodes 20         # Con mas nodos
    python compare_topologies.py --export           # Exportar a CSV
"""

import sys
from pathlib import Path
import argparse
import matplotlib.pyplot as plt
import numpy as np
import csv
from datetime import datetime

# Agregar src al path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from environment.network import NetworkEnvironment, NetworkConfig
from environment.topology import TopologyType


def run_single_simulation(topology_type, nodes, time, rate, verbose=False,
                         num_br=1, num_l=1, num_r=3):
    """Ejecuta una simulacion y retorna metricas."""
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
    
    if verbose:
        print(f"  Ejecutando {topology_type.value}...", end=" ", flush=True)
    
    env = NetworkEnvironment(config)
    env.run()
    
    # Calcular metricas
    total_sent = sum(n.packets_sent for n in env.nodes)
    total_received = sum(n.packets_received for n in env.nodes)
    total_forwarded = sum(n.packets_forwarded for n in env.nodes)
    total_dropped = sum(n.packets_dropped for n in env.nodes)
    
    delivery_ratio = (total_received / total_sent * 100) if total_sent > 0 else 0
    drop_ratio = (total_dropped / total_sent * 100) if total_sent > 0 else 0
    
    total_delay = sum(n.total_delay for n in env.nodes)
    tmr = (total_delay / total_received) if total_received > 0 else 0
    
    avg_neighbors = np.mean([len(n.neighbors) for n in env.nodes])
    
    if verbose:
        print("OK")
    
    return {
        'topology': topology_type.value,
        'nodes': len(env.nodes),
        'sent': total_sent,
        'received': total_received,
        'forwarded': total_forwarded,
        'dropped': total_dropped,
        'delivery_ratio': delivery_ratio,
        'drop_ratio': drop_ratio,
        'tmr': tmr,
        'avg_neighbors': avg_neighbors
    }


def compare_topologies(nodes=10, time=50, rate=0.2, export_csv=False,
                      num_br=1, num_l=1, num_r=3):
    """
    Compara las 4 topologias disponibles.
    """
    # Calcular End Devices
    num_ed = nodes - num_br - num_l - num_r
    
    # Validaciones
    if num_ed < 0:
        print(f"\n  ERROR: Configuracion invalida!")
        print(f"  BR({num_br}) + L({num_l}) + R({num_r}) = {num_br+num_l+num_r} > Total({nodes})")
        sys.exit(1)
    if num_br < 1 or num_l < 1:
        print("\n  ERROR: Se requiere al menos 1 BR y 1 Leader")
        sys.exit(1)
    
    print("="*70)
    print("  COMPARACION DE TOPOLOGIAS")
    print("="*70)
    print(f"\n  Configuracion:")
    print(f"    - Nodos: {nodes}")
    print(f"      * Border Routers: {num_br}")
    print(f"      * Leaders:        {num_l}")
    print(f"      * Routers:        {num_r}")
    print(f"      * End Devices:    {num_ed}")
    print(f"    - Duracion: {time}s")
    print(f"    - Tasa: {rate} pkt/s")
    print()
    
    # Topologias a comparar
    topologies = [
        TopologyType.FULL_MESH,
        TopologyType.TREE,
        TopologyType.RANDOM,
        TopologyType.DISTANCE_BASED
    ]
    
    print("  Ejecutando simulaciones:")
    results = []
    
    for topo in topologies:
        result = run_single_simulation(topo, nodes, time, rate, verbose=True,
                                      num_br=num_br, num_l=num_l, num_r=num_r)
        results.append(result)
    
    print("\n" + "="*70)
    print("  RESULTADOS DE LA COMPARACION")
    print("="*70)
    
    # Tabla de resultados
    print(f"\n  {'TOPOLOGIA':<15} {'DELIVERY':>10} {'TMR':>10} {'DROPS':>10} {'VECINOS':>10}")
    print(f"  {'-'*15} {'-'*10} {'-'*10} {'-'*10} {'-'*10}")
    
    for r in results:
        print(f"  {r['topology']:<15} {r['delivery_ratio']:>9.2f}% "
              f"{r['tmr']:>9.4f}s {r['drop_ratio']:>9.1f}% {r['avg_neighbors']:>9.1f}")
    
    print()
    
    # Encontrar mejor topologia por metrica
    best_delivery = max(results, key=lambda x: x['delivery_ratio'])
    best_tmr = min(results, key=lambda x: x['tmr'] if x['tmr'] > 0 else float('inf'))
    best_drops = min(results, key=lambda x: x['drop_ratio'])
    
    print("  Mejores topologias por metrica:")
    print(f"    - Mejor Delivery Ratio: {best_delivery['topology']} ({best_delivery['delivery_ratio']:.2f}%)")
    print(f"    - Mejor TMR (menor):    {best_tmr['topology']} ({best_tmr['tmr']:.4f}s)")
    print(f"    - Menos Drops:          {best_drops['topology']} ({best_drops['drop_ratio']:.1f}%)")
    print()
    
    # Crear graficos
    print("  Generando graficos comparativos...")
    plot_comparison_charts(results)
    
    # Exportar a CSV si se solicita
    if export_csv:
        export_results_to_csv(results)
    
    print("\n" + "="*70)
    print("  COMPARACION COMPLETADA")
    print("="*70)
    print()
    
    return results


def plot_comparison_charts(results):
    """
    Crea graficos de comparacion entre topologias.
    """
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    
    topologies = [r['topology'] for r in results]
    colors = ['#2196F3', '#4CAF50', '#FF9800', '#9C27B0']
    
    # Grafico 1: Delivery Ratio
    ax1 = axes[0, 0]
    delivery_ratios = [r['delivery_ratio'] for r in results]
    bars1 = ax1.bar(topologies, delivery_ratios, color=colors, alpha=0.7, edgecolor='black')
    ax1.set_ylabel('Delivery Ratio (%)', fontsize=11)
    ax1.set_title('Comparacion de Delivery Ratio', fontsize=12, fontweight='bold')
    ax1.grid(True, alpha=0.3, axis='y')
    ax1.set_ylim(0, max(delivery_ratios) * 1.2)
    
    # Agregar valores en barras
    for bar, value in zip(bars1, delivery_ratios):
        height = bar.get_height()
        ax1.text(bar.get_x() + bar.get_width()/2., height,
                f'{value:.1f}%', ha='center', va='bottom', fontsize=10, fontweight='bold')
    
    # Grafico 2: TMR (Time to Message Reception)
    ax2 = axes[0, 1]
    tmr_values = [r['tmr'] for r in results]
    bars2 = ax2.bar(topologies, tmr_values, color=colors, alpha=0.7, edgecolor='black')
    ax2.set_ylabel('TMR (segundos)', fontsize=11)
    ax2.set_title('Comparacion de TMR (menor es mejor)', fontsize=12, fontweight='bold')
    ax2.grid(True, alpha=0.3, axis='y')
    
    for bar, value in zip(bars2, tmr_values):
        height = bar.get_height()
        ax2.text(bar.get_x() + bar.get_width()/2., height,
                f'{value:.4f}s', ha='center', va='bottom', fontsize=9, fontweight='bold')
    
    # Grafico 3: Paquetes Forwarded vs Dropped
    ax3 = axes[1, 0]
    forwarded = [r['forwarded'] for r in results]
    dropped = [r['dropped'] for r in results]
    
    x = np.arange(len(topologies))
    width = 0.35
    
    ax3.bar(x - width/2, forwarded, width, label='Forwarded', 
           color='#4CAF50', alpha=0.7, edgecolor='black')
    ax3.bar(x + width/2, dropped, width, label='Dropped',
           color='#F44336', alpha=0.7, edgecolor='black')
    
    ax3.set_ylabel('Cantidad de Paquetes', fontsize=11)
    ax3.set_title('Paquetes Forwarded vs Dropped', fontsize=12, fontweight='bold')
    ax3.set_xticks(x)
    ax3.set_xticklabels(topologies, rotation=15)
    ax3.legend()
    ax3.grid(True, alpha=0.3, axis='y')
    
    # Grafico 4: Conectividad (vecinos promedio)
    ax4 = axes[1, 1]
    avg_neighbors = [r['avg_neighbors'] for r in results]
    bars4 = ax4.bar(topologies, avg_neighbors, color=colors, alpha=0.7, edgecolor='black')
    ax4.set_ylabel('Vecinos Promedio', fontsize=11)
    ax4.set_title('Conectividad de la Red', fontsize=12, fontweight='bold')
    ax4.grid(True, alpha=0.3, axis='y')
    
    for bar, value in zip(bars4, avg_neighbors):
        height = bar.get_height()
        ax4.text(bar.get_x() + bar.get_width()/2., height,
                f'{value:.1f}', ha='center', va='bottom', fontsize=10, fontweight='bold')
    
    plt.tight_layout()
    
    # Guardar grafico
    output_dir = Path(__file__).parent / 'outputs'
    output_dir.mkdir(exist_ok=True)
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    save_path = output_dir / f'topology_comparison_{timestamp}.png'
    plt.savefig(save_path, dpi=300, bbox_inches='tight')
    
    print(f"  Grafico guardado en: {save_path}")
    
    plt.show()
    
    return fig


def export_results_to_csv(results):
    """
    Exporta resultados a archivo CSV.
    """
    output_dir = Path(__file__).parent / 'outputs'
    output_dir.mkdir(exist_ok=True)
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    csv_path = output_dir / f'comparison_results_{timestamp}.csv'
    
    # Escribir CSV
    with open(csv_path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=results[0].keys())
        writer.writeheader()
        writer.writerows(results)
    
    print(f"  Resultados exportados a CSV: {csv_path}")


def main():
    """Funcion principal."""
    parser = argparse.ArgumentParser(
        description='Compara diferentes topologias de red',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Ejemplos de uso:
  python compare_topologies.py
  python compare_topologies.py --nodes 20 --time 100
  python compare_topologies.py --export  # Exporta resultados a CSV
        """
    )
    
    parser.add_argument('--nodes', '-n',
                       type=int,
                       default=10,
                       help='Numero de nodos (default: 10)')
    
    parser.add_argument('--time', '-T',
                       type=float,
                       default=50.0,
                       help='Duracion de simulacion (default: 50)')
    
    parser.add_argument('--rate', '-r',
                       type=float,
                       default=0.2,
                       help='Tasa de generacion de paquetes (default: 0.2)')
    
    parser.add_argument('--export', '-e',
                       action='store_true',
                       help='Exportar resultados a CSV')
    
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
        compare_topologies(
            nodes=args.nodes,
            time=args.time,
            rate=args.rate,
            export_csv=args.export,
            num_br=args.br,
            num_l=args.leaders,
            num_r=args.routers
        )
    except KeyboardInterrupt:
        print("\n\nInterrumpido por el usuario.")
        sys.exit(1)
    except Exception as e:
        print(f"\n\nError: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
