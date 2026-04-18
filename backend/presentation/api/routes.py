"""
API Routes

Defines all API endpoints.
"""
from fastapi import APIRouter, HTTPException, Request
from typing import List
from datetime import datetime, timedelta
from pathlib import Path
import re

import pandas as pd
from pydantic import BaseModel, Field

from application.use_cases import PredictionUseCase, InventoryOptimizationUseCase
from application.dtos import (
    PredictionRequest,
    PredictionResponse,
    ModelComparisonResponse,
    InventoryOptimizationRequest,
    InventoryOptimizationResponse
)
from domain.entities.prediction import ModelType
from config import settings
from infrastructure.ml_models.data_loader import (
    clear_data_caches,
    load_products_metadata,
    load_full_sales,
    load_full_sales_raw,
)

router = APIRouter()


def _load_optional_products_catalog() -> pd.DataFrame:
    backend_root = Path(__file__).resolve().parents[2]
    configured = Path(settings.data_processed_path)
    processed_path = configured if configured.is_absolute() else (backend_root / configured)
    catalog_file = (processed_path / "products_catalog.csv").resolve()

    if not catalog_file.exists():
        return pd.DataFrame(columns=["item", "name", "category", "price"])

    catalog_df = pd.read_csv(catalog_file)
    if "item" in catalog_df.columns:
        catalog_df["item"] = pd.to_numeric(catalog_df["item"], errors="coerce").astype("Int64")
    return catalog_df


def _clean_catalog_name(name: str) -> str:
    if not isinstance(name, str):
        return ""
    # Remove trailing numeric suffix patterns like "Nombre 001".
    return re.sub(r"\s+\d{3}$", "", name).strip()


class HistoricalPoint(BaseModel):
    date: datetime
    sales: float = Field(..., ge=0)


class HistoricalImportRequest(BaseModel):
    product_id: str
    data: List[HistoricalPoint]


def _base_product_id(product_id: str) -> str:
    marker = "__uploaded"
    return product_id[: -len(marker)] if product_id.endswith(marker) else product_id


