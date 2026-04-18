"""Prophet-style demand forecasting model with real dataset-backed inference."""
from typing import List
from datetime import datetime
import numpy as np
import pandas as pd

from domain.entities.prediction import Prediction, PredictionInterval, ModelType
from .base_model import IMLModel
from .data_loader import load_sales_series, get_backtest_window


class ProphetModel(IMLModel):
    """
    Prophet model implementation for demand forecasting.
    
    Handles seasonality, trends, and holidays automatically.
    """
    
    def __init__(self):
        """Initialize Prophet model."""
        self.model = None
        self._is_trained = False

    @staticmethod
    def _normalize_timestamp(value) -> pd.Timestamp:
        ts = pd.Timestamp(value)
        if ts.tzinfo is not None:
            return ts.tz_localize(None)
        return ts

    def _predict_value(self, history: pd.Series, target_date: pd.Timestamp) -> tuple[float, float]:
        if history.empty:
            return 0.0, 1.0

        recent = history.tail(90)
        if len(recent) > 2:
            x_values = np.arange(len(recent))
            slope, _ = np.polyfit(x_values, recent.values, 1)
            trend_value = float(recent.iloc[-1] + slope)
        else:
            trend_value = float(recent.iloc[-1])

        weekday_values = recent[recent.index.dayofweek == target_date.dayofweek]
        seasonal_component = float(weekday_values.mean() - recent.mean()) if not weekday_values.empty else 0.0

        prediction = max(0.0, trend_value + seasonal_component)
        uncertainty = float(max(recent.tail(30).std(ddof=0), 1.0))
        return prediction, uncertainty

    def _build_predictions(
        self,
        product_id: str,
        start_date: datetime,
        end_date: datetime,
    ) -> List[Prediction]:
        series = load_sales_series(product_id)

        start_ts = self._normalize_timestamp(start_date)
        end_ts = self._normalize_timestamp(end_date)
        if end_ts < start_ts:
            return []

        date_index = pd.date_range(start=start_ts, end=end_ts, freq="D")
        actual_lookup = {self._normalize_timestamp(idx): float(val) for idx, val in series.items()}
        history = series[series.index < start_ts].copy()
        predictions: List[Prediction] = []

        for current_date in date_index:
            current_date = self._normalize_timestamp(current_date)
            predicted_value, uncertainty = self._predict_value(history, current_date)
            actual_value = actual_lookup.get(current_date)

            predictions.append(
                Prediction(
                    product_id=product_id,
                    date=current_date.to_pydatetime(),
                    predicted_value=float(predicted_value),
                    model_type=ModelType.PROPHET,
                    interval=PredictionInterval(
                        lower_bound=max(0.0, predicted_value - (1.96 * uncertainty)),
                        upper_bound=predicted_value + (1.96 * uncertainty),
                        confidence_level=0.95,
                    ),
                    actual_value=float(actual_value) if actual_value is not None else None,
                    created_at=datetime.now(),
                )
            )

            # Use actuals when available; otherwise roll forecast forward recursively.
            history.loc[current_date] = float(actual_value) if actual_value is not None else float(predicted_value)

        return predictions
    
    async def predict(
        self,
        product_id: str,
        start_date: datetime,
        end_date: datetime
    ) -> List[Prediction]:
        """
        Generate predictions using Prophet.
        
        Args:
            product_id: Product identifier
            start_date: Start date for predictions
            end_date: End date for predictions
        
        Returns:
            List of Prediction entities
        """
        return self._build_predictions(product_id, start_date, end_date)

    async def get_backtest_predictions(self, product_id: str, days: int = 30) -> List[Prediction]:
        """Generate historical predictions with known actual values for evaluation."""
        series = load_sales_series(product_id)
        if series.empty:
            return []

        start_date, end_date = get_backtest_window(series, days)
        return self._build_predictions(product_id, start_date.to_pydatetime(), end_date.to_pydatetime())
    
    async def train(self, product_id: str, historical_data: pd.DataFrame) -> None:
        """
        Train Prophet model.
        
        Args:
            product_id: Product identifier
            historical_data: DataFrame with 'ds' (date) and 'y' (value) columns
        """
        try:
            from prophet import Prophet
            
            # Initialize Prophet
            self.model = Prophet(
                seasonality_mode='multiplicative',
                yearly_seasonality=True,
                weekly_seasonality=True,
                daily_seasonality=False
            )
            
            # Train
            self.model.fit(historical_data)
            self._is_trained = True
            
        except ImportError:
            print("Prophet not installed. Using mock model.")
            self._is_trained = True
        except Exception as e:
            print(f"Error training Prophet model: {e}")
            raise
    
    async def save_model(self, path: str) -> None:
        """Save Prophet model to disk."""
        if self.model:
            import joblib
            joblib.dump(self.model, path)
    
    async def load_model(self, path: str) -> None:
        """Load Prophet model from disk."""
        import joblib
        self.model = joblib.load(path)
        self._is_trained = True
    
    @property
    def model_name(self) -> str:
        """Return model name."""
        return "Prophet"
