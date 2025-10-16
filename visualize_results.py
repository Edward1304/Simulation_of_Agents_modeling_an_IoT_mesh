"""
Script para visualizar resultados de simulaciones con graficos.

USO:
    python visualize_results.py                           # Ejecuta y visualiza
    python visualize_results.py --topology tree           # Topologia especifica
    python visualize_results.py --save                    # Guarda graficos en archivos
"""

import sys
from pathlib import Path
import argparse
import matplotlib.pyplot as plt
import matplotlib
import numpy as np

# Configurar matplotlib para Windows
matplotlib.use('TkAgg')  # Backend interactivo

# Agregar src al path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from environment.network import NetworkEnvironment, NetworkConfig
from environment.topology import TopologyType


def plot_network_topology(env, save_path=None):
    """
    Visualiza la topologia de la red como un grafo.
    """
    fig, ax = plt.subplots(figsize=(12, 10))
    
    # Colores por rol
    role_colors = {
        'BR': '#FF0000',   # Rojo - Border Router
        'L': '#0000FF',    # Azul - Leader
        'R': '#00FF00',    # Verde - Router
        'ED': '#FFA500'    # Naranja - End Device
    }
    
    role_sizes = {
        'BR': 500,
        'L': 400,
        'R': 300,
        'ED': 200
    }
    
    # Obtener posiciones de nodos
    positions = {}
    colors = []
    sizes = []
    labels = []
    
    for node in env.nodes:
        positions[node.id] = node.position
        colors.append(role_colors.get(node.role.value, '#808080'))
        sizes.append(role_sizes.get(node.role.value, 200))
        labels.append(f"{node.id}\n({node.role.value})")
    
    # Dibujar conexiones (edges)
    for node in env.nodes:
        x1, y1 = node.position
        for neighbor in node.neighbors:
            x2, y2 = neighbor.position
            ax.plot([x1, x2], [y1, y2], 'gray', alpha=0.3, linewidth=0.5, zorder=1)
    
    # Dibujar nodos
    for i, (node_id, (x, y)) in enumerate(positions.items()):
        ax.scatter(x, y, s=sizes[i], c=colors[i], alpha=0.7, 
                  edgecolors='black', linewidths=2, zorder=3)
        ax.text(x, y, labels[i], fontsize=8, ha='center', va='center',
               fontweight='bold', zorder=4)
    
    # Leyenda
    from matplotlib.patches import Patch
    legend_elements = [
        Patch(facecolor='#FF0000', label='Border Router (BR)'),
        Patch(facecolor='#0000FF', label='Leader (L)'),
        Patch(facecolor='#00FF00', label='Router (R)'),
        Patch(facecolor='#FFA500', label='End Device (ED)')
    ]
    ax.legend(handles=legend_elements, loc='upper right', fontsize=10)
    
    ax.set_xlabel('Posicion X (m)', fontsize=12)
    ax.set_ylabel('Posicion Y (m)', fontsize=12)
    ax.set_title(f'Topologia de Red - {env.config.topology_type.value}\n'
                f'{len(env.nodes)} nodos, Rango: {env.config.transmission_range}m',
                fontsize=14, fontweight='bold')
    ax.grid(True, alpha=0.3)
    ax.set_aspect('equal')
    
    plt.tight_layout()
    
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"\n  Grafico guardado en: {save_path}")
    
    return fig


