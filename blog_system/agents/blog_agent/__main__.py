"""
Blog Agent Server - Servidor A2A para operaciones de blog.

Para ejecutar:
    python -m blog_system.agents.blog_agent
"""
import logging
import uvicorn
from a2a.server.apps import A2AStarletteApplication
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.tasks import InMemoryTaskStore
from a2a.types import AgentCard, AgentCapabilities, AgentSkill

from .agent_executor import BlogAgentExecutor


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# Definir skills
SKILLS = [
    AgentSkill(
        id='create_post',
        name='Crear Post',
        description='Crear un nuevo post de blog',
        tags=['blog', 'create'],
        examples=['crear post: Mi Primer Post | Contenido del post | tutorial,python']
    ),
    AgentSkill(
        id='edit_post',
        name='Editar Post',
        description='Editar un post existente',
        tags=['blog', 'edit'],
        examples=['editar post abc123: Título Actualizado | Nuevo contenido']
    ),
    AgentSkill(
        id='publish_post',
        name='Publicar Post',
        description='Publicar un post de borrador',
        tags=['blog', 'publish'],
        examples=['publicar post abc123']
    ),
    AgentSkill(
        id='list_posts',
        name='Listar Posts',
        description='Listar todos los posts o filtrar por estado',
        tags=['blog', 'list'],
        examples=['listar posts', 'listar posts published']
    ),
    AgentSkill(
        id='search_posts',
        name='Buscar Posts',
        description='Buscar posts por título o contenido',
        tags=['blog', 'search'],
        examples=['buscar: python tutorial']
    ),
    AgentSkill(
        id='view_post',
        name='Ver Post',
        description='Ver detalles completos de un post',
        tags=['blog', 'view'],
        examples=['ver post abc123']
    ),
    AgentSkill(
        id='analytics',
        name='Analytics',
        description='Obtener estadísticas del blog',
        tags=['blog', 'analytics'],
        examples=['analytics']
    ),
]

# Definir la Agent Card
AGENT_CARD = AgentCard(
    name='Blog Agent',
    description='Agente para gestionar operaciones de blog (crear, editar, publicar, buscar posts)',
    url='http://localhost:8001',
    version='1.0.0',
    default_input_modes=['text'],
    default_output_modes=['text'],
    capabilities=AgentCapabilities(
        streaming=False,
        state_transition_history=False
    ),
    skills=SKILLS,
    tags=['blog', 'content', 'cms', 'writing']
)


def main():
    """Inicia el servidor del Blog Agent."""
    logger.info("Iniciando Blog Agent Server...")
    
    # Crear executor
    executor = BlogAgentExecutor()
    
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
    
    logger.info(f"🚀 Blog Agent running on http://0.0.0.0:8001")
    logger.info(f"📝 Agent: {AGENT_CARD.name}")
    logger.info(f"✨ Skills: {len(AGENT_CARD.skills)} available")
    
    # Iniciar servidor
    uvicorn.run(server.build(), host='0.0.0.0', port=8001)


if __name__ == '__main__':
    main()
