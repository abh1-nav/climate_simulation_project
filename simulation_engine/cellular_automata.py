"""
Cellular Automata simulation for climate change modeling
Models climate impact through local cell interactions and rules
"""

import numpy as np
from typing import Dict, List, Tuple
from .base_simulation import BaseSimulation, ClimateCell

class CellularAutomataClimate(BaseSimulation):
    """
    Cellular Automata implementation for climate change simulation
    Each cell represents a geographic region with climate properties
    """
    
    def __init__(self, grid_size: int = 100, steps: int = 50, scenario: Dict = None):
        super().__init__(grid_size, steps, scenario)
        self.cells = None
        self.neighborhood_radius = 1
        
        # Extract scenario parameters
        self.co2_increase_rate = scenario.get('co2_increase_rate', 0.02) if scenario else 0.02
        self.deforestation_rate = scenario.get('deforestation_rate', 0.01) if scenario else 0.01
        self.temperature_rise = scenario.get('temperature_rise', 0.015) if scenario else 0.015
    
    def initialize_grid(self) -> np.ndarray:
        """
        Initialize the cellular automata grid with climate cells
        
        Returns:
            np.ndarray: Grid representing temperature distribution
        """
        self.cells = np.empty((self.grid_size, self.grid_size), dtype=object)
        temperature_grid = np.zeros((self.grid_size, self.grid_size))
        
        for i in range(self.grid_size):
            for j in range(self.grid_size):
                cell = ClimateCell(i, j)
                
                # Initialize with some randomness and patterns
                base_temp = 15.0 + np.random.normal(0, 2)
                
                # Add latitude effect (cooler at top and bottom)
                lat_effect = -abs(i - self.grid_size/2) / (self.grid_size/4) * 5
                
                # Add altitude effect (some random mountainous regions)
                if np.random.random() < 0.1:  # 10% chance of high altitude
                    alt_effect = -np.random.uniform(5, 15)
                else:
                    alt_effect = 0
                
                cell.temperature = base_temp + lat_effect + alt_effect
                
                # Initialize forest coverage with clusters
                if self._is_forest_region(i, j):
                    cell.forest_coverage = np.random.uniform(0.6, 0.9)
                else:
                    cell.forest_coverage = np.random.uniform(0.0, 0.3)
                
                # Initialize CO2 concentration
                cell.co2_concentration = 400.0 + np.random.normal(0, 20)
                
                # Initialize biodiversity
                cell.update_biodiversity()
                
                self.cells[i, j] = cell
                temperature_grid[i, j] = cell.temperature
        
        return temperature_grid
    
    def _is_forest_region(self, i: int, j: int) -> bool:
        """Determine if a cell should be in a forest region"""
        # Create forest clusters in certain areas
        center_x, center_y = self.grid_size // 2, self.grid_size // 2
        
        # Multiple forest centers
        forest_centers = [
            (center_x - 20, center_y - 20),
            (center_x + 15, center_y - 25),
            (center_x - 10, center_y + 20),
            (center_x + 25, center_y + 15)
        ]
        
        for fx, fy in forest_centers:
            if 0 <= fx < self.grid_size and 0 <= fy < self.grid_size:
                distance = np.sqrt((i - fx)**2 + (j - fy)**2)
                if distance < 15:  # Forest radius
                    return True
        
        return False
    
    def update_step(self) -> np.ndarray:
        """
        Perform one step of cellular automata simulation
        
        Returns:
            np.ndarray: Updated temperature grid
        """
        new_cells = np.empty_like(self.cells)
        temperature_grid = np.zeros((self.grid_size, self.grid_size))
        
        for i in range(self.grid_size):
            for j in range(self.grid_size):
                current_cell = self.cells[i, j]
                new_cell = ClimateCell(i, j)
                
                # Copy current state
                new_cell.temperature = current_cell.temperature
                new_cell.co2_concentration = current_cell.co2_concentration
                new_cell.forest_coverage = current_cell.forest_coverage
                new_cell.biodiversity = current_cell.biodiversity
                
                # Apply cellular automata rules
                neighbors = self._get_neighbors(i, j)
                
                # Rule 1: Temperature diffusion and CO2 effect
                avg_neighbor_temp = np.mean([n.temperature for n in neighbors])
                diffusion_effect = (avg_neighbor_temp - new_cell.temperature) * 0.1
                co2_effect = self.co2_increase_rate * (new_cell.co2_concentration - 400) / 100
                
                new_cell.temperature += diffusion_effect + co2_effect + self.temperature_rise
                
                # Rule 2: Deforestation spreads to neighboring cells
                if new_cell.forest_coverage > 0:
                    deforestation_pressure = 0
                    for neighbor in neighbors:
                        if neighbor.forest_coverage < 0.2:  # Deforested neighbor
                            deforestation_pressure += 0.001
                    
                    new_cell.forest_coverage = max(0, 
                        new_cell.forest_coverage - self.deforestation_rate - deforestation_pressure)
                
                # Rule 3: CO2 concentration changes
                # Forests absorb CO2, deforested areas release it
                co2_change = -new_cell.forest_coverage * 2 + (1 - new_cell.forest_coverage) * 1
                new_cell.co2_concentration += co2_change
                
                # Rule 4: Temperature affects biodiversity and forest health
                if new_cell.temperature > 25:  # Heat stress
                    new_cell.forest_coverage *= 0.99
                elif new_cell.temperature < 5:  # Cold stress
                    new_cell.forest_coverage *= 0.995
                
                # Update biodiversity
                new_cell.update_biodiversity()
                
                new_cells[i, j] = new_cell
                temperature_grid[i, j] = new_cell.temperature
        
        self.cells = new_cells
        return temperature_grid
    
    def _get_neighbors(self, x: int, y: int) -> List[ClimateCell]:
        """Get neighboring cells within the neighborhood radius"""
        neighbors = []
        
        for dx in range(-self.neighborhood_radius, self.neighborhood_radius + 1):
            for dy in range(-self.neighborhood_radius, self.neighborhood_radius + 1):
                if dx == 0 and dy == 0:
                    continue
                
                nx, ny = x + dx, y + dy
                if 0 <= nx < self.grid_size and 0 <= ny < self.grid_size:
                    neighbors.append(self.cells[nx, ny])
        
        return neighbors
    
    def calculate_metrics(self) -> Dict[str, float]:
        """
        Calculate current simulation metrics
        
        Returns:
            Dict with current climate metrics
        """
        if self.cells is None:
            return {key: 0.0 for key in self.metrics.keys()}
        
        temperatures = []
        co2_levels = []
        forest_coverages = []
        biodiversity_indices = []
        
        for i in range(self.grid_size):
            for j in range(self.grid_size):
                cell = self.cells[i, j]
                temperatures.append(cell.temperature)
                co2_levels.append(cell.co2_concentration)
                forest_coverages.append(cell.forest_coverage)
                biodiversity_indices.append(cell.biodiversity)
        
        # Calculate sea level rise based on temperature increase
        avg_temp = np.mean(temperatures)
        initial_temp = 15.0  # Assumed initial global temperature
        temp_increase = avg_temp - initial_temp
        sea_level_rise = max(0, temp_increase * 0.3)  # 30cm per degree
        
        return {
            'temperature': avg_temp,
            'co2_levels': np.mean(co2_levels),
            'forest_coverage': np.mean(forest_coverages) * 100,  # Percentage
            'biodiversity_index': np.mean(biodiversity_indices),
            'sea_level': sea_level_rise
        }
    
    def get_forest_coverage_grid(self) -> np.ndarray:
        """Get current forest coverage as a grid"""
        if self.cells is None:
            return np.zeros((self.grid_size, self.grid_size))
        
        forest_grid = np.zeros((self.grid_size, self.grid_size))
        for i in range(self.grid_size):
            for j in range(self.grid_size):
                forest_grid[i, j] = self.cells[i, j].forest_coverage
        
        return forest_grid
    
    def get_co2_concentration_grid(self) -> np.ndarray:
        """Get current CO2 concentration as a grid"""
        if self.cells is None:
            return np.zeros((self.grid_size, self.grid_size))
        
        co2_grid = np.zeros((self.grid_size, self.grid_size))
        for i in range(self.grid_size):
            for j in range(self.grid_size):
                co2_grid[i, j] = self.cells[i, j].co2_concentration
        
        return co2_grid
    
    def get_biodiversity_grid(self) -> np.ndarray:
        """Get current biodiversity as a grid"""
        if self.cells is None:
            return np.zeros((self.grid_size, self.grid_size))
        
        biodiversity_grid = np.zeros((self.grid_size, self.grid_size))
        for i in range(self.grid_size):
            for j in range(self.grid_size):
                biodiversity_grid[i, j] = self.cells[i, j].biodiversity
        
        return biodiversity_grid
