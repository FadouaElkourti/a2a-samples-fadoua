#!/usr/bin/env python3
"""Script simple para probar el agente Hello World usando solo httpx."""
import asyncio
import httpx
import json


async def main():
    print("🔍 Conectando al agente Hello World...\n")
    
    async with httpx.AsyncClient() as client:
        # Obtener Agent Card
        response = await client.get("http://localhost:9999/.well-known/agent-card.json")
        agent_card = response.json()
        
        print("📋 Agent Card:")
        print(f"  • Nombre: {agent_card['name']}")
        print(f"  • Descripción: {agent_card['description']}")
        print(f"  • Versión: {agent_card['version']}")
        print(f"  • URL: {agent_card['url']}")
        print(f"  • Protocolo: {agent_card['protocolVersion']}")
        print(f"  • Capabilities:")
        print(f"    - Streaming: {agent_card['capabilities']['streaming']}")
        print(f"\n  • Skills ({len(agent_card['skills'])}):")
        for skill in agent_card['skills']:
            print(f"    - ID: {skill['id']}")
            print(f"      Nombre: {skill['name']}")
            print(f"      Descripción: {skill['description']}")
            print(f"      Tags: {', '.join(skill['tags'])}")
            print(f"      Ejemplos: {', '.join(skill['examples'])}")
        
        print("\n" + "="*60)
        print("🤖 Enviando tarea al agente: 'Hello!'")
        print("="*60 + "\n")
        
        # Crear solicitud JSON-RPC
        import uuid
        request_data = {
            "jsonrpc": "2.0",
            "method": "message/send",
            "params": {
                "message": {
                    "messageId": str(uuid.uuid4()),
                    "role": "user",
                    "parts": [{"text": "Hello!"}]
                }
            },
            "id": 1
        }
        
        # Enviar solicitud
        response = await client.post(
            "http://localhost:9999/",
            json=request_data,
            headers={"Content-Type": "application/json"}
        )
        
        result = response.json()
        print("📨 Respuesta del servidor:")
        print(json.dumps(result, indent=2))


if __name__ == "__main__":
    asyncio.run(main())
