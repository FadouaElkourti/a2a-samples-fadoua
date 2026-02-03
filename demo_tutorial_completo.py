#!/usr/bin/env python3
"""
Demostración completa de todos los agentes A2A del tutorial.
Muestra la progresión del aprendizaje desde Hello World hasta servidores completos.
"""
import asyncio
import httpx
import uuid
from typing import Optional


class AgentTester:
    """Clase para probar agentes A2A."""
    
    def __init__(self, name: str, port: int, description: str):
        self.name = name
        self.port = port
        self.description = description
        self.url = f"http://localhost:{port}"
    
    async def get_agent_card(self) -> Optional[dict]:
        """Obtiene el Agent Card del agente."""
        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                response = await client.get(f"{self.url}/.well-known/agent-card.json")
                return response.json()
        except Exception:
            return None
    
    async def send_message(self, message: str) -> str:
        """Envía un mensaje al agente y retorna la respuesta."""
        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                response = await client.post(
                    f"{self.url}/",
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
                    return result['result']['parts'][0]['text']
                else:
                    return f"Error: {result.get('error', 'Unknown')}"
        except httpx.ConnectError:
            return "❌ No disponible (servidor no conectado)"
        except Exception as e:
            return f"❌ Error: {e}"


async def main():
    """Demostración principal."""
    
    print("\n" + "="*80)
    print("🎓 DEMO COMPLETA - TUTORIAL A2A PYTHON".center(80))
    print("="*80 + "\n")
    
    # Definir los agentes
    agents = [
        AgentTester(
            "Hello World Agent",
            9999,
            "Paso 3-4: Agent básico que siempre responde 'Hello World'"
        ),
        AgentTester(
            "Echo Analysis Agent",
            9998,
            "Paso 4: Agente que analiza texto (palabras, caracteres, etc.)"
        ),
        AgentTester(
            "Simple Demo Agent",
            9997,
            "Paso 5: Agente conversacional simple con lógica condicional"
        ),
    ]
    
    # Mostrar información de cada agente
    print("📋 AGENTES DISPONIBLES:\n")
    for i, agent in enumerate(agents, 1):
        print(f"{i}. {agent.name}")
        print(f"   Puerto: {agent.port}")
        print(f"   Descripción: {agent.description}")
        
        # Obtener Agent Card
        card = await agent.get_agent_card()
        if card:
            print(f"   ✅ Estado: Activo")
            print(f"   Skills: {len(card.get('skills', []))}")
            if card.get('skills'):
                skill = card['skills'][0]
                print(f"      - {skill['name']}: {skill['description']}")
        else:
            print(f"   ❌ Estado: Inactivo")
        print()
    
    print("="*80)
    print("🧪 PRUEBAS DE FUNCIONALIDAD\n")
    
    # Mensaje de prueba común
    test_message = "¡Hola desde el tutorial de A2A!"
    
    print(f"📤 Mensaje de prueba: \"{test_message}\"\n")
    print("-"*80 + "\n")
    
    # Probar cada agente
    for agent in agents:
        print(f"🤖 {agent.name}:")
        response = await agent.send_message(test_message)
        print(f"   📥 Respuesta:")
        
        # Formatear respuesta multi-línea
        for line in response.split('\n'):
            print(f"      {line}")
        print()
    
    print("="*80)
    print("📊 COMPARACIÓN DE AGENTES\n")
    
    # Tabla comparativa
    print(f"{'Característica':<25} {'Hello World':<15} {'Echo Agent':<15} {'Simple Demo':<15}")
    print("-"*80)
    print(f"{'Paso del Tutorial':<25} {'3-4':<15} {'4':<15} {'5':<15}")
    print(f"{'Complejidad':<25} {'Básica':<15} {'Media':<15} {'Media':<15}")
    print(f"{'Lógica Condicional':<25} {'No':<15} {'Sí':<15} {'Sí':<15}")
    print(f"{'Análisis de Texto':<25} {'No':<15} {'Sí':<15} {'No':<15}")
    print(f"{'Respuestas Dinámicas':<25} {'No':<15} {'Sí':<15} {'Sí':<15}")
    print(f"{'Documentación':<25} {'README.md':<15} {'README.md':<15} {'Código':<15}")
    
    print("\n" + "="*80)
    print("✅ DEMO COMPLETADA".center(80))
    print("="*80 + "\n")
    
    print("💡 COMANDOS ÚTILES:")
    print("   • Ver Agent Card:  curl http://localhost:PUERTO/.well-known/agent-card.json")
    print("   • Detener servidores: pkill -f 'python.*agent'")
    print("   • Ver progreso:    cat TUTORIAL_PROGRESS.md")
    print()


if __name__ == "__main__":
    asyncio.run(main())
