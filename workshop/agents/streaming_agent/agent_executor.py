"""
AgentExecutor para el streaming agent.
Demuestra manejo avanzado de eventos con TaskStatusUpdateEvent y TaskArtifactUpdateEvent.
"""
import logging
from uuid import uuid4

from a2a.server.agent_execution import AgentExecutor, RequestContext
from a2a.server.events import EventQueue
from a2a.types import (
    Part,
    TaskState,
    TextPart,
    Task,
    TaskStatus,
    Message,
)
from a2a.utils import get_message_text

from agent import StreamingAgent


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class StreamingAgentExecutor(AgentExecutor):
    """
    Executor que demuestra:
    - TaskStatusUpdateEvent para updates de estado
    - TaskArtifactUpdateEvent para resultados
    - Manejo de TaskState.input_required para multi-turno
    """
    
    def __init__(self):
        self.agent = StreamingAgent()
    
    async def execute(
        self,
        context: RequestContext,
        event_queue: EventQueue,
    ) -> None:
        """
        Ejecuta el agente con manejo completo de eventos.
        
        Args:
            context: Contexto de la petición con mensaje y task actual
            event_queue: Cola para enviar eventos al cliente
        """
        # Obtener mensaje del usuario
        user_message = get_message_text(context.message) if context.message else ""
        
        # Usar el task del contexto (ya creado por DefaultRequestHandler)
        task = context.current_task
        if not task:
            logger.error("No task found in context")
            return
        
        context_id = task.context_id
        task_id = task.id
        
        logger.info(f"Processing message: {user_message}")
        logger.info(f"Task ID: {task_id}, Context ID: {context_id}")
        
        # Procesar con streaming
        async for event_data in self.agent.stream_response(user_message, context_id):
            event_type = event_data['type']
            
            if event_type == 'status':
                # TaskStatusUpdateEvent
                state_str = event_data['state']
                state = TaskState[state_str] if isinstance(state_str, str) else state_str
                
                status_update = TaskStatus(
                    state=state,
                    message=Message(
                        message_id=uuid4().hex,
                        role='agent',
                        parts=[Part(root=TextPart(text=event_data['content']))]
                    )
                )
                
                # Actualizar task y enviar
                task.status = status_update
                await event_queue.enqueue_event(task)
                
                # Si es final, terminar
                if event_data.get('is_final'):
                    logger.info(f"Task {task_id} reached final state: {state}")
                    break
            
            elif event_type == 'artifact_chunk':
                # Chunk de artifact (streaming progresivo)
                # En A2A, estos se pueden enviar como status updates con el contenido parcial
                chunk_status = TaskStatus(
                    state=TaskState.working,
                    message=Message(
                        message_id=uuid4().hex,
                        role='agent',
                        parts=[Part(root=TextPart(text=event_data['content']))]
                    )
                )
                task.status = chunk_status
                await event_queue.enqueue_event(task)
            
            elif event_type == 'artifact':
                # TaskArtifactUpdateEvent - Resultado final
                artifact_part = Part(root=TextPart(text=event_data['content']))
                
                # Crear artifact en el task
                if not task.artifacts:
                    task.artifacts = []
                
                task.artifacts.append({
                    'name': event_data.get('name', 'result'),
                    'parts': [artifact_part]
                })
                
                await event_queue.enqueue_event(task)
        
        logger.info(f"Completed execution for task {task_id}")
    
    async def cancel(self, task_id: str) -> bool:
        """
        Cancela una tarea en ejecución.
        
        Args:
            task_id: ID de la tarea a cancelar
            
        Returns:
            True si se canceló exitosamente
        """
        logger.info(f"Cancellation requested for task {task_id}")
        # En un agente real, aquí detendríamos el procesamiento
        return True
