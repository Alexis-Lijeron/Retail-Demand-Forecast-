"""
Prediction Entity - Domain Model
"""
from dataclasses import dataclass
from typing import Optional, List
from datetime import datetime
from enum import Enum


class ModelType(str, Enum):
    """Supported ML model types."""
    PROPHET = "prophet"
    XGBOOST = "xgboost"
    LSTM = "lstm"
    ENSEMBLE = "ensemble"


@dataclass
class PredictionInterval:
    """Prediction confidence interval."""
    lower_bound: float
    upper_bound: float
    confidence_level: float = 0.95
    
    def __post_init__(self):
        """Validate interval."""
        if self.lower_bound > self.upper_bound:
            raise ValueError("Lower bound cannot be greater than upper bound")
        if not 0 < self.confidence_level < 1:
            raise ValueError("Confidence level must be between 0 and 1")
    
    @property
    def width(self) -> float:
        """Width of the prediction interval."""
        return self.upper_bound - self.lower_bound


@dataclass
class Prediction:
    """
    Prediction entity representing a demand forecast.
    
    Contains the predicted value, confidence intervals, and metadata.
    """
    
    product_id: str
    date: datetime
    predicted_value: float
    model_type: ModelType
    interval: Optional[PredictionInterval] = None
    actual_value: Optional[float] = None
    features: Optional[dict] = None
    created_at: Optional[datetime] = None
    
    def __post_init__(self):
        """Validate prediction."""
        if not self.product_id:
            raise ValueError("Product ID cannot be empty")
        if self.predicted_value < 0:
            raise ValueError("Predicted value cannot be negative")
        if self.actual_value is not None and self.actual_value < 0:
            raise ValueError("Actual value cannot be negative")
    
    @property
    def error(self) -> Optional[float]:
        """Calculate prediction error if actual value is known."""
        if self.actual_value is not None:
            return self.predicted_value - self.actual_value
        return None
    
    @property
    def absolute_error(self) -> Optional[float]:
        """Calculate absolute error."""
        error = self.error
        return abs(error) if error is not None else None
    
    @property
    def percentage_error(self) -> Optional[float]:
        """Calculate percentage error."""
        if self.actual_value is not None and self.actual_value > 0:
            return (self.error / self.actual_value) * 100
        return None
    
    def is_within_interval(self) -> Optional[bool]:
        """Check if actual value falls within prediction interval."""
        if self.actual_value is None or self.interval is None:
            return None
        return (self.interval.lower_bound <= self.actual_value <= 
                self.interval.upper_bound)


@dataclass
class PredictionBatch:
    """Batch of predictions for a product over a time period."""
    
    product_id: str
    predictions: List[Prediction]
    model_type: ModelType
    start_date: datetime
    end_date: datetime
    
    def __post_init__(self):
        """Validate batch."""
        if not self.predictions:
            raise ValueError("Predictions list cannot be empty")
        if self.start_date > self.end_date:
            raise ValueError("Start date cannot be after end date")
    
    @property
    def mean_predicted_value(self) -> float:
        """Calculate mean predicted value across the batch."""
        return sum(p.predicted_value for p in self.predictions) / len(self.predictions)
    
    @property
    def total_predicted_demand(self) -> float:
        """Calculate total predicted demand."""
        return sum(p.predicted_value for p in self.predictions)
    
    def get_predictions_with_errors(self) -> List[Prediction]:
        """Get only predictions with actual values (for evaluation)."""
        return [p for p in self.predictions if p.actual_value is not None]
