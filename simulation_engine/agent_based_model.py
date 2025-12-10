"""
Agent-Based Model for climate change simulation
Models interactions between different agents (humans, animals, ecosystems)
"""

import numpy as np
from typing import Dict, List, Tuple, Any
import random
from .base_simulation import BaseSimulation

class Agent:
    """Base class for all agents in the simulation"""
    
    def __init__(self, x: float, y: float, agent_id: int):
        self.x = x
        self.y = y
        self.id = agent_id
        self.alive = True
        self.age = 0
        self.energy = 100.0
    
    def move(self, environment):
        """Move the agent based on environment conditions"""
        pass
    
    def interact(self, other_agents, environment):
        """Interact with other agents and environment"""
        pass
    
    def update(self, environment):
        """Update agent state"""
        self.age += 1

class HumanAgent(Agent):
    """Human agent that affects climate through various activities"""
    
    def __init__(self, x: float, y: float, agent_id: int):
        super().__init__(x, y, agent_id)
        self.population_growth_rate = 0.02
        self.co2_emission_rate = random.uniform(5, 15)  # tons per year
        self.deforestation_activity = random.uniform(0, 1)
        self.technology_level = random.uniform(0.5, 1.0)
        
    def move(self, environment):
        """Humans move towards better climate conditions"""
        grid_size = environment.shape[0]
        
        # Move towards cooler, more forested areas
        best_x, best_y = self.x, self.y
        best_score = float('-inf')
        
        for dx in [-1, 0, 1]:
            for dy in [-1, 0, 1]:
                new_x = max(0, min(grid_size-1, int(self.x + dx)))
                new_y = max(0, min(grid_size-1, int(self.y + dy)))
                
                # Score based on temperature (prefer moderate) and forest coverage
                temp = environment[new_x, new_y]
                comfort_score = -(abs(temp - 20))**2  # Prefer 20°C
                
                if comfort_score > best_score:
                    best_score = comfort_score
                    best_x, best_y = new_x, new_y
        
        # Add some randomness
        if random.random() < 0.1:
            self.x = max(0, min(grid_size-1, self.x + random.uniform(-2, 2)))
            self.y = max(0, min(grid_size-1, self.y + random.uniform(-2, 2)))
        else:
            self.x, self.y = best_x, best_y
    
    def interact(self, other_agents, environment):
        """Humans interact through economic and social activities"""
        # Technology transfer
        nearby_humans = [agent for agent in other_agents 
                        if isinstance(agent, HumanAgent) and 
                        abs(agent.x - self.x) < 5 and abs(agent.y - self.y) < 5]
        
        if nearby_humans:
            avg_tech = np.mean([h.technology_level for h in nearby_humans])
            self.technology_level = (self.technology_level + avg_tech) / 2
            
            # Higher technology reduces emissions
            self.co2_emission_rate *= (2 - self.technology_level)
    
    def update(self, environment):
        """Update human agent"""
        super().update(environment)
        
        # Adapt technology based on climate stress
        local_temp = environment[int(self.x), int(self.y)]
        if local_temp > 25 or local_temp < 10:
            self.technology_level = min(1.0, self.technology_level + 0.01)

class AnimalAgent(Agent):
    """Animal agent affected by climate change"""
    
    def __init__(self, x: float, y: float, agent_id: int, species: str = "generic"):
        super().__init__(x, y, agent_id)
        self.species = species
        self.temperature_tolerance = random.uniform(5, 35)
        self.forest_dependency = random.uniform(0.3, 1.0)
        self.reproduction_rate = random.uniform(0.1, 0.3)
        self.migration_tendency = random.uniform(0.2, 0.8)
        
    def move(self, environment):
        """Animals migrate based on climate suitability"""
        grid_size = environment.shape[0]
        current_temp = environment[int(self.x), int(self.y)]
        
        # Check if current location is suitable
        temp_stress = abs(current_temp - self.temperature_tolerance)
        
        if temp_stress > 5 and random.random() < self.migration_tendency:
            # Find better location
            for _ in range(10):  # Try 10 random locations
                new_x = random.uniform(0, grid_size-1)
                new_y = random.uniform(0, grid_size-1)
                new_temp = environment[int(new_x), int(new_y)]
                
                if abs(new_temp - self.temperature_tolerance) < temp_stress:
                    self.x, self.y = new_x, new_y
                    break
        else:
            # Small random movement
            self.x = max(0, min(grid_size-1, self.x + random.uniform(-1, 1)))
            self.y = max(0, min(grid_size-1, self.y + random.uniform(-1, 1)))
    
    def interact(self, other_agents, environment):
        """Animals interact for reproduction and competition"""
        # Find nearby animals of same species
        nearby_same_species = [agent for agent in other_agents 
                              if isinstance(agent, AnimalAgent) and 
                              agent.species == self.species and
                              abs(agent.x - self.x) < 3 and abs(agent.y - self.y) < 3]
        
        # Reproduction based on local conditions
        if len(nearby_same_species) > 1:
            local_temp = environment[int(self.x), int(self.y)]
            temp_suitability = max(0, 1 - abs(local_temp - self.temperature_tolerance) / 10)
            
            if random.random() < self.reproduction_rate * temp_suitability:
                # Signal reproduction (handled by simulation)
                return True
        
        return False
    
    def update(self, environment):
        """Update animal agent"""
        super().update(environment)
        
        # Energy decreases based on climate stress
        local_temp = environment[int(self.x), int(self.y)]
        temp_stress = abs(local_temp - self.temperature_tolerance)
        self.energy -= temp_stress * 0.5
        
        # Death if energy too low
        if self.energy < 0:
            self.alive = False

