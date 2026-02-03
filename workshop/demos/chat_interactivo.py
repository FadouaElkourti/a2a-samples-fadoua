#!/usr/bin/env python3
"""
Cliente interactivo para chatear con agentes A2A.
Permite seleccionar un agente y chatear de forma interactiva.
"""
import asyncio
import httpx
from uuid import uuid4
import sys


class InteractiveA2AClient:
    """Cliente interactivo para chatear con agentes A2A."""
    
    def __init__(self, base_url: str, agent_name: str):
        self.base_url = base_url
        self.agent_name = agent_name
        self.conversation_history = []
    
    async def send_message(self, message: str) -> str:
        """Envía un mensaje y retorna la respuesta."""
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                request_data = {
                    'jsonrpc': '2.0',
                    'method': 'message/send',
                    'params': {
                        'message': {
                            'messageId': uuid4().hex,
                            'role': 'user',
                            'parts': [{'text': message}]
                        }
                    },
                    'id': uuid4().hex
                }
                
                response = await client.post(
                    self.base_url,
                    json=request_data,
                    headers={'Content-Type': 'application/json'}
                )
                
                result = response.json()
                
                if 'result' in result and 'parts' in result['result']:
                    return result['result']['parts'][0].get('text', 'Sin respuesta')
                else:
                    return f"Error: {result.get('error', 'Unknown')}"
        except Exception as e:
            return f"Error de conexión: {e}"
    
    async def chat_loop(self):
        """Loop principal de chat interactivo."""
        print("\n" + "="*70)
        print(f"💬 CHAT INTERACTIVO CON {self.agent_name}".center(70))
        print("="*70)
        print("\nComandos especiales:")
        print("  • 'salir' o 'quit' - Terminar el chat")
        print("  • 'historial' - Ver historial de conversación")
        print("  • 'limpiar' - Limpiar pantalla")
        print("="*70 + "\n")
        
        while True:
            try:
                # Leer input del usuario
                user_input = input("Tú: ").strip()
                
                if not user_input:
                    continue
                
                # Comandos especiales
                if user_input.lower() in ['salir', 'quit', 'exit']:
                    print("\n👋 ¡Hasta luego!\n")
                    break
                
                if user_input.lower() == 'historial':
                    self.show_history()
                    continue
                
                if user_input.lower() == 'limpiar':
                    print("\033[2J\033[H")  # Limpiar pantalla
                    continue
                
                # Enviar mensaje al agente
                response = await self.send_message(user_input)
                
                # Guardar en historial
                self.conversation_history.append({
                    'role': 'user',
                    'message': user_input
                })
                self.conversation_history.append({
                    'role': 'agent',
                    'message': response
                })
                
                # Mostrar respuesta
                print(f"\n{self.agent_name}: {response}\n")
                
            except KeyboardInterrupt:
                print("\n\n👋 Chat interrumpido. ¡Hasta luego!\n")
                break
            except EOFError:
                print("\n\n👋 ¡Hasta luego!\n")
                break
    
    def show_history(self):
        """Muestra el historial de conversación."""
        print("\n" + "="*70)
        print("📜 HISTORIAL DE CONVERSACIÓN".center(70))
        print("="*70 + "\n")
        
        if not self.conversation_history:
            print("   (No hay mensajes en el historial)\n")
            return
        
        for i, entry in enumerate(self.conversation_history, 1):
            role = "Tú" if entry['role'] == 'user' else self.agent_name
            print(f"{i}. {role}: {entry['message'][:100]}...")
        
        print()


async def select_agent():
    """Permite al usuario seleccionar un agente."""
    agents = [
        {
            'name': 'Echo Analysis Agent',
            'url': 'http://localhost:9998',
            'description': 'Analiza y hace eco de tus mensajes'
        },
        {
            'name': 'Simple Demo Agent',
            'url': 'http://localhost:9997',
            'description': 'Agente conversacional simple'
        }
    ]
    
    print("\n" + "="*70)
    print("🤖 SELECCIONA UN AGENTE PARA CHATEAR".center(70))
    print("="*70 + "\n")
    
    # Verificar disponibilidad
    available = []
    for i, agent in enumerate(agents, 1):
        try:
            async with httpx.AsyncClient(timeout=2.0) as client:
                response = await client.get(f"{agent['url']}/.well-known/agent-card.json")
                if response.status_code == 200:
                    print(f"{i}. ✅ {agent['name']}")
                    print(f"   {agent['description']}")
                    print(f"   URL: {agent['url']}\n")
                    available.append(agent)
                else:
                    print(f"{i}. ❌ {agent['name']} (No disponible)\n")
        except:
            print(f"{i}. ❌ {agent['name']} (No disponible)\n")
    
    if not available:
        print("❌ No hay agentes disponibles. Inicia los servidores primero.\n")
        return None
    
    while True:
        try:
            choice = input(f"Selecciona un agente (1-{len(available)}) o 'q' para salir: ").strip()
            
            if choice.lower() == 'q':
                return None
            
            idx = int(choice) - 1
            if 0 <= idx < len(available):
                return available[idx]
            else:
                print(f"❌ Por favor selecciona un número entre 1 y {len(available)}\n")
        except ValueError:
            print("❌ Por favor ingresa un número válido\n")
        except KeyboardInterrupt:
            print("\n")
            return None


async def main():
    """Función principal."""
    print("\n" + "="*70)
    print("🎓 CLIENTE INTERACTIVO A2A - PASO 6".center(70))
    print("="*70)
    
    # Seleccionar agente
    agent = await select_agent()
    
    if not agent:
        print("👋 ¡Hasta luego!\n")
        return
    
    # Crear cliente e iniciar chat
    client = InteractiveA2AClient(agent['url'], agent['name'])
    await client.chat_loop()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n\n👋 ¡Hasta luego!\n")
        sys.exit(0)
