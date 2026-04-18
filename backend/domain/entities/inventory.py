"""
Inventory Entity - Domain Model
"""
from dataclasses import dataclass
from typing import Optional
from datetime import datetime
from enum import Enum


class InventoryStatus(str, Enum):
    """Inventory status indicators."""
    OPTIMAL = "optimal"
    OVERSTOCK = "overstock"
    UNDERSTOCK = "understock"
    CRITICAL = "critical"


@dataclass
class InventoryRecommendation:
    """
    Inventory recommendation based on demand predictions.
    
    Encapsulates inventory optimization logic and business rules.
    """
    
    product_id: str
    reorder_point: float
    safety_stock: float
    optimal_order_quantity: float
    current_stock: Optional[float] = None
    predicted_demand: Optional[float] = None
    lead_time_days: int = 7
    service_level: float = 0.95
    holding_cost: Optional[float] = None
    stockout_cost: Optional[float] = None
    created_at: Optional[datetime] = None
    
    def __post_init__(self):
        """Validate inventory recommendation."""
        if self.reorder_point < 0:
            raise ValueError("Reorder point cannot be negative")
        if self.safety_stock < 0:
            raise ValueError("Safety stock cannot be negative")
        if self.optimal_order_quantity < 0:
            raise ValueError("Optimal order quantity cannot be negative")
        if not 0 < self.service_level <= 1:
            raise ValueError("Service level must be between 0 and 1")
        if self.lead_time_days < 0:
            raise ValueError("Lead time cannot be negative")
    
    @property
    def status(self) -> InventoryStatus:
        """Determine inventory status based on current stock and reorder point."""
        if self.current_stock is None:
            return InventoryStatus.OPTIMAL
        
        # Critical: below safety stock
        if self.current_stock < self.safety_stock:
            return InventoryStatus.CRITICAL
        
        # Understock: below reorder point
        if self.current_stock < self.reorder_point:
            return InventoryStatus.UNDERSTOCK
        
        # Overstock: significantly above reorder point
        overstock_threshold = self.reorder_point + (2 * self.optimal_order_quantity)
        if self.current_stock > overstock_threshold:
            return InventoryStatus.OVERSTOCK
        
        return InventoryStatus.OPTIMAL
    
    @property
    def should_reorder(self) -> bool:
        """Check if reorder is needed."""
        if self.current_stock is None:
            return False
        return self.current_stock <= self.reorder_point
    
    @property
    def recommended_order_quantity(self) -> float:
        """Calculate recommended order quantity."""
        if not self.should_reorder:
            return 0.0
        
        if self.current_stock is None:
            return self.optimal_order_quantity
        
        # Order enough to reach optimal level
        target_stock = self.reorder_point + self.optimal_order_quantity
        quantity_needed = target_stock - self.current_stock
        
        return max(0.0, quantity_needed)
    
    @property
    def days_of_stock(self) -> Optional[float]:
        """Estimate days of stock remaining based on predicted demand."""
        if self.current_stock is None or self.predicted_demand is None:
            return None
        
        if self.predicted_demand <= 0:
            return float('inf')
        
        # Daily demand (assuming predicted_demand is for the period)
        daily_demand = self.predicted_demand / 30  # Assuming monthly prediction
        return self.current_stock / daily_demand if daily_demand > 0 else float('inf')
    
    @property
    def estimated_cost_impact(self) -> Optional[float]:
        """Estimate cost impact of current inventory position."""
        if self.current_stock is None:
            return None
        
        cost = 0.0
        
        # Holding cost for excess inventory
        if self.holding_cost and self.current_stock > self.reorder_point:
            excess = self.current_stock - self.reorder_point
            cost += excess * self.holding_cost
        
        # Stockout risk cost
        if self.stockout_cost and self.current_stock < self.safety_stock:
            shortage = self.safety_stock - self.current_stock
            cost += shortage * self.stockout_cost
        
        return cost
    
    def get_action_message(self) -> str:
        """Get human-readable action message."""
        if self.status == InventoryStatus.CRITICAL:
            return f"CRITICO: Ordenar {self.recommended_order_quantity:.0f} unidades URGENTE"
        elif self.status == InventoryStatus.UNDERSTOCK:
            return f"Ordenar {self.recommended_order_quantity:.0f} unidades pronto"
        elif self.status == InventoryStatus.OVERSTOCK:
            return "Sobre-stock: Reducir nuevas ordenes"
        else:
            return "Nivel de inventario optimo"
