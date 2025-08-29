"""
Sustainable Agriculture Multi-Agent AI System
==========================================

A comprehensive multi-agent framework for sustainable agriculture optimization.

Features:
- Multi-agent collaboration (Farmer Advisor, Market Researcher, Weather Station, Agricultural Expert)
- SQLite database for long-term memory
- Sustainability scoring and environmental impact assessment
- Carbon footprint calculation and water optimization
- Real-time weather integration and market analysis
- Web dashboard for farmer interaction

Author: AI Assistant
Version: 1.0.0
"""

import os
import sys
from pathlib import Path

# Project root directory
PROJECT_ROOT = Path(__file__).parent

# Add project root to Python path
sys.path.insert(0, str(PROJECT_ROOT))

# Configuration constants
CONFIG = {
    'database_path': PROJECT_ROOT / 'database' / 'sustainable_agriculture.db',
    'logs_path': PROJECT_ROOT / 'logs',
    'models_path': PROJECT_ROOT / 'models',
    'agents_config': {
        'farmer_advisor': {
            'model': 'gpt-3.5-turbo',
            'temperature': 0.7,
            'max_tokens': 1000
        },
        'market_researcher': {
            'model': 'gpt-3.5-turbo',
            'temperature': 0.5,
            'max_tokens': 800
        },
        'weather_station': {
            'model': 'gpt-3.5-turbo',
            'temperature': 0.3,
            'max_tokens': 500
        },
        'agricultural_expert': {
            'model': 'gpt-4',
            'temperature': 0.6,
            'max_tokens': 1500
        }
    },
    'api_keys': {
        'openai': os.getenv('OPENAI_API_KEY', ''),
        'weather_api': os.getenv('WEATHER_API_KEY', ''),
        'market_data_api': os.getenv('MARKET_DATA_API_KEY', '')
    },
    'sustainability_thresholds': {
        'carbon_footprint_max': 2.5,  # kg CO2 per kg crop
        'water_usage_max': 1500,  # liters per kg crop
        'soil_health_min': 70,  # percentage
        'biodiversity_score_min': 60  # percentage
    }
}
