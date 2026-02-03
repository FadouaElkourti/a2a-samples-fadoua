#!/usr/bin/env python3
"""Demo de los agentes A2A - Hello World y Echo Agent."""
import asyncio
import httpx
import uuid


async def test_agent(name, port, message):
    """Prueba un agente y muestra la respuesta."""
    print(f"\n{'='*70}")
    print(f"🤖 {name} (Puerto {port})")
    print('='*70)
    print(f"📤 Enviando: \"{message}\"")
    print('-'*70)
    
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            response = await client.post(
                f'http://localhost:{port}/',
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
                    'id': 1
                }
            )
            result = response.json()
            if 'result' in result and 'parts' in result['result']:
                text = result['result']['parts'][0]['text']
                print(f"📥 Respuesta:\n\n{text}\n")
            else:
                print(f"❌ Error: {result.get('error', 'Unknown')}")
    except Exception as e:
        print(f"❌ Error de conexión: {e}")


async def main():
    print("\n" + "🎯 DEMO DE AGENTES A2A ".center(70, "="))
    
    # Test Hello World Agent
    await test_agent(
        "Hello World Agent",
        9999,
        "Hello!"
    )
    
    # Test Echo Agent con diferentes mensajes
    await test_agent(
        "Echo Analysis Agent",
        9998,
        "This is a test message for the Echo Agent"
    )
    
    await test_agent(
        "Echo Analysis Agent",
        9998,
        "¡Hola desde el tutorial de A2A!"
    )
    
    print("="*70)
    print("✅ Demo completado".center(70))
    print("="*70 + "\n")


if __name__ == "__main__":
    asyncio.run(main())
