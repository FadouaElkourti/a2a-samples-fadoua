"""
WorkIO Agent - Integración con Microsoft 365 vía MCP.

Este agente proporciona acceso a:
- OneDrive: Almacenamiento de posts
- Teams: Notificaciones de publicación
- Outlook: Envío de correos
- Calendar: Programación de eventos
"""
import json
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class M365File:
    """Representa un archivo en OneDrive."""
    id: str
    name: str
    path: str
    size: int
    created_at: datetime
    modified_at: datetime
    url: str


@dataclass
class TeamsMessage:
    """Representa un mensaje de Teams."""
    id: str
    channel_id: str
    text: str
    sent_at: datetime


@dataclass
class EmailMessage:
    """Representa un email de Outlook."""
    id: str
    to: List[str]
    subject: str
    body: str
    sent_at: datetime


@dataclass
class CalendarEvent:
    """Representa un evento de calendario."""
    id: str
    title: str
    start_time: datetime
    end_time: datetime
    attendees: List[str]
    location: Optional[str] = None


class WorkIOAgent:
    """
    Agente para integración con Microsoft 365.
    
    En producción, esto usaría el MCP SDK y Microsoft Graph API.
    Esta versión es un simulador para demostración.
    """
    
    def __init__(self):
        self.files: Dict[str, M365File] = {}
        self.messages: Dict[str, TeamsMessage] = {}
        self.emails: Dict[str, EmailMessage] = {}
        self.events: Dict[str, CalendarEvent] = {}
        
        logger.info("WorkIO Agent initialized (simulation mode)")
    
    # ============== OneDrive Operations ==============
    
    async def save_to_onedrive(
        self,
        filename: str,
        content: str,
        folder_path: str = '/Blog Posts'
    ) -> M365File:
        """
        Guarda un archivo en OneDrive.
        
        Args:
            filename: Nombre del archivo
            content: Contenido del archivo
            folder_path: Ruta de la carpeta en OneDrive
        
        Returns:
            M365File con información del archivo guardado
        """
        file_id = f"file_{len(self.files) + 1}"
        
        file = M365File(
            id=file_id,
            name=filename,
            path=f"{folder_path}/{filename}",
            size=len(content.encode('utf-8')),
            created_at=datetime.now(),
            modified_at=datetime.now(),
            url=f"https://onedrive.live.com/edit.aspx?file={file_id}"
        )
        
        self.files[file_id] = file
        
        logger.info(f"✅ Saved file to OneDrive: {file.path} ({file.size} bytes)")
        return file
    
    async def get_file_from_onedrive(self, file_id: str) -> Optional[M365File]:
        """Obtiene información de un archivo de OneDrive."""
        return self.files.get(file_id)
    
    async def list_onedrive_files(
        self,
        folder_path: str = '/Blog Posts'
    ) -> List[M365File]:
        """Lista archivos en una carpeta de OneDrive."""
        return [
            f for f in self.files.values()
            if f.path.startswith(folder_path)
        ]
    
    async def delete_from_onedrive(self, file_id: str) -> bool:
        """Elimina un archivo de OneDrive."""
        if file_id in self.files:
            del self.files[file_id]
            logger.info(f"🗑️ Deleted file from OneDrive: {file_id}")
            return True
        return False
    
    # ============== Teams Operations ==============
    
    async def send_teams_notification(
        self,
        channel_id: str,
        message: str,
        title: Optional[str] = None
    ) -> TeamsMessage:
        """
        Envía una notificación a un canal de Teams.
        
        Args:
            channel_id: ID del canal de Teams
            message: Mensaje a enviar
            title: Título opcional del mensaje
        
        Returns:
            TeamsMessage con información del mensaje enviado
        """
        message_id = f"msg_{len(self.messages) + 1}"
        
        formatted_message = message
        if title:
            formatted_message = f"**{title}**\n\n{message}"
        
        teams_msg = TeamsMessage(
            id=message_id,
            channel_id=channel_id,
            text=formatted_message,
            sent_at=datetime.now()
        )
        
        self.messages[message_id] = teams_msg
        
        logger.info(f"📢 Sent Teams notification to {channel_id}")
        return teams_msg
    
    async def send_adaptive_card(
        self,
        channel_id: str,
        card_data: Dict[str, Any]
    ) -> TeamsMessage:
        """Envía una Adaptive Card a Teams."""
        message_id = f"msg_{len(self.messages) + 1}"
        
        teams_msg = TeamsMessage(
            id=message_id,
            channel_id=channel_id,
            text=json.dumps(card_data, indent=2),
            sent_at=datetime.now()
        )
        
        self.messages[message_id] = teams_msg
        
        logger.info(f"🎴 Sent Adaptive Card to {channel_id}")
        return teams_msg
    
    # ============== Outlook Operations ==============
    
    async def send_email(
        self,
        to: List[str],
        subject: str,
        body: str,
        html: bool = False
    ) -> EmailMessage:
        """
        Envía un correo electrónico vía Outlook.
        
        Args:
            to: Lista de destinatarios
            subject: Asunto del correo
            body: Cuerpo del correo
            html: Si el cuerpo es HTML
        
        Returns:
            EmailMessage con información del correo enviado
        """
        email_id = f"email_{len(self.emails) + 1}"
        
        email = EmailMessage(
            id=email_id,
            to=to,
            subject=subject,
            body=body,
            sent_at=datetime.now()
        )
        
        self.emails[email_id] = email
        
        logger.info(f"📧 Sent email to {', '.join(to)}: {subject}")
        return email
    
    async def send_notification_email(
        self,
        post_title: str,
        post_url: str,
        recipients: List[str]
    ) -> EmailMessage:
        """Envía un email de notificación de nuevo post."""
        subject = f"Nuevo post publicado: {post_title}"
        
        body = f"""
Hola,

Se ha publicado un nuevo post en el blog:

Título: {post_title}
URL: {post_url}

¡No te lo pierdas!

---
Este es un mensaje automático del Blog System
"""
        
        return await self.send_email(
            to=recipients,
            subject=subject,
            body=body
        )
    
    # ============== Calendar Operations ==============
    
    async def create_calendar_event(
        self,
        title: str,
        start_time: datetime,
        duration_minutes: int = 30,
        attendees: Optional[List[str]] = None,
        location: Optional[str] = None,
        description: Optional[str] = None
    ) -> CalendarEvent:
        """
        Crea un evento en el calendario.
        
        Args:
            title: Título del evento
            start_time: Hora de inicio
            duration_minutes: Duración en minutos
            attendees: Lista de asistentes
            location: Ubicación (puede ser URL)
            description: Descripción del evento
        
        Returns:
            CalendarEvent con información del evento creado
        """
        event_id = f"event_{len(self.events) + 1}"
        
        event = CalendarEvent(
            id=event_id,
            title=title,
            start_time=start_time,
            end_time=start_time + timedelta(minutes=duration_minutes),
            attendees=attendees or [],
            location=location
        )
        
        self.events[event_id] = event
        
        logger.info(f"📅 Created calendar event: {title} at {start_time}")
        return event
    
    async def schedule_post_publication(
        self,
        post_title: str,
        publication_time: datetime,
        post_url: str,
        team_members: List[str]
    ) -> CalendarEvent:
        """Programa un evento para la publicación de un post."""
        return await self.create_calendar_event(
            title=f"Publicación: {post_title}",
            start_time=publication_time,
            duration_minutes=15,
            attendees=team_members,
            location=post_url,
            description=f"Publicación automática del post: {post_title}"
        )
    
    async def get_upcoming_events(
        self,
        days: int = 7
    ) -> List[CalendarEvent]:
        """Obtiene eventos próximos."""
        now = datetime.now()
        future = now + timedelta(days=days)
        
        upcoming = [
            event for event in self.events.values()
            if now <= event.start_time <= future
        ]
        
        return sorted(upcoming, key=lambda e: e.start_time)
    
    # ============== Integrated Workflows ==============
    
    async def publish_post_workflow(
        self,
        post_id: str,
        post_title: str,
        post_content: str,
        author_email: str,
        team_channel: str,
        subscribers: List[str]
    ) -> Dict[str, Any]:
        """
        Workflow completo de publicación de post:
        1. Guardar backup en OneDrive
        2. Notificar en Teams
        3. Enviar emails a suscriptores
        
        Returns:
            Dict con información de todas las acciones realizadas
        """
        logger.info(f"🚀 Starting publish workflow for: {post_title}")
        
        results = {}
        
        # 1. Backup en OneDrive
        try:
            filename = f"{post_id}_{post_title.replace(' ', '_')}.md"
            file = await self.save_to_onedrive(
                filename=filename,
                content=f"# {post_title}\n\n{post_content}",
                folder_path='/Blog Posts/Published'
            )
            results['onedrive'] = {
                'success': True,
                'file_id': file.id,
                'url': file.url
            }
        except Exception as e:
            results['onedrive'] = {'success': False, 'error': str(e)}
        
        # 2. Notificar en Teams
        try:
            post_url = f"https://blog.example.com/posts/{post_id}"
            
            # Crear Adaptive Card para Teams
            card_data = {
                'type': 'AdaptiveCard',
                'version': '1.4',
                'body': [
                    {
                        'type': 'TextBlock',
                        'text': '🚀 Nuevo Post Publicado',
                        'size': 'Large',
                        'weight': 'Bolder'
                    },
                    {
                        'type': 'TextBlock',
                        'text': post_title,
                        'size': 'Medium',
                        'weight': 'Bolder'
                    },
                    {
                        'type': 'TextBlock',
                        'text': post_content[:200] + '...',
                        'wrap': True
                    }
                ],
                'actions': [
                    {
                        'type': 'Action.OpenUrl',
                        'title': 'Ver Post',
                        'url': post_url
                    }
                ]
            }
            
            teams_msg = await self.send_adaptive_card(
                channel_id=team_channel,
                card_data=card_data
            )
            results['teams'] = {
                'success': True,
                'message_id': teams_msg.id
            }
        except Exception as e:
            results['teams'] = {'success': False, 'error': str(e)}
        
        # 3. Enviar emails a suscriptores
        try:
            if subscribers:
                email = await self.send_notification_email(
                    post_title=post_title,
                    post_url=f"https://blog.example.com/posts/{post_id}",
                    recipients=subscribers
                )
                results['email'] = {
                    'success': True,
                    'email_id': email.id,
                    'recipients': len(subscribers)
                }
        except Exception as e:
            results['email'] = {'success': False, 'error': str(e)}
        
        logger.info(f"✅ Publish workflow completed for: {post_title}")
        return results
    
    async def schedule_post_workflow(
        self,
        post_id: str,
        post_title: str,
        publication_time: datetime,
        team_members: List[str]
    ) -> Dict[str, Any]:
        """
        Workflow para programar un post:
        1. Crear evento en calendario
        2. Notificar en Teams
        
        Returns:
            Dict con información de las acciones realizadas
        """
        logger.info(f"📅 Scheduling post: {post_title} for {publication_time}")
        
        results = {}
        
        # 1. Crear evento en calendario
        try:
            post_url = f"https://blog.example.com/admin/posts/{post_id}"
            event = await self.schedule_post_publication(
                post_title=post_title,
                publication_time=publication_time,
                post_url=post_url,
                team_members=team_members
            )
            results['calendar'] = {
                'success': True,
                'event_id': event.id,
                'start_time': event.start_time.isoformat()
            }
        except Exception as e:
            results['calendar'] = {'success': False, 'error': str(e)}
        
        # 2. Notificar en Teams
        try:
            message = f"📅 Post programado: **{post_title}**\n\n"
            message += f"Fecha de publicación: {publication_time.strftime('%Y-%m-%d %H:%M')}\n"
            message += f"Asistentes: {', '.join(team_members)}"
            
            teams_msg = await self.send_teams_notification(
                channel_id='blog-team',
                message=message,
                title='Post Programado'
            )
            results['teams'] = {
                'success': True,
                'message_id': teams_msg.id
            }
        except Exception as e:
            results['teams'] = {'success': False, 'error': str(e)}
        
        logger.info(f"✅ Schedule workflow completed for: {post_title}")
        return results
    
    # ============== Analytics and Reporting ==============
    
    async def generate_analytics_report(
        self,
        blog_stats: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Genera un reporte de analytics y lo envía por email y Teams.
        
        Args:
            blog_stats: Estadísticas del blog desde BlogAgent
        
        Returns:
            Dict con información de las acciones realizadas
        """
        logger.info("📊 Generating analytics report")
        
        results = {}
        
        # Crear reporte
        report_content = f"""
# Reporte de Analytics del Blog

Generado: {datetime.now().strftime('%Y-%m-%d %H:%M')}

## Estadísticas Generales
- Posts totales: {blog_stats.get('total_posts', 0)}
- Posts publicados: {blog_stats.get('total_published', 0)}
- Borradores: {blog_stats.get('total_drafts', 0)}
- Vistas totales: {blog_stats.get('total_views', 0)}

---
Generado automáticamente por Blog System
"""
        
        # Guardar en OneDrive
        try:
            filename = f"analytics_report_{datetime.now().strftime('%Y%m%d_%H%M')}.md"
            file = await self.save_to_onedrive(
                filename=filename,
                content=report_content,
                folder_path='/Blog Posts/Reports'
            )
            results['onedrive'] = {
                'success': True,
                'file_id': file.id,
                'url': file.url
            }
        except Exception as e:
            results['onedrive'] = {'success': False, 'error': str(e)}
        
        # Enviar a Teams
        try:
            teams_msg = await self.send_teams_notification(
                channel_id='blog-analytics',
                message=report_content,
                title='📊 Reporte de Analytics'
            )
            results['teams'] = {
                'success': True,
                'message_id': teams_msg.id
            }
        except Exception as e:
            results['teams'] = {'success': False, 'error': str(e)}
        
        logger.info("✅ Analytics report generated and distributed")
        return results
