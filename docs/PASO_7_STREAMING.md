# Paso 7: Streaming & Multi-Turn Interactions

## 🎯 Objetivo
Implementar agentes avanzados con **streaming de respuestas** y capacidades de **conversación multi-turno**, similar a cómo funcionan los LLMs modernos como ChatGPT.

---

## 📚 Conceptos Clave

### 1. **Streaming de Respuestas**
El streaming permite enviar respuestas de forma progresiva (chunks) en lugar de esperar la respuesta completa:

```python
# Sin streaming - espera toda la respuesta
response = await send_message("pregunta")
print(response)  # Espera 5 segundos, luego imprime todo

# Con streaming - recibe chunks progresivamente
async for chunk in stream_message("pregunta"):
    print(chunk, end='', flush=True)  # Imprime palabra por palabra
```

**Beneficios**:
- ⚡ Respuesta más rápida (el usuario ve progreso inmediato)
- 🔄 Mejor experiencia de usuario (similar a ChatGPT)
- 📊 Permite cancelación mid-stream

### 2. **Conversaciones Multi-Turno**
Mantener contexto entre múltiples mensajes:

```
Usuario: "¿Cuánto es 100 dólares?"
Agente: "¿A qué moneda quieres convertir?"  [input_required]
Usuario: "a euros"
Agente: "100 USD = 91 EUR"  [completed]
```

**Componentes**:
- `contextId`: Identifica una conversación completa
- `taskId`: Identifica una tarea específica
- `TaskState.input_required`: Solicita más información

### 3. **Eventos de Task**

#### `TaskStatusUpdateEvent`
Actualiza el estado de una tarea:

```python
await updater.update_status(
    TaskState.working,
    new_agent_text_message("Procesando..."),
)
```

**Estados disponibles**:
- `working`: Procesando
- `input_required`: Necesita input del usuario
- `completed`: Finalizado
- `failed`: Error

#### `TaskArtifactUpdateEvent`
Envía resultados/artefactos:

```python
await updater.add_artifact(
    [Part(root=TextPart(text=result))],
    name='result',
)
```

### 4. **TaskStore**
Almacena estado de tareas para multi-turno:

```python
task_store = InMemoryTaskStore()  # Desarrollo
# task_store = RedisTaskStore()  # Producción

request_handler = DefaultRequestHandler(
    agent_executor=MyExecutor(),
    task_store=task_store,  # ← Habilita multi-turno
)
```

---

## 🛠️ Implementación

### Archivos Creados

1. **`agents/streaming_agent/agent.py`**
   - `StreamingAgent`: Lógica del agente
   - Genera respuestas en streaming con chunks
   - Detecta preguntas incompletas
   - Mantiene historial por contexto

2. **`agents/streaming_agent/agent_executor.py`**
   - `StreamingAgentExecutor`: Maneja ejecución
   - Usa `RequestContext` para obtener task actual
   - Envía eventos via `EventQueue`
   - Maneja `input_required` para multi-turno

3. **`agents/streaming_agent/__main__.py`**
   - Configuración del servidor
   - `InMemoryTaskStore` para persistencia
   - Agent Card con `streaming=True`

4. **`agents/streaming_agent/test_simple.py`**
   - Tests de Agent Card
   - Mensaje simple (non-streaming)
   - Streaming con múltiples eventos
   - Conversación multi-turno

---

## 🚀 Uso

### Iniciar el Servidor

```bash
cd /home/fadoua/repos/github/a2a-samples/agents/streaming_agent
source ../../.venv/bin/activate
python __main__.py
```

Salida esperada:
```
======================================================================
           🚀 INICIANDO STREAMING MULTI-TURN AGENT - PASO 7            
======================================================================

📍 URL: http://localhost:9996
📋 Nombre: Streaming Multi-Turn Agent
✨ Versión: 0.1.0

🎯 Capacidades:
   • Streaming: True
   • State History: True

✅ Servidor listo para recibir peticiones
```

### Ejecutar Tests

```bash
# En otra terminal
python test_simple.py
```

Tests incluidos:
1. ✅ Agent Card Discovery
2. ✅ Mensaje Simple
3. ✅ Streaming de Respuestas
4. ✅ Conversación Multi-Turno

---

## 💡 Ejemplos de Código

### Ejemplo 1: Agent que Hace Streaming

