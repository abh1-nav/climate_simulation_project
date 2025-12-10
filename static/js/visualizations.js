/**
 * Climate Simulation Project - Visualizations
 * Handles interactive charts and data visualizations using Plotly and other libraries
 */

// Global visualization state
let currentCharts = {};
let chartData = {};
let plotlyConfig = {
    responsive: true,
    displayModeBar: false,
    staticPlot: false
};

// Initialize visualizations when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    initializeVisualizations();
});

/**
 * Initialize visualization components
 */
function initializeVisualizations() {
    setupChartEventListeners();
    initializePlotlyDefaults();
    setupResponsiveCharts();
}

/**
 * Setup chart-related event listeners
 */
function setupChartEventListeners() {
    // Tab switching
    const vizTabs = document.querySelectorAll('#vizTabs .nav-link');
    vizTabs.forEach(tab => {
        tab.addEventListener('shown.bs.tab', handleTabSwitch);
    });

    // Metric selector for comparison
    const comparisonMetric = document.getElementById('comparisonMetric');
    if (comparisonMetric) {
        comparisonMetric.addEventListener('change', updateComparisonChart);
    }

    // Window resize handler for responsive charts
    window.addEventListener('resize', debounceResize);
}

/**
 * Initialize Plotly default settings
 */
function initializePlotlyDefaults() {
    // Set global Plotly configuration
    window.PlotlyConfig = {
        ...plotlyConfig,
        toImageButtonOptions: {
            format: 'png',
            filename: 'climate_simulation_chart',
            height: 600,
            width: 800,
            scale: 2
        }
    };
}

/**
 * Setup responsive chart behavior
 */
function setupResponsiveCharts() {
    if (window.ResizeObserver) {
        const resizeObserver = new ResizeObserver(entries => {
            entries.forEach(entry => {
                const chartId = entry.target.id;
                if (currentCharts[chartId]) {
                    resizeChart(chartId);
                }
            });
        });

        // Observe chart containers
        const chartContainers = document.querySelectorAll('[id$="Chart"], [id$="Visualization"]');
        chartContainers.forEach(container => {
            resizeObserver.observe(container);
        });
    }
}

/**
 * Create real-time metrics chart
 */
function createRealTimeMetricsChart(containerId, data) {
    const container = document.getElementById(containerId);
    if (!container || !data) return;

    const traces = [];
    const colors = {
        temperature: '#ff6b6b',
        co2_levels: '#ffa726',
        forest_coverage: '#66bb6a',
        biodiversity_index: '#42a5f5'
    };

    Object.entries(data).forEach(([metric, values]) => {
        if (Array.isArray(values) && values.length > 0) {
            traces.push({
                x: values.map((_, index) => index),
                y: values,
                type: 'scatter',
                mode: 'lines+markers',
                name: formatMetricName(metric),
                line: {
                    color: colors[metric] || '#999',
                    width: 3
                },
                marker: {
                    size: 6,
                    color: colors[metric] || '#999'
                }
            });
        }
    });

    const layout = {
        title: {
            text: 'Real-time Climate Metrics',
            font: { size: 18, family: 'Arial, sans-serif' }
        },
        xaxis: {
            title: 'Time Step',
            showgrid: true,
            gridcolor: '#e0e0e0'
        },
        yaxis: {
            title: 'Values',
            showgrid: true,
            gridcolor: '#e0e0e0'
        },
        plot_bgcolor: 'white',
        paper_bgcolor: 'white',
        margin: { l: 60, r: 30, t: 60, b: 60 },
        legend: {
            orientation: 'h',
            y: -0.2
        }
    };

    Plotly.newPlot(containerId, traces, layout, plotlyConfig);
    currentCharts[containerId] = true;
}

/**
 * Create temperature heatmap
 */
function createTemperatureHeatmap(containerId, gridData, title = 'Temperature Distribution') {
    const container = document.getElementById(containerId);
    if (!container || !gridData) return;

    const trace = {
        z: gridData,
        type: 'heatmap',
        colorscale: [
            [0, '#2166ac'],
            [0.25, '#4393c3'],
            [0.5, '#f7f7f7'],
            [0.75, '#f4a582'],
            [1, '#b2182b']
        ],
        colorbar: {
            title: 'Temperature (°C)',
            titleside: 'right'
        }
    };

    const layout = {
        title: {
            text: title,
            font: { size: 16 }
        },
        xaxis: {
            title: 'Longitude Grid',
            showticklabels: false
        },
        yaxis: {
            title: 'Latitude Grid',
            showticklabels: false
        },
        plot_bgcolor: 'white',
        paper_bgcolor: 'white',
        margin: { l: 60, r: 80, t: 60, b: 60 }
    };

    Plotly.newPlot(containerId, [trace], layout, plotlyConfig);
    currentCharts[containerId] = true;
}

/**
 * Create 3D surface visualization
 */
