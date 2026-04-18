/**
 * Main Application Logic
 */

// State
let currentProduct = null;
let currentPredictions = null;
let allProducts = [];

function updateSelectedProductLabel() {
    const productSelect = document.getElementById('productSelect');
    const label = document.getElementById('selectedProductLabel');
    if (!productSelect || !label) return;

    const option = productSelect.options[productSelect.selectedIndex];
    if (!option || !option.value) {
        label.textContent = 'Producto seleccionado: --';
        return;
    }

    label.textContent = `Producto seleccionado: ${option.textContent}`;
}

function formatMetric(value, suffix = '') {
    if (typeof value !== 'number' || Number.isNaN(value)) return '--';
    return `${value.toFixed(2)}${suffix}`;
}

function updateKpiPanel(metrics = null, context = 'Sin datos de evaluación') {
    document.getElementById('kpi-rmse').textContent = formatMetric(metrics?.rmse);
    document.getElementById('kpi-mae').textContent = formatMetric(metrics?.mae);
    document.getElementById('kpi-mape').textContent = formatMetric(metrics?.mape, '%');

    const contextNode = document.getElementById('kpi-context');
    if (contextNode) {
        contextNode.textContent = context;
    }
}

function getProductIdForInference() {
    const productId = document.getElementById('productSelect').value;
    const useUploaded = document.getElementById('useUploadedData')?.checked;
    if (!productId) return '';
    return useUploaded ? `${productId}__uploaded` : productId;
}

function getBaseProductId() {
    return document.getElementById('productSelect').value;
}

// Initialize app
document.addEventListener('DOMContentLoaded', async () => {
    console.log('Initializing Retail Demand Forecast App...');
    
    // Initialize chart
    Charts.initPredictionChart();
    
    // Load products
    await loadProducts();
    
    // Setup event listeners
    setupEventListeners();
});

/**
 * Load products from API
 */
async function loadProducts() {
    try {
        showLoading(true);
        const data = await API.getProducts();
        allProducts = data.products || [];
        renderProductOptions();

        updateSelectedProductLabel();
        
        showLoading(false);
    } catch (error) {
        showLoading(false);
        showError('Error al cargar productos: ' + error.message);
    }
}

function renderProductOptions(filterText = '') {
    const productSelect = document.getElementById('productSelect');
    if (!productSelect) return;

    const selectedValue = productSelect.value;
    const query = (filterText || '').trim().toLowerCase();

    const filtered = allProducts.filter((product) => {
        if (!query) return true;
        return [product.id, product.name, product.category]
            .filter(Boolean)
            .join(' ')
            .toLowerCase()
            .includes(query);
    });

    productSelect.innerHTML = '<option value="">Seleccionar...</option>';

    filtered.forEach((product) => {
        const option = document.createElement('option');
        option.value = product.id;
        option.textContent = `${product.id} - ${product.name} (${product.category})`;
        option.dataset.price = product.price;
        productSelect.appendChild(option);
    });

    if (selectedValue && filtered.some(p => p.id === selectedValue)) {
        productSelect.value = selectedValue;
    } else {
        productSelect.value = '';
        currentProduct = null;
    }
}

/**
 * Setup event listeners
 */
function setupEventListeners() {
    document.getElementById('predictBtn').addEventListener('click', handlePredict);
    document.getElementById('optimizeBtn').addEventListener('click', handleOptimize);
    document.getElementById('importDataBtn').addEventListener('click', handleImportHistoricalData);
    document.getElementById('modelSelect').addEventListener('change', handleModelSelectionChange);
    document.getElementById('productSearch').addEventListener('input', (e) => {
        renderProductOptions(e.target.value);
        updateSelectedProductLabel();
    });
    document.querySelectorAll('.days-chip').forEach((chip) => {
        chip.addEventListener('click', (event) => {
            event.preventDefault();
            document.getElementById('daysInput').value = chip.dataset.days;
        });
    });
    
    document.getElementById('productSelect').addEventListener('change', (e) => {
        currentProduct = e.target.value;
        updateSelectedProductLabel();
    });

    handleModelSelectionChange();
}