```python
class StreamingAgent:
    async def stream_response(self, query: str, context_id: str):
        """Genera respuesta en chunks."""
        # Status update: comenzando
        yield {
            'type': 'status',
            'state': 'working',
            'content': '🔍 Analizando pregunta...',
            'is_final': False
        }
        
        # Generar respuesta en chunks
        response = self.generate_response(query)
        words = response.split()
        
        for i in range(0, len(words), 3):  # 3 palabras por chunk
            chunk = ' '.join(words[i:i+3]) + ' '
            yield {
                'type': 'artifact_chunk',
                'content': chunk,
                'is_final': False
            }
            await asyncio.sleep(0.2)  # Simular typing
        
        # Completado
        yield {
            'type': 'status',
            'state': 'completed',
            'content': '✅ Completado',
            'is_final': True
        }
```

### Ejemplo 2: Executor con Streaming

```python
class StreamingAgentExecutor(AgentExecutor):
    async def execute(self, context: RequestContext, event_queue: EventQueue):
        task = context.current_task  # Obtener task del contexto
        user_message = get_message_text(context.message)
        
        # Procesar con streaming
        async for event in self.agent.stream_response(user_message, task.context_id):
            if event['type'] == 'status':
                # Actualizar estado
                task.status = TaskStatus(
                    state=TaskState[event['state']],
                    message=Message(
                        message_id=uuid4().hex,
                        role='agent',
                        parts=[Part(root=TextPart(text=event['content']))]
                    )
                )
                await event_queue.enqueue_event(task)
            
            elif event['type'] == 'artifact':
                # Agregar artifact
                task.artifacts.append({
                    'name': 'result',
                    'parts': [Part(root=TextPart(text=event['content']))]
                })
                await event_queue.enqueue_event(task)
```

### Ejemplo 3: Multi-Turno con input_required

```python
async def stream_response(self, query: str, context_id: str):
    """Maneja preguntas incompletas."""
    if self._needs_clarification(query):
        # Solicitar más información
        yield {
            'type': 'status',
            'state': 'input_required',
            'content': '¿A qué moneda quieres convertir?',
            'is_final': True
        }
        return  # Detener aquí, esperar siguiente mensaje
    
    # Procesar normalmente...
```

### Ejemplo 4: Cliente con Streaming

```python
async def stream_message(message: str, task_id=None, context_id=None):
    """Cliente que recibe streaming."""
    request = {
        'jsonrpc': '2.0',
        'method': 'message/stream',
        'params': {
            'message': {
                'messageId': uuid4().hex,
                'role': 'user',
                'parts': [{'text': message}]
            },
            'taskId': task_id,  # Para continuar conversación
            'contextId': context_id,
        },
        'id': uuid4().hex
    }
    
    async with httpx.AsyncClient() as client:
        async with client.stream('POST', url, json=request) as response:
            async for line in response.aiter_lines():
                if line.startswith('data: '):
                    data = json.loads(line[6:])
                    if 'result' in data:
                        # Procesar evento
                        print(data['result']['status']['message']['parts'][0]['text'])
```

---

## 🔍 Arquitectura del Streaming

### Flujo de Eventos

```
Cliente                   Servidor                  Agent
  |                         |                         |
  |---message/stream------->|                         |
  |                         |---execute()------------>|
  |                         |                         |
  |                         |<--status(working)-------|
  |<--data: working---------|                         |
  |                         |                         |
  |                         |<--artifact_chunk--------|
  |<--data: chunk-----------|                         |
  |                         |                         |
  |                         |<--artifact_chunk--------|
  |<--data: chunk-----------|                         |
  |                         |                         |
  |                         |<--status(completed)-----|
  |<--data: completed-------|                         |
  |                         |                         |
```

### Componentes Clave

```python
# 1. RequestContext
context.current_task      # Task actual (con ID y contextId)
context.message           # Mensaje del usuario
context.get_user_input()  # Texto extraído

# 2. EventQueue
await event_queue.enqueue_event(task)  # Enviar update al cliente

# 3. TaskUpdater (helper)
updater = TaskUpdater(event_queue, task.id, task.context_id)
await updater.update_status(TaskState.working, message)
await updater.add_artifact(parts, name='result')
await updater.complete()

# 4. TaskStore
task_store.create_task(task)  # Guardar
task = await task_store.get_task(task_id)  # Recuperar
```

---

## 🧪 Conceptos Avanzados

### 1. **Backpressure**
Controlar velocidad de streaming:

```python
async for chunk in stream_response():
    await event_queue.enqueue_event(chunk)
    if event_queue.is_full():
        await asyncio.sleep(0.1)  # Esperar si la cola está llena
```

### 2. **Cancelación**
Detener streaming mid-flight:

```python
async def cancel(self, task_id: str) -> bool:
    """Cancela una tarea en ejecución."""
    if task_id in self.active_tasks:
        self.active_tasks[task_id].cancel()
        return True
    return False
```

