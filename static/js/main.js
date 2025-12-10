/**
 * Climate Simulation Project - Main JavaScript
 * Modern dashboard with smooth interactions
 */

let currentSimulation = null;
let simulationData = [];
let isSimulationRunning = false;

// Global chart references
window.timeSeriesChart = null;
window.threeDChart = null;
window.comparisonChart = null;

document.addEventListener('DOMContentLoaded', function() {
    initializeApp();
});

function initializeApp() {
    setupEventListeners();
    initializeTooltips();
    setupSimulationForm();
    setupDataUpload();
    checkSimulationStatus();
    setupAnimations();
    setupTabHandlers();
}

function setupEventListeners() {
    const simulationForm = document.getElementById('simulationForm');
    if (simulationForm) {
        simulationForm.addEventListener('submit', handleSimulationStart);
    }

    const stopBtn = document.getElementById('stopSimBtn');
    if (stopBtn) {
        stopBtn.addEventListener('click', handleSimulationStop);
    }

    const compareBtn = document.getElementById('compareBtn');
    if (compareBtn) {
        compareBtn.addEventListener('click', handleScenarioComparison);
    }

    const exportBtn = document.getElementById('exportBtn');
    if (exportBtn) {
        exportBtn.addEventListener('click', handleResultsExport);
    }

    const runComparisonBtn = document.getElementById('runComparisonBtn');
    if (runComparisonBtn) {
        runComparisonBtn.addEventListener('click', runScenarioComparison);
    }

    const exportFromModalBtn = document.getElementById('exportFromModal');
    if (exportFromModalBtn) {
        exportFromModalBtn.addEventListener('click', handleResultsExport);
    }
}

function initializeTooltips() {
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    tooltipTriggerList.map(function(tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });
}

function setupSimulationForm() {
    const gridSizeSlider = document.getElementById('gridSize');
    const gridSizeValue = document.getElementById('gridSizeValue');
    if (gridSizeSlider && gridSizeValue) {
        gridSizeSlider.addEventListener('input', function() {
            gridSizeValue.textContent = this.value;
            gridSizeValue.classList.add('text-primary');
            setTimeout(() => gridSizeValue.classList.remove('text-primary'), 300);
        });
    }

    const stepsSlider = document.getElementById('simulationSteps');
    const stepsValue = document.getElementById('stepsValue');
    if (stepsSlider && stepsValue) {
        stepsSlider.addEventListener('input', function() {
            stepsValue.textContent = this.value;
            stepsValue.classList.add('text-primary');
            setTimeout(() => stepsValue.classList.remove('text-primary'), 300);
        });
    }

    const simulationType = document.getElementById('simulationType');
    if (simulationType) {
        simulationType.addEventListener('change', updateSimulationTypeInfo);
    }

    const climateScenario = document.getElementById('climateScenario');
    if (climateScenario) {
        climateScenario.addEventListener('change', updateScenarioInfo);
    }
}

function setupDataUpload() {
    const uploadForm = document.getElementById('uploadForm');
    if (uploadForm) {
        uploadForm.addEventListener('submit', handleDataUpload);
    }

    const fileInput = document.getElementById('fileInput');
    if (fileInput) {
        fileInput.addEventListener('change', validateFileUpload);
    }
}

function setupAnimations() {
    const cards = document.querySelectorAll('.dashboard-widget');
    cards.forEach((card, index) => {
        card.style.animationDelay = `${index * 0.1}s`;
    });
}

