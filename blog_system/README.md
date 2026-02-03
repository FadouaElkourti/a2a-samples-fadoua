# 📝 Blog System con A2A + MCP

## 🎯 Arquitectura del Sistema

```
┌─────────────────────────────────────────────────────────────────┐
│                         Usuarios                                │
│                     (Lectores/Autores)                          │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         │ HTTP/JSON-RPC
                         │
┌────────────────────────▼────────────────────────────────────────┐
│                    A2A Orchestrator                             │
│                  (Coordinador Central)                          │
│  • Recibe requests de usuarios                                  │
│  • Enruta a agentes apropiados                                  │
│  • Agrega respuestas                                            │
└─────────┬──────────────────────────────┬────────────────────────┘
          │                              │
          │ A2A Protocol                 │ A2A Protocol
          │                              │
┌─────────▼──────────────┐    ┌─────────▼──────────────────────┐
│   Agent Blog (A2A)     │    │  Agent WorkIO (A2A + MCP)      │
│                        │    │                                │
│ Skills:                │    │ Skills:                        │
│ • create_post          │    │ • save_to_onedrive             │
│ • edit_post            │    │ • share_via_teams              │
│ • delete_post          │    │ • email_notification           │
│ • search_posts         │    │ • sync_calendar                │
│ • get_analytics        │    │                                │
│                        │    │ Uses MCP Tools:                │
│ Storage:               │    │ • OneDrive API                 │
│ • PostgreSQL/SQLite    │    │ • Teams API                    │
│ • Redis (cache)        │    │ • Outlook API                  │
└────────────────────────┘    └────────────────────────────────┘
          │                              │
          │                              │ MCP Protocol
          │                              │
          │                    ┌─────────▼──────────────────────┐
          │                    │    Microsoft 365 Services      │
          │                    │                                │
          │                    │ • OneDrive (storage)           │
          │                    │ • Teams (collaboration)        │
          │                    │ • Outlook (notifications)      │
          │                    │ • Calendar (scheduling)        │
          │                    └────────────────────────────────┘
          │
┌─────────▼──────────────┐
│   Blog Database        │
│                        │
│ • Posts                │
│ • Authors              │
│ • Comments             │
│ • Analytics            │
└────────────────────────┘
```

---

## 🛠️ Implementación

### 1. Agent Blog (A2A)
Maneja todas las operaciones del blog

### 2. Agent WorkIO (A2A + MCP)
Integra con servicios de Microsoft 365 usando MCP

### 3. A2A Orchestrator
Coordina ambos agentes y gestiona el flujo

---

## 📋 Casos de Uso

### Caso 1: Publicar un Post
```
Usuario → Orchestrator → Agent Blog (crea post)
                       → Agent WorkIO (guarda en OneDrive)
                       → Agent WorkIO (notifica vía Teams)
```

### Caso 2: Editar Post con Colaboración
```
Usuario → Orchestrator → Agent Blog (edita post)
                       → Agent WorkIO (sincroniza en OneDrive)
                       → Agent WorkIO (notifica a coautores vía Teams)
```

### Caso 3: Programar Publicación
```
Usuario → Orchestrator → Agent Blog (programa post)
                       → Agent WorkIO (crea evento en Calendar)
                       → Agent WorkIO (agenda notificación Outlook)
```

### Caso 4: Análisis y Reportes
```
Usuario → Orchestrator → Agent Blog (obtiene analytics)
                       → Agent WorkIO (genera Excel en OneDrive)
                       → Agent WorkIO (comparte en Teams)
```

---

## 🚀 Features

### Agent Blog
- ✅ CRUD de posts
- ✅ Gestión de autores
- ✅ Sistema de comentarios
- ✅ Búsqueda full-text
- ✅ Analytics (views, likes, shares)
- ✅ Categorías y tags
- ✅ Drafts y scheduling

