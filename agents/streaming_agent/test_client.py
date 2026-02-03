#!/usr/bin/env python3
"""
Cliente de prueba para el Streaming Agent (Paso 7).
Demuestra diferentes escenarios de interacción.
"""
import asyncio
import httpx
import json
from uuid import uuid4


class StreamingAgentClient:
    """Cliente para interactuar con el Streaming Agent."""
    
    def __init__(self, base_url: str = "http://localhost:9996"):
        self.base_url = base_url
    
    async def get_agent_card(self) -> dict:
        """Obtiene la Agent Card."""
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/.well-known/agent-card.json"
            )
            return response.json()
    
    async def send_message_streaming(
        self, 
        message: str,
        task_id: str = None,
        context_id: str = None
    ) -> dict:
        """
        Envía un mensaje con streaming y captura todos los eventos.
        
        Args:
            message: Texto del mensaje
            task_id: ID de task existente (para multi-turno)
            context_id: ID de contexto existente (para multi-turno)
            
        Returns:
            Diccionario con task_id, context_id y eventos recibidos
        """
        async with httpx.AsyncClient(timeout=30.0) as client:
            # Preparar request
            params = {
                'message': {
                    'messageId': uuid4().hex,
                    'role': 'user',
                    'parts': [{'text': message}]
                }
            }
            
            # Agregar task/context para multi-turno
            if task_id:
                params['taskId'] = task_id
            if context_id:
                params['contextId'] = context_id
            
            request_data = {
                'jsonrpc': '2.0',
                'method': 'message/stream',
                'params': params,
                'id': uuid4().hex
            }
            
            events = []
            task_info = {
                'task_id': task_id,
                'context_id': context_id
            }
            
            # Hacer request con streaming
            async with client.stream(
                'POST',
                self.base_url,
                json=request_data,
                headers={'Content-Type': 'application/json'}
            ) as response:
                async for line in response.aiter_lines():
                    if line.startswith('data: '):
                        try:
                            data = json.loads(line[6:])
                            
                            if 'result' in data:
                                result = data['result']
                                
                                # Extraer task_id y context_id
                                if 'id' in result:
                                    task_info['task_id'] = result['id']
                                if 'contextId' in result:
                                    task_info['context_id'] = result['contextId']
                                
                                # Guardar evento
                                events.append({
                                    'type': 'task_update',
                                    'task_id': result.get('id'),
                                    'state': result.get('status', {}).get('state'),
                                    'message': self._extract_text(result),
                                    'artifacts': result.get('artifacts', [])
                                })
                        except json.JSONDecodeError:
                            pass
            
            return {
                'task_id': task_info['task_id'],
                'context_id': task_info['context_id'],
                'events': events
            }
    
    def _extract_text(self, result: dict) -> str:
        """Extrae texto de un resultado."""
        if 'status' in result and 'message' in result['status']:
            message = result['status']['message']
            if 'parts' in message and len(message['parts']) > 0:
                return message['parts'][0].get('text', '')
        return ''


async def demo_1_basic_streaming():
    """Demo 1: Streaming básico con una pregunta simple."""
    print("\n" + "="*70)
    print("📨 DEMO 1: STREAMING BÁSICO".center(70))
    print("="*70)
    
    client = StreamingAgentClient()
    
    # Verificar agent card
    try:
        card = await client.get_agent_card()
        print(f"\n✅ Conectado a: {card['agentCard']['name']}")
        print(f"📋 Versión: {card['agentCard']['version']}")
    except:
        print("\n❌ No se pudo conectar al agente. ¿Está corriendo?")
        return
    
    # Enviar mensaje
    print("\n📤 Enviando: 'Hola, ¿cómo funciona el streaming?'")
    result = await client.send_message_streaming(
        "Hola, ¿cómo funciona el streaming?"
    )
    
    print(f"\n🆔 Task ID: {result['task_id']}")
    print(f"🔗 Context ID: {result['context_id']}")
    print(f"\n📥 Eventos recibidos ({len(result['events'])}):\n")
    
    for i, event in enumerate(result['events'], 1):
        state = event.get('state', 'unknown')
        message = event.get('message', '')
        print(f"{i}. [{state}] {message[:100]}...")
    
    print("\n✅ Demo 1 completada")