function parseHistoricalCsv(text) {
    const lines = text.split(/\r?\n/).map(line => line.trim()).filter(Boolean);
    if (lines.length < 2) {
        throw new Error('El archivo debe incluir encabezado y datos');
    }

    const headers = lines[0].split(',').map(h => h.trim().toLowerCase());
    const dateIndex = headers.findIndex(h => ['date', 'fecha'].includes(h));
    const salesIndex = headers.findIndex(h => ['sales', 'ventas', 'demanda'].includes(h));

    if (dateIndex < 0 || salesIndex < 0) {
        throw new Error('CSV invalido. Debe incluir columnas date y sales');
    }

    const rows = [];
    for (let i = 1; i < lines.length; i += 1) {
        const cols = lines[i].split(',').map(c => c.trim());
        if (!cols[dateIndex] || !cols[salesIndex]) continue;

        const sales = Number(cols[salesIndex]);
        const parsedDate = new Date(cols[dateIndex]);
        if (Number.isNaN(sales) || Number.isNaN(parsedDate.getTime())) continue;

        rows.push({ date: parsedDate.toISOString(), sales });
    }

    if (rows.length < 14) {
        throw new Error('Se requieren al menos 14 filas validas');
    }

    return rows;
}

async function handleImportHistoricalData() {
    const productId = getBaseProductId();
    const fileInput = document.getElementById('historicalFile');
    const file = fileInput?.files?.[0];

    if (!productId) {
        alert('Seleccione un producto antes de importar datos históricos');
        return;
    }

    if (!file) {
        alert('Seleccione un archivo CSV para importar');
        return;
    }

    try {
        showLoading(true);
        const rows = parseHistoricalCsv(await file.text());
        const result = await API.importHistoricalData(productId, rows);
        updateKpiPanel(null, 'Histórico cargado. Ejecuta una nueva predicción para recalcular métricas.');
        showLoading(false);
        showSuccess(`Histórico importado: ${result.rows_imported} filas`);
    } catch (error) {
        showLoading(false);
        showError('Error al importar históricos: ' + error.message);
    }
}

function handleModelSelectionChange() {
    const modelType = document.getElementById('modelSelect').value;
    const comparisonModeGroup = document.getElementById('comparisonModeGroup');
    const daysLabel = document.querySelector('label[for="daysInput"] strong');

    if (modelType === 'compare') {
        comparisonModeGroup.style.display = 'block';
        daysLabel.textContent = 'Días de Análisis';
    } else {
        comparisonModeGroup.style.display = 'none';
        daysLabel.textContent = 'Días a Predecir';
    }
}

/**
 * Handle prediction request
 */
async function handlePredict() {
    const productId = getProductIdForInference();
    const days = Math.max(7, Math.min(365, parseInt(document.getElementById('daysInput').value, 10) || 30));
    document.getElementById('daysInput').value = days;
    const modelType = document.getElementById('modelSelect').value;
    const comparisonMode = document.getElementById('comparisonMode')?.value || 'forecast';
    
    if (!productId) {
        alert('Por favor seleccione un producto');
        return;
    }
    
    try {
        showLoading(true);
        
        if (modelType === 'compare') {
            // Compare all models
            const data = await API.compareModels(productId, days, comparisonMode);
            displayComparison(data, comparisonMode);
        } else {
            // Single model prediction
            const data = await API.generatePrediction(productId, days, modelType);
            currentPredictions = data;
            displayPrediction(data);
        }
        
        showLoading(false);
    } catch (error) {
        showLoading(false);
        showError('Error en predicción: ' + error.message);
    }
}

/**
 * Handle inventory optimization request
 */
async function handleOptimize() {
    const productId = getProductIdForInference();
    const currentStock = parseFloat(document.getElementById('currentStock').value);
    const selectedModel = document.getElementById('modelSelect').value;
    
    if (!productId) {
        alert('Por favor seleccione un producto');
        return;
    }
    
    try {
        showLoading(true);

        if (selectedModel === 'compare') {
            await optimizeWithAllModels(productId, currentStock);
        } else {
            const data = await API.optimizeInventory(productId, currentStock, selectedModel);
            displayInventoryRecommendations(data);
            hideInventoryComparison();
        }
        
        showLoading(false);
    } catch (error) {
        showLoading(false);
        showError('Error en optimización: ' + error.message);
    }
}

