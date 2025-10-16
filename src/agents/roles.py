"""
Definición de roles para los nodos en la red IoT Mesh.

Los roles determinan el comportamiento y responsabilidades de cada nodo.
"""

from enum import Enum


class NodeRole(Enum):
    """Roles que puede asumir un nodo en la red mesh."""
    END_DEVICE = "ED"  # Dispositivo final que genera datos
    ROUTER = "R"       # Nodo que reenvía paquetes
    LEADER = "L"       # Coordinador de la red local
    BORDER_ROUTER = "BR"  # Puerta de enlace con red externa


class NodeState(Enum):
    """Estados posibles de un nodo durante la simulación."""
    IDLE = "idle"           # Sin actividad
    TRANSMITTING = "transmitting"  # Enviando datos
    RECEIVING = "receiving"  # Recibiendo datos
    PROCESSING = "processing"  # Procesando paquetes
    FAILED = "failed"       # Nodo caído/fallido
    DISCOVERING = "discovering"  # Descubriendo vecinos


class RoleCapabilities:
    """Define las capacidades de cada rol."""
    
    CAPABILITIES = {
        NodeRole.END_DEVICE: {
            "can_generate_data": True,
            "can_route": False,
            "can_coordinate": False,
            "can_be_gateway": False,
            "max_buffer_size": 10,
            "processing_delay": 0.001,  # 1ms
        },
        NodeRole.ROUTER: {
            "can_generate_data": True,
            "can_route": True,
            "can_coordinate": False,
            "can_be_gateway": False,
            "max_buffer_size": 50,
            "processing_delay": 0.002,  # 2ms
        },
        NodeRole.LEADER: {
            "can_generate_data": True,
            "can_route": True,
            "can_coordinate": True,
            "can_be_gateway": False,
            "max_buffer_size": 100,
            "processing_delay": 0.005,  # 5ms
        },
        NodeRole.BORDER_ROUTER: {
            "can_generate_data": False,
            "can_route": True,
            "can_coordinate": True,
            "can_be_gateway": True,
            "max_buffer_size": 200,
            "processing_delay": 0.003,  # 3ms
        }
    }
    
    @classmethod
    def get_capabilities(cls, role: NodeRole) -> dict:
        """Retorna las capacidades de un rol específico."""
        return cls.CAPABILITIES.get(role, {})
    
    @classmethod
    def can_promote_to(cls, current_role: NodeRole, target_role: NodeRole) -> bool:
        """
        Determina si un nodo puede promocionarse de un rol a otro.
        
        Reglas de promoción:
        - ED puede convertirse en Router
        - Router puede convertirse en Leader
        - Leader puede convertirse en Border Router (si es necesario)
        """
        promotions = {
            NodeRole.END_DEVICE: [NodeRole.ROUTER],
            NodeRole.ROUTER: [NodeRole.LEADER],
            NodeRole.LEADER: [NodeRole.BORDER_ROUTER],
            NodeRole.BORDER_ROUTER: []  # BR no puede cambiar a otro rol
        }
        
        return target_role in promotions.get(current_role, [])
