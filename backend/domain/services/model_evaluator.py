"""
Model Evaluator Domain Service

Business logic for evaluating ML model performance.
"""
from typing import List, Dict
from domain.entities.prediction import Prediction, ModelType
import math


class ModelMetrics:
    """Container for model evaluation metrics."""
    
    def __init__(
        self,
        rmse: float,
        mae: float,
        mape: float,
        r_squared: float = None,
        predictions_count: int = 0
    ):
        self.rmse = rmse
        self.mae = mae
        self.mape = mape
        self.r_squared = r_squared
        self.predictions_count = predictions_count
    
    def to_dict(self) -> Dict:
        """Convert metrics to dictionary."""
        return {
            "rmse": round(self.rmse, 2),
            "mae": round(self.mae, 2),
            "mape": round(self.mape, 2),
            "r_squared": round(self.r_squared, 4) if self.r_squared else None,
            "predictions_count": self.predictions_count
        }


class ModelEvaluator:
    """
    Domain service for model evaluation.
    
    Calculates various error metrics for forecast evaluation.
    """
    
    @staticmethod
    def calculate_rmse(predictions: List[Prediction]) -> float:
        """
        Calculate Root Mean Square Error.
        
        RMSE = √(Σ(predicted - actual)² / n)
        
        Args:
            predictions: List of predictions with actual values
        
        Returns:
            RMSE value
        """
        valid_preds = [p for p in predictions if p.actual_value is not None]
        
        if not valid_preds:
            return 0.0
        
        squared_errors = [(p.predicted_value - p.actual_value) ** 2 
                         for p in valid_preds]
        mse = sum(squared_errors) / len(squared_errors)
        rmse = math.sqrt(mse)
        
        return rmse
    
    @staticmethod
    def calculate_mae(predictions: List[Prediction]) -> float:
        """
        Calculate Mean Absolute Error.
        
        MAE = Σ|predicted - actual| / n
        
        Args:
            predictions: List of predictions with actual values
        
        Returns:
            MAE value
        """
        valid_preds = [p for p in predictions if p.actual_value is not None]
        
        if not valid_preds:
            return 0.0
        
        absolute_errors = [abs(p.predicted_value - p.actual_value) 
                          for p in valid_preds]
        mae = sum(absolute_errors) / len(absolute_errors)
        
        return mae
    
    @staticmethod
    def calculate_mape(predictions: List[Prediction]) -> float:
        """
        Calculate Mean Absolute Percentage Error.
        
        MAPE = (Σ|predicted - actual| / actual) / n × 100
        
        Args:
            predictions: List of predictions with actual values
        
        Returns:
            MAPE value (as percentage)
        """
        valid_preds = [p for p in predictions 
                      if p.actual_value is not None and p.actual_value > 0]
        
        if not valid_preds:
            return 0.0
        
        percentage_errors = [abs((p.predicted_value - p.actual_value) / p.actual_value) 
                            for p in valid_preds]
        mape = (sum(percentage_errors) / len(percentage_errors)) * 100
        
        return mape
    
    @staticmethod
    def calculate_r_squared(predictions: List[Prediction]) -> float:
        """
        Calculate R-squared (coefficient of determination).
        
        R² = 1 - (SS_res / SS_tot)
        
        Args:
            predictions: List of predictions with actual values
        
        Returns:
            R² value
        """
        valid_preds = [p for p in predictions if p.actual_value is not None]
        
        if not valid_preds:
            return 0.0
        
        # Mean of actual values
        actual_values = [p.actual_value for p in valid_preds]
        mean_actual = sum(actual_values) / len(actual_values)
        
        # Total sum of squares
        ss_tot = sum((actual - mean_actual) ** 2 for actual in actual_values)
        
        if ss_tot == 0:
            return 0.0
        
        # Residual sum of squares
        ss_res = sum((p.actual_value - p.predicted_value) ** 2 
                    for p in valid_preds)
        
        r_squared = 1 - (ss_res / ss_tot)
        
        return r_squared
    
    def evaluate(self, predictions: List[Prediction]) -> ModelMetrics:
        """
        Calculate all evaluation metrics.
        
        Args:
            predictions: List of predictions with actual values
        
        Returns:
            ModelMetrics object with all metrics
        """
        if not predictions:
            return ModelMetrics(0.0, 0.0, 0.0, 0.0, 0)
        
        rmse = self.calculate_rmse(predictions)
        mae = self.calculate_mae(predictions)
        mape = self.calculate_mape(predictions)
        r_squared = self.calculate_r_squared(predictions)
        
        valid_count = len([p for p in predictions if p.actual_value is not None])
        
        return ModelMetrics(
            rmse=rmse,
            mae=mae,
            mape=mape,
            r_squared=r_squared,
            predictions_count=valid_count
        )
    
    def compare_models(
        self,
        predictions_by_model: Dict[ModelType, List[Prediction]]
    ) -> Dict[ModelType, ModelMetrics]:
        """
        Compare multiple models.
        
        Args:
            predictions_by_model: Dict mapping model type to predictions
        
        Returns:
            Dict mapping model type to metrics
        """
        results = {}
        
        for model_type, predictions in predictions_by_model.items():
            results[model_type] = self.evaluate(predictions)
        
        return results
    
    @staticmethod
    def get_best_model(
        metrics_by_model: Dict[ModelType, ModelMetrics],
        metric: str = "rmse"
    ) -> ModelType:
        """
        Determine best model based on a metric.
        
        Args:
            metrics_by_model: Dict mapping model type to metrics
            metric: Metric to use for comparison (rmse, mae, mape)
        
        Returns:
            Best performing model type
        """
        if not metrics_by_model:
            raise ValueError("No metrics provided")
        
        # Lower is better for error metrics
        best_model = min(
            metrics_by_model.items(),
            key=lambda x: getattr(x[1], metric)
        )[0]
        
        return best_model
