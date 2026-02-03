#!/usr/bin/env python3
"""
Cliente de prueba simplificado para el Streaming Agent.
"""
import asyncio
import httpx
import json
from uuid import uuid4


async def test_agent_card():
    """Test 1: Obtener Agent Card."""
    print("\n" + "="*70)
    print("TEST 1: AGENT CARD".center(70))
    print("="*70)
    
    async with httpx.AsyncClient() as client:
        response = await client.get("http://localhost:9996/.well-known/agent-card.json")
        card = response.json()
        
        print(f"\n✅ Agent Card obtenido:")
        print(f"   Nombre: {card['name']}")
        print(f"   Versión: {card['version']}")
        print(f"   Streaming: {card['capabilities']['streaming']}")
        print(f"   Skills: {len(card['skills'])}")
        
        return card


async def test_simple_message():
    """Test 2: Mensaje simple sin streaming."""
    print("\n" + "="*70)
    print("TEST 2: MENSAJE SIMPLE".center(70))
    print("="*70)
    
    request = {
        'jsonrpc': '2.0',
        'method': 'message/send',
        'params': {
            'message': {
                'messageId': uuid4().hex,
                'role': 'user',
                'parts': [{'text': 'Hola'}]
            }
        },
        'id': uuid4().hex
    }
    
    async with httpx.AsyncClient(timeout=10.0) as client:
        response = await client.post(
            "http://localhost:9996",
            json=request
        )
        result = response.json()
        
        if 'result' in result:
            print(f"\n✅ Respuesta recibida:")
            print(f"   Task ID: {result['result'].get('id', 'N/A')}")
            print(f"   Estado: {result['result'].get('status', {}).get('state', 'N/A')}")
            
            # Extraer mensaje
            if 'status' in result['result'] and 'message' in result['result']['status']:
                msg = result['result']['status']['message']
                if 'parts' in msg and len(msg['parts']) > 0:
                    text = msg['parts'][0].get('text', '')
                    print(f"\n💬 Mensaje:")
                    print(f"   {text[:200]}...")
        else:
            print(f"\n❌ Error: {result.get('error')}")


async def test_streaming_message():
    """Test 3: Mensaje con streaming."""
    print("\n" + "="*70)
    print("TEST 3: STREAMING".center(70))
    print("="*70)
    
    request = {
        'jsonrpc': '2.0',
        'method': 'message/stream',
        'params': {
            'message': {
                'messageId': uuid4().hex,
                'role': 'user',
                'parts': [{'text': 'Explícame el streaming'}]
            }
        },
        'id': uuid4().hex
    }
    
    event_count = 0
    
    async with httpx.AsyncClient(timeout=30.0) as client:
        async with client.stream('POST', "http://localhost:9996", json=request) as response:
            print(f"\n📡 Recibiendo eventos streaming...")
            
            async for line in response.aiter_lines():
                if line.startswith('data: '):
                    event_count += 1
                    try:
                        data = json.loads(line[6:])
                        if 'result' in data:
                            result = data['result']
                            state = result.get('status', {}).get('state', 'unknown')
                            print(f"   Evento {event_count}: [{state}]")
                    except json.JSONDecodeError:
                        pass
    
    print(f"\n✅ Total eventos recibidos: {event_count}")


async def test_multi_turn():
    """Test 4: Conversación multi-turno."""
    print("\n" + "="*70)
    print("TEST 4: MULTI-TURNO".center(70))
    print("="*70)
    
    # Turno 1: Pregunta incompleta
    print("\n📤 Turno 1: '¿Cuánto es 100 dólares?'")
    
    request1 = {
        'jsonrpc': '2.0',
        'method': 'message/send',
        'params': {
            'message': {
                'messageId': uuid4().hex,
                'role': 'user',
                'parts': [{'text': '¿Cuánto es 100 dólares?'}]
            }
        },
        'id': uuid4().hex
    }
    
    async with httpx.AsyncClient(timeout=10.0) as client:
        response = await client.post("http://localhost:9996", json=request1)
        result = response.json()
        
        if 'result' in result:
            task_id = result['result'].get('id')
            context_id = result['result'].get('contextId')
            state = result['result'].get('status', {}).get('state')
            
            print(f"\n✅ Task creado:")
            print(f"   Task ID: {task_id}")
            print(f"   Context ID: {context_id}")
            print(f"   Estado: {state}")
            
            # Extraer mensaje
            if 'status' in result['result'] and 'message' in result['result']['status']:
                msg = result['result']['status']['message']
                if 'parts' in msg and len(msg['parts']) > 0:
                    text = msg['parts'][0].get('text', '')
                    print(f"\n💬 Respuesta:")
                    print(f"   {text}")
            
            # Si requiere input, enviar segundo turno
            if state == 'input_required':
                print("\n📤 Turno 2: 'en euros'")
                
                request2 = {
                    'jsonrpc': '2.0',
                    'method': 'message/send',
                    'params': {
                        'message': {
                            'messageId': uuid4().hex,
                            'role': 'user',
                            'parts': [{'text': 'en euros'}]
                        },
                        'taskId': task_id,
                        'contextId': context_id
                    },
                    'id': uuid4().hex
                }
                
                response2 = await client.post("http://localhost:9996", json=request2)
                result2 = response2.json()
                
                if 'result' in result2:
                    print(f"\n✅ Respuesta final:")
                    if 'status' in result2['result'] and 'message' in result2['result']['status']:
                        msg = result2['result']['status']['message']
                        if 'parts' in msg and len(msg['parts']) > 0:
                            text = msg['parts'][0].get('text', '')
                            print(f"   {text[:200]}...")


async def main():
    """Ejecutar todas las pruebas."""
    print("\n" + "="*70)
    print("🧪 TESTS DEL STREAMING AGENT - PASO 7".center(70))
    print("="*70)
    
    try:
        await test_agent_card()
        await asyncio.sleep(0.5)
        
        await test_simple_message()
        await asyncio.sleep(0.5)
        
        await test_streaming_message()
        await asyncio.sleep(0.5)
        
        await test_multi_turn()
        
        print("\n" + "="*70)
        print("✅ TODOS LOS TESTS COMPLETADOS".center(70))
        print("="*70 + "\n")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(main())
