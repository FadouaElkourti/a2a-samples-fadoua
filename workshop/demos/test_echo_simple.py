#!/usr/bin/env python3
"""Script simple para probar el Echo Agent - mostrando el texto correctamente."""
import asyncio
import httpx
import json
import uuid


async def test_echo_agent():
    print("🧪 Probando Echo Agent\n")
    print("="*70)
    
    async with httpx.AsyncClient() as client:
        test_messages = [
            "Hello World from A2A!",
            "This is a longer message to test the word counting feature",
            "¡Hola! ¿Cómo estás?"
        ]
        
        for i, message in enumerate(test_messages, 1):
            print(f"\n{i}. Mensaje: \"{message}\"")
            print("-" * 70)
            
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
            
            if "result" in result and "message" in result["result"]:
                msg = result["result"]["message"]
                if "parts" in msg and len(msg["parts"]) > 0:
                    text = msg["parts"][0].get("text", "")
                    print(f"\n{text}\n")
            elif "error" in result:
                print(f"❌ Error: {result['error']}")
    
    print("="*70)
    print("\n✅ Prueba completada")


if __name__ == "__main__":
    asyncio.run(test_echo_agent())
