"""
Prediction Use Case - Application Service

Orchestrates prediction generation using ML models.
"""
from typing import List, Dict
from datetime import datetime

from domain.entities.prediction import Prediction, ModelType
from domain.services.model_evaluator import ModelEvaluator
from application.dtos.prediction_dto import (
    PredictionRequest,
    PredictionResponse,
    PredictionDataPoint,
    ModelComparisonResponse
)


class PredictionUseCase:
    """
    Use case for generating and comparing predictions.
    
    Coordinates between ML models and domain logic.
    """
    
    def __init__(self, ml_models: dict):
        """
        Initialize use case with ML models.
        
        Args:
            ml_models: Dict of {ModelType: model_instance}
        """
        self.ml_models = ml_models
        self.evaluator = ModelEvaluator()

    @staticmethod
    def _build_best_model_reason(best_model_str: str, valid_metrics: dict) -> str:
        sorted_by_rmse = sorted(valid_metrics.items(), key=lambda x: x[1]["rmse"])
        best_rmse = sorted_by_rmse[0][1]["rmse"]

        margin_text = ""
        if len(sorted_by_rmse) > 1:
            second_rmse = sorted_by_rmse[1][1]["rmse"]
            margin_text = f" La ventaja en RMSE frente al segundo mejor es {round(second_rmse - best_rmse, 2)}."

        mae = valid_metrics[best_model_str].get("mae")
        mape = valid_metrics[best_model_str].get("mape")
        return (
            f"{best_model_str.upper()} fue seleccionado porque tiene el RMSE mas bajo"
            f" ({round(best_rmse, 2)})."
            f" MAE={round(mae, 2) if mae is not None else '--'}"
            f" y MAPE={round(mape, 2) if mape is not None else '--'}%."
            f"{margin_text}"
        )

    async def _get_backtest_metrics(self, model, product_id: str):
        """Fallback metrics using historical backtesting window."""
        if not hasattr(model, "get_backtest_predictions"):
            return None

        backtest_predictions = await model.get_backtest_predictions(product_id, days=30)
        if not backtest_predictions:
            return None

        if not any(p.actual_value is not None for p in backtest_predictions):
            return None

        return self.evaluator.evaluate(backtest_predictions).to_dict()
    
    async def generate_prediction(
        self,
        request: PredictionRequest
    ) -> PredictionResponse:
        """
        Generate prediction for a product using specified model.
        
        Args:
            request: Prediction request DTO
        
        Returns:
            PredictionResponse with predictions and metrics
        """
        # Get appropriate ML model
        model = self.ml_models.get(request.model_type)
        if not model:
            raise ValueError(f"Model {request.model_type} not available")
        
        # Generate predictions using ML model
        predictions = await model.predict(
            product_id=request.product_id,
            start_date=request.start_date,
            end_date=request.end_date
        )
        
        # Convert to DTOs
        prediction_points = [
            PredictionDataPoint(
                date=p.date,
                predicted_value=p.predicted_value,
                lower_bound=p.interval.lower_bound if p.interval else None,
                upper_bound=p.interval.upper_bound if p.interval else None,
                actual_value=p.actual_value
            )
            for p in predictions
        ]
        
        # Calculate metrics if we have actual values
        metrics = None
        if any(p.actual_value is not None for p in predictions):
            model_metrics = self.evaluator.evaluate(predictions)
            metrics = model_metrics.to_dict()
        else:
            metrics = await self._get_backtest_metrics(model, request.product_id)
        
        return PredictionResponse(
            product_id=request.product_id,
            model_type=request.model_type,
            predictions=prediction_points,
            metrics=metrics
        )
    
    async def compare_models(
        self,
        product_id: str,
        start_date: datetime,
        end_date: datetime,
        mode: str = "forecast",
        days: int = 30
    ) -> ModelComparisonResponse:
        """
        Compare all available models for a product.
        
        Args:
            product_id: Product identifier
            start_date: Start date for comparison
            end_date: End date for comparison
        
        Returns:
            ModelComparisonResponse with comparison results
        """
        all_predictions = {}
        all_metrics = {}
        comparison_start = start_date
        comparison_end = end_date
        
        # Generate predictions with each model
        for model_type, model in self.ml_models.items():
            try:
                if mode == "backtest" and hasattr(model, "get_backtest_predictions"):
                    predictions = await model.get_backtest_predictions(product_id=product_id, days=days)
                else:
                    predictions = await model.predict(
                        product_id=product_id,
                        start_date=start_date,
                        end_date=end_date
                    )

                if predictions:
                    model_start = min(p.date for p in predictions)
                    model_end = max(p.date for p in predictions)
                    if model_start < comparison_start:
                        comparison_start = model_start
                    if model_end > comparison_end:
                        comparison_end = model_end
                
                # Convert to data points
                prediction_points = [
                    PredictionDataPoint(
                        date=p.date,
                        predicted_value=p.predicted_value,
                        lower_bound=p.interval.lower_bound if p.interval else None,
                        upper_bound=p.interval.upper_bound if p.interval else None,
                        actual_value=p.actual_value
                    )
                    for p in predictions
                ]
                
                all_predictions[model_type.value] = prediction_points
                
                # Calculate metrics
                if any(p.actual_value is not None for p in predictions):
                    metrics = self.evaluator.evaluate(predictions)
                    all_metrics[model_type.value] = metrics.to_dict()
                else:
                    all_metrics[model_type.value] = await self._get_backtest_metrics(
                        model,
                        product_id
                    )
                    
            except Exception as e:
                print(f"Error with model {model_type}: {e}")
                all_predictions[model_type.value] = []
                all_metrics[model_type.value] = None
        
        # Determine best model (if metrics available)
        best_model = ModelType.PROPHET  # Default
        best_model_reason = "No hubo metricas suficientes para determinar el mejor modelo."
        if all_metrics:
            # Find model with lowest RMSE
            valid_metrics = {k: v for k, v in all_metrics.items() if v}
            if valid_metrics:
                best_model_str = min(
                    valid_metrics.items(),
                    key=lambda x: x[1]["rmse"]
                )[0]
                best_model = ModelType(best_model_str)
                best_model_reason = self._build_best_model_reason(best_model_str, valid_metrics)
        
        return ModelComparisonResponse(
            product_id=product_id,
            period_start=comparison_start,
            period_end=comparison_end,
            models=all_predictions,
            metrics=all_metrics,
            best_model=best_model,
            best_model_reason=best_model_reason
        )
