"""
Blog Agent - Maneja todas las operaciones del blog.
Implementa A2A protocol para interoperabilidad.
"""
import asyncio
from datetime import datetime
from typing import Optional, List, Dict, Any
from uuid import uuid4
import json


class BlogPost:
    """Representa un post del blog."""
    
    def __init__(
        self,
        title: str,
        content: str,
        author_id: str,
        post_id: str = None,
        status: str = "draft",
        published_at: datetime = None,
        tags: List[str] = None,
        views: int = 0
    ):
        self.id = post_id or uuid4().hex
        self.title = title
        self.content = content
        self.author_id = author_id
        self.status = status
        self.published_at = published_at
        self.created_at = datetime.utcnow()
        self.updated_at = datetime.utcnow()
        self.tags = tags or []
        self.views = views
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'id': self.id,
            'title': self.title,
            'content': self.content,
            'author_id': self.author_id,
            'status': self.status,
            'published_at': self.published_at.isoformat() if self.published_at else None,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat(),
            'tags': self.tags,
            'views': self.views
        }


class BlogAgent:
    """
    Agent que maneja operaciones de blog.
    
    Skills:
    - create_post: Crea un nuevo post
    - edit_post: Edita un post existente
    - delete_post: Elimina un post
    - get_post: Obtiene un post por ID
    - list_posts: Lista posts con filtros
    - search_posts: Búsqueda full-text
    - publish_post: Publica un draft
    - get_analytics: Obtiene estadísticas
    """
    
    def __init__(self):
        # En producción, esto sería una base de datos real
        self.posts: Dict[str, BlogPost] = {}
        self.analytics: Dict[str, List[Dict]] = {}
    
    async def create_post(
        self,
        title: str,
        content: str,
        author_id: str,
        tags: List[str] = None,
        status: str = "draft"
    ) -> BlogPost:
        """Crea un nuevo post."""
        post = BlogPost(
            title=title,
            content=content,
            author_id=author_id,
            tags=tags,
            status=status
        )
        
        self.posts[post.id] = post
        
        # Log analytics
        await self._log_event(post.id, 'post_created', {
            'author_id': author_id,
            'status': status
        })
        
        return post
    
    async def edit_post(
        self,
        post_id: str,
        title: str = None,
        content: str = None,
        tags: List[str] = None
    ) -> Optional[BlogPost]:
        """Edita un post existente."""
        post = self.posts.get(post_id)
        if not post:
            return None
        
        if title:
            post.title = title
        if content:
            post.content = content
        if tags is not None:
            post.tags = tags
        
        post.updated_at = datetime.utcnow()
        
        # Log analytics
        await self._log_event(post_id, 'post_edited', {
            'updated_fields': [
                'title' if title else None,
                'content' if content else None,
                'tags' if tags else None
            ]
        })
        
        return post
    
    async def delete_post(self, post_id: str) -> bool:
        """Elimina un post."""
        if post_id in self.posts:
            post = self.posts[post_id]
            
            # Log antes de eliminar
            await self._log_event(post_id, 'post_deleted', {
                'author_id': post.author_id
            })
            
            del self.posts[post_id]
            return True
        return False
    
    async def get_post(self, post_id: str, increment_views: bool = True) -> Optional[BlogPost]:
        """Obtiene un post por ID."""
        post = self.posts.get(post_id)
        
        if post and increment_views:
            post.views += 1
            await self._log_event(post_id, 'post_viewed', {})
        
        return post
    
    async def list_posts(
        self,
        status: str = None,
        author_id: str = None,
        tags: List[str] = None,
        limit: int = 10,
        offset: int = 0
    ) -> List[BlogPost]:
        """Lista posts con filtros opcionales."""
        posts = list(self.posts.values())
        
        # Aplicar filtros
        if status:
            posts = [p for p in posts if p.status == status]
        if author_id:
            posts = [p for p in posts if p.author_id == author_id]
        if tags:
            posts = [p for p in posts if any(tag in p.tags for tag in tags)]
        
        # Ordenar por fecha de creación (más recientes primero)
        posts.sort(key=lambda p: p.created_at, reverse=True)
        
        # Paginación
        return posts[offset:offset + limit]
    
    async def search_posts(self, query: str) -> List[BlogPost]:
        """Búsqueda full-text en posts."""
        query_lower = query.lower()
        results = []
        
        for post in self.posts.values():
            # Buscar en título, contenido y tags
            if (query_lower in post.title.lower() or
                query_lower in post.content.lower() or
                any(query_lower in tag.lower() for tag in post.tags)):
                results.append(post)
        
        # Ordenar por relevancia (simplificado)
        results.sort(key=lambda p: p.created_at, reverse=True)
        
        return results
    
    async def publish_post(self, post_id: str) -> Optional[BlogPost]:
        """Publica un post (cambia de draft a published)."""
        post = self.posts.get(post_id)
        if not post:
            return None
        
        post.status = "published"
        post.published_at = datetime.utcnow()
        post.updated_at = datetime.utcnow()
        
        # Log analytics
        await self._log_event(post_id, 'post_published', {
            'author_id': post.author_id
        })
        
        return post
    
    async def schedule_post(self, post_id: str, publish_at: datetime) -> Optional[BlogPost]:
        """Programa un post para publicación futura."""
        post = self.posts.get(post_id)
        if not post:
            return None
        
        post.status = "scheduled"
        post.published_at = publish_at
        post.updated_at = datetime.utcnow()
        
        # Log analytics
        await self._log_event(post_id, 'post_scheduled', {
            'scheduled_for': publish_at.isoformat()
        })
        
        return post
    
    async def get_analytics(
        self,
        post_id: str = None,
        event_type: str = None
    ) -> Dict[str, Any]:
        """Obtiene estadísticas de posts."""
        if post_id:
            events = self.analytics.get(post_id, [])
            if event_type:
                events = [e for e in events if e['event_type'] == event_type]
            
            return {
                'post_id': post_id,
                'total_events': len(events),
                'events': events
            }
        else:
            # Estadísticas globales
            total_posts = len(self.posts)
            total_views = sum(p.views for p in self.posts.values())
            total_published = len([p for p in self.posts.values() if p.status == 'published'])
            
            return {
                'total_posts': total_posts,
                'total_views': total_views,
                'total_published': total_published,
                'total_drafts': total_posts - total_published
            }
    
    async def _log_event(self, post_id: str, event_type: str, metadata: Dict):
        """Log interno de eventos para analytics."""
        if post_id not in self.analytics:
            self.analytics[post_id] = []
        
        self.analytics[post_id].append({
            'event_type': event_type,
            'timestamp': datetime.utcnow().isoformat(),
            'metadata': metadata
        })
    
    async def get_recent_posts(self, limit: int = 5) -> List[BlogPost]:
        """Obtiene los posts más recientes publicados."""
        published_posts = [
            p for p in self.posts.values()
            if p.status == 'published'
        ]
        published_posts.sort(key=lambda p: p.published_at or p.created_at, reverse=True)
        return published_posts[:limit]
    
    async def get_popular_posts(self, limit: int = 5) -> List[BlogPost]:
        """Obtiene los posts más vistos."""
        posts = list(self.posts.values())
        posts.sort(key=lambda p: p.views, reverse=True)
        return posts[:limit]
    
    async def get_posts_by_tag(self, tag: str) -> List[BlogPost]:
        """Obtiene todos los posts con un tag específico."""
        return [p for p in self.posts.values() if tag in p.tags]
