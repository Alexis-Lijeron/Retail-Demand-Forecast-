"""
Script para preparar y limpiar el dataset de Kaggle

Procesa train.csv y crea datasets listos para ML
"""

import pandas as pd
import numpy as np
from pathlib import Path
from datetime import datetime
import matplotlib.pyplot as plt
import seaborn as sns

print("=" * 70)
print("PREPARACIÓN DE DATOS PARA RETAIL DEMAND FORECAST")
print("=" * 70)
print()

# Directorios
BASE_DIR = Path(__file__).parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

# Verificar que existe el archivo
train_file = RAW_DIR / "train.csv"
if not train_file.exists():
    print(f"[ERROR] No se encontró {train_file}")
    print()
    print("Por favor descarga el dataset primero:")
    print("  python scripts/download_kaggle_data.py")
    print()
    print("O descarga manualmente desde:")
    print("  https://www.kaggle.com/c/demand-forecasting-kernels-only/data")
    exit(1)

print(f"[OK] Dataset encontrado: {train_file}")
print()

# 1. CARGAR DATOS
print("[1/7] Cargando datos...")
df = pd.read_csv(train_file)
print(f"   Registros cargados: {len(df):,}")
print(f"   Periodo: {df['date'].min()} a {df['date'].max()}")
print()

# 2. EXPLORACIÓN INICIAL
print("[2/7] Explorando datos...")
print("\nPrimeras filas:")
print(df.head())
print("\nInfo del dataset:")
print(df.info())
print("\nEstadísticas:")
print(df.describe())
print()

# Verificar valores nulos
print("Valores nulos por columna:")
print(df.isnull().sum())
print()

# 3. LIMPIEZA DE DATOS
print("[3/7] Limpiando datos...")

# Convertir fecha a datetime
df['date'] = pd.to_datetime(df['date'])

# Ordenar por fecha
df = df.sort_values(['date', 'store', 'item']).reset_index(drop=True)

# Verificar valores negativos o nulos en ventas
if (df['sales'] < 0).any():
    print("   [WARN] Se encontraron ventas negativas, reemplazando con 0")
    df.loc[df['sales'] < 0, 'sales'] = 0

print("   [OK] Datos limpios")
print()

# 4. FEATURE ENGINEERING
print("[4/7] Creando features...")

# Features temporales
df['year'] = df['date'].dt.year
df['month'] = df['date'].dt.month
df['day'] = df['date'].dt.day
df['dayofweek'] = df['date'].dt.dayofweek  # 0=Monday, 6=Sunday
df['quarter'] = df['date'].dt.quarter
df['week'] = df['date'].dt.isocalendar().week
df['is_weekend'] = df['dayofweek'].isin([5, 6]).astype(int)
df['is_month_start'] = df['date'].dt.is_month_start.astype(int)
df['is_month_end'] = df['date'].dt.is_month_end.astype(int)

print("   Features temporales creados:")
print("   - year, month, day, dayofweek")
print("   - quarter, week")
print("   - is_weekend, is_month_start, is_month_end")
print()

# Lag features (ventas de días anteriores)
print("   Creando lag features...")
for store in df['store'].unique():
    for item in df['item'].unique():
        mask = (df['store'] == store) & (df['item'] == item)
        
        # Lags
        df.loc[mask, 'sales_lag_7'] = df.loc[mask, 'sales'].shift(7)
        df.loc[mask, 'sales_lag_14'] = df.loc[mask, 'sales'].shift(14)
        df.loc[mask, 'sales_lag_30'] = df.loc[mask, 'sales'].shift(30)
        
        # Rolling means
        df.loc[mask, 'sales_rolling_7'] = df.loc[mask, 'sales'].rolling(7, min_periods=1).mean()
        df.loc[mask, 'sales_rolling_14'] = df.loc[mask, 'sales'].rolling(14, min_periods=1).mean()
        df.loc[mask, 'sales_rolling_30'] = df.loc[mask, 'sales'].rolling(30, min_periods=1).mean()

print("   Lag features creados:")
print("   - sales_lag_7, sales_lag_14, sales_lag_30")
print("   - sales_rolling_7, sales_rolling_14, sales_rolling_30")
print()

# 5. SELECCIONAR PRODUCTOS PARA LA DEMO
print("[5/7] Seleccionando productos para demo...")

# Calcular estadísticas por producto (store=1)
product_stats = df[df['store'] == 1].groupby('item').agg({
    'sales': ['mean', 'std', 'sum']
}).reset_index()
product_stats.columns = ['item', 'mean_sales', 'std_sales', 'total_sales']
product_stats['cv'] = product_stats['std_sales'] / product_stats['mean_sales']  # Coefficient of variation

# Seleccionar 5 productos interesantes
# 1. Producto de alta demanda
high_demand = product_stats.nlargest(1, 'mean_sales')['item'].values[0]

# 2. Producto de demanda media
medium_demand = product_stats.nsmallest(25, 'mean_sales').nlargest(1, 'mean_sales')['item'].values[0]

# 3. Producto con alta variabilidad (estacional)
high_variance = product_stats.nlargest(1, 'cv')['item'].values[0]

# 4. Producto estable
stable_product = product_stats.nsmallest(1, 'cv')['item'].values[0]

# 5. Producto aleatorio diferente
remaining = product_stats[~product_stats['item'].isin([high_demand, medium_demand, high_variance, stable_product])]
random_product = remaining.sample(1)['item'].values[0]

demo_products = [high_demand, medium_demand, high_variance, stable_product, random_product]

print(f"   Productos seleccionados (Store 1):")
print(f"   - Item {high_demand}: Alta demanda")
print(f"   - Item {medium_demand}: Demanda media")
print(f"   - Item {high_variance}: Alta variabilidad")
print(f"   - Item {stable_product}: Demanda estable")
print(f"   - Item {random_product}: Producto aleatorio")
print()

