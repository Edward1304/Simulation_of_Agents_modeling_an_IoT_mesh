"""
Ejemplos avanzados de uso de la simulación.

Este módulo contiene ejemplos de cómo extender y personalizar la simulación.
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from network import NetworkEnvironment, NetworkConfig
from environment.topology import TopologyType


def example_1_compare_topologies():
    """
    Ejemplo 1: Comparar diferentes topologías.
    
    Ejecuta la misma configuración con diferentes topologías
    y compara las métricas resultantes.
    """
    print("\n" + "="*70)
    print("EJEMPLO 1: Comparación de Topologías")
    print("="*70 + "\n")
    
    topologies = [
        TopologyType.FULL_MESH,
        TopologyType.TREE,
        TopologyType.RANDOM,
        TopologyType.DISTANCE_BASED
    ]
    
    results = []
    
    for topo in topologies:
        print(f"\n--- Ejecutando con topología: {topo.value} ---")
        
        config = NetworkConfig(
            num_nodes=8,
            topology_type=topo,
            simulation_time=50.0,
            transmission_range=300.0,
            packet_generation_rate=0.3
        )
        
        network = NetworkEnvironment(config)
        network.setup()
        network.run()
        
        metrics = network.get_network_metrics()
        results.append({
            "topology": topo.value,
            "tmr": metrics["global_tmr"],
            "delivery_ratio": metrics["delivery_ratio"],
            "packets_dropped": metrics["total_packets_dropped"]
        })
    
    # Mostrar comparación
    print("\n" + "="*70)
    print("RESULTADOS COMPARATIVOS")
    print("="*70)
    print(f"{'Topología':<20} {'TMR (s)':<12} {'Delivery %':<12} {'Dropped':<10}")
    print("-"*70)
    
    for r in results:
        print(f"{r['topology']:<20} {r['tmr']:<12.4f} {r['delivery_ratio']*100:<12.2f} {r['packets_dropped']:<10}")
    
    print("="*70 + "\n")
    
    # Encontrar mejor topología
    best_topo = min(results, key=lambda x: x['tmr'])
    print(f"🏆 Mejor topología (menor TMR): {best_topo['topology']}")


def example_2_scalability_test():
    """
    Ejemplo 2: Test de escalabilidad.
    
    Evalúa cómo cambia el rendimiento al aumentar el número de nodos.
    """
    print("\n" + "="*70)
    print("EJEMPLO 2: Test de Escalabilidad")
    print("="*70 + "\n")
    
    node_counts = [5, 10, 15, 20]
    results = []
    
    for num_nodes in node_counts:
        print(f"\n--- Probando con {num_nodes} nodos ---")
        
        # Ajustar roles proporcionalmente
        num_br = max(1, num_nodes // 10)
        num_l = max(1, num_nodes // 10)
        num_r = max(1, num_nodes // 3)
        
        config = NetworkConfig(
            num_nodes=num_nodes,
            topology_type=TopologyType.DISTANCE_BASED,
            simulation_time=50.0,
            transmission_range=250.0,
            num_border_routers=num_br,
            num_leaders=num_l,
            num_routers=num_r,
            packet_generation_rate=0.3
        )
        
        network = NetworkEnvironment(config)
        network.setup()
        network.run()
        
        metrics = network.get_network_metrics()
        
        # Calcular promedio de vecinos
        avg_neighbors = sum(len(n.neighbors) for n in network.nodes) / len(network.nodes)
        
        results.append({
            "nodes": num_nodes,
            "tmr": metrics["global_tmr"],
            "delivery": metrics["delivery_ratio"],
            "forwarded": metrics["total_packets_forwarded"],
            "avg_neighbors": avg_neighbors
        })
    
    # Mostrar resultados
    print("\n" + "="*70)
    print("RESULTADOS DE ESCALABILIDAD")
    print("="*70)
    print(f"{'Nodos':<8} {'TMR (s)':<12} {'Delivery %':<12} {'Forwarded':<12} {'Avg Neighbors':<15}")
    print("-"*70)
    
    for r in results:
        print(f"{r['nodes']:<8} {r['tmr']:<12.4f} {r['delivery']*100:<12.2f} "
              f"{r['forwarded']:<12} {r['avg_neighbors']:<15.2f}")
    
    print("="*70 + "\n")


def example_3_role_distribution():
    """
    Ejemplo 3: Impacto de la distribución de roles.
    
    Prueba diferentes configuraciones de roles para ver cuál es más eficiente.
    """
    print("\n" + "="*70)
    print("EJEMPLO 3: Impacto de Distribución de Roles")
    print("="*70 + "\n")
    
    # Diferentes configuraciones de roles (BR, L, R, ED)
    role_configs = [
        {"name": "Muchos Routers", "br": 1, "l": 1, "r": 6},
        {"name": "Balanceado", "br": 1, "l": 2, "r": 3},
        {"name": "Pocos Routers", "br": 1, "l": 2, "r": 1},
        {"name": "Muchos Leaders", "br": 1, "l": 4, "r": 2},
    ]
    
    results = []
    
    for rc in role_configs:
        print(f"\n--- Probando: {rc['name']} ---")
        print(f"    BR={rc['br']}, L={rc['l']}, R={rc['r']}, ED={10 - rc['br'] - rc['l'] - rc['r']}")
        
        config = NetworkConfig(
            num_nodes=10,
            topology_type=TopologyType.DISTANCE_BASED,
            simulation_time=50.0,
            transmission_range=250.0,
            num_border_routers=rc['br'],
            num_leaders=rc['l'],
            num_routers=rc['r'],
            packet_generation_rate=0.4
        )
        
        network = NetworkEnvironment(config)
        network.setup()
        network.run()
        
        metrics = network.get_network_metrics()
        
        # Calcular carga promedio en routers
        routers = [n for n in network.nodes if n.role.value in ['R', 'L', 'BR']]
        avg_forwarded = sum(r.packets_forwarded for r in routers) / len(routers) if routers else 0
        
        results.append({
            "config": rc['name'],
            "tmr": metrics["global_tmr"],
            "delivery": metrics["delivery_ratio"],
            "dropped": metrics["total_packets_dropped"],
            "avg_forwarded": avg_forwarded
        })
    
    # Mostrar resultados
    print("\n" + "="*70)
    print("RESULTADOS POR CONFIGURACIÓN DE ROLES")
    print("="*70)
    print(f"{'Configuración':<20} {'TMR (s)':<12} {'Delivery %':<12} {'Dropped':<10} {'Avg Fwd/Router':<15}")
    print("-"*70)
    
    for r in results:
        print(f"{r['config']:<20} {r['tmr']:<12.4f} {r['delivery']*100:<12.2f} "
              f"{r['dropped']:<10} {r['avg_forwarded']:<15.2f}")
    
    print("="*70 + "\n")
    
    # Encontrar mejor configuración
    best_config = max(results, key=lambda x: x['delivery'])
    print(f"🏆 Mejor configuración (mayor delivery): {best_config['config']}")


def example_4_transmission_range_impact():
    """
    Ejemplo 4: Impacto del rango de transmisión.
    
    Evalúa cómo el rango de transmisión afecta la conectividad y el rendimiento.
    """
    print("\n" + "="*70)
    print("EJEMPLO 4: Impacto del Rango de Transmisión")
    print("="*70 + "\n")
    
    ranges = [100, 200, 300, 400, 500]
    results = []
    
    for tx_range in ranges:
        print(f"\n--- Probando con rango de {tx_range}m ---")
        
        config = NetworkConfig(
            num_nodes=10,
            topology_type=TopologyType.DISTANCE_BASED,
            simulation_time=50.0,
            transmission_range=tx_range,
            area_size=(1000, 1000),
            packet_generation_rate=0.4
        )
        
        network = NetworkEnvironment(config)
        network.setup()
        network.run()
        
        metrics = network.get_network_metrics()
        
        # Calcular conectividad promedio
        avg_neighbors = sum(len(n.neighbors) for n in network.nodes) / len(network.nodes)
        max_neighbors = max(len(n.neighbors) for n in network.nodes)
        min_neighbors = min(len(n.neighbors) for n in network.nodes)
        
        results.append({
            "range": tx_range,
            "tmr": metrics["global_tmr"],
            "delivery": metrics["delivery_ratio"],
            "avg_neighbors": avg_neighbors,
            "min_neighbors": min_neighbors,
            "max_neighbors": max_neighbors
        })
    
    # Mostrar resultados
    print("\n" + "="*70)
    print("RESULTADOS POR RANGO DE TRANSMISIÓN")
    print("="*70)
    print(f"{'Rango (m)':<12} {'TMR (s)':<12} {'Delivery %':<12} {'Avg Neigh':<12} {'Min/Max Neigh':<15}")
    print("-"*70)
    
    for r in results:
        print(f"{r['range']:<12} {r['tmr']:<12.4f} {r['delivery']*100:<12.2f} "
              f"{r['avg_neighbors']:<12.2f} {r['min_neighbors']}/{r['max_neighbors']}")
    
    print("="*70 + "\n")
    
    print("💡 Observaciones:")
    print(f"   - Rango mínimo para 100% delivery: {next((r['range'] for r in results if r['delivery'] >= 0.99), 'N/A')}m")
    print(f"   - Mejor TMR: {min(results, key=lambda x: x['tmr'])['range']}m")


def example_5_traffic_load_test():
    """
    Ejemplo 5: Test de carga de tráfico.
    
    Evalúa cómo el sistema responde a diferentes cargas de tráfico.
    """
    print("\n" + "="*70)
    print("EJEMPLO 5: Test de Carga de Tráfico")
    print("="*70 + "\n")
    
    traffic_rates = [0.2, 0.5, 1.0, 2.0, 5.0]  # paquetes por segundo
    results = []
    
    for rate in traffic_rates:
        print(f"\n--- Probando con {rate} paquetes/segundo ---")
        
        config = NetworkConfig(
            num_nodes=10,
            topology_type=TopologyType.DISTANCE_BASED,
            simulation_time=50.0,
            transmission_range=300.0,
            packet_generation_rate=rate
        )
        
        network = NetworkEnvironment(config)
        network.setup()
        network.run()
        
        metrics = network.get_network_metrics()
        
        results.append({
            "rate": rate,
            "generated": metrics["total_packets_generated"],
            "received": metrics["total_packets_received"],
            "tmr": metrics["global_tmr"],
            "delivery": metrics["delivery_ratio"],
            "dropped": metrics["total_packets_dropped"]
        })
    
    # Mostrar resultados
    print("\n" + "="*70)
    print("RESULTADOS POR CARGA DE TRÁFICO")
    print("="*70)
    print(f"{'Rate (pkt/s)':<12} {'Generated':<12} {'Received':<12} {'TMR (s)':<12} {'Delivery %':<12} {'Dropped':<10}")
    print("-"*70)
    
    for r in results:
        print(f"{r['rate']:<12} {r['generated']:<12} {r['received']:<12} "
              f"{r['tmr']:<12.4f} {r['delivery']*100:<12.2f} {r['dropped']:<10}")
    
    print("="*70 + "\n")
    
    print("💡 Análisis:")
    for i, r in enumerate(results):
        if i > 0 and r['delivery'] < results[i-1]['delivery'] * 0.9:
            print(f"   ⚠️  Degradación significativa detectada a partir de {r['rate']} pkt/s")
            break
    else:
        print(f"   ✅ Red estable hasta {traffic_rates[-1]} pkt/s")


def menu():
    """Menú interactivo para elegir ejemplo."""
    print("\n" + "="*70)
    print("EJEMPLOS AVANZADOS DE SIMULACIÓN - RED IOT MESH")
    print("="*70)
    print("\n1. Comparar diferentes topologías")
    print("2. Test de escalabilidad (número de nodos)")
    print("3. Impacto de distribución de roles")
    print("4. Impacto del rango de transmisión")
    print("5. Test de carga de tráfico")
    print("6. Ejecutar todos los ejemplos")
    print("0. Salir")
    print("\n" + "="*70)
    
    choice = input("\nElige una opción (0-6): ").strip()
    
    examples = {
        '1': example_1_compare_topologies,
        '2': example_2_scalability_test,
        '3': example_3_role_distribution,
        '4': example_4_transmission_range_impact,
        '5': example_5_traffic_load_test
    }
    
    if choice == '6':
        # Ejecutar todos
        for func in examples.values():
            func()
    elif choice in examples:
        examples[choice]()
    elif choice == '0':
        print("\n👋 ¡Hasta luego!")
        return
    else:
        print("\n❌ Opción inválida")
        return
    
    print("\n✅ Ejemplo completado!")


if __name__ == "__main__":
    try:
        menu()
    except KeyboardInterrupt:
        print("\n\n⚠️  Ejecución interrumpida por el usuario")
    except Exception as e:
        print(f"\n\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
