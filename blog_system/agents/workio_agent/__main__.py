"""
WorkIO Agent Server - Servidor A2A para integración con M365.

Para ejecutar:
    python -m blog_system.agents.workio_agent
"""
import logging
import uvicorn
from a2a.server.apps import A2AStarletteApplication
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.tasks import InMemoryTaskStore
from a2a.types import AgentCard, AgentCapabilities, AgentSkill

from .agent_executor import WorkIOAgentExecutor


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# Definir skills
SKILLS = [
    AgentSkill(
        id='save_onedrive',
        name='Guardar en OneDrive',
        description='Guardar archivos en OneDrive',
        tags=['onedrive', 'storage'],
        examples=['save to onedrive: mi_archivo.md | Contenido del archivo']
    ),
    AgentSkill(
        id='list_onedrive',
        name='Listar OneDrive',
        description='Listar archivos en OneDrive',
        tags=['onedrive', 'storage'],
        examples=['list onedrive files']
    ),
    AgentSkill(
        id='teams_notification',
        name='Notificar en Teams',
        description='Enviar notificación a un canal de Teams',
        tags=['teams', 'notification'],
        examples=['notify teams: blog-team | Nuevo post publicado | Anuncio']
    ),
    AgentSkill(
        id='send_email',
        name='Enviar Email',
        description='Enviar correo electrónico vía Outlook',
        tags=['outlook', 'email'],
        examples=['send email: user@example.com | Asunto | Contenido']
    ),
    AgentSkill(
        id='create_calendar_event',
        name='Crear Evento',
        description='Crear evento en calendario',
        tags=['calendar', 'event'],
        examples=['create event: Reunión | 2024-01-15T10:00:00 | user@example.com']
    ),
    AgentSkill(
        id='publish_workflow',
        name='Workflow de Publicación',
        description='Ejecutar workflow completo de publicación (OneDrive + Teams + Email)',
        tags=['workflow', 'publish'],
        examples=['publish workflow: abc123 | Mi Post | Contenido | autor@example.com | blog-team | sub1@example.com']
    ),
]

# Definir la Agent Card
AGENT_CARD = AgentCard(
    name='WorkIO Agent',
    description='Agente para integración con Microsoft 365 (OneDrive, Teams, Outlook, Calendar) vía MCP',
    url='http://localhost:8002',
    version='1.0.0',
    default_input_modes=['text'],
    default_output_modes=['text'],
    capabilities=AgentCapabilities(
        streaming=False,
        state_transition_history=False
    ),
    skills=SKILLS,
    tags=['microsoft365', 'm365', 'onedrive', 'teams', 'outlook', 'calendar', 'mcp', 'integration']
)


def main():
    """Inicia el servidor del WorkIO Agent."""
    logger.info("Iniciando WorkIO Agent Server...")
    
    # Crear executor
    executor = WorkIOAgentExecutor()
    
    # Crear task store
    task_store = InMemoryTaskStore()
    
    # Crear request handler
    request_handler = DefaultRequestHandler(
        agent_executor=executor,
        task_store=task_store
    )
    
    # Crear aplicación
    server = A2AStarletteApplication(
        agent_card=AGENT_CARD,
        http_handler=request_handler
    )
    
    logger.info(f"🚀 WorkIO Agent running on http://0.0.0.0:8002")
    logger.info(f"📝 Agent: {AGENT_CARD.name}")
    logger.info(f"✨ Skills: {len(AGENT_CARD.skills)} available")
    logger.info(f"🔗 M365 Integration: OneDrive, Teams, Outlook, Calendar")
    
    # Iniciar servidor
    uvicorn.run(server.build(), host='0.0.0.0', port=8002)


if __name__ == '__main__':
    main()
