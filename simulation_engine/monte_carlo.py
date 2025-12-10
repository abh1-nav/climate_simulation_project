"""
Monte Carlo simulation for climate change modeling
Uses probabilistic methods to model uncertainty in climate predictions
"""

import numpy as np
from typing import Any, Dict, List, Tuple
import random
from scipy import stats
from .base_simulation import BaseSimulation

class MonteCarloClimateModel(BaseSimulation):
    """
    Monte Carlo simulation for climate change impact assessment
    Models uncertainty and probabilistic outcomes in climate scenarios
    """
    
    def __init__(self, grid_size: int = 100, steps: int = 50, scenario: Dict = None):
        super().__init__(grid_size, steps, scenario)
        self.num_simulations = 1000  # Number of Monte Carlo runs per step
        
        # Base parameters with uncertainty
        self.base_temp = 15.0
        self.base_co2 = 400.0
        self.base_forest_coverage = 0.4
        
        # Scenario parameters with uncertainty ranges
        scenario = scenario or {}
        self.co2_increase_rate = scenario.get('co2_increase_rate', 0.02)
        self.deforestation_rate = scenario.get('deforestation_rate', 0.01)
        self.temperature_rise = scenario.get('temperature_rise', 0.015)
        
        # Uncertainty parameters (standard deviations)
        self.temp_uncertainty = 0.5
        self.co2_uncertainty = 10.0
        self.forest_uncertainty = 0.05
        
        # Climate sensitivity parameters
        self.climate_sensitivity = 3.0  # Temperature increase per CO2 doubling
        self.climate_sensitivity_uncertainty = 1.0
        
        # Feedback mechanisms
        self.feedback_strength = 0.1
        self.feedback_uncertainty = 0.05
        
        # Extreme events probability
        self.extreme_event_probability = 0.05
        self.extreme_event_impact = 2.0
        
        # Store ensemble results
        self.ensemble_results = []
        
    def initialize_grid(self) -> np.ndarray:
        """Initialize the Monte Carlo simulation grid"""
        # Create base temperature field with spatial correlation
        temperature_grid = np.zeros((self.grid_size, self.grid_size))
        
        # Generate correlated random field for temperature
        for i in range(self.grid_size):
            for j in range(self.grid_size):
                # Base temperature with latitude effect
                lat_effect = -abs(i - self.grid_size/2) / (self.grid_size/4) * 5
                
                # Add spatial correlation using nearby points
                spatial_correlation = 0
                count = 0
                for di in [-1, 0, 1]:
                    for dj in [-1, 0, 1]:
                        ni, nj = i + di, j + dj
                        if 0 <= ni < self.grid_size and 0 <= nj < self.grid_size and temperature_grid[ni, nj] != 0:
                            spatial_correlation += temperature_grid[ni, nj]
                            count += 1
                
                if count > 0:
                    spatial_correlation /= count
                    correlation_weight = 0.3
                else:
                    spatial_correlation = 0
                    correlation_weight = 0
                
                # Random component
                random_component = np.random.normal(0, self.temp_uncertainty)
                
                temperature_grid[i, j] = (self.base_temp + lat_effect + 
                                        correlation_weight * spatial_correlation + 
                                        (1 - correlation_weight) * random_component)
        
        return temperature_grid
    
    def update_step(self) -> np.ndarray:
        """Perform one Monte Carlo simulation step"""
        # Run multiple Monte Carlo simulations for this time step
        ensemble_temperatures = []
        ensemble_co2 = []
        ensemble_forest = []
        
        for sim in range(self.num_simulations):
            # Sample uncertain parameters
            current_sensitivity = np.random.normal(self.climate_sensitivity, 
                                                 self.climate_sensitivity_uncertainty)
            current_feedback = np.random.normal(self.feedback_strength, 
                                              self.feedback_uncertainty)
            
            # Sample scenario parameters with uncertainty
            co2_rate = np.random.normal(self.co2_increase_rate, self.co2_increase_rate * 0.2)
            deforest_rate = np.random.normal(self.deforestation_rate, self.deforestation_rate * 0.3)
            temp_rise = np.random.normal(self.temperature_rise, self.temperature_rise * 0.25)
            
            # Calculate CO2 concentration change
            co2_change = co2_rate * self.base_co2
            
            # Calculate forest coverage change
            forest_change = -deforest_rate
            
            # Calculate temperature change with feedbacks
            co2_effect = current_sensitivity * np.log(1 + co2_change/self.base_co2) / np.log(2)
            forest_feedback = -forest_change * 0.5  # Deforestation increases temperature
            
            # Add positive feedback loops
            feedback_effect = current_feedback * (co2_effect + forest_feedback)
            
            # Total temperature change
            total_temp_change = temp_rise + co2_effect + forest_feedback + feedback_effect
            
            # Check for extreme events
            if np.random.random() < self.extreme_event_probability:
                extreme_multiplier = np.random.lognormal(0, 0.5) * self.extreme_event_impact
                total_temp_change *= extreme_multiplier
            
            ensemble_temperatures.append(total_temp_change)
            ensemble_co2.append(co2_change)
            ensemble_forest.append(forest_change)
        
        # Calculate statistics from ensemble
        temp_mean = np.mean(ensemble_temperatures)
        temp_std = np.std(ensemble_temperatures)
        
        # Update grid with spatial variability
        new_grid = self.grid.copy()
        
        for i in range(self.grid_size):
            for j in range(self.grid_size):
                # Sample from local temperature distribution
                local_temp_change = np.random.normal(temp_mean, temp_std)
                
                # Add spatial correlation
                neighbor_changes = []
                for di in [-1, 0, 1]:
                    for dj in [-1, 0, 1]:
                        ni, nj = i + di, j + dj
                        if 0 <= ni < self.grid_size and 0 <= nj < self.grid_size:
                            if di != 0 or dj != 0:  # Exclude self
                                neighbor_changes.append(new_grid[ni, nj] - self.grid[ni, nj])
                
                if neighbor_changes:
                    spatial_influence = np.mean(neighbor_changes) * 0.2
                    local_temp_change = 0.8 * local_temp_change + 0.2 * spatial_influence
                
                new_grid[i, j] += local_temp_change
        
        # Store ensemble results for this step
        self.ensemble_results.append({
            'step': self.current_step,
            'temperature_ensemble': ensemble_temperatures,
            'co2_ensemble': ensemble_co2,
            'forest_ensemble': ensemble_forest,
            'temperature_stats': {
                'mean': temp_mean,
                'std': temp_std,
                'p10': np.percentile(ensemble_temperatures, 10),
                'p50': np.percentile(ensemble_temperatures, 50),
                'p90': np.percentile(ensemble_temperatures, 90)
            }
        })
        
        return new_grid
    
    def calculate_metrics(self) -> Dict[str, float]:
        """Calculate metrics with uncertainty quantification"""
        if self.grid is None:
            return {key: 0.0 for key in self.metrics.keys()}
        
        # Base metrics
        avg_temperature = np.mean(self.grid)
        
        # Estimate other metrics based on temperature and step
        steps_completed = self.current_step
        
        # CO2 levels with accumulation
        co2_accumulation = self.base_co2 * (1 + self.co2_increase_rate) ** steps_completed
        co2_uncertainty = co2_accumulation * 0.1 * np.sqrt(steps_completed)
        
        # Forest coverage with degradation
        forest_coverage = self.base_forest_coverage * (1 - self.deforestation_rate) ** steps_completed
        forest_coverage = max(0, forest_coverage) * 100
        
        # Biodiversity decline with temperature and forest loss
        temp_impact = max(0, 1 - (avg_temperature - 15) / 20)
        forest_impact = forest_coverage / 40  # Original 40% coverage
        biodiversity = (temp_impact * forest_impact) ** 0.5
        
        # Sea level rise
        temp_increase = avg_temperature - 15.0
        sea_level_rise = max(0, temp_increase * 0.3)
        
        return {
            'temperature': avg_temperature,
            'co2_levels': co2_accumulation,
            'forest_coverage': forest_coverage,
            'biodiversity_index': biodiversity,
            'sea_level': sea_level_rise
        }
    
    def get_uncertainty_bounds(self, metric: str, confidence: float = 0.9) -> Tuple[List[float], List[float]]:
        """
        Get uncertainty bounds for a metric over time
        
        Args:
            metric: Metric name ('temperature', 'co2_levels', etc.)
            confidence: Confidence level (0.9 for 90% confidence interval)
            
        Returns:
            Tuple of (lower_bounds, upper_bounds) lists
        """
        alpha = 1 - confidence
        lower_percentile = (alpha / 2) * 100
        upper_percentile = (1 - alpha / 2) * 100
        
        lower_bounds = []
        upper_bounds = []
        
        if metric == 'temperature':
            for result in self.ensemble_results:
                ensemble = result['temperature_ensemble']
                lower_bounds.append(np.percentile(ensemble, lower_percentile))
                upper_bounds.append(np.percentile(ensemble, upper_percentile))
        
        return lower_bounds, upper_bounds
    
    def run_probabilistic_analysis(self) -> Dict[str, Any]:
        """
        Run comprehensive probabilistic analysis
        
        Returns:
            Dictionary with probabilistic results
        """
        if not self.ensemble_results:
            return {}
        
        analysis = {
            'probability_extreme_warming': 0,
            'probability_tipping_point': 0,
            'expected_temperature_range': {},
            'risk_assessment': {}
        }
        
        # Analyze final temperature distribution
        final_temps = self.ensemble_results[-1]['temperature_ensemble']
        final_temp_grid = self.grid
        
        # Probability of extreme warming (>3°C above baseline)
        extreme_warming_threshold = 3.0
        extreme_count = sum(1 for temp in final_temps if temp > extreme_warming_threshold)
        analysis['probability_extreme_warming'] = extreme_count / len(final_temps)
        
        # Probability of hitting climate tipping points
        tipping_threshold = 2.0  # 2°C warming threshold
        tipping_count = sum(1 for temp in final_temps if temp > tipping_threshold)
        analysis['probability_tipping_point'] = tipping_count / len(final_temps)
        
        # Temperature range analysis
        analysis['expected_temperature_range'] = {
            'mean': np.mean(final_temps),
            'std': np.std(final_temps),
            'p5': np.percentile(final_temps, 5),
            'p25': np.percentile(final_temps, 25),
            'p50': np.percentile(final_temps, 50),
            'p75': np.percentile(final_temps, 75),
            'p95': np.percentile(final_temps, 95)
        }
        
        # Risk assessment
        analysis['risk_assessment'] = {
            'low_risk': sum(1 for temp in final_temps if temp < 1.5) / len(final_temps),
            'medium_risk': sum(1 for temp in final_temps if 1.5 <= temp < 2.5) / len(final_temps),
            'high_risk': sum(1 for temp in final_temps if 2.5 <= temp < 4.0) / len(final_temps),
            'extreme_risk': sum(1 for temp in final_temps if temp >= 4.0) / len(final_temps)
        }
        
        return analysis
    
    def generate_confidence_intervals(self) -> Dict[str, Dict]:
        """Generate confidence intervals for all metrics"""
        intervals = {}
        
        for confidence in [0.5, 0.8, 0.9, 0.95]:
            intervals[f'{int(confidence*100)}%'] = {}
            
            # Temperature intervals
            temp_lower, temp_upper = self.get_uncertainty_bounds('temperature', confidence)
            intervals[f'{int(confidence*100)}%']['temperature'] = {
                'lower': temp_lower,
                'upper': temp_upper
            }
        
        return intervals
    
    def get_ensemble_statistics(self) -> List[Dict]:
        """Get statistical summary of ensemble results"""
        stats_list = []
        
        for result in self.ensemble_results:
            step_stats = {
                'step': result['step'],
                'temperature': result['temperature_stats'],
                'ensemble_size': len(result['temperature_ensemble'])
            }
            stats_list.append(step_stats)
        
        return stats_list