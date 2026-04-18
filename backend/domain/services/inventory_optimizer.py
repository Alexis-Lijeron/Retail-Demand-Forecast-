"""
Inventory Optimizer Domain Service

Pure business logic for inventory optimization calculations.
No dependencies on infrastructure or frameworks.
"""
from typing import List
import math
from domain.entities.inventory import InventoryRecommendation
from domain.entities.prediction import Prediction


class InventoryOptimizer:
    """
    Domain service for inventory optimization calculations.
    
    Implements various inventory management algorithms:
    - Safety stock calculation
    - Reorder point determination
    - Economic Order Quantity (EOQ)
    - Service level optimization
    """
    
    def __init__(
        self,
        service_level: float = 0.95,
        lead_time_days: int = 7,
        holding_cost_percentage: float = 0.20,
        stockout_cost_multiplier: float = 3.0
    ):
        """
        Initialize optimizer with default parameters.
        
        Args:
            service_level: Desired service level (0-1)
            lead_time_days: Lead time for reordering in days
            holding_cost_percentage: Annual holding cost as % of item value
            stockout_cost_multiplier: Stockout cost relative to unit cost
        """
        self.service_level = service_level
        self.lead_time_days = lead_time_days
        self.holding_cost_percentage = holding_cost_percentage
        self.stockout_cost_multiplier = stockout_cost_multiplier
    
    def calculate_safety_stock(
        self,
        demand_std: float,
        z_score: float = 1.65  # 95% service level
    ) -> float:
        """
        Calculate safety stock using statistical method.
        
        Safety Stock = Z * σ * √L
        where:
        - Z = service level z-score
        - σ = standard deviation of demand
        - L = lead time
        
        Args:
            demand_std: Standard deviation of daily demand
            z_score: Z-score for desired service level
        
        Returns:
            Safety stock quantity
        """
        if demand_std <= 0:
            return 0.0
        
        lead_time_factor = math.sqrt(self.lead_time_days)
        safety_stock = z_score * demand_std * lead_time_factor
        
        return max(0.0, safety_stock)
    
    def calculate_reorder_point(
        self,
        average_daily_demand: float,
        safety_stock: float
    ) -> float:
        """
        Calculate reorder point.
        
        ROP = (Average Daily Demand × Lead Time) + Safety Stock
        
        Args:
            average_daily_demand: Average daily demand
            safety_stock: Calculated safety stock
        
        Returns:
            Reorder point quantity
        """
        lead_time_demand = average_daily_demand * self.lead_time_days
        reorder_point = lead_time_demand + safety_stock
        
        return max(0.0, reorder_point)
    
    def calculate_eoq(
        self,
        annual_demand: float,
        ordering_cost: float,
        holding_cost: float
    ) -> float:
        """
        Calculate Economic Order Quantity (EOQ).
        
        EOQ = √(2 × D × S / H)
        where:
        - D = annual demand
        - S = ordering cost per order
        - H = holding cost per unit per year
        
        Args:
            annual_demand: Annual demand quantity
            ordering_cost: Fixed cost per order
            holding_cost: Annual holding cost per unit
        
        Returns:
            Optimal order quantity
        """
        if annual_demand <= 0 or holding_cost <= 0:
            return 0.0
        
        eoq = math.sqrt((2 * annual_demand * ordering_cost) / holding_cost)
        
        return max(0.0, eoq)
    
    def get_z_score(self, service_level: float = None) -> float:
        """
        Get z-score for service level.
        
        Common mappings:
        - 90% = 1.28
        - 95% = 1.65
        - 99% = 2.33
        
        Args:
            service_level: Desired service level (0-1)
        
        Returns:
            Z-score
        """
        sl = service_level if service_level else self.service_level
        
        # Simplified mapping (could use scipy.stats.norm.ppf for precision)
        z_scores = {
            0.90: 1.28,
            0.95: 1.65,
            0.98: 2.05,
            0.99: 2.33
        }
        
        # Find closest service level
        closest = min(z_scores.keys(), key=lambda x: abs(x - sl))
        return z_scores[closest]
    
    def optimize_from_predictions(
        self,
        predictions: List[Prediction],
        current_stock: float = None,
        product_cost: float = None,
        ordering_cost: float = 50.0
    ) -> InventoryRecommendation:
        """
        Generate inventory recommendation from demand predictions.
        
        Args:
            predictions: List of demand predictions
            current_stock: Current inventory level
            product_cost: Unit cost of product
            ordering_cost: Fixed cost per order
        
        Returns:
            InventoryRecommendation with optimization results
        """
        if not predictions:
            raise ValueError("Predictions list cannot be empty")
        
        # Calculate demand statistics
        predicted_values = [p.predicted_value for p in predictions]
        avg_demand = sum(predicted_values) / len(predicted_values)
        
        # Calculate standard deviation
        variance = sum((x - avg_demand) ** 2 for x in predicted_values) / len(predicted_values)
        std_demand = math.sqrt(variance)
        
        # Get z-score for service level
        z_score = self.get_z_score()
        
        # Calculate safety stock
        safety_stock = self.calculate_safety_stock(std_demand, z_score)
        
        # Calculate reorder point
        reorder_point = self.calculate_reorder_point(avg_demand, safety_stock)
        
        # Calculate optimal order quantity
        if product_cost and product_cost > 0:
            annual_demand = avg_demand * 365
            holding_cost = product_cost * self.holding_cost_percentage
            optimal_qty = self.calculate_eoq(annual_demand, ordering_cost, holding_cost)
        else:
            # Fallback: order for 1-2 weeks of demand
            optimal_qty = avg_demand * 10
        
        # Calculate costs
        holding_cost_value = product_cost * self.holding_cost_percentage if product_cost else None
        stockout_cost_value = product_cost * self.stockout_cost_multiplier if product_cost else None
        
        # Total predicted demand
        total_predicted = sum(predicted_values)
        
        return InventoryRecommendation(
            product_id=predictions[0].product_id,
            reorder_point=reorder_point,
            safety_stock=safety_stock,
            optimal_order_quantity=optimal_qty,
            current_stock=current_stock,
            predicted_demand=total_predicted,
            lead_time_days=self.lead_time_days,
            service_level=self.service_level,
            holding_cost=holding_cost_value,
            stockout_cost=stockout_cost_value
        )
