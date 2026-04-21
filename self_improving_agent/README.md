# Self-Improving AI Agent

A production-ready self-improving AI agent system with a dual-loop architecture that learns from execution history. Features REST API, async job processing, SQLite memory, and automatic regression detection.

## Features

- **REST API** with FastAPI for frontend integration
- **Async job processing** for long-running tasks
- **Dual-loop architecture** (inner + outer loops)
- **SQLite memory** with no external dependencies
- **Automatic regression detection** and rollback
- **CORS enabled** for web applications
- **Docker support** for containerized deployment
- **CLI interface** for direct usage

## Architecture

### Project Structure

```n
src/
├── core/                    # Core domain models and configuration
│   ├── models.py           # Pydantic data models
│   ├── config.py           # Settings and configuration
│   └── prompts.py          # LLM prompt templates
├── services/               # Business logic layer
│   ├── llm_service.py      # Claude API interactions
│   ├── memory_service.py   # SQLite memory management
│   └── agent_service.py    # Main orchestration
├── api/                    # REST API layer
│   ├── app.py              # FastAPI application
│   ├── routes.py           # API endpoints
│   └── schemas.py          # Request/response schemas
└── cli/                    # Command-line interface
    └── commands.py         # CLI commands
```

### System Flow

```
┌─────────────────────────────────────────────────────────────┐
│                     Client Request                           │
│                  (API or CLI Command)                        │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│                   Entry Point Layer                          │
│  ┌──────────────┐              ┌──────────────┐            │
│  │   api.py     │              │   main.py    │            │
│  │  (FastAPI)   │              │   (Typer)    │            │
│  └──────────────┘              └──────────────┘            │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│                  Service Layer                               │
│  ┌──────────────────────────────────────────────────────┐  │
│  │           AgentService (Orchestrator)                 │  │
│  │  • Retrieves lessons from memory                     │  │
│  │  • Runs inner loop (Generate → Critique → Improve)   │  │
│  │  • Runs outer loop (Distill lessons)                 │  │
│  │  • Checks for regression                             │  │
│  │  • Saves run history                                 │  │
│  └───────────┬──────────────────────────┬────────────────┘  │
│              │                          │                    │
│              ▼                          ▼                    │
│  ┌──────────────────┐      ┌──────────────────────┐        │
│  │   LLMService     │      │   MemoryService      │        │
│  │  • Claude API    │      │  • SQLite CRUD       │        │
│  │  • Prompts       │      │  • Lessons           │        │
│  │  • Scoring       │      │  • Run history       │        │
│  └──────────────────┘      └──────────────────────┘        │
└─────────────────────────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│                   Data Layer                                 │
│  ┌──────────────┐              ┌──────────────┐            │
│  │  Claude API  │              │  memory.db   │            │
│  │  (External)  │              │  (SQLite)    │            │
│  └──────────────┘              └──────────────┘            │
└─────────────────────────────────────────────────────────────┘
```

## Quick Start

### Using Docker (Production)

1. Create `.env` file:
```bash
cp .env.example .env
# Edit .env and add your ANTHROPIC_API_KEY
```

2. Start the server:
```bash
docker-compose up -d
```

3. Access the API:
- API: http://localhost:8000
- Docs: http://localhost:8000/docs

### Using Python (Development)

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Create `.env` file:
```bash
cp .env.example .env
# Edit .env and add your ANTHROPIC_API_KEY
```

3. Start API server:
```bash
python api.py
```

## API Usage

### Start Agent Run

```bash
curl -X POST http://localhost:8000/api/v1/run \
  -H "Content-Type: application/json" \
  -d '{
    "task": "Review this code for bugs",
    "goal": "Identify all issues",
    "success_criteria": "Must find security issues",
    "max_iterations": 5,
    "quality_threshold": 0.85
  }'
```

Response:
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

### Get Lessons

```bash
curl http://localhost:8000/api/v1/lessons?task_type=review_this_code&limit=10
```

### Get Statistics

```bash
curl http://localhost:8000/api/v1/stats
```

See `api_examples.http` for complete examples.

## CLI Usage

### Run Agent

```bash
python main.py run \
  "Review this Python function: def calc(x,y): return x/y" \
  "Identify all issues" \
  "Must catch division by zero and suggest type hints"
```

### Memory Management

```bash
# List lessons
python main.py memory list --task-type "review_this_python"

# Clear lessons
python main.py memory clear --task-type "review_this_python"

# View stats
python main.py memory stats
```

## How It Works

### Inner Loop (Generate → Critique → Improve)
1. Retrieves relevant lessons from memory
2. Generates initial output using Claude
3. Iteratively critiques and improves
4. Scores each iteration (0.0-1.0)
5. Stops at quality threshold or max iterations

### Outer Loop (Distillation)
1. Analyzes complete iteration history
2. Extracts 2-4 actionable lessons
3. Stores lessons with metadata
4. Lessons retrieved for future similar tasks

### Regression Detection
1. Compares new score vs baseline (avg of last 5 runs)
2. If score drops >0.10, triggers rollback
3. Deactivates all lessons from regressing run
4. Prevents learning bad patterns

## Configuration

Environment variables (`.env`):

```bash
ANTHROPIC_API_KEY=your_key_here
MEMORY_DB_PATH=memory.db
API_HOST=0.0.0.0
API_PORT=8000
CORS_ORIGINS=*
```

## Development

### Project Structure

- `src/core/` - Domain models, config, prompts
- `src/services/` - Business logic (LLM, memory, agent)
- `src/api/` - REST API (FastAPI)
- `src/cli/` - Command-line interface
- `main.py` - CLI entry point
- `api.py` - API server entry point

### Running Tests

```bash
pytest tests/
```

### Code Quality

```bash
# Format
black src/

# Lint
pylint src/

# Type check
mypy src/
```

## Frontend Integration

See `frontend_integration.md` for:
- React/TypeScript examples
- Vue.js examples
- API client implementation
- WebSocket support (future)

## Production Considerations

1. **Database**: Consider PostgreSQL for production
2. **Job Queue**: Use Celery/RQ for better job management
3. **Authentication**: Add API key or OAuth2
4. **Rate Limiting**: Prevent API abuse
5. **Monitoring**: Add logging (Sentry, DataDog)
6. **Caching**: Cache frequently accessed data
7. **HTTPS**: Always use HTTPS in production
8. **Secrets**: Use proper secret management

## License

MIT