def plot_metrics_summary(env, save_path=None):
    """
    Crea graficos de resumen de metricas.
    """
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    
    # Calcular metricas
    total_sent = sum(n.packets_sent for n in env.nodes)
    total_received = sum(n.packets_received for n in env.nodes)
    total_forwarded = sum(n.packets_forwarded for n in env.nodes)
    total_dropped = sum(n.packets_dropped for n in env.nodes)
    
    # Grafico 1: Distribucion de paquetes (pie chart)
    ax1 = axes[0, 0]
    sizes = [total_received, total_dropped, total_forwarded - total_received]
    labels = [f'Recibidos\n{total_received}', 
             f'Descartados\n{total_dropped}',
             f'En transito\n{total_forwarded - total_received}']
    colors = ['#4CAF50', '#F44336', '#FFC107']
    explode = (0.1, 0.1, 0)
    
    ax1.pie(sizes, explode=explode, labels=labels, colors=colors,
           autopct='%1.1f%%', shadow=True, startangle=90)
    ax1.set_title('Distribucion de Paquetes', fontsize=12, fontweight='bold')
    
    # Grafico 2: Actividad por nodo (bar chart)
    ax2 = axes[0, 1]
    node_ids = [n.id for n in env.nodes[:10]]  # Top 10 nodos
    sent = [n.packets_sent for n in env.nodes[:10]]
    received = [n.packets_received for n in env.nodes[:10]]
    forwarded = [n.packets_forwarded for n in env.nodes[:10]]
    
    x = np.arange(len(node_ids))
    width = 0.25
    
    ax2.bar(x - width, sent, width, label='Enviados', color='#2196F3')
    ax2.bar(x, received, width, label='Recibidos', color='#4CAF50')
    ax2.bar(x + width, forwarded, width, label='Forwarded', color='#FF9800')
    
    ax2.set_xlabel('Nodo', fontsize=10)
    ax2.set_ylabel('Cantidad de Paquetes', fontsize=10)
    ax2.set_title('Actividad por Nodo (Top 10)', fontsize=12, fontweight='bold')
    ax2.set_xticks(x)
    ax2.set_xticklabels(node_ids, rotation=45)
    ax2.legend()
    ax2.grid(True, alpha=0.3, axis='y')
    
    # Grafico 3: Conectividad de nodos
    ax3 = axes[1, 0]
    neighbor_counts = [len(n.neighbors) for n in env.nodes]
    
    ax3.hist(neighbor_counts, bins=range(0, max(neighbor_counts)+2), 
            color='#9C27B0', alpha=0.7, edgecolor='black')
    ax3.set_xlabel('Numero de Vecinos', fontsize=10)
    ax3.set_ylabel('Cantidad de Nodos', fontsize=10)
    ax3.set_title('Distribucion de Conectividad', fontsize=12, fontweight='bold')
    ax3.grid(True, alpha=0.3, axis='y')
    
    avg_neighbors = np.mean(neighbor_counts)
    ax3.axvline(avg_neighbors, color='red', linestyle='--', linewidth=2,
               label=f'Promedio: {avg_neighbors:.1f}')
    ax3.legend()
    
    # Grafico 4: Metricas clave
    ax4 = axes[1, 1]
    delivery_ratio = (total_received / total_sent * 100) if total_sent > 0 else 0
    drop_ratio = (total_dropped / total_sent * 100) if total_sent > 0 else 0
    forward_efficiency = (total_received / total_forwarded * 100) if total_forwarded > 0 else 0
    
    # Calcular TMR
    total_delay = sum(n.total_delay for n in env.nodes)
    tmr = (total_delay / total_received) if total_received > 0 else 0
    
    metrics_names = ['Delivery\nRatio', 'Drop\nRatio', 'Forward\nEfficiency']
    metrics_values = [delivery_ratio, drop_ratio, forward_efficiency]
    metrics_colors = ['#4CAF50', '#F44336', '#2196F3']
    
    bars = ax4.barh(metrics_names, metrics_values, color=metrics_colors, alpha=0.7)
    ax4.set_xlabel('Porcentaje (%)', fontsize=10)
    ax4.set_title('Metricas Clave de Rendimiento', fontsize=12, fontweight='bold')
    ax4.grid(True, alpha=0.3, axis='x')
    
    # Agregar valores en las barras
    for i, (bar, value) in enumerate(zip(bars, metrics_values)):
        ax4.text(value + 1, i, f'{value:.1f}%', va='center', fontsize=10)
    
    # Agregar TMR como texto
    ax4.text(0.5, -0.5, f'TMR (Delay Promedio): {tmr:.4f}s', 
            transform=ax4.transAxes, fontsize=10, ha='center',
            bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
    
    plt.tight_layout()
    
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"  Grafico guardado en: {save_path}")
    
    return fig


def plot_node_roles_distribution(env, save_path=None):
    """
    Grafico de distribucion de roles.
    """
    fig, ax = plt.subplots(figsize=(10, 6))
    
    # Contar roles
    role_counts = {}
    for node in env.nodes:
        role = node.role.value
        role_counts[role] = role_counts.get(role, 0) + 1
    
    roles = list(role_counts.keys())
    counts = list(role_counts.values())
    colors_map = {'BR': '#FF0000', 'L': '#0000FF', 'R': '#00FF00', 'ED': '#FFA500'}
    colors = [colors_map.get(r, '#808080') for r in roles]
    
    bars = ax.bar(roles, counts, color=colors, alpha=0.7, edgecolor='black', linewidth=2)
    
    # Agregar etiquetas en las barras
    for bar, count in zip(bars, counts):
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2., height,
               f'{count}\n({count/len(env.nodes)*100:.1f}%)',
               ha='center', va='bottom', fontsize=12, fontweight='bold')
    
    ax.set_ylabel('Cantidad de Nodos', fontsize=12)
    ax.set_xlabel('Rol', fontsize=12)
    ax.set_title(f'Distribucion de Roles en la Red\nTotal: {len(env.nodes)} nodos',
                fontsize=14, fontweight='bold')
    ax.grid(True, alpha=0.3, axis='y')
    
    plt.tight_layout()
    
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"  Grafico guardado en: {save_path}")
    
    return fig


