"""
Product Repository Interface (Port)
"""
from abc import ABC, abstractmethod
from typing import List, Optional
from domain.entities.product import Product


class IProductRepository(ABC):
    """Interface for product data access."""
    
    @abstractmethod
    async def get_all(self, active_only: bool = True) -> List[Product]:
        """Get all products."""
        pass
    
    @abstractmethod
    async def get_by_id(self, product_id: str) -> Optional[Product]:
        """Get product by ID."""
        pass
    
    @abstractmethod
    async def get_by_category(self, category: str) -> List[Product]:
        """Get products by category."""
        pass
    
    @abstractmethod
    async def save(self, product: Product) -> Product:
        """Save or update a product."""
        pass
    
    @abstractmethod
    async def delete(self, product_id: str) -> bool:
        """Delete a product."""
        pass
    
    @abstractmethod
    async def exists(self, product_id: str) -> bool:
        """Check if product exists."""
        pass
