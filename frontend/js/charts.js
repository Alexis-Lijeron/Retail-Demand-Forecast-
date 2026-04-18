/**
 * Charts Module
 * 
 * Handles Chart.js visualization
 */

let predictionChart = null;

const Charts = {
    /**
     * Initialize prediction chart
     */
    initPredictionChart() {
        const ctx = document.getElementById('predictionChart').getContext('2d');
        
        predictionChart = new Chart(ctx, {
            type: 'line',
            data: {
                labels: [],
                datasets: []
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                interaction: {
                    intersect: false,
                    mode: 'index'
                },
                plugins: {
                    legend: {
                        position: 'top',
                    },
                    title: {
                        display: true,
                        text: 'Predicción de Demanda'
                    },
                    tooltip: {
                        callbacks: {
                            label: function(context) {
                                let label = context.dataset.label || '';
                                if (label) {
                                    label += ': ';
                                }
                                label += Math.round(context.parsed.y * 100) / 100;
                                return label;
                            }
                        }
                    }
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        title: {
                            display: true,
                            text: 'Demanda (unidades)'
                        }
                    },
                    x: {
                        title: {
                            display: true,
                            text: 'Fecha'
                        }
                    }
                }
            }
        });
    },

    /**
     * Update chart with prediction data
     */
    updateChart(predictions, modelType) {
        const labels = predictions.map(p => 
            new Date(p.date).toLocaleDateString('es-ES', { month: 'short', day: 'numeric' })
        );
        
        const predictedValues = predictions.map(p => p.predicted_value);
        const lowerBounds = predictions.map(p => p.lower_bound || p.predicted_value - 5);
        const upperBounds = predictions.map(p => p.upper_bound || p.predicted_value + 5);

        predictionChart.data.labels = labels;
        predictionChart.data.datasets = [
            {
                label: `Predicción (${modelType.toUpperCase()})`,
                data: predictedValues,
                borderColor: 'rgb(75, 192, 192)',
                backgroundColor: 'rgba(75, 192, 192, 0.1)',
                tension: 0.4,
                borderWidth: 2
            },
            {
                label: 'Límite Superior',
                data: upperBounds,
                borderColor: 'rgba(255, 99, 132, 0.5)',
                backgroundColor: 'rgba(255, 99, 132, 0.05)',
                borderDash: [5, 5],
                fill: '+1',
                tension: 0.4
            },
            {
                label: 'Límite Inferior',
                data: lowerBounds,
                borderColor: 'rgba(255, 99, 132, 0.5)',
                backgroundColor: 'rgba(255, 99, 132, 0.05)',
                borderDash: [5, 5],
                fill: false,
                tension: 0.4
            }
        ];

        predictionChart.update();
    },

    /**
     * Update chart with comparison data
     */
    updateComparisonChart(modelsData) {
        const labels = modelsData.prophet && modelsData.prophet.length > 0 
            ? modelsData.prophet.map(p => 
                new Date(p.date).toLocaleDateString('es-ES', { month: 'short', day: 'numeric' })
              )
            : [];

        const datasets = [];

        const actualSource = modelsData.prophet || modelsData.xgboost || modelsData.lstm || [];
        const hasActualValues = actualSource.some(p => p.actual_value !== null && p.actual_value !== undefined);

        // Prophet
        if (modelsData.prophet && modelsData.prophet.length > 0) {
            datasets.push({
                label: 'Prophet',
                data: modelsData.prophet.map(p => p.predicted_value),
                borderColor: 'rgb(75, 192, 192)',
                backgroundColor: 'rgba(75, 192, 192, 0.1)',
                tension: 0.4
            });
        }

        // XGBoost
        if (modelsData.xgboost && modelsData.xgboost.length > 0) {
            datasets.push({
                label: 'XGBoost',
                data: modelsData.xgboost.map(p => p.predicted_value),
                borderColor: 'rgb(255, 159, 64)',
                backgroundColor: 'rgba(255, 159, 64, 0.1)',
                tension: 0.4
            });
        }

        // LSTM
        if (modelsData.lstm && modelsData.lstm.length > 0) {
            datasets.push({
                label: 'LSTM',
                data: modelsData.lstm.map(p => p.predicted_value),
                borderColor: 'rgb(153, 102, 255)',
                backgroundColor: 'rgba(153, 102, 255, 0.1)',
                tension: 0.4
            });
        }

        if (hasActualValues) {
            datasets.push({
                label: 'Valor Real',
                data: actualSource.map(p => p.actual_value),
                borderColor: 'rgb(33, 37, 41)',
                backgroundColor: 'rgba(33, 37, 41, 0.15)',
                borderWidth: 2,
                pointRadius: 2,
                tension: 0.15
            });
        }

        predictionChart.data.labels = labels;
        predictionChart.data.datasets = datasets;
        predictionChart.update();
    }
};
