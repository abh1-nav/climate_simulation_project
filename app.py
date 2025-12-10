"""
Main Flask application for Climate Simulation Project
Provides web interface for running climate simulations and visualizations
"""

from flask import Flask, render_template, request, jsonify, send_from_directory
from flask_socketio import SocketIO, emit
from werkzeug.utils import secure_filename
import os
import json
import threading
import time
from datetime import datetime

# Import simulation engines
from simulation_engine import (
    CellularAutomataClimate, 
    AgentBasedClimateModel, 
    MonteCarloClimateModel
)

# Import utilities
from utils import ClimateDataProcessor, ClimateVisualizationGenerator
from config import Config

# Initialize Flask app
app = Flask(__name__)
app.config.from_object(Config)

# Initialize SocketIO for real-time updates
socketio = SocketIO(app, cors_allowed_origins="*", async_mode='threading')

# Initialize utilities
data_processor = ClimateDataProcessor(app.config['UPLOAD_FOLDER'])
viz_generator = ClimateVisualizationGenerator()

# Global variables for simulation state
current_simulation = None
simulation_thread = None
simulation_running = False


# --------------------- ROUTES ---------------------

@app.route('/')
def index():
    """Home page with simulation overview"""
    return render_template('index.html', scenarios=Config.CLIMATE_SCENARIOS)


@app.route('/simulation')
def simulation():
    """Simulation interface page"""
    return render_template(
        'simulation.html', 
        scenarios=Config.CLIMATE_SCENARIOS,
        max_steps=Config.MAX_SIMULATION_STEPS
    )


@app.route('/data_upload')
def data_upload():
    """Data upload and analysis page"""
    return render_template('data_upload.html')


@app.route('/api/start_simulation', methods=['POST'])
def start_simulation():
    """Start a new climate simulation"""
    global current_simulation, simulation_thread, simulation_running
    
    try:
        data = request.json
        simulation_type = data.get('simulation_type', 'cellular_automata')
        scenario_name = data.get('scenario', 'moderate')
        grid_size = min(int(data.get('grid_size', 50)), 150)
        steps = min(int(data.get('steps', 25)), Config.MAX_SIMULATION_STEPS)
        
        scenario = Config.CLIMATE_SCENARIOS.get(scenario_name, Config.CLIMATE_SCENARIOS['moderate'])
        
        # Create simulation instance
        if simulation_type == 'cellular_automata':
            current_simulation = CellularAutomataClimate(grid_size, steps, scenario)
        elif simulation_type == 'agent_based':
            current_simulation = AgentBasedClimateModel(grid_size, steps, scenario)
        elif simulation_type == 'monte_carlo':
            current_simulation = MonteCarloClimateModel(grid_size, steps, scenario)
        else:
            return jsonify({'success': False, 'error': 'Invalid simulation type'})
        
        # Start background simulation thread
        simulation_running = True
        simulation_thread = threading.Thread(target=run_simulation_background)
        simulation_thread.start()
        
        return jsonify({
            'success': True,
            'simulation_id': f"{simulation_type}_{scenario_name}_{datetime.now().strftime('%H%M%S')}",
            'parameters': {
                'type': simulation_type,
                'scenario': scenario_name,
                'grid_size': grid_size,
                'steps': steps
            }
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})


def run_simulation_background():
    """Run simulation in background with real-time updates"""
    global current_simulation, simulation_running
    
    try:
        def simulation_callback(state):
            if simulation_running:
                viz_data = {
                    'step': state['step'],
                    'grid': state['grid'].tolist(),
                    'metrics': state['metrics'],
                    'temperature_map': viz_generator.create_temperature_heatmap(
                        state['grid'], 
                        f"Temperature at Step {state['step']}"
                    )
                }
                socketio.emit('simulation_update', viz_data)
                time.sleep(0.1)
        
        history = current_simulation.run_simulation(callback=simulation_callback)
        
        if simulation_running:
            final_state = current_simulation.get_final_state()
            metrics_history = current_simulation.get_metrics_history()
            
            final_viz = {
                'metrics_chart': viz_generator.create_metrics_time_series(metrics_history),
                'final_temperature_map': viz_generator.create_temperature_heatmap(final_state['grid'], "Final Temperature Distribution"),
                '3d_surface': viz_generator.create_3d_temperature_surface(final_state['grid'])
            }
            
            if hasattr(current_simulation, 'get_agent_positions'):
                agent_positions = current_simulation.get_agent_positions()
                final_viz['agent_positions'] = viz_generator.create_agent_positions_plot(agent_positions, current_simulation.grid_size)
            
            if hasattr(current_simulation, 'get_ensemble_statistics'):
                ensemble_stats = current_simulation.get_ensemble_statistics()
                if ensemble_stats:
                    final_viz['uncertainty_bands'] = viz_generator.create_uncertainty_bands(ensemble_stats)
            
            socketio.emit('simulation_complete', {
                'success': True,
                'final_metrics': final_state['metrics'],
                'history': [{'step': h['step'], 'metrics': h['metrics']} for h in history],
                'visualizations': final_viz
            })
        
    except Exception as e:
        if simulation_running:
            socketio.emit('simulation_error', {'error': str(e)})
    
    finally:
        simulation_running = False


