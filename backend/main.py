from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from contextlib import asynccontextmanager
import uvicorn
from loguru import logger

from app.core.config import settings
from app.core.database import engine, Base
from app.core.auth import verify_token
from app.api.v1.api import api_router
from app.services.database_service import DatabaseService
from app.services.redis_service import RedisService
from app.services.llm_service import LLMService
from app.services.search_service import SearchService

# Initialize services
db_service = DatabaseService()
redis_service = RedisService()
llm_service = LLMService()
search_service = SearchService()

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("Starting up Branching Tutor AI Backend")
    
    # Create database tables
    Base.metadata.create_all(bind=engine)
    
    # Connect services
    await redis_service.connect()
    await search_service.connect()
    
    yield
    
    # Shutdown
    logger.info("Shutting down Branching Tutor AI Backend")
    await redis_service.disconnect()
    await search_service.disconnect()

app = FastAPI(
    title="Branching Tutor AI API",
    description="RESTful API for task decomposition and learning assistance",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_HOSTS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(api_router, prefix="/api/v1")

# Health check endpoint
@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "version": "1.0.0",
        "services": {
            "database": "connected",
            "redis": "connected",
            "search": "connected"
        }
    }

# Root endpoint
@app.get("/")
async def root():
    return {
        "message": "Branching Tutor AI API",
        "docs": "/docs",
        "health": "/health"
    }

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=settings.PORT,
        reload=settings.DEBUG,
        log_level="info"
    )
