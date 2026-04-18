# Guía de Inicio Rápido

## 📋 Prerrequisitos

- Python 3.9 o superior
- pip (gestor de paquetes de Python)
- Navegador web moderno (Chrome, Firefox, Edge)

## 🚀 Instalación

### 1. Clonar/Navegar al proyecto

```bash
cd retail-demand-forecast
```

### 2. Crear entorno virtual

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

### 3. Instalar dependencias

```bash
cd backend
pip install -r requirements.txt
```

## ▶️ Ejecutar la Aplicación

### 1. Iniciar el servidor backend

```bash
cd backend
python -m uvicorn presentation.api.main:app --reload
```

El servidor estará disponible en: `http://localhost:8000`

### 2. Abrir el frontend

Abrir `frontend/index.html` en tu navegador, o usar un servidor local:

```bash
# Opción 1: Python simple HTTP server
cd frontend
python -m http.server 8080

# Opción 2: VS Code Live Server extension
# Click derecho en index.html -> "Open with Live Server"
```

Frontend disponible en: `http://localhost:8080` o `http://127.0.0.1:5500`

## 📚 Documentación API

Una vez el servidor esté corriendo, visita:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## 🧪 Probar la Demo

1. **Seleccionar un producto** del dropdown
2. **Elegir un modelo** (Prophet, XGBoost, LSTM, o Comparar Todos)
3. **Especificar días** a predecir (7-90 días)
4. **Click en "Generar Predicción"**
5. **Ver resultados** en el gráfico y métricas
6. **Optimizar inventario** ingresando stock actual y haciendo click en "Optimizar Inventario"

## 📊 Endpoints Disponibles

### GET `/api/v1/products`
Lista de productos disponibles

### POST `/api/v1/predict`
Generar predicción de demanda

```json
{
  "product_id": "PROD001",
  "start_date": "2024-01-01T00:00:00",
  "end_date": "2024-01-31T00:00:00",
  "model_type": "prophet"
}
```

### GET `/api/v1/compare-models/{product_id}?days=30`
Comparar todos los modelos

### POST `/api/v1/optimize-inventory`
Optimizar niveles de inventario

```json
{
  "product_id": "PROD001",
  "current_stock": 250,
  "product_cost": 15.50,
  "service_level": 0.95
}
```

## 🏗️ Arquitectura

```
├── Backend (FastAPI)
│   ├── Domain Layer (Entities, Business Logic)
│   ├── Application Layer (Use Cases, DTOs)
│   ├── Infrastructure Layer (ML Models, Repositories)
│   └── Presentation Layer (API Routes)
│
└── Frontend (HTML/JS)
    ├── API Client
    ├── Charts (Chart.js)
    └── UI Components
```

## 🔧 Configuración

Copiar `.env.example` a `.env` y ajustar según sea necesario:

```bash
cd backend
copy .env.example .env  # Windows
cp .env.example .env    # Linux/Mac
```

## 📝 Entrenamiento de Modelos

Para entrenar los modelos con datos reales:

1. Colocar dataset CSV en `backend/data/raw/`
2. Ejecutar script de entrenamiento:

```bash
cd backend
python scripts/train_models.py
```

## 🎯 Para la Defensa

### Escenarios de Demostración

1. **Predicción Simple**: Usar Prophet para un producto
2. **Comparación de Modelos**: Mostrar las diferencias entre los 3 modelos
3. **Optimización de Inventario**: Demostrar recomendaciones automáticas
4. **Análisis de Métricas**: Explicar RMSE, MAE, MAPE

### Datos de Prueba

Productos pre-cargados:
- PROD001: Leche Entera 1L (Lácteos)
- PROD002: Pan Blanco 500g (Panadería)
- PROD003: Arroz 1kg (Abarrotes)
- PROD004: Azúcar 1kg (Abarrotes)
- PROD005: Aceite Vegetal 1L (Abarrotes)

## ❓ Solución de Problemas

### Error de CORS
- Verificar que el frontend esté en la lista `CORS_ORIGINS` en `.env`
- Usar un servidor HTTP local, no abrir el HTML directamente

### Modelos no se cargan
- Verificar que todas las dependencias estén instaladas
- Los modelos en modo mock funcionan sin entrenamiento previo

### Puerto en uso
```bash
# Cambiar puerto en config.py o .env
API_PORT=8001
```

## 📞 Soporte

Para preguntas sobre la implementación, revisar:
- Documentación de código inline
- Comentarios en cada módulo
- Estructura de Clean Architecture

---

**Autor**: Pablo Lijeron  
**Proyecto**: Monografía - Predicción de Demanda y Optimización de Inventario en Retail
