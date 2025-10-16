# ARQUITECTURA Y PSEUDOCÓDIGO DE LA SIMULACIÓN
# Red IoT Mesh con Agentes Autónomos

## 📐 ARQUITECTURA GENERAL

```
┌─────────────────────────────────────────────────────────────┐
│                   SIMULATION ENVIRONMENT                    │
│  (SimPy - Discrete Event Simulation)                        │
│                                                             │
│  ┌──────────────────────────────────────────────────────┐  │
│  │          NetworkEnvironment                           │  │
│  │  - Gestiona tiempo de simulación                     │  │
│  │  - Crea y configura nodos                            │  │
│  │  - Establece topología                               │  │
│  │  - Genera tráfico                                    │  │
│  │  - Recolecta métricas                                │  │
│  └────────────┬─────────────────────────────────────────┘  │
│               │                                             │
│               │ crea                                        │
│               ▼                                             │
│  ┌────────────────────────────────────────────┐            │
│  │         NodeAgent (Agente Autónomo)        │ ×N nodos   │
│  │  ┌──────────────────────────────────────┐ │            │
│  │  │  Atributos:                           │ │            │
│  │  │  - id, role, state                    │ │            │
│  │  │  - neighbors (lista)                  │ │            │
│  │  │  - buffer (cola)                      │ │            │
│  │  │  - routing_table (dict)               │ │            │
│  │  │  - capabilities (dict)                │ │            │
│  │  │  - métricas                           │ │            │
│  │  └──────────────────────────────────────┘ │            │
│  │  ┌──────────────────────────────────────┐ │            │
│  │  │  Comportamiento:                      │ │            │
│  │  │  - run() → loop principal             │ │            │
│  │  │  - send_packet()                      │ │            │
│  │  │  - receive_packet()                   │ │            │
│  │  │  - _process_packet()                  │ │            │
│  │  │  - _forward_packet()                  │ │            │
│  │  │  - _get_next_hop()                    │ │            │
│  │  │  - change_role()                      │ │            │
│  │  └──────────────────────────────────────┘ │            │
│  └────────────────────────────────────────────┘            │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

## 🔄 FLUJO DE EJECUCIÓN PRINCIPAL

```python
# ==============================================================
# MAIN.PY - Flujo Principal
# ==============================================================

INICIO
│
├─ 1. CONFIGURACIÓN
│   ├─ Cargar config.yaml (o usar valores por defecto)
│   ├─ Definir número de nodos
│   ├─ Definir distribución de roles (BR, L, R, ED)
│   ├─ Definir tipo de topología
│   ├─ Definir parámetros de tráfico
│   └─ Crear NetworkConfig
│
├─ 2. INICIALIZACIÓN
│   ├─ Crear NetworkEnvironment(config)
│   ├─ network.setup()
│   │   ├─ Generar posiciones aleatorias para nodos
│   │   ├─ Crear N nodos con roles asignados
│   │   │   └─ Para cada nodo:
│   │   │       ├─ Asignar rol (BR → L → R → ED)
│   │   │       ├─ Asignar posición en área 2D
│   │   │       ├─ Crear NodeAgent con capacidades según rol
│   │   │       └─ Iniciar proceso SimPy del agente
│   │   ├─ Establecer topología de red
│   │   │   └─ Según topology_type:
│   │   │       ├─ FULL_MESH: conectar todos con todos
│   │   │       ├─ TREE: crear árbol jerárquico
│   │   │       ├─ RANDOM: conexiones aleatorias
│   │   │       └─ DISTANCE_BASED: conectar si dist < range
│   │   ├─ Configurar tablas de enrutamiento básicas
│   │   │   └─ Para cada nodo:
│   │   │       └─ Establecer ruta hacia BR/Leader más cercano
│   │   └─ Programar generación de tráfico
│   │       └─ Para cada nodo que puede generar datos:
│   │           └─ Crear proceso traffic_generator
│
├─ 3. EJECUCIÓN
│   ├─ network.run()
│   │   └─ env.run(until=simulation_time)
│   │       ├─ Procesos NodeAgent.run() activos
│   │       ├─ Procesos traffic_generator activos
│   │       └─ SimPy gestiona eventos en orden temporal
│
├─ 4. ANÁLISIS
│   ├─ network.get_network_metrics()
│   │   ├─ Recolectar métricas de cada nodo
│   │   ├─ Calcular TMR global
│   │   ├─ Calcular tasa de entrega
│   │   └─ Agregar estadísticas
│   └─ network.print_metrics()
│
└─ 5. FINALIZACIÓN
    ├─ Mostrar resumen de métricas
    ├─ Exportar logs (opcional)
    └─ Sugerencias de extensión
│
FIN
```

## 🤖 PSEUDOCÓDIGO DEL AGENTE AUTÓNOMO

```python
# ==============================================================
# NODEAGENT.RUN() - Loop Principal del Agente
# ==============================================================

