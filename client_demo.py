#!/usr/bin/env python3
"""
Cliente A2A completo - Tutorial Paso 6: Interact with Server
Demuestra diferentes formas de interactuar con agentes A2A.
"""
import asyncio
import httpx
from uuid import uuid4
from typing import Optional


class A2AClientDemo:
    """Cliente de demostración para interactuar con agentes A2A."""
    
    def __init__(self, base_url: str, agent_name: str):
        self.base_url = base_url
        self.agent_name = agent_name
    
    async def get_agent_card(self) -> Optional[dict]:
        """Obtiene el Agent Card del servidor."""
        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                response = await client.get(f"{self.base_url}/.well-known/agent-card.json")
                return response.json()
        except Exception as e:
            print(f"❌ Error obteniendo Agent Card: {e}")
            return None
    
    async def send_message_non_streaming(self, message_text: str) -> dict:
        """
        Envía un mensaje usando message/send (sin streaming).
        Retorna la respuesta completa de una vez.
        """
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                # Construir la solicitud JSON-RPC
                request_data = {
                    'jsonrpc': '2.0',
                    'method': 'message/send',
                    'params': {
                        'message': {
                            'messageId': uuid4().hex,
                            'role': 'user',
                            'parts': [{'text': message_text}]
                        }
                    },
                    'id': uuid4().hex
                }
                
                response = await client.post(
                    self.base_url,
                    json=request_data,
                    headers={'Content-Type': 'application/json'}
                )
                
                return response.json()
        except Exception as e:
            return {'error': str(e)}
    
    async def send_message_streaming(self, message_text: str):
        """
        Envía un mensaje usando message/stream (con streaming).
        Recibe la respuesta en chunks.
        """
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                # Construir la solicitud JSON-RPC para streaming
                request_data = {
                    'jsonrpc': '2.0',
                    'method': 'message/stream',
                    'params': {
                        'message': {
                            'messageId': uuid4().hex,
                            'role': 'user',
                            'parts': [{'text': message_text}]
                        }
                    },
                    'id': uuid4().hex
                }
                
                # Usar streaming con Server-Sent Events (SSE)
                async with client.stream(
                    'POST',
                    self.base_url,
                    json=request_data,
                    headers={
                        'Content-Type': 'application/json',
                        'Accept': 'text/event-stream'
                    }
                ) as response:
                    async for line in response.aiter_lines():
                        if line.strip():
                            yield line
        except Exception as e:
            yield f"error: {str(e)}"


async def demo_agent_card(client: A2AClientDemo):
    """Demo 1: Obtener y mostrar el Agent Card."""
    print("\n" + "="*70)
    print(f"📋 DEMO 1: OBTENER AGENT CARD - {client.agent_name}")
    print("="*70 + "\n")
    
    card = await client.get_agent_card()
    if card:
        print(f"✅ Nombre: {card.get('name')}")
        print(f"✅ Descripción: {card.get('description')}")
        print(f"✅ Versión: {card.get('version')}")
        print(f"✅ URL: {card.get('url')}")
        print(f"✅ Protocolo: {card.get('protocolVersion')}")
        
        if card.get('capabilities'):
            print(f"\n📌 Capacidades:")
            caps = card['capabilities']
            print(f"   • Streaming: {caps.get('streaming', False)}")
        
        if card.get('skills'):
            print(f"\n🎯 Skills ({len(card['skills'])}):")
            for skill in card['skills']:
                print(f"   • {skill['name']}")
                print(f"     ID: {skill['id']}")
                print(f"     Descripción: {skill['description']}")
    else:
        print("❌ No se pudo obtener el Agent Card")


