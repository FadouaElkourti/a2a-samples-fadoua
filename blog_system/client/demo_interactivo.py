#!/usr/bin/env python3
"""
Blog System - Demo Interactivo Visual
Muestra paso a paso cómo funcionan los agentes A2A.
"""
import asyncio
from uuid import uuid4

import httpx
from a2a.client import A2ACardResolver, A2AClient
from a2a.types import (
    Message,
    MessageSendConfiguration,
    MessageSendParams,
    SendMessageRequest,
    TextPart,
    Task,
)


def print_header(text):
    """Imprime un encabezado visual."""
    print("\n" + "=" * 80)
    print(f"  {text}")
    print("=" * 80)


def print_step(number, text):
    """Imprime un paso."""
    print(f"\n🔹 PASO {number}: {text}")
    print("-" * 80)


def print_agent_info(name, url):
    """Imprime información del agente."""
    print(f"📡 Conectando a: {name}")
    print(f"   URL: {url}")


def print_sending(command):
    """Imprime el comando que se está enviando."""
    print(f"\n📤 ENVIANDO COMANDO:")
    print(f"   '{command}'")


def print_response(response):
    """Imprime la respuesta del agente."""
    print(f"\n📥 RESPUESTA DEL AGENTE:")
    print("   " + "─" * 76)
    for line in response.split('\n'):
        print(f"   {line}")
    print("   " + "─" * 76)


async def send_command(agent_url: str, agent_name: str, command: str) -> str:
    """Envía un comando a un agente y muestra el proceso."""
    print_agent_info(agent_name, agent_url)
    print_sending(command)
    
    try:
        async with httpx.AsyncClient(timeout=30) as httpx_client:
            # 1. Obtener Agent Card
            print(f"\n   ⚙️  Obteniendo información del agente...")
            card_resolver = A2ACardResolver(httpx_client, agent_url)
            card = await card_resolver.get_agent_card()
            print(f"   ✓ Agente encontrado: {card.name}")
            print(f"   ✓ Skills disponibles: {len(card.skills)}")
            
            # 2. Crear cliente A2A
            print(f"   ⚙️  Creando cliente A2A...")
            client = A2AClient(httpx_client, agent_card=card)
            
            # 3. Crear mensaje
            print(f"   ⚙️  Preparando mensaje...")
            message = Message(
                role='user',
                parts=[TextPart(text=command)],
                message_id=str(uuid4()),
            )
            
            # 4. Enviar mensaje
            print(f"   ⚙️  Enviando mensaje al agente...")
            payload = MessageSendParams(
                id=str(uuid4()),
                message=message,
                configuration=MessageSendConfiguration(
                    accepted_output_modes=['text'],
                ),
            )
            
            response = await client.send_message(
                SendMessageRequest(
                    id=str(uuid4()),
                    params=payload,
                )
            )
            
            # 5. Extraer respuesta
            print(f"   ⚙️  Procesando respuesta...")
            event = response.root.result
            
            if isinstance(event, Task):
                if event.status and event.status.message:
                    parts = event.status.message.parts
                    if parts and len(parts) > 0:
                        result = parts[0].root.text
                        print(f"   ✓ Respuesta recibida!")
                        return result
            
            return str(event)
    
    except Exception as e:
        error_msg = f"❌ Error: {str(e)}"
        print(f"\n   {error_msg}")
        return error_msg