async function optimizeWithAllModels(productId, currentStock) {
    const models = ['prophet', 'xgboost', 'lstm'];

    const results = await Promise.all(
        models.map(async (model) => {
            try {
                const data = await API.optimizeInventory(productId, currentStock, model);
                return { model, data, error: null };
            } catch (error) {
                return { model, data: null, error };
            }
        })
    );

    const validResults = results.filter(r => r.data);
    if (validResults.length === 0) {
        throw new Error('No se pudo obtener optimización para ningún modelo');
    }

    const bestByLowerOrderQty = [...validResults].sort(
        (a, b) => a.data.recommended_order_quantity - b.data.recommended_order_quantity
    )[0];

    displayInventoryRecommendations(bestByLowerOrderQty.data, false);
    displayInventoryComparison(results, bestByLowerOrderQty.model);
    showSuccess('Optimización comparativa completada con Prophet, XGBoost y LSTM');
}

/**
 * Display prediction results
 */
function displayPrediction(data) {
    // Update chart
    Charts.updateChart(data.predictions, data.model_type);
    
    updateKpiPanel(
        data.metrics,
        data.metrics ? `Modelo activo: ${data.model_type.toUpperCase()}` : 'Sin métricas disponibles'
    );
    
    // Hide comparison card
    document.getElementById('comparisonCard').style.display = 'none';
    
    // Show success message
    showSuccess(`Predicción generada con éxito usando ${data.model_type.toUpperCase()}`);
}

/**
 * Display model comparison
 */
function displayComparison(data, mode = 'forecast') {
    // Update chart
    Charts.updateComparisonChart(data.models);
    
    // Show comparison table
    const comparisonCard = document.getElementById('comparisonCard');
    const comparisonTable = document.getElementById('comparisonTable');
    
    comparisonTable.innerHTML = '';
    
    let bestMetrics = null;

    Object.entries(data.metrics || {}).forEach(([model, metrics]) => {
        if (!metrics) return;
        
        const row = document.createElement('tr');
        const isBest = model === data.best_model;
        
        if (isBest) {
            row.classList.add('table-success');
            bestMetrics = metrics;
        }
        
        row.innerHTML = `
            <td><strong>${model.toUpperCase()}</strong> ${isBest ? '🏆' : ''}</td>
            <td>${metrics.rmse?.toFixed(2) || '--'}</td>
            <td>${metrics.mae?.toFixed(2) || '--'}</td>
            <td>${metrics.mape?.toFixed(2) || '--'}</td>
            <td>${getRating(metrics.rmse)}</td>
        `;
        
        comparisonTable.appendChild(row);
    });
    
    comparisonCard.style.display = 'block';

    const reasonNode = document.getElementById('bestModelReason');
    if (reasonNode) {
        reasonNode.textContent = data.best_model_reason || `Mejor modelo: ${String(data.best_model).toUpperCase()}`;
    }

    if (bestMetrics) {
        updateKpiPanel(bestMetrics, `Mejor modelo: ${String(data.best_model).toUpperCase()}`);
    } else {
        updateKpiPanel(null, 'Comparación sin métricas válidas');
    }

    const modeText = mode === 'backtest'
        ? 'validación histórica (con datos reales)'
        : 'pronóstico futuro';
    showSuccess(`Comparación completada en modo ${modeText}`);
}

/**
 * Display inventory recommendations
 */
function displayInventoryRecommendations(data, showToast = true) {
    document.getElementById('inv-reorder').textContent = data.reorder_point.toFixed(0) + ' unidades';
    document.getElementById('inv-safety').textContent = data.safety_stock.toFixed(0) + ' unidades';
    document.getElementById('inv-optimal').textContent = data.optimal_order_quantity.toFixed(0) + ' unidades';
    document.getElementById('inv-days').textContent = data.days_of_stock 
        ? data.days_of_stock.toFixed(1) + ' días'
        : '--';
    
    // Show alert
    const alert = document.getElementById('inv-alert');
    alert.style.display = 'block';
    alert.innerHTML = `
        <strong>${getStatusIcon(data.status)} ${getStatusText(data.status)}</strong><br>
        ${data.action_message}<br><br>
        <small>
            <strong>¿Qué significa?</strong><br>
            • <strong>Punto de Reorden:</strong> Cuando el stock llegue a ${data.reorder_point.toFixed(0)} unidades, debes ordenar más.<br>
            • <strong>Stock de Seguridad:</strong> Mantén al menos ${data.safety_stock.toFixed(0)} unidades como reserva.<br>
            • <strong>Cantidad Óptima:</strong> Ordena ${data.optimal_order_quantity.toFixed(0)} unidades para minimizar costos.
        </small>
    `;
    
    // Set alert color based on status
    alert.className = 'alert';
    if (data.status === 'optimal') {
        alert.classList.add('alert-success');
    } else if (data.status === 'critical') {
        alert.classList.add('alert-danger');
    } else {
        alert.classList.add('alert-warning');
    }
    
    if (showToast) {
        showSuccess('Optimización de inventario completada');
    }
}

