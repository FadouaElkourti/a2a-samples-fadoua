"""
Cliente Simplificado para Blog System usando A2A SDK.

Este cliente usa directamente el A2AClient para comunicarse con los agentes.
"""
import asyncio
from uuid import uuid4

import httpx
from a2a.client import A2ACardResolver, A2AClient
from a2a.types import (
    Message,
    MessageSendConfiguration,
    MessageSendParams,
    SendMessageRequest,
    TextPart,
    Task,
)


async def send_message_to_agent(agent_url: str, message_text: str) -> str:
    """Envía un mensaje a un agente A2A y retorna la respuesta."""
    async with httpx.AsyncClient(timeout=30) as httpx_client:
        # Obtener Agent Card
        card_resolver = A2ACardResolver(httpx_client, agent_url)
        card = await card_resolver.get_agent_card()
        
        # Crear cliente
        client = A2AClient(httpx_client, agent_card=card)
        
        # Crear mensaje
        message = Message(
            role='user',
            parts=[TextPart(text=message_text)],
            message_id=str(uuid4()),
        )
        
        # Enviar mensaje
        payload = MessageSendParams(
            id=str(uuid4()),
            message=message,
            configuration=MessageSendConfiguration(
                accepted_output_modes=['text'],
            ),
        )
        
        response = await client.send_message(
            SendMessageRequest(
                id=str(uuid4()),
                params=payload,
            )
        )
        
        # Verificar si hay error
        from a2a.types import JSONRPCErrorResponse
        if isinstance(response.root, JSONRPCErrorResponse):
            return f"❌ Error del agente: {response.root.error}"
        
        # Extraer respuesta
        event = response.root.result
        
        if isinstance(event, Task):
            if event.status and event.status.message:
                parts = event.status.message.parts
                if parts and len(parts) > 0:
                    return parts[0].root.text
        
        return str(event)


async def demo_simple():
    """Demo simple del sistema."""
    print("\n" + "=" * 80)
    print("DEMO SIMPLE: Blog System con A2A")
    print("=" * 80)
    
    # 1. Crear post
    print("\n--- PASO 1: Crear Post ---")
    try:
        response = await send_message_to_agent(
            "http://localhost:8001",
            "crear post: Mi Primer Post con A2A | Este es un post de prueba del sistema integrado | tutorial,a2a,python"
        )
        print(response)
    except Exception as e:
        print(f"❌ Error: {e}")
    
    await asyncio.sleep(1)
    
    # 2. Listar posts
    print("\n--- PASO 2: Listar Posts ---")
    try:
        response = await send_message_to_agent(
            "http://localhost:8001",
            "listar posts"
        )
        print(response)
    except Exception as e:
        print(f"❌ Error: {e}")
    
    await asyncio.sleep(1)
    
    # 3. Analytics
    print("\n--- PASO 3: Analytics ---")
    try:
        response = await send_message_to_agent(
            "http://localhost:8001",
            "analytics"
        )
        print(response)
    except Exception as e:
        print(f"❌ Error: {e}")
    
    await asyncio.sleep(1)
    
    # 4. Guardar en OneDrive (WorkIO Agent)
    print("\n--- PASO 4: Guardar en OneDrive ---")
    try:
        response = await send_message_to_agent(
            "http://localhost:8002",
            "save to onedrive: test_post.md | # Mi Post\\n\\nContenido de prueba"
        )
        print(response)
    except Exception as e:
        print(f"❌ Error: {e}")
    
    await asyncio.sleep(1)
    
    # 5. Listar archivos OneDrive
    print("\n--- PASO 5: Listar Archivos OneDrive ---")
    try:
        response = await send_message_to_agent(
            "http://localhost:8002",
            "list onedrive files"
        )
        print(response)
    except Exception as e:
        print(f"❌ Error: {e}")
    
    await asyncio.sleep(1)
    
    # 6. Notificar en Teams
    print("\n--- PASO 6: Notificar en Teams ---")
    try:
        response = await send_message_to_agent(
            "http://localhost:8002",
            "notify teams: blog-team | ¡Nuevo post creado! | 🎉 Anuncio"
        )
        print(response)
    except Exception as e:
        print(f"❌ Error: {e}")
    
    print("\n" + "=" * 80)
    print("✅ DEMO COMPLETADO")
    print("=" * 80)


if __name__ == '__main__':
    asyncio.run(demo_simple())
