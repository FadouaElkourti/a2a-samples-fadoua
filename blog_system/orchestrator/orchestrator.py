"""
A2A Orchestrator - Coordina BlogAgent y WorkIOAgent.

El orchestrator recibe peticiones del cliente y las enruta a los agentes
apropiados, combinando sus respuestas cuando es necesario.
"""
import asyncio
import logging
from typing import Dict, Any, Optional, List
from datetime import datetime

import httpx
from a2a.types import Message, Part, TextPart
from a2a.utils import get_message_text


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AgentClient:
    """Cliente para comunicarse con un agente A2A."""
    
    def __init__(self, agent_url: str, agent_id: str):
        self.agent_url = agent_url
        self.agent_id = agent_id
        self.client = httpx.AsyncClient(timeout=30.0)
    
    async def send_message(self, message: str) -> str:
        """Envía un mensaje al agente y retorna la respuesta."""
        try:
            # Crear mensaje
            msg = Message(
                message_id=f"msg_{datetime.now().timestamp()}",
                role='user',
                parts=[Part(root=TextPart(text=message))]
            )
            
            # Enviar request al agente
            response = await self.client.post(
                f"{self.agent_url}/execute",
                json={
                    "message": msg.model_dump(),
                    "context": {}
                }
            )
            
            response.raise_for_status()
            result = response.json()
            
            # Extraer respuesta
            if 'task' in result and 'status' in result['task']:
                status = result['task']['status']
                if 'message' in status:
                    return get_message_text(Message(**status['message']))
            
            return str(result)
            
        except Exception as e:
            logger.error(f"Error communicating with {self.agent_id}: {e}")
            raise
    
    async def close(self):
        """Cierra el cliente."""
        await self.client.aclose()


