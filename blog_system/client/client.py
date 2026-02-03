"""
Blog System Client - Cliente para interactuar con el sistema de blog.

Este cliente permite interactuar con el orchestrator y los agentes
de manera simple y directa.
"""
import asyncio
import sys
from datetime import datetime, timedelta
from typing import Optional, List

import httpx

sys.path.append('/home/fadoua/repos/github/a2a-samples')
from blog_system.orchestrator.orchestrator import A2AOrchestr


class BlogSystemClient:
    """Cliente para el sistema de blog."""
    
    def __init__(
        self,
        blog_agent_url: str = "http://localhost:8001",
        workio_agent_url: str = "http://localhost:8002"
    ):
        self.orchestrator = A2AOrchestr(blog_agent_url, workio_agent_url)
        print("✅ Blog System Client inicializado")
        print(f"📝 Blog Agent: {blog_agent_url}")
        print(f"🔧 WorkIO Agent: {workio_agent_url}")
    
    async def close(self):
        """Cierra el cliente."""
        await self.orchestrator.close()
    
    # ============== High-Level Operations ==============
    
    async def create_post(
        self,
        title: str,
        content: str,
        tags: Optional[List[str]] = None,
        auto_backup: bool = True
    ):
        """Crea un post y opcionalmente lo respalda."""
        print(f"\n📝 Creando post: {title}")
        
        result = await self.orchestrator.create_and_backup_post(
            title=title,
            content=content,
            tags=tags,
            auto_backup=auto_backup
        )
        
        self._print_result("Crear Post", result)
        return result
    
    async def publish_post(
        self,
        post_id: str,
        author_email: str,
        team_channel: str = 'blog-team',
        subscribers: Optional[List[str]] = None
    ):
        """Publica un post con notificaciones completas."""
        print(f"\n🚀 Publicando post: {post_id}")
        
        result = await self.orchestrator.publish_with_notifications(
            post_id=post_id,
            author_email=author_email,
            team_channel=team_channel,
            subscribers=subscribers
        )
        
        self._print_result("Publicar Post", result)
        return result
    
    async def schedule_post(
        self,
        post_id: str,
        publication_time: datetime,
        team_members: Optional[List[str]] = None
    ):
        """Programa un post para publicación futura."""
        print(f"\n📅 Programando post: {post_id} para {publication_time}")
        
        result = await self.orchestrator.schedule_post_with_calendar(
            post_id=post_id,
            publication_time=publication_time,
            team_members=team_members
        )
        
        self._print_result("Programar Post", result)
        return result
    
    async def get_analytics(self):
        """Obtiene y comparte analytics del blog."""
        print("\n📊 Generando analytics...")
        
        result = await self.orchestrator.generate_and_share_analytics()
        
        self._print_result("Analytics", result)
        return result
    
    async def search_posts(self, query: str):
        """Busca posts y los respalda."""
        print(f"\n🔍 Buscando: {query}")
        
        result = await self.orchestrator.search_and_backup_posts(query)
        
        self._print_result("Búsqueda", result)
        return result
    
    # ============== Direct Agent Communication ==============
    
    async def list_posts(self, status: Optional[str] = None):
        """Lista posts directamente desde BlogAgent."""
        print("\n📚 Listando posts...")
        
        command = "listar posts"
        if status:
            command += f" {status}"
        
        response = await self.orchestrator.blog_client.send_message(command)
        print(response)
        return response
    
    async def view_post(self, post_id: str):
        """Ve detalles de un post."""
        print(f"\n👁️ Viendo post: {post_id}")
        
        response = await self.orchestrator.blog_client.send_message(f"ver post {post_id}")
        print(response)
        return response
    
    async def edit_post(
        self,
        post_id: str,
        title: Optional[str] = None,
        content: Optional[str] = None
    ):
        """Edita un post."""
        print(f"\n✏️ Editando post: {post_id}")
        
        updates = []
        if title:
            updates.append(title)
        if content:
            updates.append(content)
        
        command = f"editar post {post_id}: {' | '.join(updates)}"
        response = await self.orchestrator.blog_client.send_message(command)
        print(response)
        return response
    
    async def delete_post(self, post_id: str):
        """Elimina un post."""
        print(f"\n🗑️ Eliminando post: {post_id}")
        
        response = await self.orchestrator.blog_client.send_message(f"eliminar post {post_id}")
        print(response)
        return response
    
    async def recent_posts(self):
        """Obtiene posts recientes."""
        print("\n🆕 Posts recientes...")
        
        response = await self.orchestrator.blog_client.send_message("posts recientes")
        print(response)
        return response
    
    async def popular_posts(self):
        """Obtiene posts populares."""
        print("\n🔥 Posts populares...")
        
        response = await self.orchestrator.blog_client.send_message("posts populares")
        print(response)
        return response
    
    # ============== WorkIO Operations ==============
    
    async def list_onedrive_files(self):
        """Lista archivos en OneDrive."""
        print("\n📁 Archivos en OneDrive...")
        
        response = await self.orchestrator.workio_client.send_message("list onedrive files")
        print(response)
        return response
    
    async def upcoming_events(self):
        """Lista eventos próximos."""
        print("\n📅 Eventos próximos...")
        
        response = await self.orchestrator.workio_client.send_message("upcoming events")
        print(response)
        return response
    
    async def send_team_notification(
        self,
        channel: str,
        message: str,
        title: Optional[str] = None
    ):
        """Envía notificación a Teams."""
        print(f"\n📢 Enviando notificación a {channel}...")
        
        command = f"notify teams: {channel} | {message}"
        if title:
            command += f" | {title}"
        
        response = await self.orchestrator.workio_client.send_message(command)
        print(response)
        return response
    
    # ============== Helper Methods ==============
    
    def _print_result(self, operation: str, result: dict):
        """Imprime resultado de una operación."""
        print(f"\n{'=' * 60}")
        print(f"Resultado de: {operation}")
        print(f"{'=' * 60}")
        
        for key, value in result.items():
            if isinstance(value, dict):
                print(f"\n{key.upper()}:")
                for k, v in value.items():
                    if k == 'response':
                        # Acortar respuestas largas
                        response = str(v)
                        if len(response) > 200:
                            response = response[:200] + "..."
                        print(f"  {k}: {response}")
                    else:
                        print(f"  {k}: {v}")
            else:
                print(f"{key}: {value}")
        
        print(f"{'=' * 60}\n")


