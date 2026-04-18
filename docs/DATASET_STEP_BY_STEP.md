# 🎯 GUÍA PASO A PASO: Obtener Dataset de Kaggle

## ⏱️ Tiempo Total: 15-20 minutos

---

## 📝 PASO 1: Crear Cuenta en Kaggle (5 min)

1. Ir a https://www.kaggle.com
2. Click en **"Register"** (esquina superior derecha)
3. Opciones para registrarte:
   - Con Google
   - Con Facebook  
   - Con Email
4. Completa tu perfil básico
5. Verifica tu email

✅ **¡Listo! Ahora tienes cuenta en Kaggle**

---

## 🔑 PASO 2: Obtener API Token (3 min)

1. Una vez logueado, click en tu **foto de perfil** (esquina superior derecha)
2. Selecciona **"Settings"**
3. Scroll hacia abajo hasta la sección **"API"**
4. Click en **"Create New API Token"**
5. Se descargará automáticamente un archivo llamado **`kaggle.json`**

```json
// Contenido de kaggle.json (NO COMPARTIR)
{
  "username": "tu_usuario",
  "key": "tu_clave_secreta_muy_larga"
}
```

✅ **Archivo descargado: kaggle.json**

---

## 📁 PASO 3: Configurar Credenciales (2 min)

### En Windows (PowerShell o CMD):

```bash
# Crear carpeta .kaggle
mkdir %USERPROFILE%\.kaggle

# Mover el archivo (asumiendo que está en Downloads)
move %USERPROFILE%\Downloads\kaggle.json %USERPROFILE%\.kaggle\

# Verificar que está ahí
dir %USERPROFILE%\.kaggle\
```

### En Linux/Mac:

```bash
mkdir ~/.kaggle
mv ~/Downloads/kaggle.json ~/.kaggle/
chmod 600 ~/.kaggle/kaggle.json
```

✅ **Credenciales configuradas**

---

## 📦 PASO 4: Instalar Kaggle API (1 min)

```bash
# Navega a tu proyecto
cd c:\Users\xmrpa\Desktop\Monografia\retail-demand-forecast\backend

# Activa el entorno virtual (si no está activado)
venv\Scripts\activate

# Instala Kaggle API
pip install kaggle
```

Deberías ver:
```
Successfully installed kaggle-X.X.X
```

✅ **Kaggle API instalada**

---

## 🏪 PASO 5: Unirse a la Competición (2 min)

1. Ir a: https://www.kaggle.com/competitions/demand-forecasting-kernels-only
2. Click en el botón **"Join Competition"**
3. Leer y aceptar las reglas
4. Click en **"I Understand and Accept"**

✅ **Unido a la competición**

---

## ⬇️ PASO 6: Descargar Dataset (3 min)

### Opción A: Script Automático (Recomendado)

```bash
cd backend
python scripts/download_kaggle_data.py
```

Cuando pregunte, selecciona **opción 1** (Store Item Demand Forecasting)

El script:
- ✅ Descargará automáticamente los archivos
- ✅ Los colocará en `backend/data/raw/`
- ✅ Te mostrará el progreso

### Opción B: Comando Manual

```bash
# Desde la carpeta backend
kaggle competitions download -c demand-forecasting-kernels-only -p data/raw
```

### Opción C: Descarga Manual desde Web

1. Ir a: https://www.kaggle.com/c/demand-forecasting-kernels-only/data
2. Click en **"Download All"** (botón azul)
3. Se descargará un ZIP
4. Descomprimir y mover los archivos CSV a `backend/data/raw/`

✅ **Dataset descargado**

---

## 🔍 PASO 7: Verificar Archivos (1 min)

```bash
cd backend/data/raw
dir  # Windows
```

Deberías ver:
```
train.csv  (aproximadamente 13 MB)
test.csv   (aproximadamente 2 MB)
```

Si los archivos están comprimidos (.zip):
```bash
# Windows
tar -xf demand-forecasting-kernels-only.zip

# O usa WinRAR, 7-Zip, etc.
```

✅ **Archivos verificados**

---

## 🔧 PASO 8: Preparar los Datos (5 min)

```bash
cd backend
python scripts/prepare_data.py
```

