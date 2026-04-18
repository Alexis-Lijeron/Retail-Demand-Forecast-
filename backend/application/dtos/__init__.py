"""Application DTOs (Data Transfer Objects)."""

from .prediction_dto import PredictionRequest, PredictionResponse, ModelComparisonResponse
from .inventory_dto import InventoryOptimizationRequest, InventoryOptimizationResponse

__all__ = [
    "PredictionRequest",
    "PredictionResponse",
    "ModelComparisonResponse",
    "InventoryOptimizationRequest",
    "InventoryOptimizationResponse",
]
