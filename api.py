"""API server entry point"""

import uvicorn
from src.api.app import app
from src.core.config import settings

if __name__ == "__main__":
    settings.validate()
    uvicorn.run(
        "src.api.app:app",
        host=settings.API_HOST,
        port=settings.API_PORT,
        reload=True
    )