# Crear metadata de productos
products_metadata = pd.DataFrame({
    'item': demo_products,
    'name': [
        'Leche Entera 1L',
        'Pan Blanco 500g',
        'Helado Premium 1L',  # Alta variabilidad (estacional)
        'Arroz 1kg',  # Estable
        'Aceite Vegetal 1L'
    ],
    'category': [
        'Lacteos',
        'Panaderia',
        'Congelados',
        'Abarrotes',
        'Abarrotes'
    ],
    'price': [2.50, 1.20, 8.50, 3.00, 4.50],
    'cost': [1.80, 0.70, 5.50, 2.00, 3.00]
})

products_metadata.to_csv(PROCESSED_DIR / "products_metadata.csv", index=False)
print(f"   [OK] Metadata guardada: products_metadata.csv")
print()

# 6. DIVIDIR DATOS
print("[6/7] Dividiendo datos en train/validation/test...")

# Filtrar por tienda 1 y productos seleccionados
df_demo = df[(df['store'] == 1) & (df['item'].isin(demo_products))].copy()

# Dividir por fecha
# Train: 2013-2016 (4 años)
# Validation: Enero-Junio 2017 (6 meses)
# Test: Julio-Diciembre 2017 (6 meses)

train_df = df_demo[df_demo['date'] < '2017-01-01']
val_df = df_demo[(df_demo['date'] >= '2017-01-01') & (df_demo['date'] < '2017-07-01')]
test_df = df_demo[df_demo['date'] >= '2017-07-01']

print(f"   Train set: {len(train_df):,} registros ({train_df['date'].min()} a {train_df['date'].max()})")
print(f"   Validation set: {len(val_df):,} registros ({val_df['date'].min()} a {val_df['date'].max()})")
print(f"   Test set: {len(test_df):,} registros ({test_df['date'].min()} a {test_df['date'].max()})")
print()

# Guardar datasets procesados
train_df.to_csv(PROCESSED_DIR / "train_processed.csv", index=False)
val_df.to_csv(PROCESSED_DIR / "validation_processed.csv", index=False)
test_df.to_csv(PROCESSED_DIR / "test_processed.csv", index=False)
df_demo.to_csv(PROCESSED_DIR / "full_demo_dataset.csv", index=False)

print("   [OK] Datasets guardados:")
print(f"   - train_processed.csv ({len(train_df):,} registros)")
print(f"   - validation_processed.csv ({len(val_df):,} registros)")
print(f"   - test_processed.csv ({len(test_df):,} registros)")
print(f"   - full_demo_dataset.csv ({len(df_demo):,} registros)")
print()

# 7. ANÁLISIS EXPLORATORIO BÁSICO
print("[7/7] Generando visualizaciones...")

try:
    # Crear figura con subplots
    fig, axes = plt.subplots(2, 2, figsize=(15, 10))
    fig.suptitle('Análisis Exploratorio de Datos - Retail Demand', fontsize=16)
    
    # 1. Ventas por producto
    product_sales = df_demo.groupby('item')['sales'].sum()
    axes[0, 0].bar(range(len(demo_products)), [product_sales[p] for p in demo_products])
    axes[0, 0].set_xlabel('Producto')
    axes[0, 0].set_ylabel('Ventas Totales')
    axes[0, 0].set_title('Ventas Totales por Producto')
    axes[0, 0].set_xticks(range(len(demo_products)))
    axes[0, 0].set_xticklabels([f'Item {p}' for p in demo_products])
    
    # 2. Serie temporal de un producto
    item_data = df_demo[df_demo['item'] == demo_products[0]]
    axes[0, 1].plot(item_data['date'], item_data['sales'])
    axes[0, 1].set_xlabel('Fecha')
    axes[0, 1].set_ylabel('Ventas')
    axes[0, 1].set_title(f'Serie Temporal - Item {demo_products[0]}')
    axes[0, 1].tick_params(axis='x', rotation=45)
    
    # 3. Ventas por día de la semana
    dow_sales = df_demo.groupby('dayofweek')['sales'].mean()
    axes[1, 0].bar(range(7), dow_sales)
    axes[1, 0].set_xlabel('Día de la Semana')
    axes[1, 0].set_ylabel('Ventas Promedio')
    axes[1, 0].set_title('Ventas por Día de la Semana')
    axes[1, 0].set_xticks(range(7))
    axes[1, 0].set_xticklabels(['Lun', 'Mar', 'Mie', 'Jue', 'Vie', 'Sab', 'Dom'])
    
    # 4. Distribución de ventas
    axes[1, 1].hist(df_demo['sales'], bins=50, edgecolor='black')
    axes[1, 1].set_xlabel('Ventas')
    axes[1, 1].set_ylabel('Frecuencia')
    axes[1, 1].set_title('Distribución de Ventas')
    
    plt.tight_layout()
    plt.savefig(PROCESSED_DIR / "eda_visualizations.png", dpi=150, bbox_inches='tight')
    print(f"   [OK] Visualización guardada: eda_visualizations.png")
    
except Exception as e:
    print(f"   [WARN] No se pudieron generar visualizaciones: {e}")

print()
print("=" * 70)
print("PREPARACIÓN COMPLETADA!")
print("=" * 70)
print()
print("Resumen:")
print(f"  - Productos seleccionados: {len(demo_products)}")
print(f"  - Periodo total: {df_demo['date'].min()} a {df_demo['date'].max()}")
print(f"  - Total registros: {len(df_demo):,}")
print(f"  - Features creados: {len(df_demo.columns)} columnas")
print()
print("Archivos generados en:", PROCESSED_DIR)
print()
print("Próximo paso:")
print("  python scripts/train_models.py")
print()
