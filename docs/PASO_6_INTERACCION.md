# Paso 6: Interactuar con el Servidor A2A

## 🎯 Objetivo
Aprender a crear clientes que interactúan con agentes A2A usando el protocolo JSON-RPC.

---

## 📚 Conceptos Clave

### 1. **Protocolo JSON-RPC 2.0**
A2A usa JSON-RPC 2.0 sobre HTTP para la comunicación:

```json
{
  "jsonrpc": "2.0",
  "method": "message/send",
  "params": { ... },
  "id": "unique-request-id"
}
```

### 2. **Métodos Principales**

#### `message/send` - Enviar mensaje sin streaming
```python
request_data = {
    'jsonrpc': '2.0',
    'method': 'message/send',
    'params': {
        'message': {
            'messageId': uuid4().hex,
            'role': 'user',
            'parts': [{'text': 'Hola!'}]
        }
    },
    'id': uuid4().hex
}
```

#### `message/stream` - Enviar mensaje con streaming
```python
request_data = {
    'jsonrpc': '2.0',
    'method': 'message/stream',
    'params': {
        'message': {
            'messageId': uuid4().hex,
            'role': 'user',
            'parts': [{'text': 'Hola!'}]
        }
    },
    'id': uuid4().hex
}
```

### 3. **Agent Card Discovery**
Cada agente expone su metadata automáticamente:

```python
response = await client.get('http://localhost:9998/.well-known/agent-card.json')
agent_card = response.json()
```

### 4. **Estructura de Respuestas**

#### Non-streaming:
```json
{
  "jsonrpc": "2.0",
  "id": "request-id",
  "result": {
    "parts": [
      {"text": "Respuesta del agente"}
    ]
  }
}
```

#### Streaming (SSE):
```
data: {"jsonrpc":"2.0","id":"...","result":{"parts":[{"text":"Chunk 1"}]}}

data: {"jsonrpc":"2.0","id":"...","result":{"parts":[{"text":"Chunk 2"}]}}
```

---

## 🛠️ Archivos Creados

### 1. `client_demo.py`
Cliente completo con 4 demos:
- ✅ Demo 1: Obtener Agent Card
- ✅ Demo 2: Mensaje non-streaming
- ✅ Demo 3: Mensaje streaming
- ✅ Demo 4: Múltiples mensajes

### 2. `chat_interactivo.py`
Cliente interactivo de chat:
- Selección de agente
- Chat en tiempo real
- Historial de conversación
- Comandos especiales

---

## 🚀 Uso

### Demo Completo
```bash
# Ejecutar todas las demos
python client_demo.py
```

Salida esperada:
```
🎓 DEMOS DE CLIENTE A2A - PASO 6

=== AGENTE: Echo Analysis Agent (http://localhost:9998) ===
📋 Demo 1: Obtener Agent Card
✅ Agent Card obtenido exitosamente:
   Nombre: Echo Analysis Agent
   Versión: 0.0.1

📨 Demo 2: Enviar mensaje (non-streaming)
📥 Respuesta:
Análisis de texto:
...
```

### Chat Interactivo
```bash
# Iniciar chat interactivo
python chat_interactivo.py
```

Características:
- Selección de agente disponible
- Chat fluido con historial
- Comandos: `salir`, `historial`, `limpiar`

---

## 💡 Ejemplos de Código

### Cliente Básico
```python
import httpx
from uuid import uuid4

async def send_message(base_url: str, message: str):
    """Envía un mensaje simple a un agente."""
    async with httpx.AsyncClient() as client:
        request = {
            'jsonrpc': '2.0',
            'method': 'message/send',
            'params': {
                'message': {
                    'messageId': uuid4().hex,
                    'role': 'user',
                    'parts': [{'text': message}]
                }
            },
            'id': uuid4().hex
        }
        
        response = await client.post(base_url, json=request)
        result = response.json()
        
        return result['result']['parts'][0]['text']

# Uso
response = await send_message('http://localhost:9998', 'Hola!')
print(response)
```

### Cliente con Streaming
```python
async def stream_message(base_url: str, message: str):
    """Envía un mensaje y procesa la respuesta en streaming."""
    async with httpx.AsyncClient() as client:
        request = {
            'jsonrpc': '2.0',
            'method': 'message/stream',
            'params': {
                'message': {
                    'messageId': uuid4().hex,
                    'role': 'user',
                    'parts': [{'text': message}]
                }
            },
            'id': uuid4().hex
        }
        
        async with client.stream('POST', base_url, json=request) as response:
            async for line in response.aiter_lines():
                if line.startswith('data: '):
                    data = json.loads(line[6:])
                    if 'result' in data:
                        text = data['result']['parts'][0].get('text', '')
                        print(text, end='', flush=True)
```

