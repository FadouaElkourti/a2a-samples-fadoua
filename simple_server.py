#!/usr/bin/env python3
"""
Ejemplo completo de configuración de servidor A2A.
Demuestra todos los componentes necesarios para iniciar un servidor.
"""
import uvicorn
from a2a.server.apps import A2AStarletteApplication
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.tasks import InMemoryTaskStore
from a2a.server.agent_execution import AgentExecutor, RequestContext
from a2a.server.events import EventQueue
from a2a.types import AgentCapabilities, AgentCard, AgentSkill
from a2a.utils import new_agent_text_message, get_message_text


# ═══════════════════════════════════════════════════════════════
# PASO 1: Definir la lógica del agente
# ═══════════════════════════════════════════════════════════════

class SimpleAgent:
    """Lógica de negocio del agente."""
    
    async def process(self, message: str) -> str:
        """Procesa el mensaje y retorna una respuesta."""
        if "hola" in message.lower():
            return "¡Hola! 👋 Soy un agente A2A de ejemplo."
        elif "tiempo" in message.lower():
            return "No tengo acceso a información del tiempo, pero ¡es un gran día para aprender A2A! ☀️"
        else:
            return f"Recibí tu mensaje: '{message}'. Estoy aquí para ayudarte! 🤖"


# ═══════════════════════════════════════════════════════════════
# PASO 2: Implementar el AgentExecutor
# ═══════════════════════════════════════════════════════════════

class SimpleAgentExecutor(AgentExecutor):
    """
    Executor que conecta el protocolo A2A con la lógica del agente.
    """
    
    def __init__(self):
        self.agent = SimpleAgent()
    
    async def execute(
        self,
        context: RequestContext,
        event_queue: EventQueue,
    ) -> None:
        """Procesa la solicitud y envía la respuesta."""
        # Extraer mensaje del usuario
        user_message = get_message_text(context.message) if context.message else ""
        
        # Procesar con el agente
        response = await self.agent.process(user_message)
        
        # Enviar respuesta al cliente
        await event_queue.enqueue_event(new_agent_text_message(response))
    
    async def cancel(
        self,
        context: RequestContext,
        event_queue: EventQueue,
    ) -> None:
        """Maneja la cancelación de tareas."""
        await event_queue.enqueue_event(
            new_agent_text_message("⚠️ Tarea cancelada")
        )


# ═══════════════════════════════════════════════════════════════
# PASO 3: Configurar el servidor
# ═══════════════════════════════════════════════════════════════

def create_server(port: int = 9997):
    """
    Crea y configura el servidor A2A.
    
    Componentes necesarios:
    1. AgentSkill - Define las capacidades
    2. AgentCard - Tarjeta de presentación
    3. AgentExecutor - Lógica de procesamiento
    4. RequestHandler - Maneja las solicitudes RPC
    5. TaskStore - Gestiona el estado de las tareas
    6. A2AStarletteApplication - Aplicación web
    """
    
    # 1. Definir las habilidades del agente
    skill = AgentSkill(
        id='simple_chat',
        name='Simple Chat Agent',
        description='Un agente conversacional simple para demostración',
        tags=['chat', 'demo', 'tutorial'],
        examples=['Hola', '¿Cómo estás?', '¿Qué tiempo hace?'],
    )
    
    # 2. Crear la tarjeta del agente
    agent_card = AgentCard(
        name='Simple Demo Agent',
        description='Agente de demostración para el tutorial A2A - Paso 5',
        url=f'http://localhost:{port}/',
        version='1.0.0',
        default_input_modes=['text'],
        default_output_modes=['text'],
        capabilities=AgentCapabilities(streaming=True),
        skills=[skill],
    )
    
    # 3. Crear el request handler
    # El DefaultRequestHandler conecta las solicitudes HTTP con tu executor
    request_handler = DefaultRequestHandler(
        agent_executor=SimpleAgentExecutor(),
        task_store=InMemoryTaskStore(),  # Almacén en memoria para gestionar tareas
    )
    
    # 4. Crear la aplicación Starlette
    # A2AStarletteApplication maneja:
    # - Endpoint /.well-known/agent-card.json
    # - Procesamiento de solicitudes JSON-RPC
    # - Streaming de respuestas
    server = A2AStarletteApplication(
        agent_card=agent_card,
        http_handler=request_handler,
    )
    
    return server, port


# ═══════════════════════════════════════════════════════════════
# PASO 4: Iniciar el servidor
# ═══════════════════════════════════════════════════════════════

if __name__ == '__main__':
    print("\n" + "="*70)
    print("🚀 INICIANDO SERVIDOR A2A - TUTORIAL PASO 5".center(70))
    print("="*70 + "\n")
    
    # Crear servidor
    server, port = create_server(port=9997)
    
    print(f"📋 Agent Card disponible en:")
    print(f"   http://localhost:{port}/.well-known/agent-card.json\n")
    
    print(f"📡 Servidor escuchando en:")
    print(f"   http://localhost:{port}/\n")
    
    print("💡 Para probar el servidor:")
    print(f"   python test_simple_agent.py\n")
    
    print("⌨️  Presiona CTRL+C para detener el servidor")
    print("="*70 + "\n")
    
    # Iniciar servidor con uvicorn
    uvicorn.run(
        server.build(),
        host='0.0.0.0',  # Escuchar en todas las interfaces
        port=port,       # Puerto configurado
        log_level='info' # Nivel de logging
    )
