"""
Configuration settings for AI Agricultural Drone System
"""

import os

# Base directory
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Flask configuration
class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'agricultural-drone-secret-key')
    DEBUG = True
    HOST = '0.0.0.0'
    PORT = 5000


# Drone configuration
class DroneConfig:
    # Default home position (Hyderabad, India)
    DEFAULT_HOME_LAT = 17.3850
    DEFAULT_HOME_LON = 78.4867
    DEFAULT_HOME_ALT = 0.0

    # Flight parameters
    MAX_SPEED = 15.0  # m/s
    MAX_ALTITUDE = 120.0  # meters
    DEFAULT_SURVEY_ALTITUDE = 30.0  # meters
    DEFAULT_OVERLAP = 0.7  # 70% image overlap

    # Battery parameters
    BATTERY_CAPACITY = 100.0  # percentage
    BATTERY_DRAIN_RATE = 0.05  # % per second while flying
    LOW_BATTERY_THRESHOLD = 20.0  # % - triggers RTH


# NDVI configuration
class NDVIConfig:
    # Health classification thresholds
    EXCELLENT_THRESHOLD = 0.6
    GOOD_THRESHOLD = 0.4
    MODERATE_THRESHOLD = 0.3
    POOR_THRESHOLD = 0.2

    # Analysis parameters
    GRID_SIZE = 5  # Grid divisions for stress analysis
    STRESS_THRESHOLD = 0.3  # NDVI below this is considered stressed


# AI configuration
class AIConfig:
    # Model parameters
    MODEL_INPUT_SIZE = (224, 224)
    CONFIDENCE_THRESHOLD = 0.5

    # Disease classes
    DISEASE_CLASSES = [
        'healthy',
        'bacterial_blight',
        'leaf_rust',
        'powdery_mildew',
        'leaf_spot',
        'nitrogen_deficiency',
        'phosphorus_deficiency',
        'water_stress',
        'pest_damage'
    ]


# File paths
class Paths:
    DATA_DIR = os.path.join(BASE_DIR, 'data')
    MODELS_DIR = os.path.join(BASE_DIR, 'models')
    SAMPLE_IMAGES_DIR = os.path.join(BASE_DIR, 'sample_images')
    STATIC_DIR = os.path.join(BASE_DIR, 'static')
    TEMPLATES_DIR = os.path.join(BASE_DIR, 'templates')


# Create directories if they don't exist
for path in [Paths.DATA_DIR, Paths.MODELS_DIR, Paths.SAMPLE_IMAGES_DIR]:
    os.makedirs(path, exist_ok=True)