@router.post("/predict", response_model=PredictionResponse)
async def generate_prediction(
    request: PredictionRequest,
    app_request: Request
):
    """
    Generate demand prediction for a product.
    
    Args:
        request: Prediction request with product_id, dates, and model type
    
    Returns:
        PredictionResponse with predictions and metrics
    """
    try:
        # Get ML models from app state
        ml_models = app_request.app.state.ml_models
        
        # Create use case and execute
        use_case = PredictionUseCase(ml_models)
        result = await use_case.generate_prediction(request)
        
        return result
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@router.get("/compare-models/{product_id}", response_model=ModelComparisonResponse)
async def compare_models(
    product_id: str,
    days: int = 30,
    mode: str = "forecast",
    app_request: Request = None
):
    """
    Compare all ML models for a product.
    
    Args:
        product_id: Product identifier
        days: Number of days to forecast (default: 30)
        mode: forecast (futuro) o backtest (validacion historica)
    
    Returns:
        ModelComparisonResponse with comparison results
    """
    try:
        # Get ML models from app state
        ml_models = app_request.app.state.ml_models

        normalized_mode = mode.lower()
        if normalized_mode not in {"forecast", "backtest"}:
            raise ValueError("Invalid mode. Use 'forecast' or 'backtest'")
        if days < 7 or days > 365:
            raise ValueError("Days must be between 7 and 365")
        
        # Calculate date range
        end_date = datetime.now() + timedelta(days=days)
        start_date = datetime.now()
        
        # Create use case and execute
        use_case = PredictionUseCase(ml_models)
        result = await use_case.compare_models(
            product_id=product_id,
            start_date=start_date,
            end_date=end_date,
            mode=normalized_mode,
            days=days
        )
        
        return result
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@router.post("/historical-data/import")
async def import_historical_data(payload: HistoricalImportRequest):
    """Import historical daily sales data for a product from UI."""
    try:
        if len(payload.data) < 14:
            raise ValueError("At least 14 rows are required to build reliable features")

        normalized_product_id = _base_product_id(payload.product_id)
        records = [{"date": p.date, "sales": p.sales} for p in payload.data]
        frame = pd.DataFrame(records)
        frame["date"] = pd.to_datetime(frame["date"]).dt.tz_localize(None)
        frame["sales"] = pd.to_numeric(frame["sales"], errors="coerce").fillna(0.0)
        frame = frame.dropna(subset=["date"])  # type: ignore[arg-type]

        grouped = frame.groupby("date", as_index=False)["sales"].sum().sort_values("date")

        backend_root = Path(__file__).resolve().parents[2]
        configured = Path(settings.data_processed_path)
        processed_path = configured if configured.is_absolute() else (backend_root / configured)
        user_uploaded_path = (processed_path / "user_uploaded").resolve()
        user_uploaded_path.mkdir(parents=True, exist_ok=True)

        output_file = user_uploaded_path / f"{normalized_product_id}.csv"
        grouped.to_csv(output_file, index=False)
        clear_data_caches()

        return {
            "product_id": normalized_product_id,
            "rows_imported": int(len(grouped)),
            "date_start": grouped["date"].min(),
            "date_end": grouped["date"].max(),
            "message": "Historical data imported successfully"
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Import error: {str(e)}")


@router.post("/optimize-inventory", response_model=InventoryOptimizationResponse)
async def optimize_inventory(
    request: InventoryOptimizationRequest,
    app_request: Request
):
    """
    Generate inventory optimization recommendations.
    
    Args:
        request: Optimization request with product and inventory parameters
    
    Returns:
        InventoryOptimizationResponse with recommendations
    """
    try:
        # Get ML models from app state
        ml_models = app_request.app.state.ml_models
        
        # Create use case and execute
        use_case = InventoryOptimizationUseCase(ml_models)
        result = await use_case.optimize_inventory(request)
        
        return result
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@router.get("/products")
async def get_products():
    """
    Get list of available products.
    
    Returns:
        List of products (mock data for now)
    """
    metadata = load_products_metadata()
    catalog = _load_optional_products_catalog()
    processed_sales = load_full_sales()
    raw_sales = load_full_sales_raw()

    processed_items = set(processed_sales["item"].dropna().astype(int).tolist()) if not processed_sales.empty else set()
    raw_items = set(raw_sales["item"].dropna().astype(int).tolist()) if not raw_sales.empty else set()
    all_items = sorted(processed_items.union(raw_items))

    metadata_map = {}
    if not metadata.empty:
        for _, row in metadata.iterrows():
            if pd.notna(row.get("item")):
                metadata_map[int(row["item"])] = {
                    "name": _clean_catalog_name(str(row.get("name"))),
                    "category": row.get("category"),
                    "price": float(row.get("price")) if pd.notna(row.get("price")) else None,
                    "name_source": "metadata",
                }

    if not catalog.empty:
        for _, row in catalog.iterrows():
            if pd.notna(row.get("item")):
                metadata_map[int(row["item"])] = {
                    "name": _clean_catalog_name(str(row.get("name"))),
                    "category": row.get("category") if pd.notna(row.get("category")) else "General",
                    "price": float(row.get("price")) if pd.notna(row.get("price")) else None,
                    "name_source": "catalog",
                }

    products = []
    for item in all_items:
        info = metadata_map.get(item, {})
        products.append(
            {
                "id": f"ITEM{item:03d}",
                "name": info.get("name") or f"Item {item:03d}",
                "category": info.get("category") or "Sin categoria",
                "price": info.get("price") if info.get("price") is not None else 0.0,
                "unit": "unidades",
                "item_id": item,
                "name_source": info.get("name_source") or "generated",
            }
        )

    return {"products": products}


@router.get("/metrics")
async def get_metrics(
    product_id: str = "PROD001",
    app_request: Request = None
):
    """
    Get model performance metrics.
    
    Returns:
        Performance metrics for all models using backtesting
    """
    try:
        ml_models = app_request.app.state.ml_models
        use_case = PredictionUseCase(ml_models)

        # Request a future window; use case provides backtesting metrics fallback automatically.
        end_date = datetime.now() + timedelta(days=30)
        start_date = datetime.now()

        comparison = await use_case.compare_models(
            product_id=product_id,
            start_date=start_date,
            end_date=end_date
        )

        return {
            "product_id": product_id,
            "metrics": comparison.metrics,
            "best_model": comparison.best_model
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error calculating metrics: {str(e)}")