function setupTabHandlers() {
    // Handle Bootstrap tab events
    const tabElements = document.querySelectorAll('[data-bs-toggle="tab"]');
    tabElements.forEach(tabElement => {
        tabElement.addEventListener('shown.bs.tab', function(event) {
            const targetId = event.target.getAttribute('data-bs-target');
            if (!targetId) return;
            
            const tabId = targetId.replace('#', '');
            
            // Resize charts when specific tabs become visible
            setTimeout(() => {
                if (tabId === 'timeseries' && window.timeSeriesChart) {
                    try {
                        Plotly.Plots.resize(window.timeSeriesChart);
                    } catch (e) { console.log('Resize error:', e); }
                } else if (tabId === 'threed' && window.threeDChart) {
                    try {
                        Plotly.Plots.resize(window.threeDChart);
                    } catch (e) { console.log('Resize error:', e); }
                } else if (tabId === 'comparison' && window.comparisonChart) {
                    try {
                        Plotly.Plots.resize(window.comparisonChart);
                    } catch (e) { console.log('Resize error:', e); }
                }
            }, 100);
        });
    });

    // Handle comparison button
    const runComparisonBtn = document.getElementById('runComparisonBtn');
    if (runComparisonBtn) {
        runComparisonBtn.addEventListener('click', function() {
            // Get selected scenarios
            const selectedScenarios = [];
            ['compareConservative', 'compareModerate', 'compareAggressive'].forEach(id => {
                const checkbox = document.getElementById(id);
                if (checkbox && checkbox.checked) {
                    selectedScenarios.push(checkbox.value);
                }
            });

            if (selectedScenarios.length < 2) {
                showAlert('Please select at least 2 scenarios to compare.', 'warning');
                return;
            }

            // Generate and display comparison
            createComparisonPlot(selectedScenarios);
            showAlert('Comparison generated successfully!', 'success');
        });
    }

    // Initialize with sample data for demonstration
    setTimeout(() => {
        createTimeSeriesPlot('timeSeriesChart');
        create3DSurfacePlot('threeDVisualization');
    }, 1000);
}

async function handleSimulationStart(event) {
    event.preventDefault();
    if (isSimulationRunning) {
        showAlert('A simulation is already running. Please stop it first.', 'warning');
        return;
    }

    const formData = new FormData(event.target);
    const simulationParams = {
        simulation_type: formData.get('simulation_type'),
        scenario: formData.get('scenario'),
        grid_size: Number(formData.get('grid_size')),
        steps: Number(formData.get('steps'))
    };

    try {
        showLoadingModal('Starting Simulation', 'Initializing simulation parameters...');
        const response = await fetch('/api/start_simulation', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(simulationParams)
        });

        const result = await response.json();
        hideLoadingModal();

        if (result.success) {
            startSimulationUI(result);
            currentSimulation = result;
            showAlert('Simulation started successfully!', 'success');
        } else {
            showAlert('Failed to start simulation: ' + result.error, 'danger');
        }
    } catch (error) {
        hideLoadingModal();
        showAlert('Network error: ' + error.message, 'danger');
    }
}

async function handleSimulationStop() {
    try {
        const response = await fetch('/api/stop_simulation', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' }
        });

        const result = await response.json();
        if (result.success) {
            stopSimulationUI();
            showAlert('Simulation stopped.', 'info');
        }
    } catch (error) {
        showAlert('Error stopping simulation: ' + error.message, 'danger');
    }
}

function handleScenarioComparison() {
    const comparisonTab = document.querySelector('[data-bs-target="#comparison"]');
    if (comparisonTab) {
        let tab = new bootstrap.Tab(comparisonTab);
        tab.show();
    }
}

async function runScenarioComparison() {
    const selectedScenarios = [];
    const checkboxes = document.querySelectorAll('input[type="checkbox"][value]');
    checkboxes.forEach(checkbox => {
        if (checkbox.checked) {
            selectedScenarios.push(checkbox.value);
        }
    });

    if (selectedScenarios.length < 2) {
        showAlert('Please select at least 2 scenarios to compare.', 'warning');
        return;
    }

    const comparisonParams = {
        scenarios: selectedScenarios,
        simulation_type: document.getElementById('simulationType').value,
        grid_size: 30,
        steps: 20
    };

    try {
        showLoadingModal('Running Comparison', 'Comparing climate scenarios...');
        const response = await fetch('/api/compare_scenarios', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(comparisonParams)
        });

        const result = await response.json();
        hideLoadingModal();

        if (result.success) {
            displayComparisonResults(result);
            showAlert('Scenario comparison completed!', 'success');
        } else {
            showAlert('Comparison failed: ' + result.error, 'danger');
        }
    } catch (error) {
        hideLoadingModal();
        showAlert('Network error: ' + error.message, 'danger');
    }
}

