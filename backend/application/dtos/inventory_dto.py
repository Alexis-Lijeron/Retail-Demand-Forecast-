"""Inventory optimization DTOs."""

from pydantic import BaseModel, Field
from typing import Optional
from domain.entities.prediction import ModelType


class InventoryOptimizationRequest(BaseModel):
    """Request for inventory optimization."""
    product_id: str = Field(..., description="Product identifier")
    model_type: Optional[ModelType] = Field(default=None, description="Preferred ML model")
    current_stock: Optional[float] = Field(None, description="Current inventory level")
    product_cost: Optional[float] = Field(None, description="Unit cost of product")
    ordering_cost: float = Field(default=50.0, description="Fixed cost per order")
    service_level: float = Field(default=0.95, description="Desired service level")
    lead_time_days: int = Field(default=7, description="Lead time in days")
    
    class Config:
        json_schema_extra = {
            "example": {
                "product_id": "PROD001",
                "model_type": "xgboost",
                "current_stock": 250,
                "product_cost": 15.50,
                "ordering_cost": 50.0,
                "service_level": 0.95,
                "lead_time_days": 7
            }
        }


class InventoryOptimizationResponse(BaseModel):
    """Response with inventory recommendations."""
    product_id: str
    reorder_point: float
    safety_stock: float
    optimal_order_quantity: float
    current_stock: Optional[float]
    predicted_demand: float
    status: str
    should_reorder: bool
    recommended_order_quantity: float
    days_of_stock: Optional[float]
    action_message: str
    estimated_cost_impact: Optional[float]
    
    class Config:
        json_schema_extra = {
            "example": {
                "product_id": "PROD001",
                "reorder_point": 180.5,
                "safety_stock": 50.2,
                "optimal_order_quantity": 300,
                "current_stock": 250,
                "predicted_demand": 450.5,
                "status": "optimal",
                "should_reorder": False,
                "recommended_order_quantity": 0,
                "days_of_stock": 16.6,
                "action_message": "Nivel de inventario optimo",
                "estimated_cost_impact": 0.0
            }
        }