function hideInventoryComparison() {
    const comparisonCard = document.getElementById('inventoryComparisonCard');
    const comparisonTable = document.getElementById('inventoryComparisonTable');
    if (comparisonCard) comparisonCard.style.display = 'none';
    if (comparisonTable) comparisonTable.innerHTML = '';
}

function displayInventoryComparison(results, bestModel = null) {
    const comparisonCard = document.getElementById('inventoryComparisonCard');
    const comparisonTable = document.getElementById('inventoryComparisonTable');

    comparisonTable.innerHTML = '';

    results.forEach(({ model, data, error }) => {
        const row = document.createElement('tr');
        if (model === bestModel) {
            row.classList.add('table-success');
        }

        if (error || !data) {
            row.innerHTML = `
                <td><strong>${model.toUpperCase()}</strong></td>
                <td colspan="6" class="text-danger">Sin resultado (${error?.message || 'error desconocido'})</td>
            `;
        } else {
            row.innerHTML = `
                <td><strong>${model.toUpperCase()}</strong> ${model === bestModel ? '🏆' : ''}</td>
                <td>${data.reorder_point.toFixed(0)}</td>
                <td>${data.safety_stock.toFixed(0)}</td>
                <td>${data.optimal_order_quantity.toFixed(0)}</td>
                <td>${data.recommended_order_quantity.toFixed(0)}</td>
                <td>${data.days_of_stock ? data.days_of_stock.toFixed(1) : '--'}</td>
                <td>${getStatusText(data.status)}</td>
            `;
        }

        comparisonTable.appendChild(row);
    });

    comparisonCard.style.display = 'block';
}

function getStatusIcon(status) {
    const icons = {
        'optimal': '✅',
        'understock': '⚠️',
        'overstock': '📦',
        'critical': '🚨'
    };
    return icons[status] || '📊';
}

function getStatusText(status) {
    const texts = {
        'optimal': 'NIVEL ÓPTIMO',
        'understock': 'BAJO STOCK',
        'overstock': 'SOBRE-STOCK',
        'critical': 'NIVEL CRÍTICO'
    };
    return texts[status] || 'ESTADO DESCONOCIDO';
}

/**
 * Get rating stars based on RMSE
 */
function getRating(rmse) {
    if (rmse < 10) return '⭐⭐⭐⭐⭐';
    if (rmse < 12) return '⭐⭐⭐⭐';
    if (rmse < 15) return '⭐⭐⭐';
    if (rmse < 20) return '⭐⭐';
    return '⭐';
}

/**
 * Show/hide loading spinner
 */
function showLoading(show) {
    document.getElementById('loadingSpinner').style.display = show ? 'flex' : 'none';
}

/**
 * Show error message
 */
function showError(message) {
    console.error(message);
    
    // Crear toast de error
    const toast = document.createElement('div');
    toast.className = 'toast-notification error';
    toast.innerHTML = `
        <strong>❌ Error</strong><br>
        ${message}
    `;
    document.body.appendChild(toast);
    
    setTimeout(() => {
        toast.classList.add('show');
    }, 100);
    
    setTimeout(() => {
        toast.classList.remove('show');
        setTimeout(() => toast.remove(), 300);
    }, 5000);
}

/**
 * Show success message
 */
function showSuccess(message) {
    const toast = document.createElement('div');
    toast.className = 'toast-notification success';
    toast.innerHTML = `
        <strong>✅ Éxito</strong><br>
        ${message}
    `;
    document.body.appendChild(toast);
    
    setTimeout(() => {
        toast.classList.add('show');
    }, 100);
    
    setTimeout(() => {
        toast.classList.remove('show');
        setTimeout(() => toast.remove(), 300);
    }, 3000);
}
