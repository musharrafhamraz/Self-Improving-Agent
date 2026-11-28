<div align="center">

# 🧠 Self-Improving AI Agent

### *An intelligent system that learns from its own execution history*

[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.109+-green.svg)](https://fastapi.tiangolo.com/)
[![Groq](https://img.shields.io/badge/Groq-LLaMA_3.3-orange.svg)](https://groq.com/)
[![Docker](https://img.shields.io/badge/Docker-ready-blue.svg)](https://www.docker.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

[Features](#-features) • [Quick Start](#-quick-start) • [Architecture](#-architecture) • [API](#-api-usage) • [Documentation](#-documentation)

</div>

---

## 🌟 Overview

A **production-ready self-improving AI agent** featuring a **dual-loop architecture** that continuously learns and adapts. The agent iteratively generates, critiques, and improves outputs while building a knowledge base of lessons for future tasks.

### ✨ What makes it special?

- 🔄 **Dual-Loop Learning** — inner loop for iteration, outer loop for distillation
- 🧠 **Memory System** — SQLite-based persistent learning with no external dependencies
- 🛡️ **Regression Detection** — automatic rollback when performance degrades
- 🚀 **Production Ready** — clean architecture, comprehensive error handling, full documentation
- 🌐 **REST API** — async job processing with FastAPI
- 💻 **CLI Interface** — user-friendly command-line tools
- 🐳 **Docker Support** — one-command deployment

## 🎯 Features

| Technical | Functional |
|---|---|
| ✅ Clean layered architecture | ✅ Iterative improvement loop |
| ✅ Type-safe with Pydantic | ✅ Quality scoring (0.0–1.0) |
| ✅ Async background jobs | ✅ Lesson learning & retrieval |
| ✅ CORS enabled for web apps | ✅ Task type categorisation |
| ✅ Environment-based config | ✅ Automatic regression rollback |
| ✅ Comprehensive logging | ✅ Run history tracking |
| ✅ Zero code duplication | ✅ Performance analytics |

## 🚀 Quick Start

### Option 1: Docker (recommended)

```bash
# 1. Clone and navigate
git clone https://github.com/musharrafhamraz/Self-Improving-Agent.git
cd Self-Improving-Agent

# 2. Setup environment
cp .env.example .env
# 3. Launch with Docker
docker-compose up -d

# 4. Access the API
open http://localhost:8000/docs
```

### Option 2: Python

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Setup environment
cp .env.example .env
# 3. Start API server
python api.py

# Or use the CLI
python main.py run "Your task" "Your goal" "Success criteria"
```

Get a free Groq API key at [console.groq.com](https://console.groq.com/).

## 🛠️ Tech stack (verified from `requirements.txt`)

| Piece | What |
|---|---|
| Groq (LLaMA 3.3) | LLM inference |
| FastAPI + Uvicorn | REST API, async jobs |
| Pydantic | Type-safe models & config |
| Typer | CLI |
| SQLite | Persistent lesson memory |
| Docker / docker-compose | One-command deployment |

## 🏗️ Architecture

### Project structure (verified)

```
Self-Improving-Agent/
├── Dockerfile
├── docker-compose.yml
├── .env.example
├── api.py                   # API entry point
├── main.py                  # CLI entry point
├── requirements.txt
├── api_examples.http        # Example API calls
└── src/
    ├── core/                # Domain models, config, prompts
    │   ├── models.py
    │   ├── config.py
    └── services/            # Business logic
        ├── llm_service.py       # Groq API interactions
        ├── memory_service.py    # SQLite memory management
        └── agent_service.py     # Main orchestration
    └── api/                 # REST API layer (FastAPI app)
```

### How the dual loop works

1. **Inner loop** — the agent generates an output, critiques it against the goal and success criteria, and improves it, repeating until the quality score stops rising.
2. **Outer loop** — after each run, lessons are distilled into SQLite memory, so the next task starts smarter.
3. **Regression detection** — if a new approach scores worse than the stored best, the agent rolls back automatically.

## 📡 API usage

See [`api_examples.http`](api_examples.http) for ready-to-send requests, or open the interactive docs at `http://localhost:8000/docs` after starting the server.

## 🤝 Contributing

Issues and pull requests welcome. Good first contributions: eval harnesses, new task types, and memory backends beyond SQLite.

## 📄 License

MIT License — see [LICENSE](LICENSE).
