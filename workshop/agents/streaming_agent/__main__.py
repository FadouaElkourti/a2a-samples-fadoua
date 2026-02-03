#!/usr/bin/env python3
"""
Servidor para el Streaming Agent (Paso 7).
Demuestra streaming avanzado y conversaciones multi-turno.
"""
import uvicorn
import httpx
from a2a.server.apps import A2AStarletteApplication
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.tasks import (
    InMemoryTaskStore,
    BasePushNotificationSender,
    InMemoryPushNotificationConfigStore,
)
from a2a.types import (
    AgentCard,
    AgentCapabilities,
    AgentSkill,
)

from agent_executor import StreamingAgentExecutor


# Definir Agent Card
agent_card = AgentCard(
    name="Streaming Multi-Turn Agent",
    description=(
        "Agente educativo que demuestra streaming avanzado y "
        "conversaciones multi-turno con gestión de estado. "
        "Puede manejar preguntas incompletas requiriendo input adicional."
    ),
    url="http://localhost:9996",
    version="0.1.0",
    default_input_modes=["text"],
    default_output_modes=["text"],
    capabilities=AgentCapabilities(
        streaming=True,  # Soporta streaming
        state_transition_history=True,  # Mantiene historial de estados
    ),
    skills=[
        AgentSkill(
            id="streaming_demo",
            name="Streaming Demo",
            description=(
                "Demuestra streaming de respuestas con chunks progresivos, "
                "similar a como funcionan los LLMs modernos."
            ),
            tags=["streaming", "demo", "educational"]
        ),
        AgentSkill(
            id="multi_turn_conversation",
            name="Multi-Turn Conversation",
            description=(
                "Mantiene contexto entre mensajes y puede solicitar "
                "información adicional cuando las preguntas son incompletas."
            ),
            tags=["multi-turn", "conversation", "context"]
        ),
        AgentSkill(
            id="state_management",
            name="State Management",
            description=(
                "Gestiona estado de conversación y mantiene historial "
                "de interacciones por contexto."
            ),
            tags=["state", "history", "context"]
        ),
    ]
)


def main():
    """Inicia el servidor del Streaming Agent."""
    print("\n" + "="*70)
    print("🚀 INICIANDO STREAMING MULTI-TURN AGENT - PASO 7".center(70))
    print("="*70)
    print(f"\n📍 URL: {agent_card.url}")
    print(f"📋 Nombre: {agent_card.name}")
    print(f"✨ Versión: {agent_card.version}")
    print(f"\n🎯 Capacidades:")
    print(f"   • Streaming: {agent_card.capabilities.streaming}")
    print(f"   • State History: {agent_card.capabilities.state_transition_history}")
    print(f"\n🛠️ Skills disponibles:")
    for skill in agent_card.skills:
        print(f"   • {skill.name}: {skill.description}")
    print("\n" + "="*70)
    print("✅ Servidor listo para recibir peticiones")
    print("🔗 Agent Card: http://localhost:9996/.well-known/agent-card.json")
    print("⏹️  Presiona Ctrl+C para detener")
    print("="*70 + "\n")
    
    # Configurar componentes del servidor
    httpx_client = httpx.AsyncClient()
    
    push_config_store = InMemoryPushNotificationConfigStore()
    push_sender = BasePushNotificationSender(
        httpx_client=httpx_client,
        config_store=push_config_store
    )
    
    request_handler = DefaultRequestHandler(
        agent_executor=StreamingAgentExecutor(),
        task_store=InMemoryTaskStore(),  # Almacena estado de tasks
        push_config_store=push_config_store,
        push_sender=push_sender,
    )
    
    # Crear aplicación A2A
    server = A2AStarletteApplication(
        agent_card=agent_card,
        http_handler=request_handler,
    )
    
    # Iniciar servidor
    uvicorn.run(
        server.build(),
        host='0.0.0.0',
        port=9996,
        log_level='info'
    )


if __name__ == "__main__":
    main()