async def demo_explicado():
    """Demo con explicaciones paso a paso."""
    print_header("🎓 DEMO EXPLICADO: Sistema de Blog con A2A")
    
    print("""
📖 ¿QUÉ ES ESTE SISTEMA?

Este es un sistema de blog que usa el protocolo A2A (Agent-to-Agent) para
que diferentes "agentes inteligentes" trabajen juntos:

1. 🗂️  BLOG AGENT (puerto 8001): Gestiona los posts del blog
   - Crear, editar, eliminar posts
   - Buscar y listar posts
   - Generar estadísticas

2. 🔧 WORKIO AGENT (puerto 8002): Integración con Microsoft 365
   - Guardar archivos en OneDrive
   - Enviar notificaciones a Teams
   - Enviar emails con Outlook
   - Crear eventos en Calendar

Los agentes NO se acceden con un navegador web. Se comunican usando
el protocolo A2A (similar a cómo funcionan las APIs).

Vamos a ver cómo funciona...
""")
    
    input("\n⏸️  Presiona ENTER para comenzar...")
    
    # ========== PASO 1: Crear un post ==========
    print_step(1, "CREAR UN POST DE BLOG")
    print("""
Vamos a pedirle al Blog Agent que cree un post nuevo.
El comando tiene este formato:
  crear post: título | contenido | tags
""")
    
    input("⏸️  Presiona ENTER para crear el post...")
    
    response = await send_command(
        "http://localhost:8001",
        "Blog Agent",
        "crear post: ¿Cómo funciona A2A? | A2A es un protocolo que permite que agentes inteligentes se comuniquen entre sí | a2a,tutorial,explicacion"
    )
    print_response(response)
    
    # Extraer el ID del post
    post_id = None
    for line in response.split('\n'):
        if line.strip().startswith('ID:'):
            post_id = line.split(':', 1)[1].strip()
            break
    
    if not post_id:
        print("\n⚠️  No se pudo extraer el ID del post")
        return
    
    print(f"\n💡 POST CREADO CON ID: {post_id}")
    input("\n⏸️  Presiona ENTER para continuar...")
    
    # ========== PASO 2: Listar posts ==========
    print_step(2, "LISTAR TODOS LOS POSTS")
    print("""
Ahora vamos a pedirle al Blog Agent que nos muestre todos los posts.
""")
    
    input("⏸️  Presiona ENTER para listar posts...")
    
    response = await send_command(
        "http://localhost:8001",
        "Blog Agent",
        "listar posts"
    )
    print_response(response)
    
    input("\n⏸️  Presiona ENTER para continuar...")
    
    # ========== PASO 3: Ver detalles del post ==========
    print_step(3, "VER DETALLES DE UN POST")
    print(f"""
Vamos a ver todos los detalles del post que acabamos de crear.
Usaremos el ID: {post_id}
""")
    
    input("⏸️  Presiona ENTER para ver detalles...")
    
    response = await send_command(
        "http://localhost:8001",
        "Blog Agent",
        f"ver post {post_id}"
    )
    print_response(response)
    
    input("\n⏸️  Presiona ENTER para continuar...")
    
    # ========== PASO 4: Publicar el post ==========
    print_step(4, "PUBLICAR EL POST")
    print(f"""
Los posts se crean como "borradores". Vamos a publicar este post.
""")
    
    input("⏸️  Presiona ENTER para publicar...")
    
    response = await send_command(
        "http://localhost:8001",
        "Blog Agent",
        f"publicar post {post_id}"
    )
    print_response(response)
    
    input("\n⏸️  Presiona ENTER para continuar...")
    
    # ========== PASO 5: Ver estadísticas ==========
    print_step(5, "VER ESTADÍSTICAS DEL BLOG")
    print("""
Ahora vamos a ver las estadísticas: cuántos posts hay, cuántos están
publicados, cuántas vistas, etc.
""")
    
    input("⏸️  Presiona ENTER para ver analytics...")
    
    response = await send_command(
        "http://localhost:8001",
        "Blog Agent",
        "analytics"
    )
    print_response(response)
    
    input("\n⏸️  Presiona ENTER para continuar...")
    
    # ========== PASO 6: Guardar backup en OneDrive ==========
    print_step(6, "GUARDAR BACKUP EN ONEDRIVE (WorkIO Agent)")
    print("""
Ahora vamos a usar el SEGUNDO agente (WorkIO Agent) para guardar
un backup del post en OneDrive (simulado).

Este es un agente DIFERENTE, pero pueden trabajar juntos.
""")
    
    input("⏸️  Presiona ENTER para guardar en OneDrive...")
    
    response = await send_command(
        "http://localhost:8002",
        "WorkIO Agent",
        f"save to onedrive: post_{post_id}.md | # ¿Cómo funciona A2A?\\n\\nA2A es un protocolo..."
    )
    print_response(response)
    
    input("\n⏸️  Presiona ENTER para continuar...")
    
    # ========== PASO 7: Listar archivos OneDrive ==========
    print_step(7, "LISTAR ARCHIVOS EN ONEDRIVE")
    print("""
Vamos a verificar que el archivo se guardó correctamente.
""")
    
    input("⏸️  Presiona ENTER para listar archivos...")
    
    response = await send_command(
        "http://localhost:8002",
        "WorkIO Agent",
        "list onedrive files"
    )
    print_response(response)
    
    input("\n⏸️  Presiona ENTER para continuar...")
    
    # ========== PASO 8: Enviar notificación a Teams ==========
    print_step(8, "ENVIAR NOTIFICACIÓN A TEAMS")
    print("""
Finalmente, vamos a enviar una notificación al canal de Teams
avisando que se publicó un nuevo post.
""")
    
    input("⏸️  Presiona ENTER para enviar notificación...")
    
    response = await send_command(
        "http://localhost:8002",
        "WorkIO Agent",
        "notify teams: blog-team | ¡Nuevo post publicado: '¿Cómo funciona A2A?'! | 🎉 Anuncio"
    )
    print_response(response)
    
    # ========== RESUMEN FINAL ==========
    print_header("✅ DEMO COMPLETADA")
    print("""
🎉 ¡Felicidades! Has visto cómo funcionan los agentes A2A.

📝 RESUMEN DE LO QUE HICIMOS:

1. ✅ Creamos un post en el Blog Agent
2. ✅ Listamos todos los posts
3. ✅ Vimos los detalles de un post específico
4. ✅ Publicamos el post
5. ✅ Consultamos las estadísticas del blog
6. ✅ Guardamos un backup en OneDrive (WorkIO Agent)
7. ✅ Verificamos que el archivo se guardó
8. ✅ Enviamos una notificación a Teams

🔑 CONCEPTOS CLAVE:

• Los agentes A2A son "servidores inteligentes" que responden a comandos
• NO se acceden con un navegador (por eso ves "Method Not Allowed")
• Se comunican usando el protocolo A2A con mensajes especiales
• Diferentes agentes pueden especializarse en diferentes tareas
• Los agentes pueden trabajar juntos para completar tareas complejas

💡 PARA INTERACTUAR CON EL SISTEMA:

• Usa el script: python blog_system/client/simple_client.py
• O este script interactivo: python blog_system/client/demo_interactivo.py
• NO uses el navegador para acceder a localhost:8001

¿Ahora está más claro cómo funciona? 😊
""")


if __name__ == '__main__':
    try:
        asyncio.run(demo_explicado())
    except KeyboardInterrupt:
        print("\n\n👋 Demo cancelada. ¡Hasta luego!")
    except Exception as e:
        print(f"\n\n❌ Error: {e}")
        print("\n💡 Asegúrate de que los agentes estén corriendo:")
        print("   Terminal 1: python -m blog_system.agents.blog_agent")
        print("   Terminal 2: python -m blog_system.agents.workio_agent")
