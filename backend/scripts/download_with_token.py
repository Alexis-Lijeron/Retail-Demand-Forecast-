"""
Script para descargar dataset usando token de API
"""
import os
import sys
from pathlib import Path

# Configurar token
TOKEN = "KGAT_15a12953d8bf64505dc68bc6bf08afde"
os.environ['KAGGLE_API_TOKEN'] = TOKEN

print("=" * 70)
print("DESCARGA DE DATASET - STORE ITEM DEMAND FORECASTING")
print("=" * 70)
print()

# Verificar instalación de kaggle
try:
    from kaggle.api.kaggle_api_extended import KaggleApi
    print("[OK] Kaggle API instalada")
except ImportError:
    print("[ERROR] Kaggle API no instalada")
    print()
    print("Instalando ahora...")
    import subprocess
    subprocess.check_call([sys.executable, "-m", "pip", "install", "kaggle", "--quiet"])
    from kaggle.api.kaggle_api_extended import KaggleApi
    print("[OK] Kaggle API instalada exitosamente")

print()

# Configurar API
api = KaggleApi()

# Intentar autenticar
print("Autenticando con Kaggle...")
try:
    api.authenticate()
    print("[OK] Autenticación exitosa")
except Exception as e:
    print(f"[ERROR] Fallo la autenticación: {e}")
    print()
    print("Solución:")
    print("1. Verifica que tu token sea correcto")
    print("2. O ve a https://www.kaggle.com/settings/account")
    print("3. Genera un nuevo token API")
    sys.exit(1)

print()

# Directorio de destino
BASE_DIR = Path(__file__).parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"
RAW_DIR.mkdir(parents=True, exist_ok=True)

print(f"Directorio destino: {RAW_DIR}")
print()

# Descargar dataset
COMPETITION = "demand-forecasting-kernels-only"

print(f"Descargando dataset: {COMPETITION}")
print("Esto puede tomar unos minutos (~13 MB)...")
print()

try:
    # Intentar descargar
    api.competition_download_files(
        COMPETITION,
        path=str(RAW_DIR)
    )
    
    print()
    print("[OK] Dataset descargado exitosamente!")
    print()
    
    # Listar archivos descargados
    print("Archivos descargados:")
    for file in RAW_DIR.glob("*"):
        size_mb = file.stat().st_size / (1024 * 1024)
        print(f"  - {file.name} ({size_mb:.2f} MB)")
    
    print()
    print("=" * 70)
    print("DESCARGA COMPLETA")
    print("=" * 70)
    print()
    
    # Verificar si hay archivos ZIP
    zip_files = list(RAW_DIR.glob("*.zip"))
    if zip_files:
        print("Descomprimiendo archivos ZIP...")
        import zipfile
        for zip_file in zip_files:
            print(f"  Extrayendo: {zip_file.name}")
            with zipfile.ZipFile(zip_file, 'r') as zip_ref:
                zip_ref.extractall(RAW_DIR)
            print(f"  [OK] Extraído")
        
        print()
        print("Archivos finales:")
        for file in RAW_DIR.glob("*.csv"):
            size_mb = file.stat().st_size / (1024 * 1024)
            print(f"  - {file.name} ({size_mb:.2f} MB)")
    
    print()
    print("Siguiente paso:")
    print("  python scripts/prepare_data.py")
    print()
    
except Exception as e:
    print(f"[ERROR] Fallo la descarga: {e}")
    print()
    print("Posibles causas:")
    print("1. No te has unido a la competición")
    print("   Solución: Ve a https://www.kaggle.com/c/demand-forecasting-kernels-only")
    print("            Click en 'Join Competition'")
    print()
    print("2. Token inválido o expirado")
    print("   Solución: Genera un nuevo token en https://www.kaggle.com/settings/account")
    print()
    sys.exit(1)
