#!/usr/bin/env python3
"""Script de prueba para el Simple Demo Agent."""
import asyncio
import httpx
import uuid


async def test_simple_agent():
    """Prueba el Simple Demo Agent con varios mensajes."""
    print("\n" + "="*70)
    print("🧪 PROBANDO SIMPLE DEMO AGENT".center(70))
    print("="*70 + "\n")
    
    messages = [
        "Hola",
        "¿Qué tiempo hace?",
        "¿Puedes ayudarme con algo?",
    ]
    
    async with httpx.AsyncClient(timeout=10.0) as client:
        for i, message in enumerate(messages, 1):
            print(f"{i}. Mensaje: \"{message}\"")
            print("-" * 70)
            
            try:
                response = await client.post(
                    'http://localhost:9997/',
                    json={
                        'jsonrpc': '2.0',
                        'method': 'message/send',
                        'params': {
                            'message': {
                                'messageId': str(uuid.uuid4()),
                                'role': 'user',
                                'parts': [{'text': message}]
                            }
                        },
                        'id': i
                    }
                )
                
                result = response.json()
                
                if 'result' in result and 'parts' in result['result']:
                    text = result['result']['parts'][0]['text']
                    print(f"   Respuesta: {text}\n")
                else:
                    print(f"   ❌ Error: {result.get('error', 'Unknown')}\n")
                    
            except httpx.ConnectError:
                print("   ❌ No se pudo conectar al servidor.")
                print("   💡 Asegúrate de que el servidor esté corriendo:")
                print("      python simple_server.py\n")
                return
            except Exception as e:
                print(f"   ❌ Error: {e}\n")
    
    print("="*70)
    print("✅ Prueba completada".center(70))
    print("="*70 + "\n")


if __name__ == "__main__":
    asyncio.run(test_simple_agent())