function create3DSurface(containerId, gridData, title = '3D Temperature Surface') {
    const container = document.getElementById(containerId);
    if (!container || !gridData) return;

    const rows = gridData.length;
    const cols = gridData[0] ? gridData.length : 0;
    const x = Array.from({ length: cols }, (_, i) => i);
    const y = Array.from({ length: rows }, (_, i) => i);

    const trace = {
        z: gridData,
        x: x,
        y: y,
        type: 'surface',
        colorscale: [
            [0, '#2166ac'],
            [0.25, '#4393c3'],
            [0.5, '#f7f7f7'],
            [0.75, '#f4a582'],
            [1, '#b2182b']
        ],
        colorbar: {
            title: 'Temperature (°C)',
            titleside: 'right'
        }
    };

    const layout = {
        title: {
            text: title,
            font: { size: 16 }
        },
        scene: {
            xaxis: { title: 'Longitude Grid' },
            yaxis: { title: 'Latitude Grid' },
            zaxis: { title: 'Temperature (°C)' },
            camera: { eye: { x: 1.2, y: 1.2, z: 0.8 } }
        },
        plot_bgcolor: 'white',
        paper_bgcolor: 'white',
        margin: { l: 60, r: 60, t: 60, b: 60 }
    };

    Plotly.newPlot(containerId, [trace], layout, plotlyConfig);
    currentCharts[containerId] = true;
}

/**
 * Create scenario comparison chart
 */
function createScenarioComparison(containerId, scenariosData, metric = 'temperature') {
    const container = document.getElementById(containerId);
    if (!container || !scenariosData) return;

    const traces = [];
    const colors = ['#3498db', '#e74c3c', '#f39c12', '#9b59b6', '#2ecc71'];

    Object.entries(scenariosData).forEach(([scenarioName, data], index) => {
        if (data[metric] && Array.isArray(data[metric])) {
            traces.push({
                x: data[metric].map((_, i) => i),
                y: data[metric],
                type: 'scatter',
                mode: 'lines+markers',
                name: scenarioName.charAt(0).toUpperCase() + scenarioName.slice(1),
                line: {
                    color: colors[index % colors.length],
                    width: 3
                },
                marker: {
                    size: 8,
                    color: colors[index % colors.length]
                }
            });
        }
    });

    const layout = {
        title: {
            text: `${formatMetricName(metric)} Comparison Across Scenarios`,
            font: { size: 16 }
        },
        xaxis: {
            title: 'Time Step',
            showgrid: true,
            gridcolor: '#e0e0e0'
        },
        yaxis: {
            title: getMetricUnit(metric),
            showgrid: true,
            gridcolor: '#e0e0e0'
        },
        plot_bgcolor: 'white',
        paper_bgcolor: 'white',
        margin: { l: 60, r: 30, t: 60, b: 60 },
        legend: {
            orientation: 'h',
            y: -0.2
        }
    };

    Plotly.newPlot(containerId, traces, layout, plotlyConfig);
    currentCharts[containerId] = true;
}

/**
 * Create uncertainty bands chart (for Monte Carlo)
 */
function createUncertaintyBands(containerId, ensembleData) {
    const container = document.getElementById(containerId);
    if (!container || !ensembleData) return;

    const steps = ensembleData.map(d => d.step);
    const means = ensembleData.map(d => d.temperature_stats.mean);
    const p10s = ensembleData.map(d => d.temperature_stats.p10);
    const p90s = ensembleData.map(d => d.temperature_stats.p90);

    const traces = [
        // 80% confidence interval
        {
            x: [...steps, ...steps.slice().reverse()],
            y: [...p10s, ...p90s.slice().reverse()],
            fill: 'toself',
            fillcolor: 'rgba(0,100,80,0.2)',
            line: { color: 'transparent' },
            name: '80% Confidence Interval',
            showlegend: true
        },
        // Mean line
        {
            x: steps,
            y: means,
            type: 'scatter',
            mode: 'lines',
            line: { color: 'rgb(0,100,80)', width: 3 },
            name: 'Mean Temperature'
        }
    ];

    const layout = {
        title: {
            text: 'Temperature Prediction with Uncertainty',
            font: { size: 16 }
        },
        xaxis: {
            title: 'Time Step',
            showgrid: true,
            gridcolor: '#e0e0e0'
        },
        yaxis: {
            title: 'Temperature (°C)',
            showgrid: true,
            gridcolor: '#e0e0e0'
        },
        plot_bgcolor: 'white',
        paper_bgcolor: 'white',
        margin: { l: 60, r: 30, t: 60, b: 60 }
    };

    Plotly.newPlot(containerId, traces, layout, plotlyConfig);
    currentCharts[containerId] = true;
}

/**
 * Create agent positions scatter plot
 */
