"""Prediction DTOs for API requests/responses."""

from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime
from domain.entities.prediction import ModelType


class PredictionRequest(BaseModel):
    """Request to generate predictions."""
    product_id: str = Field(..., description="Product identifier")
    start_date: datetime = Field(..., description="Start date for predictions")
    end_date: datetime = Field(..., description="End date for predictions")
    model_type: ModelType = Field(default=ModelType.PROPHET, description="ML model to use")
    
    class Config:
        json_schema_extra = {
            "example": {
                "product_id": "PROD001",
                "start_date": "2024-01-01T00:00:00",
                "end_date": "2024-01-31T00:00:00",
                "model_type": "prophet"
            }
        }


class PredictionDataPoint(BaseModel):
    """Single prediction data point."""
    date: datetime
    predicted_value: float
    lower_bound: Optional[float] = None
    upper_bound: Optional[float] = None
    actual_value: Optional[float] = None


class PredictionResponse(BaseModel):
    """Response with predictions."""
    product_id: str
    model_type: ModelType
    predictions: List[PredictionDataPoint]
    metrics: Optional[dict] = None
    
    class Config:
        json_schema_extra = {
            "example": {
                "product_id": "PROD001",
                "model_type": "prophet",
                "predictions": [
                    {
                        "date": "2024-01-01T00:00:00",
                        "predicted_value": 150.5,
                        "lower_bound": 140.2,
                        "upper_bound": 160.8
                    }
                ],
                "metrics": {
                    "rmse": 12.5,
                    "mae": 10.2,
                    "mape": 8.5
                }
            }
        }


class ModelComparisonResponse(BaseModel):
    """Response comparing multiple models."""
    product_id: str
    period_start: datetime
    period_end: datetime
    models: dict = Field(..., description="Predictions by model type")
    metrics: dict = Field(..., description="Metrics by model type")
    best_model: ModelType = Field(..., description="Best performing model")
    best_model_reason: Optional[str] = Field(default=None, description="Explanation of why this model is best")
    
    class Config:
        json_schema_extra = {
            "example": {
                "product_id": "PROD001",
                "period_start": "2024-01-01T00:00:00",
                "period_end": "2024-01-31T00:00:00",
                "models": {
                    "prophet": [],
                    "xgboost": [],
                    "lstm": []
                },
                "metrics": {
                    "prophet": {"rmse": 12.5, "mae": 10.2, "mape": 8.5},
                    "xgboost": {"rmse": 11.8, "mae": 9.8, "mape": 7.9},
                    "lstm": {"rmse": 13.2, "mae": 10.8, "mape": 9.1}
                },
                "best_model": "xgboost",
                "best_model_reason": "Tiene el menor RMSE y una ventaja de 0.7 frente al segundo mejor."
            }
        }
