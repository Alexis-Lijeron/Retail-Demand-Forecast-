# 📊 Guía para Obtener Dataset de Kaggle

## Opción Recomendada: Store Item Demand Forecasting Challenge

Este dataset es ideal para tu proyecto porque:
- ✅ 5 años de datos históricos (2013-2017)
- ✅ 50 productos diferentes
- ✅ 10 tiendas
- ✅ 913,000+ registros de ventas diarias
- ✅ Patrones estacionales claros
- ✅ Perfecto para predicción de demanda

---

## 🚀 Método 1: Descarga Automática (Recomendado)

### Paso 1: Instalar Kaggle API

```bash
pip install kaggle
```

### Paso 2: Obtener Credenciales de Kaggle

1. **Crear cuenta** en [kaggle.com](https://www.kaggle.com) (gratis)
2. Ir a **Account Settings**: https://www.kaggle.com/settings/account
3. Scroll hasta la sección **API**
4. Click en **"Create New API Token"**
5. Se descargará `kaggle.json`

### Paso 3: Configurar Credenciales

**Windows:**
```bash
# Crear carpeta .kaggle en tu home
mkdir %USERPROFILE%\.kaggle

# Mover el archivo kaggle.json ahí
move Downloads\kaggle.json %USERPROFILE%\.kaggle\
```

**Linux/Mac:**
```bash
mkdir ~/.kaggle
mv ~/Downloads/kaggle.json ~/.kaggle/
chmod 600 ~/.kaggle/kaggle.json
```

### Paso 4: Descargar Dataset

```bash
cd backend
python scripts/download_kaggle_data.py
```

Selecciona opción **1** (Store Item Demand Forecasting)

---

## 📥 Método 2: Descarga Manual

### Paso 1: Ir a Kaggle

Visita: https://www.kaggle.com/competitions/demand-forecasting-kernels-only/data

### Paso 2: Aceptar Reglas

1. Click en **"Join Competition"** (si es necesario)
2. Aceptar las reglas

### Paso 3: Descargar Archivos

1. Click en **"Download All"**
2. Se descargará un archivo `.zip`

### Paso 4: Extraer y Colocar

```bash
# Descomprimir
unzip demand-forecasting-kernels-only.zip

# Mover a la carpeta del proyecto
move train.csv "C:\Users\xmrpa\Desktop\Monografia\retail-demand-forecast\backend\data\raw\"
move test.csv "C:\Users\xmrpa\Desktop\Monografia\retail-demand-forecast\backend\data\raw\"
```

---

## 📋 Estructura del Dataset

### train.csv
```
date,store,item,sales
2013-01-01,1,1,13
2013-01-01,1,2,11
2013-01-01,1,3,14
...
```

**Columnas:**
- `date`: Fecha de la venta (YYYY-MM-DD)
- `store`: ID de la tienda (1-10)
- `item`: ID del producto (1-50)
- `sales`: Cantidad vendida ese día

**Total:** ~913,000 registros

### test.csv
Similar estructura pero sin la columna `sales` (para predicciones futuras)

---

## 🔍 Características del Dataset

### Productos (50 items)
- Productos de supermercado
- Diferentes categorías
- Patrones de demanda variados

### Tiendas (10 stores)
- Diferentes ubicaciones
- Volúmenes de venta variados

### Periodo (5 años)
- 2013-01-01 a 2017-12-31
- 1,826 días de datos
- Captura estacionalidad anual

### Estadísticas Típicas
- Media de ventas diarias: ~52 unidades
- Desviación estándar: ~28 unidades
- Rango: 0 a ~231 unidades

---

## ✅ Verificar Descarga

Después de descargar, verifica que tienes los archivos:

```bash
cd backend/data/raw
dir  # Windows
ls   # Linux/Mac
```

Deberías ver:
```
train.csv  (~13 MB)
test.csv   (~2 MB)
```

---

## 🔄 Próximo Paso: Preparar los Datos

Una vez descargado, ejecuta:

```bash
python backend/scripts/prepare_data.py
```

Este script:
1. ✅ Cargará train.csv
2. ✅ Limpiará los datos
3. ✅ Creará features derivados
4. ✅ Dividirá en train/validation/test
5. ✅ Guardará en `data/processed/`

---

## 🆘 Problemas Comunes

### Error: "Unauthorized"
**Solución**: Verifica que `kaggle.json` esté en `~/.kaggle/` o `%USERPROFILE%\.kaggle\`

### Error: "Competition not found"
**Solución**: Debes unirte a la competición primero en Kaggle.com

### Error: "pip install kaggle" falla
**Solución**: 
```bash
# Asegúrate de estar en el venv
venv\Scripts\activate  # Windows
source venv/bin/activate  # Linux/Mac

# Luego instala
pip install kaggle
```

### Dataset muy grande / lento
**Alternativa**: Usa solo una muestra del dataset
```python
# En prepare_data.py
df = pd.read_csv('train.csv', nrows=100000)  # Solo 100k registros
```

---

## 📊 Alternativas de Datasets

Si tienes problemas con el recomendado, otras opciones:

### Opción B: Walmart Store Sales
- **URL**: https://www.kaggle.com/c/walmart-recruiting-store-sales-forecasting
- **Tamaño**: Más pequeño (~700 KB)
- **Características**: Incluye datos de holidays y eventos

### Opción C: Rossmann Store Sales
- **URL**: https://www.kaggle.com/c/rossmann-store-sales
- **Tamaño**: Más grande (~38 MB)
- **Características**: Múltiples tiendas en Europa, información de promociones

---

## 💡 Tips

1. **Para la demo**: Con 1-2 productos es suficiente
2. **Para análisis completo**: Usa todo el dataset
3. **Si tienes poco tiempo**: Usa datos simulados primero (método más rápido)
4. **Para la monografía**: Dataset real da más credibilidad

---

## ⏱️ Tiempo Estimado

- Crear cuenta Kaggle: 5 min
- Configurar API: 5 min
- Descargar dataset: 2-5 min
- Preparar datos: 5-10 min
- **Total: ~20-30 minutos**

---

## 📞 ¿Necesitas Ayuda?

Si tienes problemas:
1. Verifica que seguiste todos los pasos
2. Revisa los mensajes de error
3. Puedes usar datos simulados temporalmente mientras resuelves

---

**¡Listo para descargar!** 🚀

Ejecuta: `python backend/scripts/download_kaggle_data.py`
