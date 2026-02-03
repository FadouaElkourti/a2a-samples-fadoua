"""
Blog Agent Executor - Implementación A2A del Blog Agent.
"""
import json
import logging
from uuid import uuid4
from datetime import datetime

from a2a.server.agent_execution import AgentExecutor, RequestContext
from a2a.server.events import EventQueue
from a2a.types import Part, TextPart, TaskState, Task, TaskStatus, Message
from a2a.utils import get_message_text, new_agent_text_message

from .agent import BlogAgent


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class BlogAgentExecutor(AgentExecutor):
    """
    Executor que conecta BlogAgent con el protocolo A2A.
    
    Maneja comandos como:
    - "crear post: título | contenido | tags"
    - "editar post <id>: nuevo título | nuevo contenido"
    - "publicar post <id>"
    - "listar posts"
    - "buscar: query"
    - "analytics"
    """
    
    def __init__(self):
        self.agent = BlogAgent()
    
    async def execute(
        self,
        context: RequestContext,
        event_queue: EventQueue,
    ) -> None:
        """Ejecuta comandos del blog."""
        user_message = get_message_text(context.message) if context.message else ""
        
        logger.info(f"Processing blog command: {user_message}")
        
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
        
        # Comando: crear post
        if command_lower.startswith('crear post'):
            return await self._handle_create_post(command)
        
        # Comando: editar post
        elif command_lower.startswith('editar post'):
            return await self._handle_edit_post(command)
        
        # Comando: eliminar post
        elif command_lower.startswith('eliminar post'):
            return await self._handle_delete_post(command)
        
        # Comando: publicar post
        elif command_lower.startswith('publicar post'):
            return await self._handle_publish_post(command)
        
        # Comando: listar posts
        elif command_lower.startswith('listar'):
            return await self._handle_list_posts(command)
        
        # Comando: buscar
        elif command_lower.startswith('buscar'):
            return await self._handle_search(command)
        
        # Comando: ver post
        elif command_lower.startswith('ver post'):
            return await self._handle_get_post(command)
        
        # Comando: analytics
        elif 'analytic' in command_lower or 'estadistic' in command_lower:
            return await self._handle_analytics()
        
        # Comando: posts recientes
        elif 'reciente' in command_lower:
            return await self._handle_recent_posts()
        
        # Comando: posts populares
        elif 'popular' in command_lower:
            return await self._handle_popular_posts()
        
        # Comando desconocido
        else:
            return self._get_help_message()
    
    async def _handle_create_post(self, command: str) -> str:
        """Maneja: crear post: título | contenido | tags"""
        try:
            # Extraer datos del comando
            parts = command.split(':', 1)[1].strip().split('|')
            
            if len(parts) < 2:
                return "❌ Formato incorrecto. Usa: crear post: título | contenido | tag1,tag2"
            
            title = parts[0].strip()
            content = parts[1].strip()
            tags = []
            if len(parts) > 2:
                tags = [t.strip() for t in parts[2].split(',')]
            
            # Crear post
            post = await self.agent.create_post(
                title=title,
                content=content,
                author_id='default-author',  # En producción vendría del contexto
                tags=tags,
                status='draft'
            )
            
            return f"""
✅ Post creado exitosamente!

📝 **Detalles del Post**
ID: {post.id}
Título: {post.title}
Estado: {post.status}
Tags: {', '.join(post.tags) if post.tags else 'ninguno'}
Creado: {post.created_at.strftime('%Y-%m-%d %H:%M')}

💡 Usa "publicar post {post.id}" para publicarlo
"""
        except Exception as e:
            return f"❌ Error creando post: {str(e)}"
    
    async def _handle_edit_post(self, command: str) -> str:
        """Maneja: editar post <id>: nuevo título | nuevo contenido"""
        try:
            # Extraer ID y datos
            parts = command.split(':', 1)
            post_id = parts[0].split()[-1].strip()
            
            if len(parts) < 2:
                return f"❌ Formato incorrecto. Usa: editar post {post_id}: nuevo título | nuevo contenido"
            
            updates = parts[1].strip().split('|')
            title = updates[0].strip() if len(updates) > 0 else None
            content = updates[1].strip() if len(updates) > 1 else None
            
            # Editar post
            post = await self.agent.edit_post(
                post_id=post_id,
                title=title,
                content=content
            )
            
            if not post:
                return f"❌ Post {post_id} no encontrado"
            
            return f"""
✅ Post actualizado!

📝 **Detalles del Post**
ID: {post.id}
Título: {post.title}
Estado: {post.status}
Actualizado: {post.updated_at.strftime('%Y-%m-%d %H:%M')}
"""
        except Exception as e:
            return f"❌ Error editando post: {str(e)}"
    
    async def _handle_delete_post(self, command: str) -> str:
        """Maneja: eliminar post <id>"""
        try:
            post_id = command.split()[-1].strip()
            success = await self.agent.delete_post(post_id)
            
            if success:
                return f"✅ Post {post_id} eliminado exitosamente"
            else:
                return f"❌ Post {post_id} no encontrado"
        except Exception as e:
            return f"❌ Error eliminando post: {str(e)}"
    
    async def _handle_publish_post(self, command: str) -> str:
        """Maneja: publicar post <id>"""
        try:
            post_id = command.split()[-1].strip()
            post = await self.agent.publish_post(post_id)
            
            if not post:
                return f"❌ Post {post_id} no encontrado"
            
            return f"""
🚀 Post publicado!

📝 **Detalles del Post**
ID: {post.id}
Título: {post.title}
Publicado: {post.published_at.strftime('%Y-%m-%d %H:%M')}
Vistas: {post.views}
"""
        except Exception as e:
            return f"❌ Error publicando post: {str(e)}"
    
    async def _handle_list_posts(self, command: str) -> str:
        """Maneja: listar posts [published|draft]"""
        try:
            # Determinar filtro de estado
            status = None
            if 'published' in command.lower() or 'publicado' in command.lower():
                status = 'published'
            elif 'draft' in command.lower() or 'borrador' in command.lower():
                status = 'draft'
            
            posts = await self.agent.list_posts(status=status, limit=10)
            
            if not posts:
                return "📭 No hay posts para mostrar"
            
            result = f"📚 **Lista de Posts** ({len(posts)} encontrados)\n\n"
            
            for i, post in enumerate(posts, 1):
                result += f"{i}. **{post.title}**\n"
                result += f"   ID: {post.id}\n"
                result += f"   Estado: {post.status}\n"
                result += f"   Vistas: {post.views}\n"
                result += f"   Creado: {post.created_at.strftime('%Y-%m-%d')}\n"
                if post.tags:
                    result += f"   Tags: {', '.join(post.tags)}\n"
                result += "\n"
            
            return result
        except Exception as e:
            return f"❌ Error listando posts: {str(e)}"
    
    async def _handle_search(self, command: str) -> str:
        """Maneja: buscar: query"""
        try:
            query = command.split(':', 1)[1].strip()
            posts = await self.agent.search_posts(query)
            
            if not posts:
                return f"🔍 No se encontraron posts para '{query}'"
            
            result = f"🔍 **Resultados de búsqueda para '{query}'** ({len(posts)} encontrados)\n\n"
            
            for i, post in enumerate(posts[:5], 1):
                result += f"{i}. **{post.title}**\n"
                result += f"   ID: {post.id}\n"
                result += f"   Preview: {post.content[:100]}...\n"
                result += f"   Estado: {post.status} | Vistas: {post.views}\n\n"
            
            return result
        except Exception as e:
            return f"❌ Error en búsqueda: {str(e)}"
    
    async def _handle_get_post(self, command: str) -> str:
        """Maneja: ver post <id>"""
        try:
            post_id = command.split()[-1].strip()
            post = await self.agent.get_post(post_id)
            
            if not post:
                return f"❌ Post {post_id} no encontrado"
            
            return f"""
📄 **{post.title}**

{post.content}

---
📊 **Información**
ID: {post.id}
Autor: {post.author_id}
Estado: {post.status}
Vistas: {post.views}
Tags: {', '.join(post.tags) if post.tags else 'ninguno'}
Creado: {post.created_at.strftime('%Y-%m-%d %H:%M')}
Actualizado: {post.updated_at.strftime('%Y-%m-%d %H:%M')}
"""
        except Exception as e:
            return f"❌ Error obteniendo post: {str(e)}"
    
    async def _handle_analytics(self) -> str:
        """Maneja: analytics"""
        try:
            stats = await self.agent.get_analytics()
            
            return f"""
📊 **Estadísticas del Blog**

📝 Posts totales: {stats['total_posts']}
🚀 Publicados: {stats['total_published']}
📋 Borradores: {stats['total_drafts']}
👀 Vistas totales: {stats['total_views']}
"""
        except Exception as e:
            return f"❌ Error obteniendo analytics: {str(e)}"
    
    async def _handle_recent_posts(self) -> str:
        """Maneja: posts recientes"""
        try:
            posts = await self.agent.get_recent_posts(limit=5)
            
            if not posts:
                return "📭 No hay posts publicados recientes"
            
            result = "🆕 **Posts Recientes**\n\n"
            
            for i, post in enumerate(posts, 1):
                result += f"{i}. **{post.title}**\n"
                result += f"   ID: {post.id} | Vistas: {post.views}\n"
                result += f"   Publicado: {post.published_at.strftime('%Y-%m-%d %H:%M')}\n\n"
            
            return result
        except Exception as e:
            return f"❌ Error obteniendo posts recientes: {str(e)}"
    
    async def _handle_popular_posts(self) -> str:
        """Maneja: posts populares"""
        try:
            posts = await self.agent.get_popular_posts(limit=5)
            
            if not posts:
                return "📭 No hay posts disponibles"
            
            result = "🔥 **Posts Más Populares**\n\n"
            
            for i, post in enumerate(posts, 1):
                result += f"{i}. **{post.title}**\n"
                result += f"   ID: {post.id}\n"
                result += f"   👀 {post.views} vistas\n"
                result += f"   Estado: {post.status}\n\n"
            
            return result
        except Exception as e:
            return f"❌ Error obteniendo posts populares: {str(e)}"
    
    def _get_help_message(self) -> str:
        """Retorna mensaje de ayuda."""
        return """
📚 **Comandos Disponibles del Blog Agent**

**Crear y Editar:**
• `crear post: título | contenido | tag1,tag2`
• `editar post <id>: nuevo título | nuevo contenido`
• `eliminar post <id>`

**Publicación:**
• `publicar post <id>`

**Consultas:**
• `listar posts [published|draft]`
• `buscar: query`
• `ver post <id>`

**Estadísticas:**
• `analytics` - Estadísticas generales
• `posts recientes` - Últimos publicados
• `posts populares` - Más vistos

**Ejemplos:**
```
crear post: Mi Primer Post | Este es el contenido | tutorial,python
publicar post abc123
buscar: python
```
"""
    
    async def cancel(self, task_id: str) -> bool:
        """Cancela una tarea."""
        logger.info(f"Cancel requested for task {task_id}")
        return True