async def demo_2_multi_turn():
    """Demo 2: Conversación multi-turno."""
    print("\n" + "="*70)
    print("🔄 DEMO 2: CONVERSACIÓN MULTI-TURNO".center(70))
    print("="*70)
    
    client = StreamingAgentClient()
    
    # Turno 1: Pregunta incompleta
    print("\n📤 Turno 1: '¿Cuánto es 100 dólares?'")
    result1 = await client.send_message_streaming(
        "¿Cuánto es 100 dólares?"
    )
    
    task_id = result1['task_id']
    context_id = result1['context_id']
    
    print(f"\n🆔 Task creado: {task_id}")
    print(f"🔗 Context: {context_id}")
    
    # Mostrar última respuesta
    if result1['events']:
        last_event = result1['events'][-1]
        print(f"\n🤖 Estado: {last_event['state']}")
        print(f"💬 Respuesta: {last_event['message']}")
    
    # Verificar si necesita input
    needs_input = any(
        e.get('state') == 'input_required' 
        for e in result1['events']
    )
    
    if needs_input:
        print("\n⏸️  El agente solicita más información...")
        
        # Turno 2: Proporcionar información faltante
        print("\n📤 Turno 2: 'en euros'")
        result2 = await client.send_message_streaming(
            "en euros",
            task_id=task_id,
            context_id=context_id
        )
        
        print(f"\n📥 Respuesta final:")
        if result2['events']:
            for event in result2['events']:
                if event.get('state') == 'completed':
                    print(f"💬 {event['message']}")
                    
                    # Mostrar artifacts si existen
                    if event.get('artifacts'):
                        print(f"\n📎 Artifacts: {len(event['artifacts'])}")
    
    print("\n✅ Demo 2 completada")


async def demo_3_context_history():
    """Demo 3: Verificar que se mantiene el contexto."""
    print("\n" + "="*70)
    print("📜 DEMO 3: HISTORIAL Y CONTEXTO".center(70))
    print("="*70)
    
    client = StreamingAgentClient()
    
    # Mensaje 1
    print("\n📤 Mensaje 1: 'Hola'")
    result1 = await client.send_message_streaming("Hola")
    context_id = result1['context_id']
    
    # Mensaje 2 en mismo contexto
    print(f"\n📤 Mensaje 2: '¿Cuántos mensajes llevo?' (mismo contexto)")
    result2 = await client.send_message_streaming(
        "¿Cuántos mensajes llevo en esta conversación?",
        context_id=context_id
    )
    
    # Mostrar respuesta
    if result2['events']:
        last_event = result2['events'][-1]
        print(f"\n💬 Respuesta:")
        print(f"{last_event['message']}")
    
    # Mensaje 3 en mismo contexto
    print(f"\n📤 Mensaje 3: 'muéstrame el historial' (mismo contexto)")
    result3 = await client.send_message_streaming(
        "muéstrame el historial",
        context_id=context_id
    )
    
    # Mostrar respuesta
    if result3['events']:
        last_event = result3['events'][-1]
        print(f"\n💬 Respuesta:")
        print(f"{last_event['message']}")
    
    print("\n✅ Demo 3 completada")


async def demo_4_streaming_chunks():
    """Demo 4: Observar chunks de streaming."""
    print("\n" + "="*70)
    print("⚡ DEMO 4: OBSERVAR CHUNKS DE STREAMING".center(70))
    print("="*70)
    
    client = StreamingAgentClient()
    
    print("\n📤 Enviando: 'Dame una explicación larga sobre streaming'")
    result = await client.send_message_streaming(
        "Dame una explicación larga sobre streaming"
    )
    
    print(f"\n📊 Análisis del streaming:")
    print(f"   • Total eventos: {len(result['events'])}")
    print(f"   • Task ID: {result['task_id']}")
    print(f"\n📝 Secuencia de eventos:\n")
    
    for i, event in enumerate(result['events'], 1):
        state = event.get('state', 'unknown')
        message = event.get('message', '')[:60]
        print(f"   {i}. [{state}] {message}...")
    
    print("\n✅ Demo 4 completada")


async def main():
    """Ejecuta todas las demos."""
    print("\n" + "="*70)
    print("🎓 CLIENTE DE PRUEBA - STREAMING AGENT (PASO 7)".center(70))
    print("="*70)
    
    try:
        await demo_1_basic_streaming()
        await asyncio.sleep(1)
        
        await demo_2_multi_turn()
        await asyncio.sleep(1)
        
        await demo_3_context_history()
        await asyncio.sleep(1)
        
        await demo_4_streaming_chunks()
        
        print("\n" + "="*70)
        print("✅ TODAS LAS DEMOS COMPLETADAS".center(70))
        print("="*70 + "\n")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("\n💡 Asegúrate de que el servidor esté corriendo:")
        print("   cd /home/fadoua/repos/github/a2a-samples/agents/streaming_agent")
        print("   python __main__.py\n")


if __name__ == "__main__":
    asyncio.run(main())