class EcosystemAgent(Agent):
    """Ecosystem agent representing local environmental systems"""
    
    def __init__(self, x: float, y: float, agent_id: int):
        super().__init__(x, y, agent_id)
        self.forest_coverage = random.uniform(0.2, 0.8)
        self.co2_absorption_rate = self.forest_coverage * 10
        self.biodiversity = random.uniform(0.5, 1.0)
        self.resilience = random.uniform(0.3, 0.9)
        
    def move(self, environment):
        """Ecosystems don't move but can expand/contract"""
        pass
    
    def interact(self, other_agents, environment):
        """Ecosystems interact with nearby agents"""
        # Affected by human deforestation
        nearby_humans = [agent for agent in other_agents 
                        if isinstance(agent, HumanAgent) and 
                        abs(agent.x - self.x) < 3 and abs(agent.y - self.y) < 3]
        
        total_deforestation = sum([h.deforestation_activity for h in nearby_humans])
        self.forest_coverage = max(0, self.forest_coverage - total_deforestation * 0.001)
        
        # Benefit from animal presence (pollination, seed dispersal)
        nearby_animals = [agent for agent in other_agents 
                         if isinstance(agent, AnimalAgent) and 
                         abs(agent.x - self.x) < 2 and abs(agent.y - self.y) < 2]
        
        if nearby_animals:
            self.biodiversity = min(1.0, self.biodiversity + len(nearby_animals) * 0.001)
    
    def update(self, environment):
        """Update ecosystem based on climate"""
        super().update(environment)
        
        local_temp = environment[int(self.x), int(self.y)]
        
        # Forest coverage affected by temperature
        optimal_temp = 20
        temp_stress = abs(local_temp - optimal_temp)
        
        if temp_stress > 5:
            stress_factor = (temp_stress - 5) / 20
            self.forest_coverage *= (1 - stress_factor * 0.01)
        
        # Update CO2 absorption
        self.co2_absorption_rate = self.forest_coverage * 10 * self.biodiversity