PROCESO run():
    MIENTRAS True:
        # Esperar por un paquete en la cola
        packet ← ESPERAR packet_queue.get()
        
        # Cambiar a estado de procesamiento
        state ← PROCESSING
        
        # Simular delay de procesamiento
        ESPERAR processing_delay segundos
        
        # Procesar el paquete
        _process_packet(packet)
        
        # Volver a estado idle
        state ← IDLE


# ==============================================================
# _PROCESS_PACKET() - Lógica de Procesamiento de Paquetes
# ==============================================================

FUNCIÓN _process_packet(packet):
    SI packet.destination_id == self.id:
        # Soy el destino final
        packet.timestamp_received ← tiempo_actual
        packets_received ← packets_received + 1
        delay ← packet.timestamp_received - packet.timestamp_created
        total_delay ← total_delay + delay
        
        LOG "Paquete recibido: " + packet.packet_id
        LOG "  Delay: " + delay + "s"
        LOG "  Saltos: " + packet.hop_count
    
    SINO:
        # Soy nodo intermediario
        SI capabilities["can_route"] == True:
            # Puedo rutear, reenviar
            _forward_packet(packet)
        SINO:
            # No puedo rutear (End Device), descartar
            packets_dropped ← packets_dropped + 1
            LOG "Paquete descartado: " + packet.packet_id


# ==============================================================
# _FORWARD_PACKET() - Lógica de Reenvío
# ==============================================================

FUNCIÓN _forward_packet(packet):
    # Buscar siguiente salto
    next_hop ← _get_next_hop(packet.destination_id)
    
    SI next_hop EXISTE:
        # Agregar este nodo a la ruta
        packet.add_hop(self.id)
        
        # Incrementar contador
        packets_forwarded ← packets_forwarded + 1
        
        # Enviar al siguiente nodo
        next_hop.receive_packet(packet)
        
        LOG "Paquete reenviado: " + packet.packet_id + " → " + next_hop.id
    
    SINO:
        # No hay ruta disponible
        packets_dropped ← packets_dropped + 1
        LOG "Paquete descartado: sin ruta a " + packet.destination_id


# ==============================================================
# _GET_NEXT_HOP() - Algoritmo de Selección de Ruta
# ==============================================================

FUNCIÓN _get_next_hop(destination_id):
    # 1. Buscar en tabla de enrutamiento
    SI destination_id EN routing_table:
        next_hop_id ← routing_table[destination_id]
        RETORNAR buscar_vecino_por_id(next_hop_id)
    
    # 2. Heurística: enviar hacia Leader/BR
    PARA CADA neighbor EN neighbors:
        SI neighbor.role == LEADER O neighbor.role == BORDER_ROUTER:
            RETORNAR neighbor
    
    # 3. Heurística: enviar a cualquier Router
    PARA CADA neighbor EN neighbors:
        SI neighbor.role == ROUTER:
            RETORNAR neighbor
    
    # 4. Último recurso: vecino aleatorio
    SI neighbors NO VACÍA:
        RETORNAR vecino_aleatorio(neighbors)
    
    # 5. Sin opciones
    RETORNAR NULL


# ==============================================================
# SEND_PACKET() - Generación de Nuevo Paquete
# ==============================================================

FUNCIÓN send_packet(destination_id, data, priority=1):
    # Verificar si puedo generar datos
    SI capabilities["can_generate_data"] == False:
        LOG "ERROR: No puedo generar datos"
        RETORNAR
    
    # Crear paquete
    packet ← NUEVO Packet(
        packet_id = "PKT-" + self.id + "-" + packets_sent,
        source_id = self.id,
        destination_id = destination_id,
        data = data,
        timestamp_created = tiempo_actual,
        priority = priority
    )
    
    # Agregar este nodo como primer salto
    packet.add_hop(self.id)
    
    # Incrementar contador
    packets_sent ← packets_sent + 1
    
    # Buscar siguiente salto
    next_hop ← _get_next_hop(destination_id)
    
    SI next_hop EXISTE:
        next_hop.receive_packet(packet)
        LOG "Paquete enviado: " + packet.packet_id + " → " + next_hop.id
    SINO:
        packets_dropped ← packets_dropped + 1
        LOG "Paquete descartado: sin vecinos"


# ==============================================================
# CHANGE_ROLE() - Cambio Dinámico de Rol
# ==============================================================

FUNCIÓN change_role(new_role):
    # Verificar si la promoción es válida
    SI RoleCapabilities.can_promote_to(self.role, new_role):
        old_role ← self.role
        self.role ← new_role
        
        # Actualizar capacidades
        capabilities ← RoleCapabilities.get_capabilities(new_role)
        processing_delay ← capabilities["processing_delay"]
        max_buffer_size ← capabilities["max_buffer_size"]
        
        LOG "Cambio de rol: " + old_role + " → " + new_role
        
        # Notificar a vecinos (futuro)
        # broadcast_role_change()
        
        # Actualizar tablas de enrutamiento (futuro)
        # update_routing_tables()
    SINO:
        LOG "ERROR: No se puede cambiar de " + self.role + " a " + new_role
