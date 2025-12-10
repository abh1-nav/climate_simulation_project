"""
Base simulation class for all climate simulation models
"""

import numpy as np
import matplotlib.pyplot as plt
from abc import ABC, abstractmethod
from typing import Dict, List, Tuple, Any
import json

class BaseSimulation(ABC):
    """
    Abstract base class for all climate simulations
    Provides common functionality and interface for all simulation types
    """
    
    def __init__(self, grid_size: int = 100, steps: int = 50, scenario: Dict = None):
        """
        Initialize the base simulation
        
        Args:
            grid_size (int): Size of the simulation grid
            steps (int): Number of simulation steps
            scenario (Dict): Climate scenario parameters
        """
        self.grid_size = grid_size
        self.steps = steps
        self.scenario = scenario or {}
        self.current_step = 0
        self.history = []
        self.grid = None
        self.metrics = {
            'temperature': [],
            'co2_levels': [],
            'forest_coverage': [],
            'biodiversity_index': [],
            'sea_level': []
        }
        
    @abstractmethod
    def initialize_grid(self) -> np.ndarray:
        """Initialize the simulation grid"""
        pass
    
    @abstractmethod
    def update_step(self) -> np.ndarray:
        """Perform one simulation step"""
        pass
    
    @abstractmethod
    def calculate_metrics(self) -> Dict[str, float]:
        """Calculate current simulation metrics"""
        pass
    
    def run_simulation(self, callback=None) -> List[Dict]:
        """
        Run the complete simulation
        
        Args:
            callback: Optional callback function for real-time updates
            
        Returns:
            List of simulation states
        """
        self.grid = self.initialize_grid()
        self.history = []
        self.current_step = 0
        
        # Store initial state
        initial_metrics = self.calculate_metrics()
        self.update_metrics(initial_metrics)
        self.history.append({
            'step': 0,
            'grid': self.grid.copy(),
            'metrics': initial_metrics
        })
        
        # Run simulation steps
        for step in range(1, self.steps + 1):
            self.current_step = step
            self.grid = self.update_step()
            
            # Calculate and store metrics
            current_metrics = self.calculate_metrics()
            self.update_metrics(current_metrics)
            
            # Store simulation state
            state = {
                'step': step,
                'grid': self.grid.copy(),
                'metrics': current_metrics
            }
            self.history.append(state)
            
            # Call callback if provided (for real-time updates)
            if callback:
                callback(state)
        
        return self.history
    
    def update_metrics(self, current_metrics: Dict[str, float]):
        """Update the metrics history"""
        for key, value in current_metrics.items():
            if key in self.metrics:
                self.metrics[key].append(value)
    
    def get_final_state(self) -> Dict:
        """Get the final simulation state"""
        if self.history:
            return self.history[-1]
        return None
    
    def get_metrics_history(self) -> Dict[str, List[float]]:
        """Get the complete metrics history"""
        return self.metrics
    
    def export_results(self, filename: str = None) -> str:
        """
        Export simulation results to JSON
        
        Args:
            filename (str): Output filename
            
        Returns:
            JSON string of results
        """
        results = {
            'simulation_type': self.__class__.__name__,
            'parameters': {
                'grid_size': self.grid_size,
                'steps': self.steps,
                'scenario': self.scenario
            },
            'metrics_history': self.metrics,
            'final_metrics': self.history[-1]['metrics'] if self.history else {}
        }
        
        json_results = json.dumps(results, indent=2, default=str)
        
        if filename:
            with open(filename, 'w') as f:
                f.write(json_results)
        
        return json_results
    
    def reset_simulation(self):
        """Reset the simulation to initial state"""
        self.current_step = 0
        self.history = []
        self.grid = None
        for key in self.metrics:
            self.metrics[key] = []

class ClimateCell:
    """
    Represents a single cell in the climate simulation grid
    Contains various environmental properties
    """
    
    def __init__(self, x: int, y: int):
        self.x = x
        self.y = y
        self.temperature = 15.0  # Celsius
        self.co2_concentration = 400.0  # ppm
        self.forest_coverage = 0.3  # 30% forest coverage
        self.population = 0  # Population density
        self.biodiversity = 1.0  # Biodiversity index
        self.water_level = 0.0  # Water level
        
    def update_temperature(self, co2_effect: float, deforestation_effect: float):
        """Update temperature based on CO2 and deforestation"""
        self.temperature += co2_effect + deforestation_effect
        
    def update_forest_coverage(self, deforestation_rate: float):
        """Update forest coverage"""
        self.forest_coverage = max(0, self.forest_coverage - deforestation_rate)
        
    def update_biodiversity(self):
        """Update biodiversity based on temperature and forest coverage"""
        temp_factor = max(0, 1 - abs(self.temperature - 15) / 10)
        forest_factor = self.forest_coverage
        self.biodiversity = (temp_factor + forest_factor) / 2
        
    def to_dict(self) -> Dict:
        """Convert cell to dictionary"""
        return {
            'x': self.x,
            'y': self.y,
            'temperature': self.temperature,
            'co2_concentration': self.co2_concentration,
            'forest_coverage': self.forest_coverage,
            'population': self.population,
            'biodiversity': self.biodiversity,
            'water_level': self.water_level
        }