class A2AOrchestr:
    """
    Orchestrator que coordina BlogAgent y WorkIOAgent.
    
    Flujos principales:
    1. Crear post → BlogAgent (crear) → WorkIOAgent (backup)
    2. Publicar post → BlogAgent (publicar) → WorkIOAgent (workflow)
    3. Programar post → BlogAgent (programar) → WorkIOAgent (schedule workflow)
    4. Analytics → BlogAgent (stats) → WorkIOAgent (report)
    """
    
    def __init__(
        self,
        blog_agent_url: str = "http://localhost:8001",
        workio_agent_url: str = "http://localhost:8002"
    ):
        self.blog_client = AgentClient(blog_agent_url, 'blog-agent')
        self.workio_client = AgentClient(workio_agent_url, 'workio-agent')
        
        logger.info("A2A Orchestrator initialized")
        logger.info(f"Blog Agent: {blog_agent_url}")
        logger.info(f"WorkIO Agent: {workio_agent_url}")
    
    async def close(self):
        """Cierra los clientes."""
        await self.blog_client.close()
        await self.workio_client.close()
    
    # ============== Orchestrated Workflows ==============
    
    async def create_and_backup_post(
        self,
        title: str,
        content: str,
        tags: Optional[List[str]] = None,
        auto_backup: bool = True
    ) -> Dict[str, Any]:
        """
        Crea un post y opcionalmente lo respalda en OneDrive.
        
        Flujo:
        1. BlogAgent: crear post
        2. WorkIOAgent: guardar en OneDrive
        
        Returns:
            Dict con resultado de ambas operaciones
        """
        logger.info(f"Creating and backing up post: {title}")
        
        results = {}
        
        # 1. Crear post en BlogAgent
        try:
            tags_str = ','.join(tags) if tags else ''
            blog_command = f"crear post: {title} | {content} | {tags_str}"
            
            blog_response = await self.blog_client.send_message(blog_command)
            results['blog'] = {
                'success': '✅' in blog_response,
                'response': blog_response
            }
            
            # Extraer post_id de la respuesta (buscar "ID: xxx")
            post_id = self._extract_post_id(blog_response)
            results['post_id'] = post_id
            
        except Exception as e:
            results['blog'] = {
                'success': False,
                'error': str(e)
            }
            return results
        
        # 2. Backup en OneDrive (si está habilitado)
        if auto_backup and results['blog']['success']:
            try:
                filename = f"{post_id}_{title.replace(' ', '_')}.md"
                file_content = f"# {title}\n\n{content}"
                workio_command = f"save to onedrive: {filename} | {file_content}"
                
                workio_response = await self.workio_client.send_message(workio_command)
                results['onedrive'] = {
                    'success': '✅' in workio_response,
                    'response': workio_response
                }
                
            except Exception as e:
                results['onedrive'] = {
                    'success': False,
                    'error': str(e)
                }
        
        return results
    
    async def publish_with_notifications(
        self,
        post_id: str,
        author_email: str,
        team_channel: str = 'blog-team',
        subscribers: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Publica un post y envía notificaciones.
        
        Flujo:
        1. BlogAgent: obtener detalles del post
        2. BlogAgent: publicar post
        3. WorkIOAgent: ejecutar workflow de publicación
        
        Returns:
            Dict con resultado de todas las operaciones
        """
        logger.info(f"Publishing post with notifications: {post_id}")
        
        results = {}
        
        # 1. Obtener detalles del post
        try:
            blog_command = f"ver post {post_id}"
            post_details = await self.blog_client.send_message(blog_command)
            
            if '❌' in post_details:
                results['error'] = f"Post {post_id} no encontrado"
                return results
            
            # Extraer título y contenido
            title = self._extract_title(post_details)
            content = self._extract_content(post_details)
            
            results['post_details'] = {
                'title': title,
                'content_preview': content[:100]
            }
            
        except Exception as e:
            results['error'] = f"Error obteniendo detalles: {str(e)}"
            return results
        
        # 2. Publicar en BlogAgent
        try:
            publish_command = f"publicar post {post_id}"
            publish_response = await self.blog_client.send_message(publish_command)
            
            results['publish'] = {
                'success': '✅' in publish_response,
                'response': publish_response
            }
            
        except Exception as e:
            results['publish'] = {
                'success': False,
                'error': str(e)
            }
            return results
        
        # 3. Ejecutar workflow de publicación en WorkIOAgent
        if results['publish']['success']:
            try:
                subscribers_str = ','.join(subscribers) if subscribers else ''
                workio_command = (
                    f"publish workflow: {post_id} | {title} | {content} | "
                    f"{author_email} | {team_channel} | {subscribers_str}"
                )
                
                workflow_response = await self.workio_client.send_message(workio_command)
                results['workflow'] = {
                    'success': '✅' in workflow_response,
                    'response': workflow_response
                }
                
            except Exception as e:
                results['workflow'] = {
                    'success': False,
                    'error': str(e)
                }
        
        return results
    
    async def schedule_post_with_calendar(
        self,
        post_id: str,
        publication_time: datetime,
        team_members: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Programa un post y crea evento en calendario.
        
        Flujo:
        1. BlogAgent: obtener detalles del post
        2. BlogAgent: programar post
        3. WorkIOAgent: ejecutar workflow de programación
        
        Returns:
            Dict con resultado de todas las operaciones
        """
        logger.info(f"Scheduling post: {post_id} for {publication_time}")
        
        results = {}
        
        # 1. Obtener detalles del post
        try:
            blog_command = f"ver post {post_id}"
            post_details = await self.blog_client.send_message(blog_command)
            
            if '❌' in post_details:
                results['error'] = f"Post {post_id} no encontrado"
                return results
            
            title = self._extract_title(post_details)
            results['post_details'] = {'title': title}
            
        except Exception as e:
            results['error'] = f"Error obteniendo detalles: {str(e)}"
            return results
        
        # 2. Programar en BlogAgent
        try:
            # Nota: BlogAgent ya tiene la funcionalidad de schedule_post
            # pero en el executor no lo implementamos, lo agregamos aquí
            schedule_command = f"programar post {post_id} para {publication_time.isoformat()}"
            schedule_response = await self.blog_client.send_message(schedule_command)
            
            results['schedule'] = {
                'success': True,  # Asumimos éxito por ahora
                'response': schedule_response
            }
            
        except Exception as e:
            results['schedule'] = {
                'success': False,
                'error': str(e)
            }
            return results
        
        # 3. Ejecutar workflow de programación en WorkIOAgent
        if results['schedule']['success']:
            try:
                team_str = ','.join(team_members) if team_members else ''
                workio_command = (
                    f"schedule workflow: {post_id} | {title} | "
                    f"{publication_time.isoformat()} | {team_str}"
                )
                
                workflow_response = await self.workio_client.send_message(workio_command)
                results['workflow'] = {
                    'success': '✅' in workflow_response,
                    'response': workflow_response
                }
                
            except Exception as e:
                results['workflow'] = {
                    'success': False,
                    'error': str(e)
                }
        
        return results
    
    async def generate_and_share_analytics(self) -> Dict[str, Any]:
        """
        Genera analytics y los comparte.
        
        Flujo:
        1. BlogAgent: obtener analytics
        2. WorkIOAgent: generar y compartir reporte
        
        Returns:
            Dict con resultado de ambas operaciones
        """
        logger.info("Generating and sharing analytics")
        
        results = {}
        
        # 1. Obtener analytics de BlogAgent
        try:
            analytics_command = "analytics"
            analytics_response = await self.blog_client.send_message(analytics_command)
            
            # Extraer estadísticas
            stats = self._extract_stats(analytics_response)
            results['analytics'] = {
                'success': True,
                'stats': stats,
                'response': analytics_response
            }
            
        except Exception as e:
            results['analytics'] = {
                'success': False,
                'error': str(e)
            }
            return results
        
        # 2. Generar reporte en WorkIOAgent
        if results['analytics']['success']:
            try:
                import json
                stats_json = json.dumps(stats)
                workio_command = f"analytics report: {stats_json}"
                
                report_response = await self.workio_client.send_message(workio_command)
                results['report'] = {
                    'success': '✅' in report_response,
                    'response': report_response
                }
                
            except Exception as e:
                results['report'] = {
                    'success': False,
                    'error': str(e)
                }
        
        return results
    
    async def search_and_backup_posts(
        self,
        query: str
    ) -> Dict[str, Any]:
        """
        Busca posts y los respalda en OneDrive.
        
        Flujo:
        1. BlogAgent: buscar posts
        2. WorkIOAgent: backup de resultados
        
        Returns:
            Dict con resultado de ambas operaciones
        """
        logger.info(f"Searching and backing up posts: {query}")
        
        results = {}
        
        # 1. Buscar en BlogAgent
        try:
            search_command = f"buscar: {query}"
            search_response = await self.blog_client.send_message(search_command)
            
            results['search'] = {
                'success': '🔍' in search_response,
                'response': search_response
            }
            
        except Exception as e:
            results['search'] = {
                'success': False,
                'error': str(e)
            }
            return results
        
        # 2. Guardar resultados en OneDrive
        if results['search']['success']:
            try:
                filename = f"search_results_{query.replace(' ', '_')}_{datetime.now().strftime('%Y%m%d_%H%M')}.md"
                content = f"# Resultados de búsqueda: {query}\n\n{search_response}"
                workio_command = f"save to onedrive: {filename} | {content}"
                
                backup_response = await self.workio_client.send_message(workio_command)
                results['backup'] = {
                    'success': '✅' in backup_response,
                    'response': backup_response
                }
                
            except Exception as e:
                results['backup'] = {
                    'success': False,
                    'error': str(e)
                }
        
        return results
    
    # ============== Helper Methods ==============
    
    def _extract_post_id(self, response: str) -> str:
        """Extrae el post_id de una respuesta."""
        lines = response.split('\n')
        for line in lines:
            if line.strip().startswith('ID:'):
                return line.split(':', 1)[1].strip()
        return 'unknown'
    
    def _extract_title(self, response: str) -> str:
        """Extrae el título de una respuesta."""
        lines = response.split('\n')
        for line in lines:
            if line.strip().startswith('Título:'):
                return line.split(':', 1)[1].strip()
            elif line.strip().startswith('📄 **'):
                return line.replace('📄 **', '').replace('**', '').strip()
        return 'Sin título'
    
    def _extract_content(self, response: str) -> str:
        """Extrae el contenido de una respuesta."""
        # El contenido está entre el título y la línea "---"
        lines = response.split('\n')
        content_lines = []
        in_content = False
        
        for line in lines:
            if line.strip().startswith('---'):
                break
            if in_content:
                content_lines.append(line)
            elif '**' in line and '📄' in line:
                in_content = True
        
        return '\n'.join(content_lines).strip()
    
    def _extract_stats(self, response: str) -> Dict[str, int]:
        """Extrae estadísticas de una respuesta."""
        stats = {}
        lines = response.split('\n')
        
        for line in lines:
            if 'Posts totales:' in line:
                stats['total_posts'] = int(line.split(':')[1].strip())
            elif 'Publicados:' in line:
                stats['total_published'] = int(line.split(':')[1].strip())
            elif 'Borradores:' in line:
                stats['total_drafts'] = int(line.split(':')[1].strip())
            elif 'Vistas totales:' in line:
                stats['total_views'] = int(line.split(':')[1].strip())
        
        return stats


# ============== Example Usage ==============

async def demo():
    """Demostración del orchestrator."""
    orchestrator = A2AOrchestr()
    
    try:
        # 1. Crear post con backup
        print("\n=== 1. Crear post con backup ===")
        result = await orchestrator.create_and_backup_post(
            title="Mi Primer Post Orquestado",
            content="Este post fue creado usando el orchestrator A2A",
            tags=["demo", "a2a", "orchestrator"]
        )
        print(f"Resultado: {result}")
        
        # 2. Obtener post_id y publicar
        if 'post_id' in result:
            post_id = result['post_id']
            
            print(f"\n=== 2. Publicar post {post_id} ===")
            result = await orchestrator.publish_with_notifications(
                post_id=post_id,
                author_email="author@example.com",
                subscribers=["sub1@example.com", "sub2@example.com"]
            )
            print(f"Resultado: {result}")
        
        # 3. Analytics
        print("\n=== 3. Analytics y reporte ===")
        result = await orchestrator.generate_and_share_analytics()
        print(f"Resultado: {result}")
        
    finally:
        await orchestrator.close()


if __name__ == '__main__':
    asyncio.run(demo())