```

## 🌐 PSEUDOCÓDIGO DE CONFIGURACIÓN DE TOPOLOGÍA

```python
# ==============================================================
# TOPOLOGÍA BASADA EN DISTANCIA
# ==============================================================

FUNCIÓN create_distance_based_topology(nodes, positions, range):
    connections ← []
    
    PARA i ← 0 HASTA len(nodes):
        PARA j ← i+1 HASTA len(nodes):
            # Calcular distancia euclidiana
            dist ← sqrt((pos[i].x - pos[j].x)² + (pos[i].y - pos[j].y)²)
            
            SI dist <= transmission_range:
                # Dentro del rango, crear conexión bidireccional
                connections.agregar((i, j))
    
    RETORNAR connections


# ==============================================================
# APLICAR TOPOLOGÍA A NODOS
# ==============================================================

FUNCIÓN apply_topology(nodes, connections):
    PARA CADA (i, j) EN connections:
        # Conexión bidireccional
        nodes[i].add_neighbor(nodes[j])
        nodes[j].add_neighbor(nodes[i])
```

## 📊 PSEUDOCÓDIGO DE CÁLCULO DE MÉTRICAS

```python
# ==============================================================
# CÁLCULO DE TMR (Tiempo Medio de Recepción)
# ==============================================================

FUNCIÓN get_global_tmr():
    suma_delays ← 0
    total_paquetes ← 0
    
    PARA CADA nodo EN red:
        suma_delays ← suma_delays + nodo.total_delay
        total_paquetes ← total_paquetes + nodo.packets_received
    
    SI total_paquetes > 0:
        tmr_global ← suma_delays / total_paquetes
    SINO:
        tmr_global ← 0
    
    RETORNAR tmr_global


# ==============================================================
# CÁLCULO DE TASA DE ENTREGA
# ==============================================================

FUNCIÓN get_delivery_ratio():
    total_enviados ← suma(nodo.packets_sent para cada nodo)
    total_recibidos ← suma(nodo.packets_received para cada nodo)
    
    SI total_enviados > 0:
        ratio ← total_recibidos / total_enviados
    SINO:
        ratio ← 0
    
    RETORNAR ratio * 100  # porcentaje
```

## 🎯 EXTENSIONES FUTURAS

### 1. Elección Dinámica de Líder
```python
CUANDO leader_falla:
    candidatos ← nodos_con_rol_ROUTER
    
    PARA CADA candidato EN candidatos:
        score ← calcular_score(candidato)
        # score basado en: conectividad, energía, carga
    
    nuevo_leader ← candidato_con_mayor_score
    nuevo_leader.change_role(LEADER)
    
    broadcast_nuevo_leader(nuevo_leader.id)
```

### 2. Teoría de Juegos - Estrategia de Cooperación
```python
FUNCIÓN decidir_reenvio_cooperativo(packet, costo_energia):
    SI estrategia == "cooperativo":
        RETORNAR True  # Siempre reenviar
    
    SI estrategia == "egoista":
        SI es_mi_paquete(packet):
            RETORNAR True
        SINO:
            RETORNAR False  # No ayudar a otros
    
    SI estrategia == "adaptativo":
        beneficio ← estimar_reciprocidad()
        SI beneficio > costo_energia:
            RETORNAR True
        SINO:
            RETORNAR False
```

### 3. Replicador Dinámico
```python
FUNCIÓN evolucionar_estrategias():
    PARA CADA generacion:
        # Evaluar fitness de cada estrategia
        fitness ← calcular_fitness_por_estrategia()
        
        # Replicar estrategias exitosas
        nuevas_estrategias ← []
        PARA CADA estrategia:
            proporcion ← fitness[estrategia] / suma(fitness)
            copias ← int(proporcion * poblacion_total)
            nuevas_estrategias.agregar(copias de estrategia)
        
        # Aplicar mutación
        aplicar_mutacion(nuevas_estrategias, tasa_mutacion)
        
        # Asignar nuevas estrategias a nodos
        asignar_estrategias(nodos, nuevas_estrategias)
```

---

## 📝 NOTAS DE IMPLEMENTACIÓN

1. **SimPy**: Motor de simulación de eventos discretos
   - Gestiona tiempo de simulación
   - Maneja procesos concurrentes
   - Colas y recursos compartidos

2. **Agentes Autónomos**: Cada NodeAgent es independiente
   - Toma decisiones locales
   - No requiere coordinación central
   - Comportamiento emergente de la red

3. **Escalabilidad**: Diseño modular permite:
   - Agregar nuevos roles
   - Nuevos algoritmos de enrutamiento
   - Nuevas métricas
   - Nuevos modelos de fallo

4. **Extensibilidad**: Base para:
   - Teoría de juegos
   - Machine learning
   - Optimización multi-objetivo
   - Análisis de seguridad