# ============== Demo Scenarios ==============

async def demo_complete_workflow():
    """Demostración de workflow completo."""
    client = BlogSystemClient()
    
    try:
        print("\n" + "=" * 80)
        print("DEMO: Workflow Completo del Blog System")
        print("=" * 80)
        
        # 1. Crear post
        print("\n--- PASO 1: Crear Post con Backup ---")
        create_result = await client.create_post(
            title="Introducción a A2A y MCP",
            content="""
Este es un post de ejemplo que demuestra la integración de A2A y MCP.

A2A (Agent-to-Agent) permite la comunicación entre agentes inteligentes,
mientras que MCP (Model Context Protocol) proporciona herramientas y
contexto para modelos de lenguaje.

En este sistema, usamos:
- BlogAgent para operaciones de blog
- WorkIOAgent para integración con Microsoft 365
- Orchestrator para coordinar ambos

¡Es una combinación poderosa!
""",
            tags=["a2a", "mcp", "tutorial", "microsoft365"],
            auto_backup=True
        )
        
        await asyncio.sleep(2)
        
        # Extraer post_id
        post_id = create_result.get('post_id', 'unknown')
        
        if post_id != 'unknown':
            # 2. Ver el post creado
            print("\n--- PASO 2: Ver Post Creado ---")
            await client.view_post(post_id)
            await asyncio.sleep(2)
            
            # 3. Editar el post
            print("\n--- PASO 3: Editar Post ---")
            await client.edit_post(
                post_id=post_id,
                content="Contenido actualizado con más información sobre A2A y MCP..."
            )
            await asyncio.sleep(2)
            
            # 4. Publicar con notificaciones
            print("\n--- PASO 4: Publicar con Notificaciones ---")
            await client.publish_post(
                post_id=post_id,
                author_email="fadoua@example.com",
                team_channel="blog-team",
                subscribers=["subscriber1@example.com", "subscriber2@example.com"]
            )
            await asyncio.sleep(2)
        
        # 5. Listar posts
        print("\n--- PASO 5: Listar Posts Publicados ---")
        await client.list_posts(status='published')
        await asyncio.sleep(2)
        
        # 6. Posts populares
        print("\n--- PASO 6: Ver Posts Populares ---")
        await client.popular_posts()
        await asyncio.sleep(2)
        
        # 7. Analytics
        print("\n--- PASO 7: Analytics y Reporte ---")
        await client.get_analytics()
        await asyncio.sleep(2)
        
        # 8. Buscar posts
        print("\n--- PASO 8: Buscar Posts ---")
        await client.search_posts("A2A")
        await asyncio.sleep(2)
        
        # 9. Ver archivos en OneDrive
        print("\n--- PASO 9: Archivos en OneDrive ---")
        await client.list_onedrive_files()
        await asyncio.sleep(2)
        
        # 10. Eventos próximos
        print("\n--- PASO 10: Eventos en Calendario ---")
        await client.upcoming_events()
        
        print("\n" + "=" * 80)
        print("✅ DEMO COMPLETADO!")
        print("=" * 80)
        
    except Exception as e:
        print(f"\n❌ Error en demo: {e}")
    
    finally:
        await client.close()


