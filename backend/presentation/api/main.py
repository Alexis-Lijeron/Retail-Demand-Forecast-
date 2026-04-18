"""
FastAPI Main Application

Entry point for the API server.
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from config import settings
from presentation.api import routes
from infrastructure.ml_models import ProphetModel, XGBoostModel, LSTMModel
from domain.entities.prediction import ModelType


# Global ML models registry
ml_models = {}


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan management.
    
    Initialize resources on startup, cleanup on shutdown.
    """
    # Startup: Initialize ML models
    print("Initializing ML models...")
    ml_models[ModelType.PROPHET] = ProphetModel()
    ml_models[ModelType.XGBOOST] = XGBoostModel()
    ml_models[ModelType.LSTM] = LSTMModel()
    print(f"Loaded {len(ml_models)} ML models")
    
    # Store in app state for access in routes
    app.state.ml_models = ml_models
    
    yield
    
    # Shutdown: Cleanup
    print("Shutting down...")
    ml_models.clear()


# Create FastAPI application
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="API for retail demand forecasting and inventory optimization",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Permite todos los orígenes en desarrollo
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(routes.router, prefix="/api/v1")


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "name": settings.app_name,
        "version": settings.app_version,
        "status": "online",
        "docs": "/docs"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "models_loaded": len(ml_models)
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "presentation.api.main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=settings.api_reload
    )
