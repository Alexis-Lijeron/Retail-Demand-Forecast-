"""
Inventory Optimization Use Case - Application Service

Orchestrates inventory optimization based on demand predictions.
"""
from datetime import datetime, timedelta

from domain.services.inventory_optimizer import InventoryOptimizer
from domain.entities.prediction import ModelType
from application.dtos.inventory_dto import (
    InventoryOptimizationRequest,
    InventoryOptimizationResponse
)


class InventoryOptimizationUseCase:
    """
    Use case for inventory optimization.
    
    Coordinates between ML predictions and inventory optimization logic.
    """
    
    def __init__(self, ml_models: dict):
        """
        Initialize use case with ML models.
        
        Args:
            ml_models: Dict of {ModelType: model_instance}
        """
        self.ml_models = ml_models
    
    async def optimize_inventory(
        self,
        request: InventoryOptimizationRequest
    ) -> InventoryOptimizationResponse:
        """
        Generate inventory optimization recommendations.
        
        Args:
            request: Optimization request DTO
        
        Returns:
            InventoryOptimizationResponse with recommendations
        """
        # Initialize optimizer with request parameters
        optimizer = InventoryOptimizer(
            service_level=request.service_level,
            lead_time_days=request.lead_time_days
        )
        
        # Build model priority using selected model first (if provided)
        default_priority = [ModelType.XGBOOST, ModelType.PROPHET, ModelType.LSTM]
        if request.model_type and request.model_type in default_priority:
            model_priority = [request.model_type] + [m for m in default_priority if m != request.model_type]
        else:
            model_priority = default_priority

        predictions = None
        
        end_date = datetime.now() + timedelta(days=30)
        start_date = datetime.now()
        
        for model_type in model_priority:
            model = self.ml_models.get(model_type)
            if model:
                try:
                    predictions = await model.predict(
                        product_id=request.product_id,
                        start_date=start_date,
                        end_date=end_date
                    )
                    break
                except Exception as e:
                    print(f"Model {model_type} failed: {e}")
                    continue
        
        if not predictions:
            raise ValueError("No ML model available for predictions")
        
        # Generate optimization recommendation
        recommendation = optimizer.optimize_from_predictions(
            predictions=predictions,
            current_stock=request.current_stock,
            product_cost=request.product_cost,
            ordering_cost=request.ordering_cost
        )
        
        # Convert to DTO
        return InventoryOptimizationResponse(
            product_id=recommendation.product_id,
            reorder_point=recommendation.reorder_point,
            safety_stock=recommendation.safety_stock,
            optimal_order_quantity=recommendation.optimal_order_quantity,
            current_stock=recommendation.current_stock,
            predicted_demand=recommendation.predicted_demand,
            status=recommendation.status.value,
            should_reorder=recommendation.should_reorder,
            recommended_order_quantity=recommendation.recommended_order_quantity,
            days_of_stock=recommendation.days_of_stock,
            action_message=recommendation.get_action_message(),
            estimated_cost_impact=recommendation.estimated_cost_impact
        )
