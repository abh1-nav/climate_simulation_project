/**
 * Climate Simulation Project - Socket Handler
 * Manages WebSocket connections for real-time simulation updates
 */

let socket = null;
let reconnectAttempts = 0;
const maxReconnectAttempts = 5;

document.addEventListener('DOMContentLoaded', function() {
    initializeSocket();
});

function initializeSocket() {
    socket = io({
        transports: ['websocket', 'polling'],
        timeout: 20000,
        forceNew: true
    });

    setupSocketListeners();
}

function setupSocketListeners() {
    socket.on('connect', handleSocketConnect);
    socket.on('disconnect', handleSocketDisconnect);
    socket.on('connect_error', handleSocketError);

    socket.on('simulation_update', handleSimulationUpdate);
    socket.on('simulation_complete', handleSimulationComplete);
    socket.on('simulation_error', handleSimulationError);
    socket.on('simulation_status', handleSimulationStatus);

    socket.on('connected', handleConnected);
}

function handleSocketConnect() {
    console.log('Connected to simulation server');
    reconnectAttempts = 0;

    updateConnectionStatus(true);
    socket.emit('request_simulation_status');
}

function handleSocketDisconnect(reason) {
    console.log('Disconnected from server:', reason);
    updateConnectionStatus(false);
    if (reason === 'io server disconnect') {
        // Server disconnected intentionally; do not reconnect
        return;
    }
    attemptReconnect();
}

function handleSocketError(error) {
    console.error('Socket connection error:', error);
    updateConnectionStatus(false);
    attemptReconnect();
}
function displayFinalVisualizations(visualizations) {
    if (!visualizations) return;

    // Update time series chart
    if (visualizations.metrics_chart) {
        const timeSeriesChart = document.getElementById('timeSeriesChart');
        if (timeSeriesChart) {
            timeSeriesChart.innerHTML = visualizations.metrics_chart;
        }
    }

    // Update 3D visualization
    if (visualizations['3d_surface']) {
        const threeDVisualization = document.getElementById('threeDVisualization');
        if (threeDVisualization) {
            threeDVisualization.innerHTML = visualizations['3d_surface'];
        }
    }

    // Show further visualizations if needed
    if (visualizations.agent_positions) {
        // Handle agent positions chart here if needed
        console.log('Agent positions visualization available');
    }
    if (visualizations.uncertainty_bands) {
        // Handle uncertainty bands chart here if needed
        console.log('Uncertainty bands visualization available');
    }
}


function handleConnected(data) {
    console.log('Server says:', data.message);
}

function handleSimulationUpdate(data) {
    console.log('Simulation update received:', data.step);

    updateSimulationProgress(data.step);

    updateCurrentMetrics(data.metrics);

    updateTemperatureMap(data);

    if (data.agent_counts) {
        updateAgentCounts(data.agent_counts);
    }

    animateMetricUpdates();
}

function handleSimulationComplete(data) {
    console.log('Simulation completed successfully');

    // HIDE THE LOADING MODAL!
    if (typeof hideLoadingModal === 'function') {
        hideLoadingModal();
    }

    if (data.success) {
        if (typeof stopSimulationUI === 'function') {
            stopSimulationUI();
        }

        updateCurrentMetrics(data.final_metrics);
        displayFinalVisualizations(data.visualizations);
        showCompletionModal(data.final_metrics);
        updateChartsTab(data.history);

        if (typeof showAlert === 'function') {
            showAlert('Simulation completed successfully!', 'success');
        }
    }
}


function handleSimulationError(data) {
    console.error('Simulation error:', data);

    if (typeof stopSimulationUI === 'function') stopSimulationUI();

    if (typeof showAlert === 'function') {
        showAlert('Simulation error: ' + (data.error || 'Unknown error'), 'danger');
    }
}

function handleSimulationStatus(data) {
    if (data.running) {
        updateSimulationProgress(data.current_step, data.total_steps);
    }
}

function updateConnectionStatus(connected) {
    const statusEl = document.getElementById('simulation-status');
    if (!statusEl) return;
    const icon = statusEl.querySelector('i');
    const textNode = statusEl.childNodes;[1]

    if (connected) {
        icon.className = 'fas fa-circle text-success me-1';
        if (textNode) textNode.textContent = 'Connected';
    } else {
        icon.className = 'fas fa-circle text-danger me-1';
        if (textNode) textNode.textContent = 'Disconnected';
    }
}

