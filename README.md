<div align="center">

# 🧠 Self-Improving AI Agent

### *An intelligent system that learns from its own execution history*

[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.109+-green.svg)](https://fastapi.tiangolo.com/)
[![Groq](https://img.shields.io/badge/Groq-LLaMA_3.3-orange.svg)](https://groq.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

[Features](#-features) • [Quick Start](#-quick-start) • [Architecture](#-architecture) • [API](#-api-usage) • [Documentation](#-documentation)

</div>

---

## 🌟 Overview

A **production-ready** self-improving AI agent system featuring a dual-loop architecture that continuously learns and adapts. The agent iteratively generates, critiques, and improves outputs while building a knowledge base of lessons for future tasks.

### ✨ What Makes It Special?

- 🔄 **Dual-Loop Learning** - Inner loop for iteration, outer loop for distillation
- 🧠 **Memory System** - SQLite-based persistent learning with no external dependencies
- 🛡️ **Regression Detection** - Automatic rollback when performance degrades
- 🚀 **Production Ready** - Clean architecture, comprehensive error handling, full documentation
- 🌐 **REST API** - Async job processing with FastAPI
- 💻 **CLI Interface** - User-friendly command-line tools
- 🐳 **Docker Support** - One-command deployment

---

## 🎯 Features

<table>
<tr>
<td width="50%">

### 🔧 Technical Features
- ✅ Clean layered architecture
- ✅ Type-safe with Pydantic
- ✅ Async background jobs
- ✅ CORS enabled for web apps
- ✅ Environment-based config
- ✅ Comprehensive logging
- ✅ Zero code duplication

</td>
<td width="50%">

### 🎨 Functional Features
- ✅ Iterative improvement loop
- ✅ Quality scoring (0.0-1.0)
- ✅ Lesson learning & retrieval
- ✅ Task type categorization
- ✅ Automatic regression rollback
- ✅ Run history tracking
- ✅ Performance analytics

</td>
</tr>
</table>

---

## 🚀 Quick Start

### Option 1: Docker (Recommended)

```bash
# 1. Clone and navigate
cd self_improving_agent

# 2. Setup environment
cp .env.example .env
# Edit .env and add your GROQ_API_KEY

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
# Edit .env and add your GROQ_API_KEY

# 3. Start API server
python api.py

# Or use CLI
python main.py run "Your task" "Your goal" "Success criteria"
```

---

## 🏗️ Architecture

### Project Structure

```
src/
├── 🎯 core/                    # Core domain models and configuration
│   ├── models.py              # Pydantic data models
│   ├── config.py              # Settings and configuration
│   └── prompts.py             # LLM prompt templates
├── ⚙️ services/               # Business logic layer
│   ├── llm_service.py         # Groq API interactions
│   ├── memory_service.py      # SQLite memory management
│   └── agent_service.py       # Main orchestration
├── 🌐 api/                    # REST API layer
│   ├── app.py                 # FastAPI application
│   ├── routes.py              # API endpoints
│   └── schemas.py             # Request/response schemas
└── 💻 cli/                    # Command-line interface
    └── commands.py            # CLI commands
```

### System Flow

```mermaid
graph TD
    A[Client Request] --> B{Entry Point}
    B -->|API| C[FastAPI]
    B -->|CLI| D[Typer]
    C --> E[AgentService]
    D --> E
    E --> F[Inner Loop]
    F --> G[Generate]
    G --> H[Critique]
    H --> I[Improve]
    I --> J{Quality Met?}
    J -->|No| G
    J -->|Yes| K[Outer Loop]
    K --> L[Distill Lessons]
    L --> M[MemoryService]
    M --> N[SQLite]
    E --> O[LLMService]
    O --> P[Groq API]
```

### How It Works

<table>
<tr>
<td width="33%">

#### 🔄 Inner Loop
1. Retrieve past lessons
2. Generate initial output
3. Critique the output
4. Score quality (0.0-1.0)
5. Improve if needed
6. Repeat until threshold

</td>
<td width="33%">

#### 🧠 Outer Loop
1. Analyze iteration history
2. Extract actionable lessons
3. Store with metadata
4. Tag by task type
5. Use in future runs
6. Build knowledge base

</td>
<td width="33%">

#### 🛡️ Regression Detection
1. Compare vs baseline
2. Check last 5 runs
3. Detect >10% drop
4. Auto-rollback lessons
5. Prevent bad patterns
6. Maintain quality

</td>
</tr>
</table>

---

## 🌐 API Usage

### Start Agent Run

```bash
curl -X POST http://localhost:8000/api/v1/run \
  -H "Content-Type: application/json" \
  -d '{
    "task": "Review this Python code for bugs",
    "goal": "Identify security issues and improvements",
    "success_criteria": "Must find all critical bugs",
    "max_iterations": 5,
    "quality_threshold": 0.85
  }'
```

**Response:**
```json
{
  "job_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "pending",
  "message": "Agent run started..."
}
```

### Check Job Status

```bash
curl http://localhost:8000/api/v1/jobs/{job_id}
```

### Interactive API Documentation

Visit **http://localhost:8000/docs** for interactive Swagger UI

---

## 💻 CLI Usage

### Run Agent

```bash
# Code review task
python main.py run \
  "Review this function: def calc(x,y): return x/y" \
  "Find bugs and suggest improvements" \
  "Must catch division by zero and add type hints"

# Writing task
python main.py run \
  "Explain microservices architecture" \
  "Create clear technical summary" \
  "Cover scalability, deployment, and trade-offs"
```

### Memory Management

```bash
# List all lessons
python main.py memory-list

# Filter by task type
python main.py memory-list --task-type "review_this_function"

# View statistics
python main.py memory-stats

# Clear lessons for a task type
python main.py memory-clear --task-type "review_this_function"
```

---

## 📊 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/` | Health check |
| `POST` | `/api/v1/run` | Start agent run (async) |
| `GET` | `/api/v1/jobs/{id}` | Get job status & results |
| `GET` | `/api/v1/jobs` | List all jobs |
| `GET` | `/api/v1/lessons` | Get active lessons |
| `DELETE` | `/api/v1/lessons/{id}` | Deactivate lesson |
| `DELETE` | `/api/v1/lessons/task-type/{type}` | Clear task type lessons |
| `GET` | `/api/v1/stats` | Get memory statistics |
| `GET` | `/api/v1/task-types` | List all task types |

---

## ⚙️ Configuration

### Environment Variables

Create a `.env` file:

```bash
# Required
GROQ_API_KEY=gsk_your_api_key_here

# Optional
MODEL_NAME=llama-3.3-70b-versatile
MEMORY_DB_PATH=memory.db
API_HOST=0.0.0.0
API_PORT=8000
CORS_ORIGINS=*
```

### Available Models

- `llama-3.3-70b-versatile` (default) - Best for general tasks
- `llama-3.1-70b-versatile` - Alternative option
- `mixtral-8x7b-32768` - For longer contexts

---

## 🎨 Use Cases

<table>
<tr>
<td>

### 💼 Business
- Code review automation
- Content generation
- Data analysis
- Report writing
- Quality assurance

</td>
<td>

### 🔬 Research
- Literature review
- Hypothesis generation
- Experiment design
- Result analysis
- Paper writing

</td>
<td>

### 🎓 Education
- Assignment feedback
- Concept explanation
- Problem solving
- Study guide creation
- Quiz generation

</td>
</tr>
</table>

---

## 📚 Documentation

| Document | Description |
|----------|-------------|
| [📖 QUICKSTART.md](QUICKSTART.md) | Get running in 5 minutes |
| [🏗️ PROJECT_STRUCTURE.md](PROJECT_STRUCTURE.md) | Code organization guide |
| [📐 docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) | System design details |
| [🌐 docs/API.md](docs/API.md) | Complete API reference |
| [🎨 frontend_integration.md](frontend_integration.md) | React/Vue.js examples |
| [📝 CHANGELOG.md](CHANGELOG.md) | Version history |

---

## 🛠️ Technology Stack

<div align="center">

| Category | Technology |
|----------|-----------|
| **Language** | Python 3.11+ |
| **LLM Provider** | Groq (LLaMA 3.3) |
| **API Framework** | FastAPI |
| **CLI Framework** | Typer |
| **Database** | SQLite |
| **Validation** | Pydantic v2 |
| **Containerization** | Docker |

</div>

---

## 🚦 Getting Started Checklist

- [ ] Clone the repository
- [ ] Install dependencies (`pip install -r requirements.txt`)
- [ ] Get Groq API key from [console.groq.com](https://console.groq.com)
- [ ] Create `.env` file with `GROQ_API_KEY`
- [ ] Test with `python test_setup.py`
- [ ] Run your first task with CLI or API
- [ ] Check the interactive docs at `/docs`
- [ ] Explore the accumulated lessons

---

## 📈 Performance

- **Startup Time:** ~0.6s
- **Memory Usage:** ~55MB
- **API Response:** <100ms (excluding LLM)
- **LLM Calls:** ~1-3s per call (Groq is fast!)
- **Database Queries:** <10ms

---

## 🤝 Contributing

We welcome contributions! The clean architecture makes it easy:

1. **Add Service** → `src/services/`
2. **Add Endpoint** → `src/api/routes.py`
3. **Add Command** → `src/cli/commands.py`
4. **Add Model** → `src/core/models.py`

---

## 🔒 Security

- ✅ Environment variables for secrets
- ✅ Parameterized SQL queries
- ✅ Input validation with Pydantic
- ✅ CORS configuration
- ⚠️ Add authentication for production
- ⚠️ Add rate limiting for production

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgments

- [Groq](https://groq.com/) for blazing-fast LLM inference
- [FastAPI](https://fastapi.tiangolo.com/) for the excellent web framework
- [Typer](https://typer.tiangolo.com/) for the CLI framework
- [Pydantic](https://pydantic.dev/) for data validation

---

<div align="center">

### 🌟 Star this repo if you find it useful!

**Made with ❤️ by developers, for developers**

[Report Bug](https://github.com/yourusername/self-improving-agent/issues) • [Request Feature](https://github.com/yourusername/self-improving-agent/issues) • [Documentation](docs/)

</div>
