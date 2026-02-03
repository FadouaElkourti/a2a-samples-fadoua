"""
WorkIO Agent Executor - Implementación A2A del WorkIO Agent.
"""
import json
import logging
from uuid import uuid4
from datetime import datetime

from a2a.server.agent_execution import AgentExecutor, RequestContext
from a2a.server.events import EventQueue
from a2a.types import Part, TextPart, TaskState, Task, TaskStatus, Message
from a2a.utils import get_message_text, new_agent_text_message

from .agent import WorkIOAgent


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class WorkIOAgentExecutor(AgentExecutor):
    """
    Executor que conecta WorkIOAgent con el protocolo A2A.
    
    Maneja comandos como:
    - "save to onedrive: filename | content"
    - "notify teams: channel | message | title"
    - "send email: recipients | subject | body"
    - "create event: title | datetime | attendees"
    - "publish workflow: post_id | title | content | ..."
    - "schedule workflow: post_id | title | datetime | ..."
    """
    
    def __init__(self):
        self.agent = WorkIOAgent()
    
    async def execute(
        self,
        context: RequestContext,
        event_queue: EventQueue,
    ) -> None:
        """Ejecuta comandos de WorkIO."""
        user_message = get_message_text(context.message) if context.message else ""
        
        logger.info(f"Processing WorkIO command: {user_message}")
        
        try:
            # Parsear comando y obtener resultado
            result = await self._process_command(user_message)
            
            # Enviar respuesta
            await event_queue.enqueue_event(new_agent_text_message(result))
            
        except Exception as e:
            logger.error(f"Error processing command: {e}")
            error_message = f"\u274c Error: {str(e)}"
            await event_queue.enqueue_event(new_agent_text_message(error_message))
    
    async def _process_command(self, command: str) -> str:
        """Procesa un comando y retorna el resultado."""
        command_lower = command.lower().strip()
        
        # OneDrive commands
        if 'save' in command_lower and 'onedrive' in command_lower:
            return await self._handle_save_to_onedrive(command)
        
        elif 'list' in command_lower and 'onedrive' in command_lower:
            return await self._handle_list_onedrive_files(command)
        
        # Teams commands
        elif 'notify' in command_lower and 'teams' in command_lower:
            return await self._handle_teams_notification(command)
        
        elif 'adaptive card' in command_lower or 'teams card' in command_lower:
            return await self._handle_adaptive_card(command)
        
        # Email commands
        elif 'send email' in command_lower or 'email' in command_lower:
            return await self._handle_send_email(command)
        
        # Calendar commands
        elif 'create event' in command_lower or 'calendar' in command_lower:
            return await self._handle_create_event(command)
        
        elif 'upcoming events' in command_lower:
            return await self._handle_upcoming_events()
        
        # Workflow commands
        elif 'publish workflow' in command_lower:
            return await self._handle_publish_workflow(command)
        
        elif 'schedule workflow' in command_lower:
            return await self._handle_schedule_workflow(command)
        
        elif 'analytics report' in command_lower:
            return await self._handle_analytics_report(command)
        
        # Unknown command
        else:
            return self._get_help_message()
    
    async def _handle_save_to_onedrive(self, command: str) -> str:
        """Maneja: save to onedrive: filename | content"""
        try:
            parts = command.split(':', 1)[1].strip().split('|')
            
            if len(parts) < 2:
                return "❌ Formato incorrecto. Usa: save to onedrive: filename | content"
            
            filename = parts[0].strip()
            content = parts[1].strip()
            
            file = await self.agent.save_to_onedrive(
                filename=filename,
                content=content
            )
            
            return f"""
✅ Archivo guardado en OneDrive!

📁 **Detalles del Archivo**
ID: {file.id}
Nombre: {file.name}
Ruta: {file.path}
Tamaño: {file.size} bytes
URL: {file.url}
Creado: {file.created_at.strftime('%Y-%m-%d %H:%M')}
"""
        except Exception as e:
            return f"❌ Error guardando en OneDrive: {str(e)}"
    
    async def _handle_list_onedrive_files(self, command: str) -> str:
        """Maneja: list onedrive files"""
        try:
            files = await self.agent.list_onedrive_files()
            
            if not files:
                return "📭 No hay archivos en OneDrive"
            
            result = f"📁 **Archivos en OneDrive** ({len(files)} encontrados)\n\n"
            
            for i, file in enumerate(files, 1):
                result += f"{i}. **{file.name}**\n"
                result += f"   ID: {file.id}\n"
                result += f"   Ruta: {file.path}\n"
                result += f"   Tamaño: {file.size} bytes\n"
                result += f"   Modificado: {file.modified_at.strftime('%Y-%m-%d %H:%M')}\n\n"
            
            return result
        except Exception as e:
            return f"❌ Error listando archivos: {str(e)}"
    
    async def _handle_teams_notification(self, command: str) -> str:
        """Maneja: notify teams: channel | message | title"""
        try:
            parts = command.split(':', 1)[1].strip().split('|')
            
            if len(parts) < 2:
                return "❌ Formato incorrecto. Usa: notify teams: channel | message | title"
            
            channel_id = parts[0].strip()
            message = parts[1].strip()
            title = parts[2].strip() if len(parts) > 2 else None
            
            teams_msg = await self.agent.send_teams_notification(
                channel_id=channel_id,
                message=message,
                title=title
            )
            
            return f"""
✅ Notificación enviada a Teams!

📢 **Detalles del Mensaje**
ID: {teams_msg.id}
Canal: {teams_msg.channel_id}
Enviado: {teams_msg.sent_at.strftime('%Y-%m-%d %H:%M')}
"""
        except Exception as e:
            return f"❌ Error enviando notificación: {str(e)}"
    
    async def _handle_adaptive_card(self, command: str) -> str:
        """Maneja: send adaptive card: channel | json_data"""
        try:
            parts = command.split(':', 1)[1].strip().split('|', 1)
            
            if len(parts) < 2:
                return "❌ Formato incorrecto. Usa: send adaptive card: channel | json_data"
            
            channel_id = parts[0].strip()
            card_json = parts[1].strip()
            
            card_data = json.loads(card_json)
            
            teams_msg = await self.agent.send_adaptive_card(
                channel_id=channel_id,
                card_data=card_data
            )
            
            return f"""
✅ Adaptive Card enviada a Teams!

🎴 **Detalles del Mensaje**
ID: {teams_msg.id}
Canal: {teams_msg.channel_id}
Enviado: {teams_msg.sent_at.strftime('%Y-%m-%d %H:%M')}
"""
        except json.JSONDecodeError:
            return "❌ Error: JSON inválido para Adaptive Card"
        except Exception as e:
            return f"❌ Error enviando Adaptive Card: {str(e)}"
    
    async def _handle_send_email(self, command: str) -> str:
        """Maneja: send email: recipients | subject | body"""
        try:
            parts = command.split(':', 1)[1].strip().split('|')
            
            if len(parts) < 3:
                return "❌ Formato incorrecto. Usa: send email: recipients | subject | body"
            
            recipients = [r.strip() for r in parts[0].split(',')]
            subject = parts[1].strip()
            body = parts[2].strip()
            
            email = await self.agent.send_email(
                to=recipients,
                subject=subject,
                body=body
            )
            
            return f"""
✅ Email enviado!

📧 **Detalles del Email**
ID: {email.id}
Destinatarios: {', '.join(email.to)}
Asunto: {email.subject}
Enviado: {email.sent_at.strftime('%Y-%m-%d %H:%M')}
"""
        except Exception as e:
            return f"❌ Error enviando email: {str(e)}"
    
    async def _handle_create_event(self, command: str) -> str:
        """Maneja: create event: title | datetime | attendees"""
        try:
            parts = command.split(':', 1)[1].strip().split('|')
            
            if len(parts) < 2:
                return "❌ Formato incorrecto. Usa: create event: title | datetime | attendees"
            
            title = parts[0].strip()
            start_time_str = parts[1].strip()
            attendees = []
            if len(parts) > 2:
                attendees = [a.strip() for a in parts[2].split(',')]
            
            # Parsear datetime
            start_time = datetime.fromisoformat(start_time_str)
            
            event = await self.agent.create_calendar_event(
                title=title,
                start_time=start_time,
                attendees=attendees
            )
            
            return f"""
✅ Evento creado en calendario!

📅 **Detalles del Evento**
ID: {event.id}
Título: {event.title}
Inicio: {event.start_time.strftime('%Y-%m-%d %H:%M')}
Fin: {event.end_time.strftime('%Y-%m-%d %H:%M')}
Asistentes: {', '.join(event.attendees) if event.attendees else 'ninguno'}
"""
        except ValueError:
            return "❌ Error: Formato de fecha inválido. Usa ISO format (YYYY-MM-DDTHH:MM:SS)"
        except Exception as e:
            return f"❌ Error creando evento: {str(e)}"
    
    async def _handle_upcoming_events(self) -> str:
        """Maneja: upcoming events"""
        try:
            events = await self.agent.get_upcoming_events(days=7)
            
            if not events:
                return "📭 No hay eventos próximos en los próximos 7 días"
            
            result = f"📅 **Eventos Próximos** ({len(events)} encontrados)\n\n"
            
            for i, event in enumerate(events, 1):
                result += f"{i}. **{event.title}**\n"
                result += f"   ID: {event.id}\n"
                result += f"   Inicio: {event.start_time.strftime('%Y-%m-%d %H:%M')}\n"
                result += f"   Duración: {(event.end_time - event.start_time).seconds // 60} minutos\n"
                if event.attendees:
                    result += f"   Asistentes: {', '.join(event.attendees)}\n"
                result += "\n"
            
            return result
        except Exception as e:
            return f"❌ Error obteniendo eventos: {str(e)}"
    
    async def _handle_publish_workflow(self, command: str) -> str:
        """Maneja: publish workflow: post_id | title | content | author | channel | subscribers"""
        try:
            parts = command.split(':', 1)[1].strip().split('|')
            
            if len(parts) < 4:
                return "❌ Formato incorrecto. Usa: publish workflow: post_id | title | content | author | channel | subscribers"
            
            post_id = parts[0].strip()
            title = parts[1].strip()
            content = parts[2].strip()
            author_email = parts[3].strip()
            channel = parts[4].strip() if len(parts) > 4 else 'blog-team'
            subscribers = []
            if len(parts) > 5:
                subscribers = [s.strip() for s in parts[5].split(',')]
            
            results = await self.agent.publish_post_workflow(
                post_id=post_id,
                post_title=title,
                post_content=content,
                author_email=author_email,
                team_channel=channel,
                subscribers=subscribers
            )
            
            output = "🚀 **Workflow de Publicación Completado**\n\n"
            
            # OneDrive
            if results['onedrive']['success']:
                output += f"✅ OneDrive: Archivo guardado (ID: {results['onedrive']['file_id']})\n"
            else:
                output += f"❌ OneDrive: {results['onedrive']['error']}\n"
            
            # Teams
            if results['teams']['success']:
                output += f"✅ Teams: Notificación enviada (ID: {results['teams']['message_id']})\n"
            else:
                output += f"❌ Teams: {results['teams']['error']}\n"
            
            # Email
            if 'email' in results:
                if results['email']['success']:
                    output += f"✅ Email: {results['email']['recipients']} destinatarios notificados\n"
                else:
                    output += f"❌ Email: {results['email']['error']}\n"
            
            return output
        except Exception as e:
            return f"❌ Error en workflow de publicación: {str(e)}"
    
    async def _handle_schedule_workflow(self, command: str) -> str:
        """Maneja: schedule workflow: post_id | title | datetime | team_members"""
        try:
            parts = command.split(':', 1)[1].strip().split('|')
            
            if len(parts) < 3:
                return "❌ Formato incorrecto. Usa: schedule workflow: post_id | title | datetime | team_members"
            
            post_id = parts[0].strip()
            title = parts[1].strip()
            pub_time_str = parts[2].strip()
            team_members = []
            if len(parts) > 3:
                team_members = [m.strip() for m in parts[3].split(',')]
            
            # Parsear datetime
            publication_time = datetime.fromisoformat(pub_time_str)
            
            results = await self.agent.schedule_post_workflow(
                post_id=post_id,
                post_title=title,
                publication_time=publication_time,
                team_members=team_members
            )
            
            output = "📅 **Workflow de Programación Completado**\n\n"
            
            # Calendar
            if results['calendar']['success']:
                output += f"✅ Calendar: Evento creado (ID: {results['calendar']['event_id']})\n"
                output += f"   Fecha: {results['calendar']['start_time']}\n"
            else:
                output += f"❌ Calendar: {results['calendar']['error']}\n"
            
            # Teams
            if results['teams']['success']:
                output += f"✅ Teams: Notificación enviada (ID: {results['teams']['message_id']})\n"
            else:
                output += f"❌ Teams: {results['teams']['error']}\n"
            
            return output
        except ValueError:
            return "❌ Error: Formato de fecha inválido. Usa ISO format (YYYY-MM-DDTHH:MM:SS)"
        except Exception as e:
            return f"❌ Error en workflow de programación: {str(e)}"
    
    async def _handle_analytics_report(self, command: str) -> str:
        """Maneja: analytics report: stats_json"""
        try:
            parts = command.split(':', 1)
            
            if len(parts) < 2:
                return "❌ Formato incorrecto. Usa: analytics report: {json_stats}"
            
            stats_json = parts[1].strip()
            blog_stats = json.loads(stats_json)
            
            results = await self.agent.generate_analytics_report(blog_stats)
            
            output = "📊 **Reporte de Analytics Generado**\n\n"
            
            # OneDrive
            if results['onedrive']['success']:
                output += f"✅ OneDrive: Reporte guardado (ID: {results['onedrive']['file_id']})\n"
                output += f"   URL: {results['onedrive']['url']}\n"
            else:
                output += f"❌ OneDrive: {results['onedrive']['error']}\n"
            
            # Teams
            if results['teams']['success']:
                output += f"✅ Teams: Reporte compartido (ID: {results['teams']['message_id']})\n"
            else:
                output += f"❌ Teams: {results['teams']['error']}\n"
            
            return output
        except json.JSONDecodeError:
            return "❌ Error: JSON de estadísticas inválido"
        except Exception as e:
            return f"❌ Error generando reporte: {str(e)}"
    
    def _get_help_message(self) -> str:
        """Retorna mensaje de ayuda."""
        return """
🔧 **Comandos Disponibles del WorkIO Agent**

**OneDrive:**
• `save to onedrive: filename | content`
• `list onedrive files`

**Teams:**
• `notify teams: channel | message | title`
• `send adaptive card: channel | json_data`

**Email:**
• `send email: recipients | subject | body`

**Calendar:**
• `create event: title | datetime | attendees`
• `upcoming events`

**Workflows Integrados:**
• `publish workflow: post_id | title | content | author | channel | subscribers`
• `schedule workflow: post_id | title | datetime | team_members`
• `analytics report: {json_stats}`

**Ejemplos:**
```
save to onedrive: mi_post.md | # Mi Post\\n\\nContenido...
notify teams: blog-team | Nuevo post publicado! | 🚀 Anuncio
send email: user@example.com | Asunto | Contenido del email
create event: Reunión de Blog | 2024-01-15T10:00:00 | user1@example.com,user2@example.com
```
"""
    
    async def cancel(self, task_id: str) -> bool:
        """Cancela una tarea."""
        logger.info(f"Cancel requested for task {task_id}")
        return True
