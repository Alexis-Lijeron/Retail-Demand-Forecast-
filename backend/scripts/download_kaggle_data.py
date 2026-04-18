"""
Script para descargar dataset de Kaggle

Opciones de datasets recomendados para este proyecto:
1. Store Item Demand Forecasting Challenge
2. Walmart Store Sales Forecasting
3. Rossmann Store Sales
"""

import os
import sys
from pathlib import Path

print("=" * 70)
print("DESCARGA DE DATASET DE KAGGLE")
print("=" * 70)
print()

# Verificar si kaggle está instalado
try:
    import kaggle
    print("[OK] Kaggle API instalada")
except ImportError:
    print("[ERROR] Kaggle API no instalada")
    print()
    print("Para instalar:")
    print("  pip install kaggle")
    print()
    sys.exit(1)

# Verificar credenciales
kaggle_config = Path.home() / ".kaggle" / "kaggle.json"
if not kaggle_config.exists():
    print("[ERROR] Credenciales de Kaggle no configuradas")
    print()
    print("Pasos para configurar:")
    print("1. Ir a https://www.kaggle.com/settings/account")
    print("2. Scroll hasta 'API' y click en 'Create New Token'")
    print("3. Guardar kaggle.json en:", kaggle_config.parent)
    print()
    sys.exit(1)

print("[OK] Credenciales de Kaggle configuradas")
print()

# Directorio de destino
data_dir = Path(__file__).parent.parent / "data" / "raw"
data_dir.mkdir(parents=True, exist_ok=True)

print("Opciones de datasets disponibles:")
print()
print("1. Store Item Demand Forecasting")
print("   - Dataset: competitions/demand-forecasting-kernels-only")
print("   - Tamaño: ~13 MB")
print("   - Registros: 913,000+ ventas")
print("   - Periodo: 5 años (2013-2017)")
print("   - Ideal para: Predicción de demanda multi-producto")
print()
print("2. Walmart Store Sales Forecasting")
print("   - Dataset: competitions/walmart-recruiting-store-sales-forecasting")
print("   - Tamaño: ~700 KB")
print("   - Registros: 421,570 ventas semanales")
print("   - Ideal para: Análisis con holidays y eventos")
print()
print("3. Rossmann Store Sales")
print("   - Dataset: competitions/rossmann-store-sales")
print("   - Tamaño: ~38 MB")
print("   - Registros: 1,017,209 ventas diarias")
print("   - Ideal para: Múltiples tiendas y productos")
print()

opcion = input("Selecciona opción (1, 2 o 3): ").strip()

datasets = {
    "1": {
        "name": "demand-forecasting-kernels-only",
        "type": "competition",
        "description": "Store Item Demand Forecasting"
    },
    "2": {
        "name": "walmart-recruiting-store-sales-forecasting",
        "type": "competition",
        "description": "Walmart Store Sales"
    },
    "3": {
        "name": "rossmann-store-sales",
        "type": "competition",
        "description": "Rossmann Store Sales"
    }
}

if opcion not in datasets:
    print("[ERROR] Opción inválida")
    sys.exit(1)

dataset = datasets[opcion]
print()
print(f"Descargando: {dataset['description']}...")
print(f"Destino: {data_dir}")
print()

try:
    # Descargar dataset
    if dataset['type'] == 'competition':
        from kaggle.api.kaggle_api_extended import KaggleApi
        api = KaggleApi()
        api.authenticate()
        
        # Descargar
        api.competition_download_files(
            dataset['name'],
            path=str(data_dir)
        )
        
        print()
        print("[OK] Dataset descargado exitosamente!")
        print()
        print("Archivos descargados en:", data_dir)
        
        # Listar archivos
        print()
        print("Archivos:")
        for file in data_dir.glob("*"):
            size_mb = file.stat().st_size / (1024 * 1024)
            print(f"  - {file.name} ({size_mb:.2f} MB)")
        
        print()
        print("Próximo paso:")
        print("  1. Descomprimir los archivos .zip si es necesario")
        print("  2. Ejecutar: python scripts/prepare_data.py")
        print()
        
except Exception as e:
    print(f"[ERROR] Fallo al descargar: {e}")
    print()
    print("Solución alternativa:")
    print(f"1. Ir a: https://www.kaggle.com/c/{dataset['name']}/data")
    print("2. Descargar manualmente")
    print(f"3. Colocar archivos en: {data_dir}")
    print()
    sys.exit(1)
