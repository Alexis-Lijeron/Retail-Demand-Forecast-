"""
Configuration module for the application.
Uses pydantic-settings for environment variable management.
"""
from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # Application
    app_name: str = Field(default="Retail Demand Forecast API", alias="APP_NAME")
    app_version: str = Field(default="1.0.0", alias="APP_VERSION")
    debug: bool = Field(default=False, alias="DEBUG")
    environment: str = Field(default="production", alias="ENVIRONMENT")
    
    # API Configuration
    api_host: str = Field(default="0.0.0.0", alias="API_HOST")
    api_port: int = Field(default=8000, alias="API_PORT")
    api_reload: bool = Field(default=False, alias="API_RELOAD")
    
    # CORS
    cors_origins: List[str] = Field(
        default=[
            "http://localhost:3000",
            "http://localhost:8080",
            "http://127.0.0.1:5500",
            "http://127.0.0.1:8080",
            "http://localhost:5500",
            "http://localhost:5501",
            "http://localhost:5502",
            "null"  # Para archivos locales
        ],
        alias="CORS_ORIGINS"
    )
    
    # Paths
    data_raw_path: str = Field(default="./data/raw", alias="DATA_RAW_PATH")
    data_processed_path: str = Field(default="./data/processed", alias="DATA_PROCESSED_PATH")
    models_path: str = Field(default="./models", alias="MODELS_PATH")
    
    # Model Configuration
    prophet_seasonality_mode: str = Field(default="multiplicative", alias="PROPHET_SEASONALITY_MODE")
    xgboost_n_estimators: int = Field(default=100, alias="XGBOOST_N_ESTIMATORS")
    lstm_epochs: int = Field(default=50, alias="LSTM_EPOCHS")
    lstm_batch_size: int = Field(default=32, alias="LSTM_BATCH_SIZE")
    
    # Inventory Optimization
    service_level: float = Field(default=0.95, alias="SERVICE_LEVEL")
    lead_time_days: int = Field(default=7, alias="LEAD_TIME_DAYS")
    holding_cost_percentage: float = Field(default=0.20, alias="HOLDING_COST_PERCENTAGE")
    stockout_cost_multiplier: float = Field(default=3.0, alias="STOCKOUT_COST_MULTIPLIER")
    
    # Logging
    log_level: str = Field(default="INFO", alias="LOG_LEVEL")
    log_format: str = Field(default="json", alias="LOG_FORMAT")
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )


# Global settings instance
settings = Settings()
