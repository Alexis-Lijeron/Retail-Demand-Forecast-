# Arquitectura del Sistema

## 📐 Clean Architecture

El proyecto sigue los principios de Clean Architecture con separación clara de responsabilidades en capas:

```
┌─────────────────────────────────────────────────────────────┐
│                    PRESENTATION LAYER                        │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  FastAPI Routes & Controllers                        │  │
│  │  - /api/v1/predict                                   │  │
│  │  - /api/v1/compare-models                            │  │
│  │  - /api/v1/optimize-inventory                        │  │
│  └──────────────────────────────────────────────────────┘  │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│                   APPLICATION LAYER                          │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  Use Cases (Orchestration)                           │  │
│  │  - PredictionUseCase                                 │  │
│  │  - InventoryOptimizationUseCase                      │  │
│  │                                                       │  │
│  │  DTOs (Data Transfer Objects)                        │  │
│  │  - PredictionRequest/Response                        │  │
│  │  - InventoryOptimizationRequest/Response             │  │
│  └──────────────────────────────────────────────────────┘  │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│                     DOMAIN LAYER                             │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  Entities (Business Objects)                         │  │
│  │  - Product                                           │  │
│  │  - Prediction                                        │  │
│  │  - InventoryRecommendation                           │  │
│  │                                                       │  │
│  │  Domain Services (Pure Business Logic)              │  │
│  │  - InventoryOptimizer                                │  │
│  │  - ModelEvaluator                                    │  │
│  │                                                       │  │
│  │  Repository Interfaces (Ports)                       │  │
│  │  - IProductRepository                                │  │
│  │  - IPredictionRepository                             │  │
│  └──────────────────────────────────────────────────────┘  │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│                  INFRASTRUCTURE LAYER                        │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  ML Models (Adapters)                                │  │
│  │  - ProphetModel                                      │  │
│  │  - XGBoostModel                                      │  │
│  │  - LSTMModel                                         │  │
│  │                                                       │  │
│  │  Repository Implementations                          │  │
│  │  - ProductRepository                                 │  │
│  │  - PredictionRepository                              │  │
│  │                                                       │  │
│  │  Data Sources                                        │  │
│  │  - CSV Files                                         │  │
│  │  - Database (future)                                 │  │
│  └──────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

## 🔄 Flujo de Datos

### Predicción de Demanda

```
1. Frontend (Usuario)
   │
   ▼
2. POST /api/v1/predict
   │
   ▼
3. PredictionUseCase
   │
   ├──▶ Obtiene modelo ML apropiado
   │
   ├──▶ Genera predicciones
   │
   └──▶ Evalúa métricas (ModelEvaluator)
   │
   ▼
4. PredictionResponse
   │
   ▼
5. Frontend (Visualización Chart.js)
```

### Optimización de Inventario

```
1. Frontend (Usuario)
   │
   ▼
2. POST /api/v1/optimize-inventory
   │
   ▼
3. InventoryOptimizationUseCase
   │
   ├──▶ Obtiene predicciones (ML Model)
   │
   ├──▶ Calcula optimización (InventoryOptimizer)
   │    ├─ Safety Stock
   │    ├─ Reorder Point
   │    └─ Economic Order Quantity
   │
   ▼
4. InventoryOptimizationResponse
   │
   ▼
5. Frontend (Recomendaciones)
```

## 🏛️ Principios de Diseño

### 1. Dependency Inversion Principle (DIP)
- Las capas externas dependen de las internas
- El dominio no conoce la infraestructura
- Interfaces definen contratos

### 2. Single Responsibility Principle (SRP)
- Cada clase tiene una única responsabilidad
- Entidades: lógica de negocio
- Servicios: orquestación
- Repositorios: acceso a datos

### 3. Open/Closed Principle (OCP)
- Abierto para extensión
- Cerrado para modificación
- Nuevos modelos ML sin cambiar código existente

### 4. Separation of Concerns
- Domain: ¿QUÉ hace el sistema?
- Application: ¿CÓMO se orquesta?
- Infrastructure: ¿CON QUÉ herramientas?
- Presentation: ¿CÓMO se expone?

## 🔌 Interfaces y Contratos

### IMLModel (Port)
```python
class IMLModel(ABC):
    async def predict(product_id, start_date, end_date) -> List[Prediction]
    async def train(product_id, historical_data) -> None
    async def save_model(path) -> None
    async def load_model(path) -> None
```

### Implementaciones (Adapters)
- `ProphetModel`: Facebook Prophet
- `XGBoostModel`: Gradient Boosting
- `LSTMModel`: Recurrent Neural Network

## 📦 Módulos Principales

### Backend

```
backend/
├── config.py                    # Configuración global
├── domain/                      # Capa de dominio
│   ├── entities/               # Objetos de negocio
│   │   ├── product.py
│   │   ├── prediction.py
│   │   └── inventory.py
│   ├── repositories/           # Interfaces (ports)
│   └── services/               # Servicios de dominio
├── application/                # Capa de aplicación
│   ├── use_cases/             # Casos de uso
│   └── dtos/                  # Transfer objects
├── infrastructure/            # Capa de infraestructura
│   ├── ml_models/            # Implementaciones ML
│   └── repositories/         # Repos concretos
└── presentation/             # Capa de presentación
    └── api/                  # FastAPI routes
```

### Frontend

```
frontend/
├── index.html               # Interfaz principal
├── css/
│   └── styles.css          # Estilos personalizados
└── js/
    ├── api.js              # Cliente API
    ├── charts.js           # Visualizaciones
    └── app.js              # Lógica principal
```

## 🎯 Ventajas de esta Arquitectura

1. **Testeable**: Cada capa puede testearse independientemente
2. **Mantenible**: Cambios aislados por capa
3. **Escalable**: Fácil agregar nuevos modelos o features
4. **Portable**: El dominio es independiente de frameworks
5. **Profesional**: Arquitectura de nivel empresarial

## 🔮 Extensibilidad Futura

### Nuevos Modelos ML
```python
class RandomForestModel(IMLModel):
    # Implementar interfaz
    async def predict(...):
        ...
```

### Nueva Base de Datos
```python
class PostgresProductRepository(IProductRepository):
    # Implementar interfaz
    async def get_all(...):
        ...
```

### Nuevos Casos de Uso
```python
class PriceOptimizationUseCase:
    # Nuevo caso de uso sin modificar existentes
    async def optimize_price(...):
        ...
```

---

Esta arquitectura garantiza un sistema robusto, profesional y preparado para evolucionar con las necesidades del negocio.