def run_simulation_with_visualization(topology='full_mesh', nodes=10, time=50, 
                                     rate=0.2, save=False,
                                     num_br=1, num_l=1, num_r=3):
    """
    Ejecuta simulacion y muestra visualizaciones.
    """
    print("="*70)
    print("  SIMULACION CON VISUALIZACION")
    print("="*70)
    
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
    
    print(f"\n  Configuracion:")
    print(f"    - Topologia: {topology}")
    print(f"    - Nodos totales: {nodes}")
    print(f"      * Border Routers: {num_br}")
    print(f"      * Leaders:        {num_l}")
    print(f"      * Routers:        {num_r}")
    print(f"      * End Devices:    {num_ed}")
    print(f"    - Duracion: {time}s")
    print(f"    - Tasa: {rate} pkt/s")
    print()
    
    # Mapear topologia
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
    
    # Ejecutar simulacion
    print("  Ejecutando simulacion...")
    env = NetworkEnvironment(config)
    env.run()
    
    print("\n  Generando graficos...")
    
    # Crear directorio para graficos si no existe
    output_dir = Path(__file__).parent / 'outputs'
    output_dir.mkdir(exist_ok=True)
    
    # Generar graficos
    if save:
        timestamp = Path(f"{topology}_{nodes}nodes")
        
        print("\n  Graficos:")
        fig1 = plot_network_topology(env, 
            save_path=output_dir / f'{timestamp}_topology.png')
        
        fig2 = plot_metrics_summary(env,
            save_path=output_dir / f'{timestamp}_metrics.png')
        
        fig3 = plot_node_roles_distribution(env,
            save_path=output_dir / f'{timestamp}_roles.png')
        
        print(f"\n  Todos los graficos guardados en: {output_dir}")
    else:
        print("\n  Mostrando graficos interactivos...")
        fig1 = plot_network_topology(env)
        fig2 = plot_metrics_summary(env)
        fig3 = plot_node_roles_distribution(env)
    
    # Mostrar metricas en consola
    print("\n" + "="*70)
    print("  RESUMEN DE METRICAS")
    print("="*70)
    
    total_sent = sum(n.packets_sent for n in env.nodes)
    total_received = sum(n.packets_received for n in env.nodes)
    total_forwarded = sum(n.packets_forwarded for n in env.nodes)
    total_dropped = sum(n.packets_dropped for n in env.nodes)
    
    delivery_ratio = (total_received / total_sent * 100) if total_sent > 0 else 0
    total_delay = sum(n.total_delay for n in env.nodes)
    tmr = (total_delay / total_received) if total_received > 0 else 0
    
    print(f"\n  Paquetes enviados:     {total_sent}")
    print(f"  Paquetes recibidos:    {total_received}")
    print(f"  Paquetes forwarded:    {total_forwarded}")
    print(f"  Paquetes descartados:  {total_dropped}")
    print(f"\n  Delivery Ratio:        {delivery_ratio:.2f}%")
    print(f"  TMR (delay promedio):  {tmr:.4f}s")
    print()
    
    if not save:
        print("\n  Cerrando las ventanas de graficos continuara el programa...")
        plt.show()
    
    print("\n" + "="*70)
    print("  VISUALIZACION COMPLETADA")
    print("="*70)
    print()
    
    return env


def main():
    """Funcion principal."""
    parser = argparse.ArgumentParser(
        description='Ejecuta simulacion con visualizaciones graficas',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Ejemplos de uso:
  python visualize_results.py
  python visualize_results.py --topology tree --nodes 20
  python visualize_results.py --save  # Guarda graficos en archivos
  python visualize_results.py --topology distance --time 100 --save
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
                       help='Duracion de simulacion (default: 50)')
    
    parser.add_argument('--rate', '-r',
                       type=float,
                       default=0.2,
                       help='Tasa de generacion de paquetes (default: 0.2)')
    
    parser.add_argument('--save', '-s',
                       action='store_true',
                       help='Guardar graficos en archivos (en vez de mostrarlos)')
    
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
        run_simulation_with_visualization(
            topology=args.topology,
            nodes=args.nodes,
            time=args.time,
            rate=args.rate,
            save=args.save,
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
