#!/usr/bin/env python3
"""Script simple para probar el agente Hello World."""
import sys
sys.path.insert(0, '/home/fadoua/repos/github/a2a-samples/samples/python')

import asyncio
import httpx
from common.a2a_client import A2AClient


async def main():
    print("🔍 Conectando al agente Hello World...\n")
    
    # Crear cliente HTTP
    httpx_client = httpx.AsyncClient()
    
    # Obtener Agent Card
    response = await httpx_client.get("http://localhost:9999/.well-known/agent-card.json")
    agent_card = response.json()
    
    print("📋 Agent Card:")
    print(f"  • Nombre: {agent_card['name']}")
    print(f"  • Descripción: {agent_card['description']}")
    print(f"  • Versión: {agent_card['version']}")
    print(f"  • Skills: {len(agent_card['skills'])}")
    for skill in agent_card['skills']:
        print(f"    - {skill['name']}: {skill['description']}")
        print(f"      Ejemplos: {', '.join(skill['examples'])}")
    
    print("\n🤖 Enviando mensaje al agente...")
    
    # Crear cliente A2A
    from common.models import AgentCard
    card = AgentCard.model_validate(agent_card)
    client = A2AClient(httpx_client, agent_card=card)
    
    # Enviar mensaje
    result = await client.submit_task("Hello!")
    
    print("\n📨 Respuesta del agente:")
    async for event in result:
        if hasattr(event, 'message') and event.message:
            for part in event.message.parts:
                if hasattr(part, 'text'):
                    print(f"  {part.text}")
    
    await httpx_client.aclose()


if __name__ == "__main__":
    asyncio.run(main())
