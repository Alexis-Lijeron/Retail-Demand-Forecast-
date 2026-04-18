"""
Prediction Repository Interface (Port)

Defines the contract for prediction data access.
Infrastructure layer will provide concrete implementation.
"""
from abc import ABC, abstractmethod
from typing import List, Optional
from datetime import datetime
from domain.entities.prediction import Prediction, ModelType


class IPredictionRepository(ABC):
    """Interface for prediction data access."""
    
    @abstractmethod
    async def save(self, prediction: Prediction) -> Prediction:
        """Save a prediction."""
        pass
    
    @abstractmethod
    async def save_batch(self, predictions: List[Prediction]) -> List[Prediction]:
        """Save multiple predictions."""
        pass
    
    @abstractmethod
    async def get_by_product_and_date(
        self,
        product_id: str,
        start_date: datetime,
        end_date: datetime,
        model_type: Optional[ModelType] = None
    ) -> List[Prediction]:
        """Get predictions for a product within a date range."""
        pass
    
    @abstractmethod
    async def get_latest(
        self,
        product_id: str,
        model_type: Optional[ModelType] = None,
        limit: int = 10
    ) -> List[Prediction]:
        """Get latest predictions for a product."""
        pass
    
    @abstractmethod
    async def delete_by_product(
        self,
        product_id: str,
        model_type: Optional[ModelType] = None
    ) -> int:
        """Delete predictions for a product."""
        pass
