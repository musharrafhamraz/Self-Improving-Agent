"""FastAPI application"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from src.api.routes import router
from src.core.config import settings


def create_app() -> FastAPI:
    """Create and configure FastAPI application"""
    
    app = FastAPI(
        title="Self-Improving AI Agent API",
        description="REST API for the self-improving AI agent system",
        version="1.0.0"
    )
    
    # CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    # Include routes
    app.include_router(router)
    
    @app.get("/")
    def root():
        """Health check endpoint"""
        return {
            "status": "healthy",
            "service": "Self-Improving AI Agent API",
            "version": "1.0.0"
        }
    
    return app


app = create_app()
