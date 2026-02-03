# Paso 5: Starting the Server 🚀

## Descripción General

Este paso explica cómo configurar e iniciar un servidor A2A usando el SDK de Python.

## 🏗️ Arquitectura del Servidor

```
┌─────────────────────────────────────────────────────────────┐
│                     Cliente HTTP                             │
└──────────────────────────┬──────────────────────────────────┘
                           │
                           │ JSON-RPC Request
                           │
┌──────────────────────────▼──────────────────────────────────┐
│              A2AStarletteApplication                         │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  • Expone /.well-known/agent-card.json              │   │
│  │  • Maneja JSON-RPC                                   │   │
│  │  • Gestiona streaming                                │   │
│  └───────────────────────┬──────────────────────────────┘   │
└──────────────────────────┼──────────────────────────────────┘
                           │
┌──────────────────────────▼──────────────────────────────────┐
│              DefaultRequestHandler                           │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  • Enruta llamadas RPC                               │   │
│  │  • Gestiona TaskStore                                │   │
│  │  • Conecta con AgentExecutor                         │   │
│  └───────────────────────┬──────────────────────────────┘   │
└──────────────────────────┼──────────────────────────────────┘
                           │
┌──────────────────────────▼──────────────────────────────────┐
│                   AgentExecutor                              │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  • execute()  - Procesa solicitudes                  │   │
│  │  • cancel()   - Cancela tareas                       │   │
│  └───────────────────────┬──────────────────────────────┘   │
└──────────────────────────┼──────────────────────────────────┘
                           │
┌──────────────────────────▼──────────────────────────────────┐
│              Lógica del Agente                               │
│              (Tu implementación)                             │
└─────────────────────────────────────────────────────────────┘
```

## 📦 Componentes Necesarios

### 1. **AgentSkill** (Ya visto en Paso 3)
Define las capacidades del agente:
```python
skill = AgentSkill(
    id='simple_chat',
    name='Simple Chat Agent',
    description='Un agente conversacional',
    tags=['chat', 'demo'],
    examples=['Hola', '¿Cómo estás?'],
)
```

### 2. **AgentCard** (Ya visto en Paso 3)
Tarjeta de presentación del agente:
```python
agent_card = AgentCard(
    name='Simple Demo Agent',
    description='Agente de demostración',
    url='http://localhost:9997/',
    version='1.0.0',
    capabilities=AgentCapabilities(streaming=True),
    skills=[skill],
)
```

### 3. **AgentExecutor** (Ya visto en Paso 4)
Implementa la lógica de procesamiento:
```python
class SimpleAgentExecutor(AgentExecutor):
    async def execute(self, context, event_queue):
        message = get_message_text(context.message)
        result = await self.agent.process(message)
        await event_queue.enqueue_event(new_agent_text_message(result))
```

### 4. **DefaultRequestHandler** 🆕
Maneja las solicitudes RPC y conecta con el executor:
```python
request_handler = DefaultRequestHandler(
    agent_executor=SimpleAgentExecutor(),
    task_store=InMemoryTaskStore(),
)
```

**Responsabilidades:**
- Enrutar llamadas RPC (`message/send`, `message/stream`, etc.)
- Gestionar el ciclo de vida de las tareas
- Manejar el `TaskStore` para estado persistente

### 5. **InMemoryTaskStore** 🆕
Almacena el estado de las tareas en memoria:
```python
task_store = InMemoryTaskStore()
```

**Propósito:**
- Guardar tareas activas
- Permitir resubscripción a tareas
- Gestionar streaming
- Rastrear estado de tareas

### 6. **A2AStarletteApplication** 🆕
Aplicación web basada en Starlette:
```python
server = A2AStarletteApplication(
    agent_card=agent_card,
    http_handler=request_handler,
)
```

**Características:**
- Expone `/.well-known/agent-card.json`
- Maneja JSON-RPC sobre HTTP
- Soporta streaming con Server-Sent Events (SSE)
- Compatible con ASGI