async function handleResultsExport() {
    if (!currentSimulation) {
        showAlert('No simulation data available to export.', 'warning');
        return;
    }

    try {
        const response = await fetch('/api/export_results', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' }
        });

        const result = await response.json();

        if (result.success) {
            const link = document.createElement('a');
            link.href = result.download_url;
            link.download = result.filename;
            link.click();
            showAlert('Results exported successfully!', 'success');
        } else {
            showAlert('Export failed: ' + result.error, 'danger');
        }
    } catch (error) {
        showAlert('Network error: ' + error.message, 'danger');
    }
}

function startSimulationUI(simulationInfo) {
    isSimulationRunning = true;
    document.getElementById('startSimBtn').disabled = true;
    document.getElementById('stopSimBtn').disabled = false;
    
    const progressSection = document.getElementById('progressSection');
    if (progressSection) progressSection.style.display = 'block';
    
    const metricsRow = document.getElementById('metricsRow');
    if (metricsRow) {
        metricsRow.style.display = 'flex';
        // Animate metrics cards
        const metricCards = metricsRow.querySelectorAll('.metric-card');
        metricCards.forEach((card, index) => {
            setTimeout(() => {
                card.classList.add('dashboard-widget');
            }, index * 100);
        });
    }
    
    updateSimulationInfo(simulationInfo);
    updateStatusIndicator('Running', 'warning');
}

function stopSimulationUI() {
    isSimulationRunning = false;
    document.getElementById('startSimBtn').disabled = false;
    document.getElementById('stopSimBtn').disabled = true;
    document.getElementById('exportBtn').disabled = false;
    
    const progressSection = document.getElementById('progressSection');
    if (progressSection) progressSection.style.display = 'none';
    
    updateStatusIndicator('Completed', 'success');
}

function updateSimulationInfo(info) {
    const elements = {
        'modelType': info.parameters?.type || 'Unknown',
        'currentScenario': info.parameters?.scenario || 'Unknown',
        'totalSteps': info.parameters?.steps || 0
    };
    
    Object.entries(elements).forEach(([id, value]) => {
        const element = document.getElementById(id);
        if (element) element.textContent = value;
    });
}

function updateStatusIndicator(status, type = 'success') {
    const statusEl = document.getElementById('simulation-status');
    if (!statusEl) return;
    
    const icon = statusEl.querySelector('i');
    const textNode = statusEl.childNodes[1];
    
    const colorClasses = {
        'success': 'text-success',
        'warning': 'text-warning',
        'danger': 'text-danger',
        'info': 'text-info'
    };
    
    Object.values(colorClasses).forEach(cls => icon.classList.remove(cls));
    icon.classList.add(colorClasses[type] || 'text-success');
    
    if (textNode) textNode.textContent = status;
}

function updateSimulationTypeInfo() {
    const simulationType = document.getElementById('simulationType').value;
    const descriptions = {
        'cellular_automata': 'Grid-based model with local climate interactions and spreading effects.',
        'agent_based': 'Multi-agent model simulating humans, animals, and ecosystems.',
        'monte_carlo': 'Probabilistic model quantifying uncertainty in climate predictions.'
    };
    
    const helpElement = document.getElementById('simulationTypeHelp');
    if (helpElement) {
        helpElement.textContent = descriptions[simulationType] || 'Choose the modeling approach.';
    }
}

