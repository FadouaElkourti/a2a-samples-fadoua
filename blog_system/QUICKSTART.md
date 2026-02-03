# Guía de Inicio Rápido - Blog System

Sistema de blog con integración A2A (Agent-to-Agent) y MCP (Model Context Protocol) para Microsoft 365.

## 🚀 Inicio Rápido

### 1. Activar Entorno Virtual

```bash
cd /home/fadoua/repos/github/a2a-samples
source .venv/bin/activate
```

### 2. Instalar Dependencias

```bash
pip install httpx
```

### 3. Iniciar Servidores

Opción A - Script automático:
```bash
python blog_system/run_all.py
```

Opción B - Manual (3 terminales):

**Terminal 1 - Blog Agent:**
```bash
python -m blog_system.agents.blog_agent
```

**Terminal 2 - WorkIO Agent:**
```bash
python -m blog_system.agents.workio_agent
```

### 4. Ejecutar Cliente

**Terminal 3:**

```bash
# Demo completo (recomendado para primera vez)
python blog_system/client/client.py demo

# Demo de programación
python blog_system/client/client.py schedule

# Modo interactivo
python blog_system/client/client.py interactive
```

## 📋 Estructura del Sistema

```
┌──────────────┐
│    Cliente   │
└──────┬───────┘
       │
       ▼
┌──────────────┐
│ Orchestrator │ (coordina agentes)
└──┬────────┬──┘
   │        │
   ▼        ▼
┌─────┐  ┌─────────┐
│Blog │  │WorkIO   │
│Agent│  │Agent    │
└─────┘  └────┬────┘
   │          │
   │          ▼
   │     ┌─────────┐
   │     │M365     │
   │     │(OneDrive│
   │     │Teams    │
   │     │Outlook) │
   │     └─────────┘
   ▼
┌─────────┐
│Database │
└─────────┘
```

## 🎯 Ejemplos de Uso

### Crear Post

```python
await client.create_post(
    title="Mi Post",
    content="Contenido...",
    tags=["tutorial", "python"],
    auto_backup=True
)
```

### Publicar con Notificaciones

```python
await client.publish_post(
    post_id="abc123",
    author_email="autor@example.com",
    subscribers=["sub@example.com"]
)
```

### Programar Publicación

```python
from datetime import datetime, timedelta

await client.schedule_post(
    post_id="abc123",
    publication_time=datetime.now() + timedelta(days=1),
    team_members=["team@example.com"]
)
```

## 🔧 Puertos

- Blog Agent: `http://localhost:8001`
- WorkIO Agent: `http://localhost:8002`

## 📚 Documentación Completa

Ver [README.md](README.md) para documentación completa.

## ❓ Solución de Problemas

### Error: Puerto en uso

```bash
# Verificar procesos en puertos 8001-8002
lsof -i :8001
lsof -i :8002

# Matar proceso si es necesario
kill -9 <PID>
```

### Error: Módulo no encontrado

```bash
# Asegurarse de estar en el directorio correcto
cd /home/fadoua/repos/github/a2a-samples

# Asegurarse de que el entorno virtual está activado
source .venv/bin/activate
```

## ✅ Verificar Instalación

```bash
# Verificar que los agentes están corriendo
curl http://localhost:8001/
curl http://localhost:8002/
```

## 🎓 Aprender Más

- [Tutorial A2A](../README_TUTORIAL.md)
- [Documentación A2A](../docs/)
- [Arquitectura del Sistema](README.md)
