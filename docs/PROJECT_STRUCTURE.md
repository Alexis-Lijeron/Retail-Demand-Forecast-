# Estructura Completa del Proyecto

```
retail-demand-forecast/
│
├── README.md                          # Documentación principal
├── .gitignore                         # Archivos ignorados por Git
│
├── backend/                           # Aplicación Backend
│   │
│   ├── config.py                      # Configuración global (Settings)
│   ├── requirements.txt               # Dependencias Python
│   ├── .env.example                   # Ejemplo de variables de entorno
│   │
│   ├── domain/                        # CAPA DE DOMINIO (Business Logic)
│   │   ├── __init__.py
│   │   │
│   │   ├── entities/                  # Entidades de negocio
│   │   │   ├── __init__.py
│   │   │   ├── product.py            # Entidad Producto
│   │   │   ├── prediction.py         # Entidad Predicción
│   │   │   └── inventory.py          # Entidad Inventario
│   │   │
│   │   ├── repositories/              # Interfaces (Ports)
│   │   │   ├── __init__.py
│   │   │   ├── product_repository.py
│   │   │   └── prediction_repository.py
│   │   │
│   │   └── services/                  # Servicios de dominio
│   │       ├── __init__.py
│   │       ├── inventory_optimizer.py # Optimización de inventario
│   │       └── model_evaluator.py    # Evaluación de modelos
│   │
│   ├── application/                   # CAPA DE APLICACIÓN (Use Cases)
│   │   ├── __init__.py
│   │   │
│   │   ├── use_cases/                # Casos de uso
│   │   │   ├── __init__.py
│   │   │   ├── prediction_use_case.py
│   │   │   └── inventory_use_case.py
│   │   │
│   │   └── dtos/                     # Data Transfer Objects
│   │       ├── __init__.py
│   │       ├── prediction_dto.py
│   │       └── inventory_dto.py
│   │
│   ├── infrastructure/                # CAPA DE INFRAESTRUCTURA (Technical)
│   │   ├── __init__.py
│   │   │
│   │   ├── ml_models/                # Modelos de Machine Learning
│   │   │   ├── __init__.py
│   │   │   ├── base_model.py         # Interface IMLModel
│   │   │   ├── prophet_model.py      # Facebook Prophet
│   │   │   ├── xgboost_model.py      # XGBoost
│   │   │   └── lstm_model.py         # LSTM (TensorFlow)
│   │   │
│   │   ├── repositories/             # Implementaciones de repos
│   │   │   └── __init__.py
│   │   │
│   │   └── data_sources/             # Fuentes de datos
│   │       └── __init__.py
│   │
│   ├── presentation/                  # CAPA DE PRESENTACIÓN (API)
│   │   ├── __init__.py
│   │   │
│   │   └── api/                      # FastAPI
│   │       ├── __init__.py
│   │       ├── main.py               # Aplicación FastAPI principal
│   │       └── routes.py             # Endpoints REST
│   │
│   ├── data/                         # Datos
│   │   ├── raw/                      # Datos crudos
│   │   │   └── .gitkeep
│   │   └── processed/                # Datos procesados
│   │       └── .gitkeep
│   │
│   ├── models/                       # Modelos ML entrenados (*.pkl, *.h5)
│   │
│   ├── scripts/                      # Scripts de utilidad
│   │   └── train_models.py          # Entrenamiento de modelos
│   │
│   └── tests/                        # Tests
│       ├── unit/                     # Tests unitarios
│       └── integration/              # Tests de integración
│
├── frontend/                         # Aplicación Frontend
│   │
│   ├── index.html                    # Página principal
│   │
│   ├── css/                          # Estilos
│   │   └── styles.css               # Estilos personalizados
│   │
│   ├── js/                           # JavaScript
│   │   ├── api.js                   # Cliente API
│   │   ├── charts.js                # Visualizaciones Chart.js
│   │   └── app.js                   # Lógica principal
│   │
│   └── assets/                       # Recursos estáticos
│       └── images/
│
├── notebooks/                        # Jupyter Notebooks
│   ├── 01_exploratory_analysis.ipynb
│   ├── 02_model_training.ipynb
│   └── 03_evaluation.ipynb
│
└── docs/                             # Documentación
    ├── QUICKSTART.md                # Guía de inicio rápido
    ├── ARCHITECTURE.md              # Documentación de arquitectura
    └── DEFENSE_GUIDE.md             # Guía para la defensa
```

## 📊 Métricas del Proyecto

- **Total de archivos Python**: ~30
- **Líneas de código**: ~3000+
- **Capas de arquitectura**: 4 (Domain, Application, Infrastructure, Presentation)
- **Modelos ML**: 3 (Prophet, XGBoost, LSTM)
- **Endpoints API**: 5
- **Componentes frontend**: 3 (HTML, CSS, JS)

## 🎯 Archivos Clave

### Backend

1. **`config.py`** - Configuración centralizada
2. **`domain/entities/`** - Lógica de negocio pura
3. **`infrastructure/ml_models/`** - Implementaciones ML
4. **`presentation/api/main.py`** - Entry point de la API
5. **`presentation/api/routes.py`** - Definición de endpoints

### Frontend

1. **`index.html`** - Interfaz de usuario
2. **`js/api.js`** - Comunicación con backend
3. **`js/charts.js`** - Visualizaciones
4. **`js/app.js`** - Lógica de aplicación

### Documentación

1. **`README.md`** - Visión general del proyecto
2. **`docs/QUICKSTART.md`** - Inicio rápido
3. **`docs/ARCHITECTURE.md`** - Detalles de arquitectura
4. **`docs/DEFENSE_GUIDE.md`** - Guía para presentación

## 🔄 Flujo de Trabajo

1. **Desarrollo**:
   ```bash
   cd backend
   python -m uvicorn presentation.api.main:app --reload
   ```

2. **Frontend**:
   ```bash
   cd frontend
   # Abrir index.html en navegador o usar servidor HTTP
   ```

3. **Testing**:
   ```bash
   pytest backend/tests/
   ```

4. **Entrenamiento**:
   ```bash
   python backend/scripts/train_models.py
   ```

## 🏗️ Principios de Diseño

- **Clean Architecture**: Separación de responsabilidades
- **SOLID**: Principios de diseño orientado a objetos
- **DRY**: Don't Repeat Yourself
- **Separation of Concerns**: Cada módulo una responsabilidad
- **Dependency Inversion**: Las capas externas dependen de las internas

## 📦 Tecnologías por Capa

### Domain Layer
- Python dataclasses
- Type hints
- Pure business logic

### Application Layer
- Pydantic (DTOs)
- Async/await patterns

### Infrastructure Layer
- Prophet (Facebook)
- XGBoost
- TensorFlow/Keras
- Pandas/NumPy
- Joblib

### Presentation Layer
- FastAPI
- Uvicorn
- CORS middleware

### Frontend
- Vanilla JavaScript
- Chart.js
- Bootstrap 5
- Fetch API

## 🎓 Para la Monografía

Esta estructura demuestra:
- ✅ Conocimiento de arquitectura de software
- ✅ Aplicación de ML en problema real
- ✅ Full-stack development
- ✅ Buenas prácticas de ingeniería
- ✅ Código limpio y mantenible
- ✅ Separación de responsabilidades
- ✅ Escalabilidad y extensibilidad

---

**Nota**: Esta es una arquitectura de nivel profesional, no un proyecto simple académico. Demuestra madurez técnica y preparación para el mundo laboral.