function updateScenarioInfo() {
    if (typeof SCENARIOS !== 'undefined') {
        const scenario = document.getElementById('climateScenario').value;
        const scenarioData = SCENARIOS[scenario];
        
        if (scenarioData) {
            const descElement = document.getElementById('scenarioDescription');
            if (descElement) {
                descElement.textContent = scenarioData.description;
            }
        }
    }
}

async function handleDataUpload(event) {
    event.preventDefault();
    const fileInput = document.getElementById('fileInput');
    const file = fileInput.files[0];
    
    if (!file) {
        showAlert('Please select a file to upload.', 'warning');
        return;
    }
    
    const formData = new FormData();
    formData.append('file', file);

    try {
        showLoadingModal('Processing Data', 'Analyzing your climate dataset...');
        const response = await fetch('/api/upload_data', {
            method: 'POST',
            body: formData
        });
        
        const result = await response.json();
        hideLoadingModal();
        
        if (result.success) {
            displayUploadResults(result);
            showAlert('Data uploaded and processed successfully!', 'success');
        } else {
            showAlert('Upload failed: ' + result.error, 'danger');
        }
    } catch (error) {
        hideLoadingModal();
        showAlert('Network error: ' + error.message, 'danger');
    }
}

function validateFileUpload(event) {
    const file = event.target.files[0];
    if (!file) return;
    
    const allowedExtensions = ['csv', 'json', 'txt'];
    const fileExtension = file.name.split('.').pop().toLowerCase();
    
    if (!allowedExtensions.includes(fileExtension)) {
        showAlert('Invalid file type. Please select a CSV, JSON, or TXT file.', 'danger');
        event.target.value = '';
        return;
    }
    
    if (file.size > 16 * 1024 * 1024) {
        showAlert('File size too large. Please select a file smaller than 16MB.', 'danger');
        event.target.value = '';
        return;
    }
}

function displayUploadResults(data) {
    console.log('Upload results:', data);
}

function displayComparisonResults(data) {
    const comparisonChart = document.getElementById('comparisonChart');
    if (comparisonChart && data.comparison_chart) {
        comparisonChart.innerHTML = data.comparison_chart;
    }
}

function displayFinalVisualizations(visualizations) {
    if (!visualizations) return;

    hideLoadingModal();

    // Handle Time Series Chart
    if (visualizations.metrics_chart) {
        const timeSeriesChart = document.getElementById('timeSeriesChart');
        if (timeSeriesChart) {
            timeSeriesChart.innerHTML = visualizations.metrics_chart;
        }
    } else {
        // Create time series from simulation data if available
        createTimeSeriesPlot('timeSeriesChart');
    }

    // Handle 3D Surface
    if (visualizations['3d_surface']) {
        const threeDVisualization = document.getElementById('threeDVisualization');
        if (threeDVisualization) {
            threeDVisualization.innerHTML = visualizations['3d_surface'];
        }
    } else {
        // Create 3D visualization from available data
        create3DSurfacePlot('threeDVisualization');
    }

    // Switch to results tab
    const timeSeriesTab = document.querySelector('[data-bs-target="#timeseries"]');
    if (timeSeriesTab) {
        const tab = new bootstrap.Tab(timeSeriesTab);
        tab.show();
    }

    console.log('Final visualizations displayed successfully!');
}

function checkSimulationStatus() {
    if (!isSimulationRunning) {
        document.getElementById('startSimBtn').disabled = false;
        document.getElementById('stopSimBtn').disabled = true;
    }
}

/**
 * Show completion modal with final metrics
 */