@app.route('/api/stop_simulation', methods=['POST'])
def stop_simulation():
    """Stop the current simulation"""
    global simulation_running
    simulation_running = False
    return jsonify({'success': True, 'message': 'Simulation stopped'})


@app.route('/api/upload_data', methods=['POST'])
def upload_data():
    """Handle climate data file upload"""
    try:
        if 'file' not in request.files:
            return jsonify({'success': False, 'error': 'No file uploaded'})
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'success': False, 'error': 'No file selected'})
        
        if file and Config.allowed_file(file.filename):
            filename = secure_filename(file.filename)
            file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(file_path)
            
            processed_data = data_processor.process_uploaded_file(file_path)
            
            if processed_data['success']:
                viz_data = {}
                
                if processed_data['metadata'].get('climate_columns'):
                    data_records = processed_data['data']
                    if isinstance(data_records, list) and len(data_records) > 0:
                        time_series_data = {}
                        climate_cols = processed_data['metadata']['climate_columns']
                        
                        for category, columns in climate_cols.items():
                            if columns and category in ['temperature', 'co2']:
                                values = []
                                for record in data_records:
                                    if columns[0] in record and record[columns[0]] is not None:
                                        try:
                                            values.append(float(record[columns[0]]))
                                        except (ValueError, TypeError):
                                            pass
                                
                                if values:
                                    time_series_data[category] = values
                        
                        if time_series_data:
                            viz_data['time_series'] = viz_generator.create_metrics_time_series(time_series_data, "Uploaded Climate Data")
                
                return jsonify({
                    'success': True,
                    'filename': filename,
                    'metadata': processed_data['metadata'],
                    'sample_data': processed_data['data'][:5] if isinstance(processed_data['data'], list) else None,
                    'visualizations': viz_data
                })
            else:
                return jsonify(processed_data)
        
        return jsonify({'success': False, 'error': 'Invalid file type'})
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})


@app.route('/api/scenarios')
def get_scenarios():
    """Get available climate scenarios"""
    return jsonify(Config.CLIMATE_SCENARIOS)


@app.route('/api/compare_scenarios', methods=['POST'])
def compare_scenarios():
    """Compare multiple climate scenarios"""
    try:
        data = request.json
        scenarios_to_compare = data.get('scenarios', ['conservative', 'moderate'])
        simulation_type = data.get('simulation_type', 'cellular_automata')
        grid_size = min(int(data.get('grid_size', 30)), 50)
        steps = min(int(data.get('steps', 20)), 30)
        
        scenarios_results = {}
        
        for scenario_name in scenarios_to_compare:
            if scenario_name in Config.CLIMATE_SCENARIOS:
                scenario = Config.CLIMATE_SCENARIOS[scenario_name]
                
                if simulation_type == 'cellular_automata':
                    sim = CellularAutomataClimate(grid_size, steps, scenario)
                elif simulation_type == 'agent_based':
                    sim = AgentBasedClimateModel(grid_size, steps, scenario)
                elif simulation_type == 'monte_carlo':
                    sim = MonteCarloClimateModel(grid_size, steps, scenario)
                else:
                    continue
                
                history = sim.run_simulation()
                metrics = sim.get_metrics_history()
                scenarios_results[scenario_name] = metrics
        
        comparison_viz = viz_generator.create_scenario_comparison(scenarios_results, 'temperature')
        
        return jsonify({
            'success': True,
            'scenarios_data': scenarios_results,
            'comparison_chart': comparison_viz
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})


@app.route('/api/export_results', methods=['POST'])
def export_results():
    """Export simulation results"""
    global current_simulation
    
    try:
        if current_simulation is None:
            return jsonify({'success': False, 'error': 'No simulation data available'})
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"climate_simulation_results_{timestamp}.json"
        export_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        
        current_simulation.export_results(export_path)
        
        return jsonify({
            'success': True,
            'filename': filename,
            'download_url': f"/download/{filename}"
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})


@app.route('/download/<filename>')
def download_file(filename):
    """Download exported files"""
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename, as_attachment=True)


# --------------------- WebSocket ---------------------

@socketio.on('connect')
def handle_connect():
    emit('connected', {'message': 'Connected to simulation server'})


@socketio.on('disconnect')
def handle_disconnect():
    print('Client disconnected')


@socketio.on('request_simulation_status')
def handle_status_request():
    status = {
        'running': simulation_running,
        'current_step': current_simulation.current_step if current_simulation else 0,
        'total_steps': current_simulation.steps if current_simulation else 0
    }
    emit('simulation_status', status)


# --------------------- Error Handling ---------------------

@app.route('/favicon.ico')
def favicon():
    """Return empty favicon to prevent 404"""
    return '', 204


@app.errorhandler(404)
def not_found_error(error):
    return render_template('index.html', scenarios=Config.CLIMATE_SCENARIOS), 404


@app.errorhandler(500)
def internal_error(error):
    return render_template('index.html', scenarios=Config.CLIMATE_SCENARIOS), 500


# --------------------- App Startup ---------------------

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

if __name__ == '__main__':
    print("Starting Climate Simulation Server...")
    print(f"Open your browser to: http://localhost:5000")
    socketio.run(app, debug=True, host='0.0.0.0', port=5000)
