/**
 * API Communication Module
 * 
 * Handles all HTTP requests to the backend API
 */

const API_BASE_URL = 'http://localhost:8000/api/v1';

const API = {
    /**
     * Get list of products
     */
    async getProducts() {
        const response = await fetch(`${API_BASE_URL}/products`);
        if (!response.ok) throw new Error('Failed to fetch products');
        return await response.json();
    },

    /**
     * Generate prediction for a product
     */
    async generatePrediction(productId, days, modelType) {
        const startDate = new Date().toISOString();
        const endDate = new Date(Date.now() + days * 24 * 60 * 60 * 1000).toISOString();

        const response = await fetch(`${API_BASE_URL}/predict`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                product_id: productId,
                start_date: startDate,
                end_date: endDate,
                model_type: modelType
            })
        });

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Prediction failed');
        }

        return await response.json();
    },

    /**
     * Compare all models for a product
     */
    async compareModels(productId, days, mode = 'forecast') {
        const response = await fetch(
            `${API_BASE_URL}/compare-models/${productId}?days=${days}&mode=${mode}`
        );
        
        if (!response.ok) throw new Error('Model comparison failed');
        return await response.json();
    },

    /**
     * Optimize inventory for a product
     */
    async optimizeInventory(productId, currentStock, modelType = 'xgboost', productCost = 15.0) {
        const response = await fetch(`${API_BASE_URL}/optimize-inventory`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                product_id: productId,
                model_type: modelType,
                current_stock: currentStock,
                product_cost: productCost,
                ordering_cost: 50.0,
                service_level: 0.95,
                lead_time_days: 7
            })
        });

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Inventory optimization failed');
        }

        return await response.json();
    },

    /**
     * Import historical data for a product.
     */
    async importHistoricalData(productId, rows) {
        const response = await fetch(`${API_BASE_URL}/historical-data/import`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                product_id: productId,
                data: rows
            })
        });

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Historical data import failed');
        }

        return await response.json();
    },

    /**
     * Get model metrics
     */
    async getMetrics() {
        const response = await fetch(`${API_BASE_URL}/metrics`);
        if (!response.ok) throw new Error('Failed to fetch metrics');
        return await response.json();
    }
};