async def demo_schedule_workflow():
    """Demostración de programación de posts."""
    client = BlogSystemClient()
    
    try:
        print("\n" + "=" * 80)
        print("DEMO: Programar Post para Publicación Futura")
        print("=" * 80)
        
        # 1. Crear post
        print("\n--- Crear Post ---")
        result = await client.create_post(
            title="Post Programado: Novedades de Enero",
            content="Este post se publicará automáticamente en la fecha programada.",
            tags=["programado", "enero", "novedades"]
        )
        
        post_id = result.get('post_id', 'unknown')
        
        if post_id != 'unknown':
            # 2. Programar publicación para dentro de 1 día
            print("\n--- Programar Publicación ---")
            publication_time = datetime.now() + timedelta(days=1)
            
            await client.schedule_post(
                post_id=post_id,
                publication_time=publication_time,
                team_members=["fadoua@example.com", "team@example.com"]
            )
            
            # 3. Ver eventos
            print("\n--- Ver Eventos Programados ---")
            await client.upcoming_events()
        
        print("\n✅ Demo de programación completado!")
        
    finally:
        await client.close()


async def interactive_mode():
    """Modo interactivo del cliente."""
    client = BlogSystemClient()
    
    print("\n" + "=" * 80)
    print("Blog System - Modo Interactivo")
    print("=" * 80)
    print("\nComandos disponibles:")
    print("  create - Crear post")
    print("  list - Listar posts")
    print("  view - Ver post")
    print("  publish - Publicar post")
    print("  search - Buscar posts")
    print("  analytics - Ver analytics")
    print("  onedrive - Ver archivos OneDrive")
    print("  events - Ver eventos")
    print("  quit - Salir")
    print("\n" + "=" * 80)
    
    try:
        while True:
            command = input("\n> ").strip().lower()
            
            if command == 'quit' or command == 'exit':
                break
            
            elif command == 'create':
                title = input("Título: ")
                content = input("Contenido: ")
                tags_input = input("Tags (separados por coma): ")
                tags = [t.strip() for t in tags_input.split(',')] if tags_input else None
                
                await client.create_post(title, content, tags)
            
            elif command == 'list':
                status = input("Estado (published/draft/enter para todos): ").strip()
                await client.list_posts(status if status else None)
            
            elif command == 'view':
                post_id = input("Post ID: ")
                await client.view_post(post_id)
            
            elif command == 'publish':
                post_id = input("Post ID: ")
                author = input("Email del autor: ")
                subs = input("Suscriptores (separados por coma): ")
                subscribers = [s.strip() for s in subs.split(',')] if subs else None
                
                await client.publish_post(post_id, author, subscribers=subscribers)
            
            elif command == 'search':
                query = input("Búsqueda: ")
                await client.search_posts(query)
            
            elif command == 'analytics':
                await client.get_analytics()
            
            elif command == 'onedrive':
                await client.list_onedrive_files()
            
            elif command == 'events':
                await client.upcoming_events()
            
            else:
                print("❌ Comando no reconocido")
    
    finally:
        await client.close()
        print("\n👋 ¡Hasta luego!")


async def main():
    """Función principal."""
    if len(sys.argv) > 1:
        mode = sys.argv[1]
        
        if mode == 'demo':
            await demo_complete_workflow()
        elif mode == 'schedule':
            await demo_schedule_workflow()
        elif mode == 'interactive':
            await interactive_mode()
        else:
            print(f"❌ Modo desconocido: {mode}")
            print("Modos disponibles: demo, schedule, interactive")
    else:
        print("Blog System Client")
        print("\nUso:")
        print("  python client.py demo         - Ejecutar demo completo")
        print("  python client.py schedule     - Demo de programación")
        print("  python client.py interactive  - Modo interactivo")


if __name__ == '__main__':
    asyncio.run(main())
