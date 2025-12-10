"""
Minimal visualization generator for climate simulation results
"""

import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend to avoid GUI issues
import matplotlib.pyplot as plt
import numpy as np
import base64
import io

class ClimateVisualizationGenerator:
    """Generates basic visualizations for climate simulation data"""
    
    def __init__(self):
        self.figure_size = (10, 6)
        self.dpi = 100
    
    def create_temperature_heatmap(self, temperature_grid, title="Temperature Distribution"):
        """Create a simple temperature heatmap"""
        try:
            fig, ax = plt.subplots(figsize=self.figure_size, dpi=self.dpi)
            im = ax.imshow(temperature_grid, cmap='RdYlBu_r', aspect='equal')
            plt.colorbar(im, ax=ax, label='Temperature (°C)')
            ax.set_title(title)
            ax.set_xlabel('Longitude Grid')
            ax.set_ylabel('Latitude Grid')
            
            # Convert to base64
            buffer = io.BytesIO()
            plt.savefig(buffer, format='png', bbox_inches='tight', dpi=self.dpi)
            buffer.seek(0)
            image_base64 = base64.b64encode(buffer.getvalue()).decode('utf-8')
            plt.close()
            
            return image_base64
        except Exception as e:
            print(f"Error creating heatmap: {e}")
            return ""
    
    def create_metrics_time_series(self, metrics_history, title="Climate Metrics"):
        """Create a simple time series plot"""
        try:
            # Create a simple HTML chart
            html = f"""
            <div class="chart-container">
                <h5>{title}</h5>
                <p>Time series visualization would appear here</p>
                <p>Metrics available: {list(metrics_history.keys()) if metrics_history else 'None'}</p>
            </div>
            """
            return html
        except Exception as e:
            print(f"Error creating time series: {e}")
            return "<p>Error creating time series chart</p>"
    
    def create_scenario_comparison(self, scenarios_data, metric='temperature'):
        """Create a simple comparison chart"""
        try:
            html = f"""
            <div class="chart-container">
                <h5>Scenario Comparison - {metric}</h5>
                <p>Comparison visualization would appear here</p>
                <p>Scenarios: {list(scenarios_data.keys()) if scenarios_data else 'None'}</p>
            </div>
            """
            return html
        except Exception as e:
            print(f"Error creating comparison: {e}")
            return "<p>Error creating comparison chart</p>"
    
    def create_3d_temperature_surface(self, temperature_grid, title="3D Temperature"):
        """Create a placeholder for 3D surface"""
        try:
            html = f"""
            <div class="chart-container">
                <h5>{title}</h5>
                <p>3D surface visualization would appear here</p>
                <p>Grid size: {temperature_grid.shape if hasattr(temperature_grid, 'shape') else 'Unknown'}</p>
            </div>
            """
            return html
        except Exception as e:
            print(f"Error creating 3D surface: {e}")
            return "<p>Error creating 3D surface</p>"
    
    def create_agent_positions_plot(self, agent_positions, grid_size=100):
        """Create a placeholder for agent positions"""
        html = f"""
        <div class="chart-container">
            <h5>Agent Positions</h5>
            <p>Agent positions visualization would appear here</p>
            <p>Grid size: {grid_size}</p>
        </div>
        """
        return html
    
    def create_uncertainty_bands(self, ensemble_data):
        """Create a placeholder for uncertainty bands"""
        html = """
        <div class="chart-container">
            <h5>Uncertainty Bands</h5>
            <p>Uncertainty visualization would appear here</p>
        </div>
        """
        return html
