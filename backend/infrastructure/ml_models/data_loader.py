"""Utilities to load and map historical sales data for model inference."""

from functools import lru_cache
from pathlib import Path
from typing import Dict

import pandas as pd

from config import settings


def _backend_root() -> Path:
    return Path(__file__).resolve().parents[2]


def _processed_data_path() -> Path:
    configured = Path(settings.data_processed_path)
    if configured.is_absolute():
        return configured
    return (_backend_root() / configured).resolve()


def _raw_data_path() -> Path:
    configured = Path(settings.data_raw_path)
    if configured.is_absolute():
        return configured
    return (_backend_root() / configured).resolve()


def _uploaded_data_path() -> Path:
    return (_processed_data_path() / "user_uploaded").resolve()


def _normalize_timestamp(value) -> pd.Timestamp:
    ts = pd.Timestamp(value)
    if ts.tzinfo is not None:
        return ts.tz_localize(None)
    return ts


def _split_product_token(product_id: str) -> tuple[str, bool]:
    marker = "__uploaded"
    if product_id.endswith(marker):
        return product_id[: -len(marker)], True
    return product_id, False


@lru_cache(maxsize=1)
def load_products_metadata() -> pd.DataFrame:
    path = _processed_data_path() / "products_metadata.csv"
    if not path.exists():
        return pd.DataFrame(columns=["item", "name", "category", "price", "cost"])

    metadata = pd.read_csv(path)
    if "item" in metadata.columns:
        metadata["item"] = pd.to_numeric(metadata["item"], errors="coerce").astype("Int64")
    return metadata


@lru_cache(maxsize=1)
def load_full_sales() -> pd.DataFrame:
    processed_path = _processed_data_path()
    files = [
        processed_path / "train_processed.csv",
        processed_path / "validation_processed.csv",
        processed_path / "test_processed.csv",
    ]

    frames = []
    for file_path in files:
        if file_path.exists():
            frame = pd.read_csv(file_path, usecols=["date", "item", "sales"])
            frames.append(frame)

    if not frames:
        return pd.DataFrame(columns=["date", "item", "sales"])

    full_df = pd.concat(frames, ignore_index=True)
    full_df["date"] = pd.to_datetime(full_df["date"])
    full_df["item"] = pd.to_numeric(full_df["item"], errors="coerce").astype("Int64")
    full_df["sales"] = pd.to_numeric(full_df["sales"], errors="coerce").fillna(0.0)
    full_df = full_df.dropna(subset=["date", "item"])  # type: ignore[arg-type]

    return full_df


@lru_cache(maxsize=1)
def load_full_sales_raw() -> pd.DataFrame:
    raw_file = _raw_data_path() / "train.csv"
    if not raw_file.exists():
        return pd.DataFrame(columns=["date", "item", "sales"])

    raw_df = pd.read_csv(raw_file, usecols=["date", "item", "sales"])
    raw_df["date"] = pd.to_datetime(raw_df["date"])
    raw_df["item"] = pd.to_numeric(raw_df["item"], errors="coerce").astype("Int64")
    raw_df["sales"] = pd.to_numeric(raw_df["sales"], errors="coerce").fillna(0.0)
    raw_df = raw_df.dropna(subset=["date", "item"])  # type: ignore[arg-type]
    return raw_df


def map_product_id_to_item(product_id: str) -> int:
    """Map API product ids (e.g. PROD001) or numeric ids to dataset item ids."""
    product_id, _ = _split_product_token(product_id)
    metadata = load_products_metadata()

    if product_id.upper().startswith("ITEM"):
        suffix = product_id[4:]
        if suffix.isdigit():
            return int(suffix)

    if product_id.isdigit():
        return int(product_id)

    product_map: Dict[str, int] = {
        "PROD001": 15,
        "PROD002": 9,
        "PROD003": 13,
        "PROD004": 5,
        "PROD005": 28,
    }

    if product_id in product_map:
        return product_map[product_id]

    if metadata.empty:
        return 15

    # Deterministic fallback for unknown ids.
    ordered = sorted(int(v) for v in metadata["item"].dropna().tolist())
    return ordered[0] if ordered else 15


def load_sales_series(product_id: str) -> pd.Series:
    """Return daily aggregated sales for one product item."""
    base_product_id, use_uploaded = _split_product_token(product_id)

    uploaded_file = _uploaded_data_path() / f"{base_product_id}.csv"
    if use_uploaded and uploaded_file.exists():
        uploaded = pd.read_csv(uploaded_file)
        if "date" in uploaded.columns and "sales" in uploaded.columns:
            uploaded["date"] = pd.to_datetime(uploaded["date"])
            uploaded["sales"] = pd.to_numeric(uploaded["sales"], errors="coerce").fillna(0.0)
            uploaded = uploaded.dropna(subset=["date"])
            grouped_uploaded = uploaded.groupby("date", as_index=False)["sales"].sum().sort_values("date")
            uploaded_series = pd.Series(
                grouped_uploaded["sales"].values,
                index=pd.to_datetime(grouped_uploaded["date"])
            )
            uploaded_series.index = pd.DatetimeIndex([
                _normalize_timestamp(v) for v in uploaded_series.index
            ])
            return uploaded_series.astype(float)

    sales_df = load_full_sales()
    if sales_df.empty:
        sales_df = load_full_sales_raw()
        if sales_df.empty:
            return pd.Series(dtype=float)

    item_id = map_product_id_to_item(base_product_id)
    item_df = sales_df[sales_df["item"] == item_id].copy()
    if item_df.empty:
        raw_sales_df = load_full_sales_raw()
        item_df = raw_sales_df[raw_sales_df["item"] == item_id].copy()

    if item_df.empty:
        return pd.Series(dtype=float)

    grouped = item_df.groupby("date", as_index=False)["sales"].sum()
    grouped = grouped.sort_values("date")
    series = pd.Series(grouped["sales"].values, index=pd.to_datetime(grouped["date"]))
    series.index = pd.DatetimeIndex([_normalize_timestamp(v) for v in series.index])
    return series.astype(float)


def get_backtest_window(series: pd.Series, days: int) -> tuple[pd.Timestamp, pd.Timestamp]:
    if series.empty:
        now = _normalize_timestamp(pd.Timestamp.now())
        return now, now

    end_date = _normalize_timestamp(series.index.max())
    start_date = end_date - pd.Timedelta(days=max(days - 1, 0))
    return start_date, end_date


def clear_data_caches() -> None:
    """Clear memoized datasets after user imports new historical data."""
    load_products_metadata.cache_clear()
    load_full_sales.cache_clear()
    load_full_sales_raw.cache_clear()
