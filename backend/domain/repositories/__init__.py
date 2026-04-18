"""Repository interfaces (ports) for data access."""

from .prediction_repository import IPredictionRepository
from .product_repository import IProductRepository

__all__ = [
    "IPredictionRepository",
    "IProductRepository",
]
