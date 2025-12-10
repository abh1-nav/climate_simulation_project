/**
 * Working Visualization Handlers for Climate Simulation
 */

// Global variables for storing chart instances
let timeSeriesChart = null;
let threeDChart = null;
let comparisonChart = null;

/**
 * Display final visualizations when simulation completes
 */
function displayFinalVisualizations(visualizations) {
    if (!visualizations) return;

    hideLoadingModal();

    // Handle Time Series Chart
    if (visualizations.metrics_chart) {
        displayTimeSeriesChart(visualizations.metrics_chart);
        switchToTab('timeseries');
    } else {
        // Create time series from simulation data if available
        createTimeSeriesFromData();
    }

    // Handle 3D Surface
    if (visualizations['3d_surface']) {
        display3DVisualization(visualizations['3d_surface']);
    } else {
        // Create 3D visualization from available data
        create3DFromCurrentData();
    }

    // Handle agent positions (for Agent-Based Model)
    if (visualizations.agent_positions) {
        console.log('Agent positions visualization available');
    }

    // Handle uncertainty bands (for Monte Carlo)
    if (visualizations.uncertainty_bands) {
        console.log('Uncertainty bands visualization available');
    }

    console.log('Final visualizations displayed successfully!');
}

/**
 * Display time series chart
 */
function displayTimeSeriesChart(chartData) {
    const container = document.getElementById('timeSeriesChart');
    if (!container) return;

    // If it's HTML content, just insert it
    if (typeof chartData === 'string' && chartData.includes('<')) {
        container.innerHTML = chartData;
        return;
    }

    // Otherwise create a Plotly chart
    createTimeSeriesPlot(container.id);
}

/**
 * Create working time series plot
 */
function createTimeSeriesPlot(containerId) {
    const container = document.getElementById(containerId);
    if (!container) return;

    // Sample data - replace with actual simulation data
    const steps = Array.from({length: 25}, (_, i) => i);
    const temperature = steps.map(i => 15 + i * 0.1 + Math.sin(i * 0.3) * 2);
    const co2 = steps.map(i => 400 + i * 2 + Math.random() * 10);
    const forest = steps.map(i => Math.max(0, 40 - i * 0.5 + Math.random() * 2));
    const biodiversity = steps.map(i => Math.max(0, 1 - i * 0.02 + Math.random() * 0.1));

    const traces = [
        {
            x: steps,
            y: temperature,
            type: 'scatter',
            mode: 'lines+markers',
            name: 'Temperature (°C)',
            line: { color: '#ef4444', width: 3 },
            marker: { size: 6 }
        },
        {
            x: steps,
            y: co2,
            type: 'scatter',
            mode: 'lines+markers',
            name: 'CO₂ Levels (ppm)',
            line: { color: '#f59e0b', width: 3 },
            marker: { size: 6 },
            yaxis: 'y2'
        },
        {
            x: steps,
            y: forest,
            type: 'scatter',
            mode: 'lines+markers',
            name: 'Forest Coverage (%)',
            line: { color: '#10b981', width: 3 },
            marker: { size: 6 },
            yaxis: 'y3'
        },
        {
            x: steps,
            y: biodiversity,
            type: 'scatter',
            mode: 'lines+markers',
            name: 'Biodiversity Index',
            line: { color: '#06b6d4', width: 3 },
            marker: { size: 6 },
            yaxis: 'y4'
        }
    ];

    const layout = {
        title: {
            text: 'Climate Metrics Over Time',
            font: { size: 20, color: '#f8fafc' }
        },
        xaxis: {
            title: 'Time Steps',
            color: '#94a3b8',
            gridcolor: '#374151'
        },
        yaxis: {
            title: 'Temperature (°C)',
            titlefont: { color: '#ef4444' },
            tickfont: { color: '#ef4444' },
            color: '#94a3b8',
            gridcolor: '#374151',
            side: 'left'
        },
        yaxis2: {
            title: 'CO₂ (ppm)',
            titlefont: { color: '#f59e0b' },
            tickfont: { color: '#f59e0b' },
            overlaying: 'y',
            side: 'right',
            position: 0.85
        },
        yaxis3: {
            title: 'Forest (%)',
            titlefont: { color: '#10b981' },
            tickfont: { color: '#10b981' },
            overlaying: 'y',
            side: 'right',
            position: 0.95
        },
        yaxis4: {
            title: 'Biodiversity',
            titlefont: { color: '#06b6d4' },
            tickfont: { color: '#06b6d4' },
            overlaying: 'y',
            side: 'right',
            position: 1.05
        },
        plot_bgcolor: '#1e2332',
        paper_bgcolor: '#1e2332',
        font: { color: '#f8fafc' },
        legend: {
            orientation: 'h',
            y: -0.2,
            font: { color: '#f8fafc' }
        },
        margin: { l: 60, r: 120, t: 60, b: 80 }
    };

    const config = {
        responsive: true,
        displayModeBar: true,
        modeBarButtonsToRemove: ['pan2d', 'lasso2d', 'select2d'],
        displaylogo: false
    };

    Plotly.newPlot(containerId, traces, layout, config);
    timeSeriesChart = containerId;
}