### 7. **Uvicorn** 🆕
Servidor ASGI para ejecutar la aplicación:
```python
uvicorn.run(
    server.build(),
    host='0.0.0.0',  # Todas las interfaces
    port=9997,       # Puerto
    log_level='info' # Logging
)
```

## 🔄 Flujo de una Solicitud

1. **Cliente** envía JSON-RPC request a `http://localhost:9997/`
2. **Uvicorn** recibe la solicitud HTTP
3. **A2AStarletteApplication** parsea JSON-RPC
4. **DefaultRequestHandler** identifica el método (ej: `message/send`)
5. **RequestHandler** llama a `executor.execute()`
6. **AgentExecutor** extrae el mensaje y lo procesa
7. **AgentExecutor** envía respuesta al `EventQueue`
8. **RequestHandler** serializa y envía la respuesta
9. **Cliente** recibe la respuesta JSON-RPC

## 🎯 Ejemplo Completo

Ver archivos:
- [`simple_server.py`](../simple_server.py) - Servidor completo comentado
- [`test_simple_agent.py`](../test_simple_agent.py) - Script de prueba

## 🚀 Ejecución

### Terminal 1: Iniciar servidor
```bash
python simple_server.py
```

### Terminal 2: Probar el servidor
```bash
python test_simple_agent.py
```

O manualmente:
```bash
# Obtener Agent Card
curl http://localhost:9997/.well-known/agent-card.json | jq .

# Enviar mensaje
curl -X POST http://localhost:9997/ \
  -H "Content-Type: application/json" \
  -d '{
    "jsonrpc": "2.0",
    "method": "message/send",
    "params": {
      "message": {
        "messageId": "test-1",
        "role": "user",
        "parts": [{"text": "Hola"}]
      }
    },
    "id": 1
  }'
```

## 🔑 Conceptos Clave

### DefaultRequestHandler
- **Propósito:** Intermediario entre HTTP y tu AgentExecutor
- **Funciones:**
  - Validación de solicitudes
  - Gestión de tareas
  - Enrutamiento de métodos RPC
  
### TaskStore
- **InMemoryTaskStore:** Almacenamiento en memoria (no persiste entre reinicios)
- **Alternativas:** Implementaciones personalizadas con base de datos

### A2AStarletteApplication
- **Framework:** Basado en Starlette (async web framework)
- **ASGI:** Compatible con servidores ASGI como Uvicorn, Hypercorn, etc.
- **Endpoints automáticos:**
  - `GET /.well-known/agent-card.json` - Agent Card
  - `POST /` - JSON-RPC endpoint

### Uvicorn
- **Tipo:** Servidor ASGI ultrarrápido
- **Configuración común:**
  - `host='0.0.0.0'` - Escuchar en todas las interfaces
  - `host='127.0.0.1'` - Solo localhost
  - `port=XXXX` - Puerto del servidor
  - `log_level` - 'debug', 'info', 'warning', 'error'

## 📊 Comparación con Echo Agent

| Componente | Echo Agent | Simple Server |
|-----------|-----------|---------------|
| Puerto | 9998 | 9997 |
| Funcionalidad | Análisis de texto | Chat simple |
| Complejidad | Media | Baja |
| Documentación | README.md completo | Código comentado |

## 🎓 Aprendizajes

✅ Entender la arquitectura completa del servidor A2A
✅ Configurar todos los componentes necesarios
✅ Usar `DefaultRequestHandler` y `InMemoryTaskStore`
✅ Crear y configurar `A2AStarletteApplication`
✅ Ejecutar el servidor con Uvicorn
✅ Exponer el Agent Card automáticamente

## 🔗 Referencias

- [A2A SDK - Server Apps](https://a2a-protocol.org/latest/sdk/python/api/)
- [Starlette Documentation](https://www.starlette.io/)
- [Uvicorn Documentation](https://www.uvicorn.org/)
- [Tutorial oficial - Paso 5](https://a2a-protocol.org/latest/tutorials/python/5-start-server/)