function updateSimulationProgress(currentStep, totalSteps = null) {
    const progressBar = document.getElementById('progressBar');
    const progressText = document.getElementById('progressText');
    const currentStepEl = document.getElementById('currentStep');
    const totalStepsEl = document.getElementById('totalSteps');

    if (currentStepEl) currentStepEl.textContent = currentStep;
    if (totalStepsEl && totalSteps) totalStepsEl.textContent = totalSteps;

    if (progressBar) {
        const total = totalSteps || (totalStepsEl ? parseInt(totalStepsEl.textContent) : 1);
        let percent = Math.min(100, (currentStep / total) * 100);
        progressBar.style.width = percent + '%';
        progressBar.setAttribute('aria-valuenow', percent);
    }

    if (progressText) {
        progressText.textContent = `Step ${currentStep}${totalSteps ? ' of ' + totalSteps : ''}`;
    }
}

function updateCurrentMetrics(metrics) {
    if (!metrics) return;
    const map = {
        temp: 'tempMetric',
        co2: 'co2Metric',
        forest: 'forestMetric',
        biodiversity: 'biodiversityMetric'
    };

    if (metrics.temperature !== undefined) {
        let el = document.getElementById(map.temp);
        if (el) el.textContent = metrics.temperature.toFixed(1) + ' °C';
    }
    if (metrics.co2_levels !== undefined) {
        let el = document.getElementById(map.co2);
        if (el) el.textContent = Math.round(metrics.co2_levels) + ' ppm';
    }
    if (metrics.forest_coverage !== undefined) {
        let el = document.getElementById(map.forest);
        if (el) el.textContent = metrics.forest_coverage.toFixed(1) + ' %';
    }
    if (metrics.biodiversity_index !== undefined) {
        let el = document.getElementById(map.biodiversity);
        if (el) el.textContent = metrics.biodiversity_index.toFixed(2);
    }

    const metricsContainer = document.getElementById('metricsRow');
    if (metricsContainer) metricsContainer.style.display = 'flex';
}

function updateTemperatureMap(data) {
    const mapContainer = document.getElementById('temperatureMap');
    if (!mapContainer || !data.temperature_map) return;
    mapContainer.innerHTML = `
        <h6 class="mb-2">Step ${data.step}</h6>
        <img src="data:image/png;base64,${data.temperature_map}" alt="Temperature Map" class="img-fluid rounded shadow"/>
    `;
}

function updateAgentCounts(counts) {
    const ids = ['humanCount', 'animalCount', 'ecosystemCount'];
    if (!counts) return;
    ids.forEach(id => {
        let el = document.getElementById(id);
        if (el && counts[id.replace('Count','').toLowerCase()] !== undefined) {
            el.textContent = counts[id.replace('Count','').toLowerCase()];
        }
    });
    const agentInfo = document.getElementById('agentInfo');
    if (agentInfo) agentInfo.style.display = 'block';
}

function animateMetricUpdates() {
    const cards = document.querySelectorAll('.metric-card');
    cards.forEach(card => {
        card.classList.add('animate-glow');
        setTimeout(() => card.classList.remove('animate-glow'), 2000);
    });
}

function attemptReconnect() {
    if (reconnectAttempts >= maxReconnectAttempts) {
        console.log('Max reconnect attempts reached');
        if (typeof showAlert === 'function') showAlert('Connection lost. Please refresh the page.', 'warning');
        return;
    }
    reconnectAttempts++;
    let delay = Math.min(1000 * Math.pow(2, reconnectAttempts), 30000);
    console.log(`Attempting reconnect #${reconnectAttempts} in ${delay} ms`);
    setTimeout(() => {
        if (socket.connected) return;
        socket.connect();
    }, delay);
}

function requestSimulationStatus() {
    if (socket && socket.connected) socket.emit('request_simulation_status');
}

function sendSocketEvent(event, data={}) {
    if (socket && socket.connected) socket.emit(event, data);
    else console.warn('Socket not connected:', event);
}

window.SocketHandler = {
    socket,
    requestSimulationStatus,
    sendSocketEvent,
    updateConnectionStatus
};