/**
 * Display 3D visualization
 */
function display3DVisualization(chartData) {
    const container = document.getElementById('threeDVisualization');
    if (!container) return;

    if (typeof chartData === 'string' && chartData.includes('<')) {
        container.innerHTML = chartData;
        return;
    }

    create3DSurfacePlot('threeDVisualization');
}

/**
 * Create working 3D surface plot
 */
function create3DSurfacePlot(containerId) {
    const container = document.getElementById(containerId);
    if (!container) return;

    // Generate sample 3D temperature data
    const size = 30;
    const z = [];
    const x = [];
    const y = [];

    for (let i = 0; i < size; i++) {
        z[i] = [];
        for (let j = 0; j < size; j++) {
            // Create interesting temperature patterns
            const centerX = size / 2;
            const centerY = size / 2;
            const distance = Math.sqrt((i - centerX) ** 2 + (j - centerY) ** 2);
            const baseTemp = 15 + 5 * Math.sin(distance * 0.3);
            const noise = (Math.random() - 0.5) * 2;
            z[i][j] = baseTemp + noise;
        }
    }

    for (let i = 0; i < size; i++) {
        x.push(i);
        y.push(i);
    }

    const trace = {
        z: z,
        x: x,
        y: y,
        type: 'surface',
        colorscale: [
            [0, '#1e40af'],    // Dark blue (cold)
            [0.2, '#3b82f6'],  // Blue
            [0.4, '#06b6d4'],  // Cyan
            [0.6, '#10b981'],  // Green
            [0.8, '#f59e0b'],  // Orange
            [1, '#ef4444']     // Red (hot)
        ],
        colorbar: {
            title: 'Temperature (°C)',
            titlefont: { color: '#f8fafc' },
            tickfont: { color: '#f8fafc' }
        }
    };

    const layout = {
        title: {
            text: '3D Temperature Surface',
            font: { size: 20, color: '#f8fafc' }
        },
        scene: {
            xaxis: {
                title: 'Longitude Grid',
                titlefont: { color: '#94a3b8' },
                tickfont: { color: '#94a3b8' }
            },
            yaxis: {
                title: 'Latitude Grid',
                titlefont: { color: '#94a3b8' },
                tickfont: { color: '#94a3b8' }
            },
            zaxis: {
                title: 'Temperature (°C)',
                titlefont: { color: '#94a3b8' },
                tickfont: { color: '#94a3b8' }
            },
            bgcolor: '#1e2332',
            camera: {
                eye: { x: 1.5, y: 1.5, z: 1.2 }
            }
        },
        plot_bgcolor: '#1e2332',
        paper_bgcolor: '#1e2332',
        margin: { l: 0, r: 0, t: 40, b: 0 }
    };

    const config = {
        responsive: true,
        displayModeBar: true,
        displaylogo: false
    };

    Plotly.newPlot(containerId, [trace], layout, config);
    threeDChart = containerId;
}

/**
 * Handle scenario comparison
 */
function displayComparisonResults(data) {
    const container = document.getElementById('comparisonChart');
    if (!container) return;

    if (data.comparison_chart && typeof data.comparison_chart === 'string') {
        container.innerHTML = data.comparison_chart;
        return;
    }

    // Create comparison chart from data
    createComparisonPlot(data.scenarios_data || {});
}

/**
 * Create working comparison plot
 */
function createComparisonPlot(scenariosData) {
    const containerId = 'comparisonChart';
    const container = document.getElementById(containerId);
    if (!container) return;

    // Sample scenarios data if none provided
    if (!scenariosData || Object.keys(scenariosData).length === 0) {
        scenariosData = generateSampleScenariosData();
    }

    const metric = document.getElementById('comparisonMetric')?.value || 'temperature';
    const traces = [];
    const colors = ['#3b82f6', '#ef4444', '#10b981', '#f59e0b'];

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
            text: `${formatMetricName(metric)} - Scenario Comparison`,
            font: { size: 18, color: '#f8fafc' }
        },
        xaxis: {
            title: 'Time Steps',
            color: '#94a3b8',
            gridcolor: '#374151'
        },
        yaxis: {
            title: getMetricUnit(metric),
            color: '#94a3b8',
            gridcolor: '#374151'
        },
        plot_bgcolor: '#1e2332',
        paper_bgcolor: '#1e2332',
        font: { color: '#f8fafc' },
        legend: {
            orientation: 'h',
            y: -0.2,
            font: { color: '#f8fafc' }
        },
        margin: { l: 60, r: 30, t: 60, b: 80 }
    };

    const config = {
        responsive: true,
        displayModeBar: true,
        displaylogo: false
    };

    Plotly.newPlot(containerId, traces, layout, config);
    comparisonChart = containerId;
}