### Agent WorkIO
- ✅ Backup automático en OneDrive
- ✅ Colaboración vía Teams
- ✅ Notificaciones por email
- ✅ Sincronización de calendario
- ✅ Generación de reportes
- ✅ Control de versiones

### Orchestrator
- ✅ Routing inteligente
- ✅ Agregación de respuestas
- ✅ Error handling
- ✅ Rate limiting
- ✅ Logging centralizado

---

## 📦 Stack Tecnológico

### Backend
- **Python 3.10+**
- **A2A SDK** (agentes)
- **FastAPI** (orchestrator)
- **PostgreSQL** (blog data)
- **Redis** (cache/sessions)

### MCP Integration
- **MCP SDK**
- **Microsoft Graph API**
- **Azure AD** (auth)

### Frontend (Opcional)
- **React/Next.js**
- **TailwindCSS**
- **A2A Client Library**

---

## 🔒 Seguridad

- OAuth 2.0 con Azure AD
- API keys para A2A agents
- Rate limiting por usuario
- Input validation
- SQL injection protection
- XSS prevention

---

## 📊 Base de Datos Schema

```sql
-- Posts
CREATE TABLE posts (
    id UUID PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    content TEXT NOT NULL,
    author_id UUID REFERENCES authors(id),
    status VARCHAR(20), -- draft, published, scheduled
    published_at TIMESTAMP,
    created_at TIMESTAMP,
    updated_at TIMESTAMP,
    views INTEGER DEFAULT 0,
    onedrive_url TEXT
);

-- Authors
CREATE TABLE authors (
    id UUID PRIMARY KEY,
    name VARCHAR(100),
    email VARCHAR(255) UNIQUE,
    m365_id VARCHAR(255),
    created_at TIMESTAMP
);

-- Comments
CREATE TABLE comments (
    id UUID PRIMARY KEY,
    post_id UUID REFERENCES posts(id),
    author_name VARCHAR(100),
    content TEXT,
    created_at TIMESTAMP
);

-- Analytics
CREATE TABLE analytics (
    id UUID PRIMARY KEY,
    post_id UUID REFERENCES posts(id),
    event_type VARCHAR(50), -- view, like, share
    timestamp TIMESTAMP,
    metadata JSONB
);
```

---

## 🔄 Flujos de Trabajo

### Flujo 1: Crear Post con Backup
```python
# 1. Usuario crea post
request = {
    'title': 'Mi Primer Post',
    'content': 'Contenido...',
    'author_id': 'user-123'
}

# 2. Orchestrator procesa
orchestrator.handle_create_post(request)
    ↓
# 3. Agent Blog crea en DB
blog_agent.create_post(request)
    ↓
# 4. Agent WorkIO backup
workio_agent.backup_to_onedrive(post_data)
    ↓
# 5. Agent WorkIO notifica
workio_agent.notify_team(post_data)
```

### Flujo 2: Edición Colaborativa
```python
# 1. Usuario edita post
edit_request = {
    'post_id': 'post-456',
    'changes': {...}
}

# 2. Orchestrator coordina
orchestrator.handle_edit_post(edit_request)
    ↓
# 3. Agent Blog actualiza
blog_agent.update_post(edit_request)
    ↓
# 4. Agent WorkIO versiona
workio_agent.create_version_in_onedrive(post_data)
    ↓
# 5. Agent WorkIO notifica coautores
workio_agent.notify_coauthors_via_teams(post_data)
```

---

## 📝 Próximos Pasos

Voy a crear la implementación completa en los siguientes archivos:

1. `blog_system/orchestrator/` - A2A Orchestrator
2. `blog_system/agents/blog_agent/` - Agent Blog
3. `blog_system/agents/workio_agent/` - Agent WorkIO (A2A + MCP)
4. `blog_system/database/` - Schemas y migrations
5. `blog_system/client/` - Cliente de ejemplo
6. `blog_system/docs/` - Documentación detallada