function createAgentPositions(containerId, agentPositions, gridSize = 100) {
    const container = document.getElementById(containerId);
    if (!container || !agentPositions) return;

    const traces = [];
    const colors = { humans: '#e74c3c', animals: '#3498db', ecosystems: '#2ecc71' };
    const symbols = { humans: 'circle', animals: 'triangle-up', ecosystems: 'square' };

    Object.entries(agentPositions).forEach(([agentType, positions]) => {
        if (positions && positions.length > 0) {
            const x = positions.map(pos => pos[0]);
            const y = positions.map(pos => pos[1]);
            traces.push({
                x: x,
                y: y,
                type: 'scatter',
                mode: 'markers',
                name: agentType.charAt(0).toUpperCase() + agentType.slice(1),
                marker: {
                    color: colors[agentType] || '#999',
                    symbol: symbols[agentType] || 'circle',
                    size: 8,
                    opacity: 0.7
                }
            });
        }
    });

    const layout = {
        title: {
            text: 'Agent Positions in Simulation Grid',
            font: { size: 16 }
        },
        xaxis: {
            title: 'X Coordinate',
            range: [0, gridSize],
            showgrid: true,
            gridcolor: '#e0e0e0'
        },
        yaxis: {
            title: 'Y Coordinate',
            range: [0, gridSize],
            showgrid: true,
            gridcolor: '#e0e0e0'
        },
        plot_bgcolor: 'white',
        paper_bgcolor: 'white',
        margin: { l: 60, r: 30, t: 60, b: 60 }
    };

    Plotly.newPlot(containerId, traces, layout, plotlyConfig);
    currentCharts[containerId] = true;
}

/**
 * Update existing chart with new data
 */
function updateChart(containerId, newData, traceIndex = 0) {
    if (!currentCharts[containerId]) return;
    try {
        Plotly.extendTraces(containerId, newData, [traceIndex]);
    } catch (error) {
        console.error('Error updating chart:', error);
    }
}

/**
 * Resize chart to fit container
 */
function resizeChart(containerId) {
    if (!currentCharts[containerId]) return;
    try {
        Plotly.Plots.resize(containerId);
    } catch (error) {
        console.error('Error resizing chart:', error);
    }
}

/**
/**
 * Handle tab switching - FIXED VERSION
 */
function handleTabSwitch(event) {
    // Safety check for null href
    const href = event.target.getAttribute('href') || event.target.getAttribute('data-bs-target');
    if (!href) return;
    
    const targetId = href.startsWith('#') ? href.substring(1) : href;
    
    // Resize charts when tabs become visible
    setTimeout(() => {
        Object.keys(currentCharts).forEach(chartId => {
            const chartElement = document.getElementById(chartId);
            if (chartElement && chartElement.closest('#' + targetId)) {
                resizeChart(chartId);
            }
        });
    }, 100);
}


/**
 * Update comparison chart based on selected metric
 */
function updateComparisonChart() {
    const metric = document.getElementById('comparisonMetric').value;
    // This would update the comparison chart with the new metric
    // Implementation depends on having the scenarios data available
    console.log('Updating comparison chart for metric:', metric);
}

/**
 * Format metric name for display
 */
function formatMetricName(metric) {
    const names = {
        'temperature': 'Temperature',
        'co2_levels': 'CO₂ Levels',
        'forest_coverage': 'Forest Coverage',
        'biodiversity_index': 'Biodiversity Index',
        'sea_level': 'Sea Level Rise'
    };
    return names[metric] || metric.replace('_', ' ').toUpperCase();
}

/**
 * Get metric unit for axis labels
 */
function getMetricUnit(metric) {
    const units = {
        'temperature': 'Temperature (°C)',
        'co2_levels': 'CO₂ Concentration (ppm)',
        'forest_coverage': 'Forest Coverage (%)',
        'biodiversity_index': 'Biodiversity Index (0-1)',
        'sea_level': 'Sea Level Rise (cm)'
    };
    return units[metric] || 'Value';
}

/**
 * Debounced resize handler
 */
const debounceResize = debounce(() => {
    Object.keys(currentCharts).forEach(chartId => {
        resizeChart(chartId);
    });
}, 250);

/**
 * Clear all charts
 */
function clearAllCharts() {
    Object.keys(currentCharts).forEach(chartId => {
        const element = document.getElementById(chartId);
        if (element) {
            Plotly.purge(chartId);
        }
    });
    currentCharts = {};
}

/**
 * Export chart as image
 */
function exportChart(containerId, filename = 'chart') {
    if (!currentCharts[containerId]) return;
    Plotly.downloadImage(containerId, {
        format: 'png',
        width: 1200,
        height: 800,
        filename: filename
    });
}

/**
 * Create animated chart transition
 */
function animateChartTransition(containerId, newData, duration = 1000) {
    if (!currentCharts[containerId]) return;
    try {
        Plotly.animate(containerId, {
            data: newData
        }, {
            transition: { duration: duration },
            frame: { duration: duration }
        });
    } catch (error) {
        console.error('Error animating chart:', error);
    }
}

// Debounce utility
function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

// Export functions for use in other modules
window.ClimatePlots = {
    createRealTimeMetricsChart,
    createTemperatureHeatmap,
    create3DSurface,
    createScenarioComparison,
    createUncertaintyBands,
    createAgentPositions,
    updateChart,
    resizeChart,
    clearAllCharts,
    exportChart,
    animateChartTransition
};
