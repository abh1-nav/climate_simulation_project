"""
Configuration settings for the Climate Simulation Project
"""

import os

class Config:
    """Base configuration class"""
    
    # Flask settings
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'climate-simulation-secret-key-2024'
    DEBUG = True
    
    # Upload settings
    UPLOAD_FOLDER = 'static/uploads'
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max file size
    ALLOWED_EXTENSIONS = {'csv', 'json', 'txt'}
    
    # Simulation settings
    DEFAULT_GRID_SIZE = 100
    DEFAULT_SIMULATION_STEPS = 50
    MAX_SIMULATION_STEPS = 200
    
    # Climate scenarios
    CLIMATE_SCENARIOS = {
        'conservative': {
            'co2_increase_rate': 0.02,  # 2% annual increase
            'deforestation_rate': 0.01,  # 1% annual deforestation
            'temperature_rise': 0.015,  # 1.5°C per century
            'description': 'Conservative climate change scenario'
        },
        'moderate': {
            'co2_increase_rate': 0.035,  # 3.5% annual increase
            'deforestation_rate': 0.025,  # 2.5% annual deforestation
            'temperature_rise': 0.025,  # 2.5°C per century
            'description': 'Moderate climate change scenario'
        },
        'aggressive': {
            'co2_increase_rate': 0.05,  # 5% annual increase
            'deforestation_rate': 0.04,  # 4% annual deforestation
            'temperature_rise': 0.04,  # 4°C per century
            'description': 'Aggressive climate change scenario'
        }
    }
    
    # Visualization settings
    PLOT_WIDTH = 800
    PLOT_HEIGHT = 600
    ANIMATION_INTERVAL = 100  # milliseconds
    
    @staticmethod
    def allowed_file(filename):
        """Check if file extension is allowed"""
        return '.' in filename and \
               filename.rsplit('.', 1)[1].lower() in Config.ALLOWED_EXTENSIONS

class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True

class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False

# Configuration mapping
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}
