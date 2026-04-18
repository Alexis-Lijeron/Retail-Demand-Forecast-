"""
Product Entity - Domain Model
"""
from dataclasses import dataclass
from typing import Optional
from datetime import datetime


@dataclass
class Product:
    """
    Product entity representing a retail product.
    
    This is a domain entity with business logic and invariants.
    """
    
    id: str
    name: str
    category: Optional[str] = None
    price: Optional[float] = None
    cost: Optional[float] = None
    unit: Optional[str] = "units"
    active: bool = True
    created_at: Optional[datetime] = None
    
    def __post_init__(self):
        """Validate product invariants."""
        if not self.id:
            raise ValueError("Product ID cannot be empty")
        if not self.name:
            raise ValueError("Product name cannot be empty")
        if self.price is not None and self.price < 0:
            raise ValueError("Product price cannot be negative")
        if self.cost is not None and self.cost < 0:
            raise ValueError("Product cost cannot be negative")
    
    @property
    def margin(self) -> Optional[float]:
        """Calculate profit margin if price and cost are available."""
        if self.price is not None and self.cost is not None and self.cost > 0:
            return (self.price - self.cost) / self.price
        return None
    
    def update_price(self, new_price: float) -> None:
        """Update product price with validation."""
        if new_price < 0:
            raise ValueError("Price cannot be negative")
        self.price = new_price
    
    def deactivate(self) -> None:
        """Mark product as inactive."""
        self.active = False
    
    def activate(self) -> None:
        """Mark product as active."""
        self.active = True