### 3. **Contexto Persistente**
Mantener estado entre sesiones:

```python
class PersistentAgent:
    def __init__(self, db):
        self.db = db
    
    async def stream_response(self, query, context_id):
        # Cargar historial previo
        history = await self.db.get_history(context_id)
        
        # Usar historial para generar respuesta contextual
        response = self.generate_with_history(query, history)
        
        # Guardar nuevo intercambio
        await self.db.save_message(context_id, 'user', query)
        await self.db.save_message(context_id, 'agent', response)
```

---

## 📊 Comparación: Non-Streaming vs Streaming

| Aspecto | Non-Streaming | Streaming |
|---------|---------------|-----------|
| **Latencia percibida** | Alta (espera completa) | Baja (chunks inmediatos) |
| **Complejidad** | Simple | Media |
| **Cancelación** | Difícil | Fácil |
| **Uso de memoria** | Toda la respuesta en RAM | Chunks incrementales |
| **Experiencia UX** | "Cargando..." | Similar a ChatGPT |
| **Casos de uso** | Respuestas cortas | Respuestas largas/LLMs |

---

## 🎓 Aprendido en Este Paso

1. ✅ **Streaming de respuestas** con Server-Sent Events
2. ✅ **Conversaciones multi-turno** con `contextId` y `taskId`
3. ✅ **TaskStatusUpdateEvent** para updates de estado
4. ✅ **TaskArtifactUpdateEvent** para resultados
5. ✅ **TaskState.input_required** para solicitar input adicional
6. ✅ **TaskStore** para persistencia de estado
7. ✅ **EventQueue** para comunicación asíncrona
8. ✅ **Chunks progresivos** para mejor UX

---

## 🚀 Siguiente Paso: Ejemplo LangGraph

### Instalación de Gemini API (Opcional)

Para usar el ejemplo oficial con LangGraph:

1. **Obtener API Key de Gemini**:
   - Ir a: https://ai.google.dev/gemini-api/docs/api-key
   - Crear una API key

2. **Configurar .env**:
   ```bash
   cd /home/fadoua/repos/github/a2a-samples/samples/python/agents/langgraph
   echo "GOOGLE_API_KEY=tu-api-key-aqui" > .env
   ```

3. **Ejecutar servidor LangGraph**:
   ```bash
   cd app
   python __main__.py  # Puerto 10000
   ```

4. **Probar con cliente**:
   ```bash
   python test_client.py
   ```

### Features del Ejemplo LangGraph

- ✅ Integración real con Gemini LLM
- ✅ Agent que responde preguntas de conversión de moneda
- ✅ Tools (get_exchange_rate via API externa)
- ✅ Streaming real de respuestas del LLM
- ✅ Multi-turno con input_required
- ✅ State management avanzado con LangGraph

---

## 🔗 Referencias

- [Tutorial Oficial - Paso 7](https://a2a-protocol.org/latest/tutorials/python/7-streaming-and-multiturn/)
- [Server-Sent Events (SSE)](https://developer.mozilla.org/en-US/docs/Web/API/Server-sent_events)
- [LangGraph Documentation](https://python.langchain.com/docs/langgraph)
- [Gemini API](https://ai.google.dev/)
- [A2A Streaming Spec](https://a2a-protocol.org/latest/topics/streaming-and-async/)

---

## 📝 Notas de Implementación

### Debugging Streaming

```python
# Logging de eventos
logger.info(f"Sending event: {event['type']} - {event['state']}")

# Ver eventos en cliente
async for line in response.aiter_lines():
    print(f"Raw: {line}")  # Ver SSE raw
    if line.startswith('data: '):
        data = json.loads(line[6:])
        print(f"Parsed: {data}")
```

### Errores Comunes

1. **Task ID Mismatch**
   - ❌ Problema: Crear nuevo task en lugar de usar `context.current_task`
   - ✅ Solución: Siempre usar `task = context.current_task`

2. **Streaming No Funciona**
   - ❌ Problema: Olvidar `capabilities.streaming=True`
   - ✅ Solución: Verificar Agent Card capabilities

3. **Multi-turno No Mantiene Contexto**
   - ❌ Problema: No pasar `taskId` y `contextId` en segundo mensaje
   - ✅ Solución: Cliente debe guardar y reenviar IDs

4. **Events No Llegan**
   - ❌ Problema: No await `event_queue.enqueue_event()`
   - ✅ Solución: Siempre usar `await` para enqueue

---

**Estado**: ✅ Paso 7 Completado
**Siguiente**: Paso 8 - Next Steps
