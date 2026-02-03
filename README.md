# Agent2Agent (A2A) Samples

<a href="https://studio.firebase.google.com/new?template=https%3A%2F%2Fgithub.com%2Fa2aproject%2Fa2a-samples%2Ftree%2Fmain%2F.firebase-studio">
  <picture>
    <source
      media="(prefers-color-scheme: dark)"
      srcset="https://cdn.firebasestudio.dev/btn/try_light_20.svg">
    <source
      media="(prefers-color-scheme: light)"
      srcset="https://cdn.firebasestudio.dev/btn/try_dark_20.svg">
    <img
      height="20"
      alt="Try in Firebase Studio"
      src="https://cdn.firebasestudio.dev/btn/try_blue_20.svg">
  </picture>
</a>

<div style="text-align: right;">
  <details>
    <summary>🌐 Language</summary>
    <div style="text-align: center;">
      <a href="https://openaitx.github.io/view.html?user=a2aproject&project=a2a-samples&lang=en">English</a>
      | <a href="https://openaitx.github.io/view.html?user=a2aproject&project=a2a-samples&lang=zh-CN">简体中文</a>
      | <a href="https://openaitx.github.io/view.html?user=a2aproject&project=a2a-samples&lang=zh-TW">繁體中文</a>
      | <a href="https://openaitx.github.io/view.html?user=a2aproject&project=a2a-samples&lang=ja">日本語</a>
      | <a href="https://openaitx.github.io/view.html?user=a2aproject&project=a2a-samples&lang=ko">한국어</a>
      | <a href="https://openaitx.github.io/view.html?user=a2aproject&project=a2a-samples&lang=hi">हिन्दी</a>
      | <a href="https://openaitx.github.io/view.html?user=a2aproject&project=a2a-samples&lang=th">ไทย</a>
      | <a href="https://openaitx.github.io/view.html?user=a2aproject&project=a2a-samples&lang=fr">Français</a>
      | <a href="https://openaitx.github.io/view.html?user=a2aproject&project=a2a-samples&lang=de">Deutsch</a>
      | <a href="https://openaitx.github.io/view.html?user=a2aproject&project=a2a-samples&lang=es">Español</a>
      | <a href="https://openaitx.github.io/view.html?user=a2aproject&project=a2a-samples&lang=it">Italiano</a>
      | <a href="https://openaitx.github.io/view.html?user=a2aproject&project=a2a-samples&lang=ru">Русский</a>
      | <a href="https://openaitx.github.io/view.html?user=a2aproject&project=a2a-samples&lang=pt">Português</a>
      | <a href="https://openaitx.github.io/view.html?user=a2aproject&project=a2a-samples&lang=nl">Nederlands</a>
      | <a href="https://openaitx.github.io/view.html?user=a2aproject&project=a2a-samples&lang=pl">Polski</a>
      | <a href="https://openaitx.github.io/view.html?user=a2aproject&project=a2a-samples&lang=ar">العربية</a>
      | <a href="https://openaitx.github.io/view.html?user=a2aproject&project=a2a-samples&lang=fa">فارسی</a>
      | <a href="https://openaitx.github.io/view.html?user=a2aproject&project=a2a-samples&lang=tr">Türkçe</a>
      | <a href="https://openaitx.github.io/view.html?user=a2aproject&project=a2a-samples&lang=vi">Tiếng Việt</a>
      | <a href="https://openaitx.github.io/view.html?user=a2aproject&project=a2a-samples&lang=id">Bahasa Indonesia</a>
    </div>
  </details>
</div>