function showCompletionModal(finalMetrics) {
    const modal = document.getElementById('simulationCompleteModal');
    if (!modal || !finalMetrics) return;
    
    // Update final metrics in modal
    const finalMetricElements = {
        'finalTemp': finalMetrics.temperature ? finalMetrics.temperature.toFixed(1) + '°C' : '--',
        'finalCO2': finalMetrics.co2_levels ? Math.round(finalMetrics.co2_levels) + ' ppm' : '--',
        'finalForest': finalMetrics.forest_coverage ? finalMetrics.forest_coverage.toFixed(1) + '%' : '--',
        'finalBiodiversity': finalMetrics.biodiversity_index ? finalMetrics.biodiversity_index.toFixed(2) : '--'
    };
    
    Object.entries(finalMetricElements).forEach(([elementId, value]) => {
        const element = document.getElementById(elementId);
        if (element) {
            element.textContent = value;
        }
    });
    
    // Show modal
    try {
        const bsModal = new bootstrap.Modal(modal);
        bsModal.show();
    } catch (error) {
        console.log('Modal display error:', error);
        // Fallback: just show a simple alert
        showAlert('Simulation completed successfully! Check the visualization tabs for results.', 'success');
    }
}

function showLoadingModal(title = 'Loading...', subtitle = 'Please wait...') {
    const modal = document.getElementById('loadingModal');
    const titleElement = document.getElementById('loadingText');
    const subtitleElement = document.getElementById('loadingSubtext');
    
    if (titleElement) titleElement.textContent = title;
    if (subtitleElement) subtitleElement.textContent = subtitle;
    
    if (modal) {
        const bsModal = new bootstrap.Modal(modal);
        bsModal.show();
    }
}

function hideLoadingModal() {
    const modal = document.getElementById('loadingModal');
    if (modal) {
        const bsModal = bootstrap.Modal.getInstance(modal);
        if (bsModal) bsModal.hide();
    }
}

function showAlert(message, type = 'info') {
    const alertDiv = document.createElement('div');
    alertDiv.className = `alert alert-${type} alert-dismissible fade show animate-slideInUp`;
    alertDiv.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    
    const main = document.querySelector('main');
    if (main) {
        main.insertBefore(alertDiv, main.firstChild);
        setTimeout(() => {
            if (alertDiv.parentNode) alertDiv.remove();
        }, 5000);
    }
}

// Visualization Functions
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
    window.timeSeriesChart = containerId;
}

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
    window.threeDChart = containerId;
}

function createComparisonPlot(selectedScenarios) {
    const containerId = 'comparisonChart';
    const container = document.getElementById(containerId);
    if (!container) return;

    // Generate sample scenarios data
    const scenariosData = generateSampleScenariosData();
    const metric = document.getElementById('comparisonMetric')?.value || 'temperature';
    
    const traces = [];
    const colors = ['#3b82f6', '#ef4444', '#10b981', '#f59e0b'];

    selectedScenarios.forEach((scenarioName, index) => {
        if (scenariosData[scenarioName] && scenariosData[scenarioName][metric]) {
            traces.push({
                x: scenariosData[scenarioName][metric].map((_, i) => i),
                y: scenariosData[scenarioName][metric],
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
    window.comparisonChart = containerId;
}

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

function formatNumber(num, decimals = 2) {
    if (num === null || num === undefined || isNaN(num)) return '--';
    return parseFloat(num).toFixed(decimals);
}

function formatPercentage(num, decimals = 1) {
    if (num === null || num === undefined || isNaN(num)) return '--';
    return parseFloat(num).toFixed(decimals) + '%';
}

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

function throttle(func, limit) {
    let inThrottle;
    return function() {
        const args = arguments;
        const context = this;
        if (!inThrottle) {
            func.apply(context, args);
            inThrottle = true;
            setTimeout(() => inThrottle = false, limit);
        }
    };
}

window.ClimateSimulation = {
    formatNumber,
    formatPercentage,
    showAlert,
    showLoadingModal,
    hideLoadingModal,
    debounce,
    throttle,
    displayFinalVisualizations,
    showCompletionModal
};

// Make functions globally available
window.displayFinalVisualizations = displayFinalVisualizations;
window.displayComparisonResults = displayComparisonResults;
window.createTimeSeriesPlot = createTimeSeriesPlot;
window.create3DSurfacePlot = create3DSurfacePlot;
window.createComparisonPlot = createComparisonPlot;
window.showCompletionModal = showCompletionModal;