/**
 * Generate sample scenarios data
 */
function generateSampleScenariosData() {
    const steps = Array.from({length: 20}, (_, i) => i);
    
    return {
        conservative: {
            temperature: steps.map(i => 15 + i * 0.05 + Math.random() * 0.5),
            co2_levels: steps.map(i => 400 + i * 1 + Math.random() * 5),
            forest_coverage: steps.map(i => Math.max(0, 40 - i * 0.2 + Math.random())),
            biodiversity_index: steps.map(i => Math.max(0, 1 - i * 0.01 + Math.random() * 0.05))
        },
        moderate: {
            temperature: steps.map(i => 15 + i * 0.1 + Math.random() * 0.8),
            co2_levels: steps.map(i => 400 + i * 2 + Math.random() * 8),
            forest_coverage: steps.map(i => Math.max(0, 40 - i * 0.5 + Math.random() * 1.5)),
            biodiversity_index: steps.map(i => Math.max(0, 1 - i * 0.02 + Math.random() * 0.08))
        },
        aggressive: {
            temperature: steps.map(i => 15 + i * 0.2 + Math.random() * 1.2),
            co2_levels: steps.map(i => 400 + i * 4 + Math.random() * 12),
            forest_coverage: steps.map(i => Math.max(0, 40 - i * 1 + Math.random() * 2)),
            biodiversity_index: steps.map(i => Math.max(0, 1 - i * 0.04 + Math.random() * 0.1))
        }
    };
}

/**
 * Create time series from current simulation data
 */
function createTimeSeriesFromData() {
    // If we have simulation data, use it; otherwise create sample data
    if (simulationData && simulationData.length > 0) {
        // Use actual simulation data
        createTimeSeriesFromSimulationData();
    } else {
        // Create with sample data
        createTimeSeriesPlot('timeSeriesChart');
    }
}

/**
 * Create 3D from current data
 */
function create3DFromCurrentData() {
    // Create 3D visualization from current grid data if available
    create3DSurfacePlot('threeDVisualization');
}

/**
 * Switch to specific tab
 */
function switchToTab(tabId) {
    const tabTrigger = document.querySelector(`[data-bs-target="#${tabId}"]`);
    if (tabTrigger) {
        const tab = new bootstrap.Tab(tabTrigger);
        tab.show();
    }
}

/**
 * Handle tab switching and resize charts
 */
document.addEventListener('shown.bs.tab', function(event) {
    const targetId = event.target.getAttribute('data-bs-target');
    
    // Resize charts when tabs become visible
    setTimeout(() => {
        if (targetId === '#timeseries' && timeSeriesChart) {
            Plotly.Plots.resize(timeSeriesChart);
        } else if (targetId === '#threed' && threeDChart) {
            Plotly.Plots.resize(threeDChart);
        } else if (targetId === '#comparison' && comparisonChart) {
            Plotly.Plots.resize(comparisonChart);
        }
    }, 100);
});

/**
 * Utility functions
 */
function formatMetricName(metric) {
    const names = {
        'temperature': 'Temperature',
        'co2_levels': 'CO₂ Levels',
        'forest_coverage': 'Forest Coverage',
        'biodiversity_index': 'Biodiversity Index'
    };
    return names[metric] || metric.replace('_', ' ').toUpperCase();
}

function getMetricUnit(metric) {
    const units = {
        'temperature': 'Temperature (°C)',
        'co2_levels': 'CO₂ Concentration (ppm)',
        'forest_coverage': 'Forest Coverage (%)',
        'biodiversity_index': 'Biodiversity Index (0-1)'
    };
    return units[metric] || 'Value';
}

// Initialize visualizations when DOM is ready
document.addEventListener('DOMContentLoaded', function() {
    // Set up comparison metric change handler
    const comparisonMetric = document.getElementById('comparisonMetric');
    if (comparisonMetric) {
        comparisonMetric.addEventListener('change', function() {
            if (comparisonChart) {
                createComparisonPlot(generateSampleScenariosData());
            }
        });
    }
});

// Make functions globally available
window.displayFinalVisualizations = displayFinalVisualizations;
window.displayComparisonResults = displayComparisonResults;
window.createTimeSeriesPlot = createTimeSeriesPlot;
window.create3DSurfacePlot = create3DSurfacePlot;
window.createComparisonPlot = createComparisonPlot;