Este script:
1. ✅ Carga el dataset completo
2. ✅ Limpia y valida los datos
3. ✅ Crea features derivados (lag, rolling means, temporales)
4. ✅ Selecciona 5 productos interesantes para la demo
5. ✅ Divide en train/validation/test
6. ✅ Genera visualizaciones exploratorias
7. ✅ Guarda archivos procesados en `data/processed/`

Salida esperada:
```
======================================================================
PREPARACIÓN DE DATOS PARA RETAIL DEMAND FORECAST
======================================================================

[OK] Dataset encontrado: ...\train.csv
[1/7] Cargando datos...
   Registros cargados: 913,000
   Periodo: 2013-01-01 a 2017-12-31

[2/7] Explorando datos...
...
[7/7] Generando visualizaciones...
   [OK] Visualización guardada: eda_visualizations.png

======================================================================
PREPARACIÓN COMPLETADA!
======================================================================
```

✅ **Datos preparados y listos para entrenar**

---

## 📊 Archivos Generados

Después del paso 8, tendrás en `backend/data/processed/`:

```
✅ train_processed.csv          # Datos de entrenamiento (2013-2016)
✅ validation_processed.csv     # Validación (Ene-Jun 2017)
✅ test_processed.csv           # Test (Jul-Dic 2017)
✅ full_demo_dataset.csv        # Dataset completo para demo
✅ products_metadata.csv        # Info de los 5 productos seleccionados
✅ eda_visualizations.png       # Gráficos exploratorios
```

---

## 🎯 Productos Seleccionados para la Demo

El script automáticamente selecciona 5 productos con características diferentes:

1. **Item X**: Leche Entera 1L (Alta demanda) 🥛
2. **Item Y**: Pan Blanco 500g (Demanda media) 🍞
3. **Item Z**: Helado Premium 1L (Alta variabilidad/estacional) 🍦
4. **Item W**: Arroz 1kg (Demanda estable) 🍚
5. **Item V**: Aceite Vegetal 1L (Producto aleatorio) 🛢️

Cada uno con patrones diferentes para demostrar la versatilidad de los modelos.

---

## ✅ CHECKLIST COMPLETO

- [ ] Cuenta Kaggle creada
- [ ] API token descargado (kaggle.json)
- [ ] Credenciales configuradas en ~/.kaggle/
- [ ] Kaggle API instalada (pip install kaggle)
- [ ] Unido a la competición
- [ ] Dataset descargado (train.csv, test.csv)
- [ ] Datos preparados (prepare_data.py ejecutado)
- [ ] Archivos procesados verificados en data/processed/

---

## 🆘 Solución de Problemas

### Error: "Could not find kaggle.json"
```bash
# Verifica que el archivo esté en el lugar correcto
# Windows:
dir %USERPROFILE%\.kaggle\kaggle.json

# Linux/Mac:
ls ~/.kaggle/kaggle.json
```

### Error: "403 Forbidden"
- Debes unirte a la competición primero (Paso 5)
- Asegúrate de haber aceptado las reglas

### Error: "ModuleNotFoundError: No module named 'kaggle'"
```bash
# Asegúrate de estar en el entorno virtual
venv\Scripts\activate  # Windows
source venv/bin/activate  # Linux/Mac

# Reinstala
pip install kaggle
```

### Dataset muy grande / descarga lenta
- Puedes descargar solo train.csv si test.csv no es necesario
- O usa una muestra más pequeña en prepare_data.py

### Error al preparar datos (prepare_data.py)
```bash
# Verifica que matplotlib y seaborn estén instalados
pip install matplotlib seaborn

# Si persiste, comenta la sección de visualizaciones
```

---

## 📞 Ayuda Adicional

Si tienes problemas, consulta:
- Documentación oficial: https://github.com/Kaggle/kaggle-api
- FAQ de Kaggle: https://www.kaggle.com/docs/api

---

## 🎉 ¡Siguiente Paso!

Una vez completados todos los pasos:

```bash
# Entrenar los modelos ML
python backend/scripts/train_models.py
```

---

**Tiempo Total Real**: 15-20 minutos  
**Dificultad**: Fácil  
**Requisitos**: Conexión a internet

¡Éxitos! 🚀
