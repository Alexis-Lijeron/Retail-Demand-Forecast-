"""
Base ML Model Interface

Defines the contract that all ML models must implement.
"""
from abc import ABC, abstractmethod
from typing import List
from datetime import datetime
from domain.entities.prediction import Prediction


class IMLModel(ABC):
    """Interface for ML models used in demand forecasting."""
    
    @abstractmethod
    async def predict(
        self,
        product_id: str,
        start_date: datetime,
        end_date: datetime
    ) -> List[Prediction]:
        """
        Generate predictions for a product within a date range.
        
        Args:
            product_id: Product identifier
            start_date: Start date for predictions
            end_date: End date for predictions
        
        Returns:
            List of Prediction entities
        """
        pass
    
    @abstractmethod
    async def train(self, product_id: str, historical_data: any) -> None:
        """
        Train the model with historical data.
        
        Args:
            product_id: Product identifier
            historical_data: Historical sales data
        """
        pass
    
    @abstractmethod
    async def save_model(self, path: str) -> None:
        """Save trained model to disk."""
        pass
    
    @abstractmethod
    async def load_model(self, path: str) -> None:
        """Load trained model from disk."""
        pass
    
    @property
    @abstractmethod
    def model_name(self) -> str:
        """Return model name."""
        pass