async def demo_non_streaming(client: A2AClientDemo, message: str):
    """Demo 2: Enviar mensaje sin streaming."""
    print("\n" + "="*70)
    print(f"📤 DEMO 2: MENSAJE SIN STREAMING - {client.agent_name}")
    print("="*70 + "\n")
    
    print(f"Enviando: \"{message}\"")
    print("-" * 70)
    
    response = await client.send_message_non_streaming(message)
    
    if 'result' in response:
        result = response['result']
        if 'parts' in result:
            for part in result['parts']:
                text = part.get('text', '')
                print(f"\n📥 Respuesta:\n{text}")
        print(f"\n✅ ID de respuesta: {response.get('id')}")
    elif 'error' in response:
        print(f"❌ Error: {response['error']}")


async def demo_streaming(client: A2AClientDemo, message: str):
    """Demo 3: Enviar mensaje con streaming."""
    print("\n" + "="*70)
    print(f"📡 DEMO 3: MENSAJE CON STREAMING - {client.agent_name}")
    print("="*70 + "\n")
    
    print(f"Enviando: \"{message}\"")
    print("-" * 70)
    print("\n📥 Respuesta en streaming:")
    
    chunk_count = 0
    async for chunk in client.send_message_streaming(message):
        chunk_count += 1
        print(f"   Chunk {chunk_count}: {chunk[:100]}...")  # Primeros 100 chars
    
    print(f"\n✅ Total de chunks recibidos: {chunk_count}")


async def demo_multiple_messages(client: A2AClientDemo, messages: list):
    """Demo 4: Enviar múltiples mensajes."""
    print("\n" + "="*70)
    print(f"🔄 DEMO 4: MÚLTIPLES MENSAJES - {client.agent_name}")
    print("="*70 + "\n")
    
    for i, message in enumerate(messages, 1):
        print(f"\n{i}. Mensaje: \"{message}\"")
        response = await client.send_message_non_streaming(message)
        
        if 'result' in response and 'parts' in response['result']:
            text = response['result']['parts'][0].get('text', '')
            # Mostrar solo la primera línea
            first_line = text.split('\n')[0]
            print(f"   Respuesta: {first_line}...")


async def main():
    """Función principal con todas las demos."""
    
    print("\n" + "="*80)
    print("🎓 TUTORIAL A2A - PASO 6: INTERACT WITH SERVER".center(80))
    print("="*80)
    
    # Crear clientes para los agentes activos
    agents = [
        A2AClientDemo('http://localhost:9998', 'Echo Analysis Agent'),
        A2AClientDemo('http://localhost:9997', 'Simple Demo Agent'),
    ]
    
    # Verificar qué agentes están disponibles
    print("\n🔍 Verificando agentes disponibles...\n")
    available_agents = []
    
    for agent in agents:
        card = await agent.get_agent_card()
        if card:
            print(f"✅ {agent.agent_name} - Disponible")
            available_agents.append(agent)
        else:
            print(f"❌ {agent.agent_name} - No disponible")
    
    if not available_agents:
        print("\n❌ No hay agentes disponibles. Inicia los servidores primero.")
        return
    
    # Ejecutar demos con cada agente disponible
    for agent in available_agents:
        # Demo 1: Agent Card
        await demo_agent_card(agent)
        
        # Demo 2: Mensaje sin streaming
        await demo_non_streaming(
            agent,
            "Hola, ¿cómo estás?"
        )
        
        # Demo 3: Mensaje con streaming
        await demo_streaming(
            agent,
            "Este es un mensaje de prueba para streaming"
        )
        
        # Demo 4: Múltiples mensajes
        await demo_multiple_messages(
            agent,
            [
                "Primer mensaje",
                "Segundo mensaje",
                "Tercer mensaje"
            ]
        )
    
    print("\n" + "="*80)
    print("✅ TODAS LAS DEMOS COMPLETADAS".center(80))
    print("="*80 + "\n")
    
    print("📚 CONCEPTOS APRENDIDOS:")
    print("  • Obtener Agent Card de un servidor")
    print("  • Enviar mensajes sin streaming (message/send)")
    print("  • Enviar mensajes con streaming (message/stream)")
    print("  • Manejar múltiples interacciones con agentes")
    print()


if __name__ == "__main__":
    asyncio.run(main())