class AgentBasedClimateModel(BaseSimulation):
    """Agent-Based Model for climate simulation"""
    
    def __init__(self, grid_size: int = 100, steps: int = 50, scenario: Dict = None):
        super().__init__(grid_size, steps, scenario)
        self.agents = []
        self.temperature_grid = None
        self.next_agent_id = 0
        
        # Scenario parameters
        self.co2_increase_rate = scenario.get('co2_increase_rate', 0.02) if scenario else 0.02
        self.deforestation_rate = scenario.get('deforestation_rate', 0.01) if scenario else 0.01
        self.temperature_rise = scenario.get('temperature_rise', 0.015) if scenario else 0.015
        
        # Model parameters
        self.num_humans = min(200, grid_size)
        self.num_animals = min(500, grid_size * 2)
        self.num_ecosystems = min(100, grid_size)
    
    def initialize_grid(self) -> np.ndarray:
        """Initialize the agent-based model"""
        # Initialize temperature grid
        self.temperature_grid = np.random.normal(15, 3, (self.grid_size, self.grid_size))
        
        # Add latitude effect
        for i in range(self.grid_size):
            lat_effect = -abs(i - self.grid_size/2) / (self.grid_size/4) * 5
            self.temperature_grid[i, :] += lat_effect
        
        # Initialize agents
        self.agents = []
        self.next_agent_id = 0
        
        # Create human agents
        for _ in range(self.num_humans):
            x = random.uniform(0, self.grid_size-1)
            y = random.uniform(0, self.grid_size-1)
            self.agents.append(HumanAgent(x, y, self.next_agent_id))
            self.next_agent_id += 1
        
        # Create animal agents
        species_list = ["deer", "wolf", "bird", "fish", "insect"]
        for _ in range(self.num_animals):
            x = random.uniform(0, self.grid_size-1)
            y = random.uniform(0, self.grid_size-1)
            species = random.choice(species_list)
            self.agents.append(AnimalAgent(x, y, self.next_agent_id, species))
            self.next_agent_id += 1
        
        # Create ecosystem agents
        for _ in range(self.num_ecosystems):
            x = random.uniform(0, self.grid_size-1)
            y = random.uniform(0, self.grid_size-1)
            self.agents.append(EcosystemAgent(x, y, self.next_agent_id))
            self.next_agent_id += 1
        
        return self.temperature_grid
    
    def update_step(self) -> np.ndarray:
        """Perform one simulation step"""
        # Update all agents
        new_agents = []
        
        for agent in self.agents:
            if agent.alive:
                # Agent movement
                agent.move(self.temperature_grid)
                
                # Agent interactions
                reproduction = agent.interact(self.agents, self.temperature_grid)
                
                # Agent update
                agent.update(self.temperature_grid)
                
                # Handle reproduction for animals
                if isinstance(agent, AnimalAgent) and reproduction:
                    if random.random() < 0.1:  # 10% chance of successful reproduction
                        new_x = agent.x + random.uniform(-1, 1)
                        new_y = agent.y + random.uniform(-1, 1)
                        new_x = max(0, min(self.grid_size-1, new_x))
                        new_y = max(0, min(self.grid_size-1, new_y))
                        new_agents.append(AnimalAgent(new_x, new_y, self.next_agent_id, agent.species))
                        self.next_agent_id += 1
        
        # Add new agents
        self.agents.extend(new_agents)
        
        # Remove dead agents
        self.agents = [agent for agent in self.agents if agent.alive]
        
        # Update temperature grid based on agent activities
        human_co2_emissions = np.zeros((self.grid_size, self.grid_size))
        ecosystem_co2_absorption = np.zeros((self.grid_size, self.grid_size))
        
        for agent in self.agents:
            grid_x, grid_y = int(agent.x), int(agent.y)
            
            if isinstance(agent, HumanAgent):
                # Add CO2 emissions
                for dx in range(-2, 3):
                    for dy in range(-2, 3):
                        nx, ny = grid_x + dx, grid_y + dy
                        if 0 <= nx < self.grid_size and 0 <= ny < self.grid_size:
                            distance = np.sqrt(dx*dx + dy*dy)
                            if distance <= 2:
                                human_co2_emissions[nx, ny] += agent.co2_emission_rate / (distance + 1)
            
            elif isinstance(agent, EcosystemAgent):
                # Add CO2 absorption
                for dx in range(-1, 2):
                    for dy in range(-1, 2):
                        nx, ny = grid_x + dx, grid_y + dy
                        if 0 <= nx < self.grid_size and 0 <= ny < self.grid_size:
                            ecosystem_co2_absorption[nx, ny] += agent.co2_absorption_rate
        
        # Update temperature based on CO2 balance
        net_co2_effect = (human_co2_emissions - ecosystem_co2_absorption) / 1000
        self.temperature_grid += net_co2_effect + self.temperature_rise
        
        return self.temperature_grid
    
    def calculate_metrics(self) -> Dict[str, float]:
        """Calculate current metrics from agent states"""
        if not self.agents:
            return {key: 0.0 for key in self.metrics.keys()}
        
        # Count agents by type
        humans = [a for a in self.agents if isinstance(a, HumanAgent)]
        animals = [a for a in self.agents if isinstance(a, AnimalAgent)]
        ecosystems = [a for a in self.agents if isinstance(a, EcosystemAgent)]
        
        # Calculate metrics
        avg_temperature = np.mean(self.temperature_grid)
        
        # CO2 levels based on human emissions and ecosystem absorption
        total_emissions = sum([h.co2_emission_rate for h in humans])
        total_absorption = sum([e.co2_absorption_rate for e in ecosystems])
        co2_balance = 400 + (total_emissions - total_absorption) / 10
        
        # Forest coverage from ecosystems
        forest_coverage = np.mean([e.forest_coverage for e in ecosystems]) * 100 if ecosystems else 0
        
        # Biodiversity from ecosystems and animal diversity
        biodiversity = 0
        if ecosystems:
            ecosystem_biodiversity = np.mean([e.biodiversity for e in ecosystems])
            animal_diversity = len(set([a.species for a in animals])) / 5  # Normalize by max species
            biodiversity = (ecosystem_biodiversity + animal_diversity) / 2
        
        # Sea level rise
        temp_increase = avg_temperature - 15.0
        sea_level_rise = max(0, temp_increase * 0.3)
        
        return {
            'temperature': avg_temperature,
            'co2_levels': co2_balance,
            'forest_coverage': forest_coverage,
            'biodiversity_index': biodiversity,
            'sea_level': sea_level_rise
        }
    
    def get_agent_positions(self) -> Dict[str, List[Tuple[float, float]]]:
        """Get positions of all agents by type"""
        positions = {
            'humans': [],
            'animals': [],
            'ecosystems': []
        }
        
        for agent in self.agents:
            if isinstance(agent, HumanAgent):
                positions['humans'].append((agent.x, agent.y))
            elif isinstance(agent, AnimalAgent):
                positions['animals'].append((agent.x, agent.y))
            elif isinstance(agent, EcosystemAgent):
                positions['ecosystems'].append((agent.x, agent.y))
        
        return positions
    
    def get_agent_counts(self) -> Dict[str, int]:
        """Get count of agents by type"""
        humans = len([a for a in self.agents if isinstance(a, HumanAgent)])
        animals = len([a for a in self.agents if isinstance(a, AnimalAgent)])
        ecosystems = len([a for a in self.agents if isinstance(a, EcosystemAgent)])
        
        return {
            'humans': humans,
            'animals': animals,
            'ecosystems': ecosystems,
            'total': len(self.agents)
        }
