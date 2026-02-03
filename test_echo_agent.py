#!/usr/bin/env python3
"""Script para probar el Echo Agent."""
import asyncio
import httpx
import json


async def test_echo_agent():
    print("🧪 Probando Echo Agent...\n")
    
    async with httpx.AsyncClient() as client:
        # 1. Obtener Agent Card
        print("1️⃣ Obteniendo Agent Card...")
        response = await client.get("http://localhost:9998/.well-known/agent-card.json")
        agent_card = response.json()
        
        print(f"   ✅ Nombre: {agent_card['name']}")
        print(f"   ✅ Skills: {agent_card['skills'][0]['name']}\n")
        
        # 2. Enviar mensaje de prueba
        test_messages = [
            "Hello World from A2A!",
            "This is a longer message to test the word counting feature",
            "¡Hola! ¿Cómo estás?"
        ]
        
        for i, message in enumerate(test_messages, 1):
            print(f"{i}️⃣ Enviando mensaje: \"{message}\"")
            
            import uuid
            request_data = {
                "jsonrpc": "2.0",
                "method": "message/send",
                "params": {
                    "message": {
                        "messageId": str(uuid.uuid4()),
                        "role": "user",
                        "parts": [{"text": message}]
                    }
                },
                "id": i
            }
            
            response = await client.post(
                "http://localhost:9998/",
                json=request_data,
                headers={"Content-Type": "application/json"},
                timeout=10.0
            )
            
            result = response.json()
            
            # Debug: ver la estructura completa de la respuesta
            # print(f"   Debug - Respuesta completa: {json.dumps(result, indent=2)}")
            
            if "result" in result:
                # La respuesta puede estar en diferentes formatos
                res_data = result["result"]
                
                # Caso 1: Respuesta directa con mensaje
                if "message" in res_data:
                    msg = res_data["message"]
                    if "parts" in msg and len(msg["parts"]) > 0:
                        part = msg["parts"][0]
                        # El texto puede estar en diferentes formatos
                        text = part.get("text") or part.get("data", "")
                        if text:
                            print(f"\n   📨 Respuesta del agente:")
                            for line in text.split('\n'):
                                print(f"   {line}")
                
                # Caso 2: Respuesta con taskId (modo async)
                elif "taskId" in res_data:
                    print(f"\n   ⏳ Tarea creada: {res_data['taskId']}")
                    print(f"   💡 El agente está procesando en modo asíncrono")
                
                # Caso 3: Respuesta sin estructura clara
                else:
                    print(f"\n   📦 Respuesta: {json.dumps(res_data, indent=2)}")
                    
            elif "error" in result:
                print(f"   ❌ Error: {result['error']}")
            else:
                print(f"   ⚠️  Respuesta inesperada: {json.dumps(result, indent=2)}")
            
            print("\n" + "="*70 + "\n")


if __name__ == "__main__":
    asyncio.run(test_echo_agent())
