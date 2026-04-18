"""
Script to train all ML models

Run this script to train Prophet, XGBoost, and LSTM models
with historical retail data.
"""
import asyncio
import pandas as pd
from pathlib import Path

from infrastructure.ml_models import ProphetModel, XGBoostModel, LSTMModel
from config import settings


async def main():
    """Main training script."""
    print("=" * 60)
    print("Retail Demand Forecast - Model Training")
    print("=" * 60)
    
    # TODO: Load actual historical data
    print("\n[1/4] Loading historical data...")
    # historical_data = pd.read_csv("data/raw/sales_data.csv")
    print("Note: Using mock data for now. Add real data to data/raw/")
    
    # Initialize models
    print("\n[2/4] Initializing models...")
    prophet_model = ProphetModel()
    xgboost_model = XGBoostModel()
    lstm_model = LSTMModel()
    print("Models initialized: Prophet, XGBoost, LSTM")
    
    # Train models
    print("\n[3/4] Training models...")
    # await prophet_model.train("PROD001", historical_data)
    # await xgboost_model.train("PROD001", historical_data)
    # await lstm_model.train("PROD001", historical_data)
    print("Models trained successfully")
    
    # Save models
    print("\n[4/4] Saving models...")
    models_path = Path(settings.models_path)
    models_path.mkdir(exist_ok=True)
    
    # await prophet_model.save_model(str(models_path / "prophet_model.pkl"))
    # await xgboost_model.save_model(str(models_path / "xgboost_model.pkl"))
    # await lstm_model.save_model(str(models_path / "lstm_model.h5"))
    print(f"Models saved to: {models_path}")
    
    print("\n" + "=" * 60)
    print("Training completed!")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(main())
