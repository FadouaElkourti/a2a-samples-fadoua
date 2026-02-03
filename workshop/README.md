# 🎓 A2A Workshop - Tutorial y Ejemplos

Este directorio contiene el material del workshop y tutorial del protocolo A2A (Agent-to-Agent).

## 📂 Estructura

```
workshop/
├── agents/              # Agentes de ejemplo del tutorial
│   └── streaming_agent/ # Agente con soporte de streaming
├── demos/              # Scripts de demostración y pruebas
├── docs/               # Documentación paso a paso
├── README_TUTORIAL.md  # Tutorial completo
├── TUTORIAL_*.md       # Resúmenes del tutorial
└── PASO_*.md          # Guías paso a paso
```

## 🚀 Quick Start

### 1. Iniciar el Streaming Agent

```bash
cd workshop/agents/streaming_agent
python -m streaming_agent
```

El agente se ejecutará en `http://localhost:9999`

### 2. Probar el Agente

```bash
# Desde el directorio workshop/demos/
python test_simple_agent.py
```

## 📚 Documentación

- **[README_TUTORIAL.md](README_TUTORIAL.md)**: Guía completa del tutorial
- **[TUTORIAL_COMPLETO_RESUMEN.md](TUTORIAL_COMPLETO_RESUMEN.md)**: Resumen de todos los pasos
- **[docs/](docs/)**: Guías detalladas por paso

## 🎯 Agentes Disponibles

### Streaming Agent (Puerto 9999)
- **Propósito**: Demostración de streaming en A2A
- **Skills**: Análisis de texto con respuestas en streaming
- **Ubicación**: `agents/streaming_agent/`

## 🔧 Demos y Pruebas

El directorio `demos/` contiene:
- `test_simple_agent.py`: Cliente simple de prueba
- `test_agent.py`: Cliente con más funcionalidades
- `demo_agents.py`: Demostración interactiva
- `chat_interactivo.py`: Chat interactivo con el agente
- `simple_server.py`: Servidor de ejemplo

## 📖 Aprendizaje

Sigue los documentos en este orden:

1. [README_TUTORIAL.md](README_TUTORIAL.md) - Introducción
2. [docs/PASO_5_START_SERVER.md](docs/PASO_5_START_SERVER.md) - Iniciar servidor
3. [docs/PASO_6_INTERACCION.md](docs/PASO_6_INTERACCION.md) - Interactuar con agentes
4. [docs/PASO_7_STREAMING.md](docs/PASO_7_STREAMING.md) - Implementar streaming
5. [docs/PASO_8_NEXT_STEPS.md](docs/PASO_8_NEXT_STEPS.md) - Próximos pasos

## 🔗 Enlaces

- [Protocolo A2A](https://a2a-protocol.org/)
- [Proyecto del Blog](../blog_system/) - Implementación práctica
- [Repositorio Principal](../)