Este repositorio contiene ejemplos de código y demos que utilizan el [Protocolo Agent2Agent (A2A)](https://goo.gle/a2a).

## 📂 Estructura del Repositorio

```
a2a-samples-fadoua/
├── workshop/          # 🎓 Tutorial y ejemplos del protocolo A2A
│   ├── agents/       # Agentes de ejemplo (streaming_agent, etc.)
│   ├── demos/        # Scripts de demostración y pruebas
│   └── docs/         # Documentación paso a paso
│
├── blog_system/      # 📝 Proyecto completo: Sistema de Blog con A2A + MCP
│   ├── agents/       # blog_agent, workio_agent
│   ├── client/       # Clientes de prueba
│   ├── orchestrator/ # Coordinador A2A
│   └── README.md     # Documentación del proyecto
│
└── README.md         # Este archivo
```

## 🚀 Quick Start

### Workshop - Tutorial A2A

El directorio [workshop/](workshop/) contiene material educativo y ejemplos del protocolo A2A:

```bash
# Ver documentación del workshop
cd workshop
cat README.md

# Iniciar un agente de ejemplo
cd agents/streaming_agent
python -m streaming_agent
```

**📚 Recursos del Workshop:**
- [README_TUTORIAL.md](workshop/README_TUTORIAL.md) - Tutorial completo
- [docs/](workshop/docs/) - Guías paso a paso
- [demos/](workshop/demos/) - Scripts de prueba

### Blog System - Proyecto Completo

El directorio [blog_system/](blog_system/) contiene una implementación completa de un sistema de blog usando A2A y MCP:

```bash
# Ver documentación del blog system
cd blog_system
cat README.md

# Iniciar el sistema completo
python run_all.py
```

**🏗️ Arquitectura:**
- **A2A Orchestrator**: Coordinador central
- **Blog Agent**: Gestión de posts y contenido
- **WorkIO Agent**: Integración con Microsoft 365 (MCP)

## 🎯 Propósito de cada Directorio

### 📚 Workshop
**Para:** Aprender el protocolo A2A
**Incluye:**
- Agentes simples de ejemplo
- Tutoriales paso a paso
- Scripts de prueba y demostración
- Documentación educativa

**Ideal para:** Comenzar con A2A, entender conceptos básicos

### 🏢 Blog System
**Para:** Ver una implementación real y completa
**Incluye:**
- Arquitectura multi-agente
- Integración con servicios externos (Microsoft 365)
- Orquestador A2A
- Cliente completo con UI

**Ideal para:** Implementar proyectos reales, patrones avanzados

## 📖 Aprendizaje Recomendado

1. **Empezar con Workshop**
   - Leer [workshop/README_TUTORIAL.md](workshop/README_TUTORIAL.md)
   - Ejecutar demos simples
   - Entender conceptos básicos de A2A

2. **Explorar Blog System**
   - Estudiar la arquitectura
   - Ver cómo se coordinan múltiples agentes
   - Entender integración con MCP

3. **Crear tu Propio Proyecto**
   - Usar el workshop como referencia
   - Aplicar patrones del blog system
   - Experimentar con nuevos agentes

## Related Repositories

- [A2A](https://github.com/a2aproject/A2A) - A2A Specification and documentation.
- [a2a-python](https://github.com/a2aproject/a2a-python) - A2A Python SDK.
- [a2a-inspector](https://github.com/a2aproject/a2a-inspector) - UI tool for inspecting A2A enabled agents.

## Contributing

Contributions welcome! See the [Contributing Guide](CONTRIBUTING.md).

---

**Nota**: Este es un fork personal con fines educativos. Para el proyecto oficial, visita [a2aproject/a2a-samples](https://github.com/a2aproject/a2a-samples).

## Getting help

Please use the [issues page](https://github.com/a2aproject/a2a-samples/issues) to provide suggestions, feedback or submit a bug report.

## Disclaimer

This repository itself is not an officially supported Google product. The code in this repository is for demonstrative purposes only.

Important: The sample code provided is for demonstration purposes and illustrates the mechanics of the Agent-to-Agent (A2A) protocol. When building production applications, it is critical to treat any agent operating outside of your direct control as a potentially untrusted entity.

All data received from an external agent—including but not limited to its AgentCard, messages, artifacts, and task statuses—should be handled as untrusted input. For example, a malicious agent could provide an AgentCard containing crafted data in its fields (e.g., description, name, skills.description). If this data is used without sanitization to construct prompts for a Large Language Model (LLM), it could expose your application to prompt injection attacks.  Failure to properly validate and sanitize this data before use can introduce security vulnerabilities into your application.

Developers are responsible for implementing appropriate security measures, such as input validation and secure handling of credentials to protect their systems and users.