### Obtener Agent Card
```python
async def get_agent_card(base_url: str):
    """Obtiene la Agent Card de un agente."""
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{base_url}/.well-known/agent-card.json"
        )
        return response.json()

# Uso
card = await get_agent_card('http://localhost:9998')
print(f"Agente: {card['agentCard']['name']}")
print(f"Descripción: {card['agentCard']['description']}")
```

---

## 🧪 Pruebas

### Verificar Servidores Activos
```bash
# Echo Agent (puerto 9998)
curl http://localhost:9998/.well-known/agent-card.json

# Simple Agent (puerto 9997)
curl http://localhost:9997/.well-known/agent-card.json
```

### Enviar Mensaje con curl
```bash
curl -X POST http://localhost:9998 \
  -H "Content-Type: application/json" \
  -d '{
    "jsonrpc": "2.0",
    "method": "message/send",
    "params": {
      "message": {
        "messageId": "test-123",
        "role": "user",
        "parts": [{"text": "Hola desde curl!"}]
      }
    },
    "id": "req-123"
  }'
```

---

## 🔍 Conceptos Importantes

### 1. **Message IDs**
- Cada mensaje necesita un ID único
- Usar `uuid4().hex` para generar IDs

### 2. **Request IDs**
- Cada request JSON-RPC necesita un ID
- Permite correlacionar requests con responses

### 3. **Message Parts**
- Los mensajes se dividen en "parts"
- Cada part puede ser text, image, etc.
- En nuestros ejemplos solo usamos text parts

### 4. **Roles**
- `user` - Mensajes del usuario
- `agent` - Respuestas del agente
- `system` - Mensajes del sistema (opcional)

### 5. **Error Handling**
```python
result = response.json()
if 'error' in result:
    print(f"Error: {result['error']}")
else:
    print(f"Resultado: {result['result']}")
```

---

## 📊 Resultados de Pruebas

### ✅ Completado

1. **Agent Card Discovery**
   - Echo Agent: ✅
   - Simple Demo Agent: ✅

2. **Non-streaming Messages**
   - Echo Agent: ✅ (análisis de texto)
   - Simple Demo Agent: ✅ (respuestas conversacionales)

3. **Streaming Messages**
   - Echo Agent: ✅ (streaming SSE)
   - Simple Demo Agent: ✅ (streaming SSE)

4. **Multiple Messages**
   - Secuencias de mensajes: ✅
   - Historial mantenido: ✅

---

## 🎓 Aprendido en Este Paso

1. ✅ Protocolo JSON-RPC 2.0 para A2A
2. ✅ Métodos `message/send` y `message/stream`
3. ✅ Agent Card discovery automático
4. ✅ Manejo de respuestas (non-streaming y streaming)
5. ✅ Construcción de clientes A2A completos
6. ✅ Manejo de múltiples mensajes
7. ✅ Server-Sent Events (SSE) para streaming

---

## 🚀 Siguientes Pasos

### Paso 7: Streaming & Multiturn
URL: https://a2a-protocol.org/latest/tutorials/python/7-streaming-and-multiturn/

Temas a explorar:
- Streaming avanzado con chunks
- Conversaciones multi-turno
- Gestión de estado de conversación
- Patrones de streaming complejos

---

## 🔗 Referencias

- Protocolo A2A: https://a2a-protocol.org/
- JSON-RPC 2.0: https://www.jsonrpc.org/specification
- Server-Sent Events: https://developer.mozilla.org/en-US/docs/Web/API/Server-sent_events
- httpx Async Client: https://www.python-httpx.org/async/

---

## 📝 Notas Adicionales

### Tips para Clientes
1. Siempre verificar disponibilidad del agente primero
2. Manejar timeouts apropiadamente
3. Implementar retry logic para production
4. Guardar historial de conversación para contexto

### Errores Comunes
1. Olvidar el `messageId` - Causa: Missing required field
2. ID duplicados - Causa: No usar IDs únicos
3. Timeout en streaming - Solución: Aumentar timeout en httpx
4. Formato incorrecto - Solución: Validar JSON-RPC structure

### Debugging
```python
# Logging de requests
import logging
logging.basicConfig(level=logging.DEBUG)

# Ver requests completos
print(f"Request: {json.dumps(request_data, indent=2)}")

# Ver responses completos
print(f"Response: {json.dumps(response.json(), indent=2)}")
```
