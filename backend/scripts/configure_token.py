"""
Script para configurar el token de Kaggle y descargar dataset
"""
import os
from pathlib import Path

print("=" * 70)
print("CONFIGURACION DE KAGGLE TOKEN")
print("=" * 70)
print()

# Configurar token como variable de entorno
token = "KGAT_15a12953d8bf64505dc68bc6bf08afde"
os.environ['KAGGLE_API_TOKEN'] = token

print("[OK] Token configurado para esta sesión")
print()

# Verificar que funciona
try:
    import kaggle
    print("[OK] Kaggle API disponible")
    print()
    
    # Listar competiciones para verificar autenticación
    print("Verificando autenticación...")
    from kaggle.api.kaggle_api_extended import KaggleApi
    api = KaggleApi()
    api.authenticate()
    print("[OK] Autenticación exitosa!")
    print()
    
except ImportError:
    print("[INFO] Kaggle API no instalada aún")
    print("Instalaremos en el siguiente paso")
    print()

print("=" * 70)
print("LISTO PARA DESCARGAR")
print("=" * 70)
print()
print("Siguiente paso:")
print("  python scripts/download_with_token.py")
print()
