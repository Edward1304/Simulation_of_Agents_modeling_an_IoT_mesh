"""
Generador de topologías para la red mesh.

Proporciona diferentes estrategias para conectar nodos:
- Malla completa (full mesh)
- Árbol jerárquico
- Topología aleatoria
- Topología basada en distancia
"""

import random
import math
from typing import List, Tuple
from enum import Enum


class TopologyType(Enum):
    """Tipos de topología disponibles."""
    FULL_MESH = "full_mesh"
    TREE = "tree"
    RANDOM = "random"
    DISTANCE_BASED = "distance_based"


class TopologyGenerator:
    """Genera diferentes topologías de red."""
    
    @staticmethod
    def generate_positions(num_nodes: int, area_size: Tuple[float, float] = (1000, 1000)) -> List[Tuple[float, float]]:
        """
        Genera posiciones aleatorias para los nodos en un área 2D.
        
        Args:
            num_nodes: Número de nodos
            area_size: Tamaño del área (ancho, alto)
        
        Returns:
            Lista de posiciones (x, y)
        """
        positions = []
        for _ in range(num_nodes):
            x = random.uniform(0, area_size[0])
            y = random.uniform(0, area_size[1])
            positions.append((x, y))
        return positions
    
    @staticmethod
    def calculate_distance(pos1: Tuple[float, float], pos2: Tuple[float, float]) -> float:
        """Calcula la distancia euclidiana entre dos posiciones."""
        return math.sqrt((pos1[0] - pos2[0])**2 + (pos1[1] - pos2[1])**2)
    
    @staticmethod
    def create_full_mesh(nodes: List) -> List[Tuple[int, int]]:
        """
        Crea una topología de malla completa.
        Todos los nodos están conectados entre sí.
        
        PSEUDOCÓDIGO:
        - Para cada par de nodos (i, j):
            * Crear conexión bidireccional
        
        Args:
            nodes: Lista de nodos
        
        Returns:
            Lista de tuplas (i, j) representando conexiones
        """
        connections = []
        n = len(nodes)
        
        for i in range(n):
            for j in range(i + 1, n):
                connections.append((i, j))
        
        return connections
    
    @staticmethod
    def create_tree_topology(nodes: List) -> List[Tuple[int, int]]:
        """
        Crea una topología en árbol.
        
        PSEUDOCÓDIGO:
        - Nodo 0 es la raíz (BR)
        - Cada nodo se conecta a su padre
        - Distribución equilibrada de hijos
        
        Args:
            nodes: Lista de nodos
        
        Returns:
            Lista de tuplas (parent, child) representando conexiones
        """
        connections = []
        n = len(nodes)
        
        # Cada nodo (excepto el 0) se conecta con su padre
        for i in range(1, n):
            parent = (i - 1) // 2  # Árbol binario balanceado
            connections.append((parent, i))
        
        return connections
    
    @staticmethod
    def create_random_topology(nodes: List, connection_probability: float = 0.3) -> List[Tuple[int, int]]:
        """
        Crea una topología aleatoria.
        
        PSEUDOCÓDIGO:
        - Para cada par de nodos:
            * Con probabilidad P, crear conexión
        - Garantizar que todos los nodos tengan al menos 1 vecino
        
        Args:
            nodes: Lista de nodos
            connection_probability: Probabilidad de conexión entre nodos
        
        Returns:
            Lista de tuplas (i, j) representando conexiones
        """
        connections = []
        n = len(nodes)
        node_connections = [0] * n
        
        # Crear conexiones aleatorias
        for i in range(n):
            for j in range(i + 1, n):
                if random.random() < connection_probability:
                    connections.append((i, j))
                    node_connections[i] += 1
                    node_connections[j] += 1
        
        # Garantizar que cada nodo tenga al menos 1 conexión
        for i in range(n):
            if node_connections[i] == 0:
                # Conectar con un nodo aleatorio
                j = random.choice([x for x in range(n) if x != i])
                connections.append((i, j))
        
        return connections
    
    @staticmethod
    def create_distance_based_topology(
        nodes: List,
        positions: List[Tuple[float, float]],
        transmission_range: float = 200.0
    ) -> List[Tuple[int, int]]:
        """
        Crea una topología basada en distancia.
        Los nodos se conectan si están dentro del rango de transmisión.
        
        PSEUDOCÓDIGO:
        - Para cada par de nodos:
            * Calcular distancia euclidiana
            * Si distancia <= transmission_range:
                - Crear conexión
        
        Args:
            nodes: Lista de nodos
            positions: Posiciones de los nodos
            transmission_range: Rango máximo de transmisión
        
        Returns:
            Lista de tuplas (i, j) representando conexiones
        """
        connections = []
        n = len(nodes)
        
        for i in range(n):
            for j in range(i + 1, n):
                distance = TopologyGenerator.calculate_distance(positions[i], positions[j])
                if distance <= transmission_range:
                    connections.append((i, j))
        
        return connections
    
    @staticmethod
    def apply_topology(nodes: List, connections: List[Tuple[int, int]]):
        """
        Aplica las conexiones a los nodos.
        
        Args:
            nodes: Lista de NodeAgent
            connections: Lista de tuplas (i, j) representando conexiones
        """
        for i, j in connections:
            nodes[i].add_neighbor(nodes[j])
            nodes[j].add_neighbor(nodes[i])
    
    @staticmethod
    def print_topology_info(nodes: List):
        """Imprime información de la topología."""
        print("\n=== TOPOLOGY INFORMATION ===")
        for node in nodes:
            neighbor_ids = [n.id for n in node.neighbors]
            print(f"{node.id} ({node.role.value}): {len(node.neighbors)} neighbors -> {neighbor_ids}")
        print("===========================\n")
