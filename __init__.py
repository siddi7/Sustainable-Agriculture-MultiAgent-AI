"""
Sustainable Agriculture Multi-Agent AI System
=============================================

Root package initialization and main entry point.
"""

import sys
from pathlib import Path

# Add current directory to Python path
sys.path.insert(0, str(Path(__file__).parent))

from .main import system, SustainableAgricultureSystem
from .core import BaseAgent, Message, coordinator, AgentCoordinator
from .agents import (
    FarmerAdvisorAgent,
    MarketResearcherAgent,
    WeatherStationAgent,
    AgriculturalExpertAgent
)
from .database import DatabaseManager
from .utils import (
    SustainabilityScorer,
    CarbonFootprintCalculator,
    WaterOptimizationSystem,
    SoilHealthMonitor
)
from .config import CONFIG

__version__ = "1.0.0"
__author__ = "AI Assistant"
__description__ = "Industry-level multi-agent AI system for sustainable agriculture optimization"

__all__ = [
    'system',
    'SustainableAgricultureSystem',
    'BaseAgent',
    'Message',
    'coordinator',
    'AgentCoordinator',
    'FarmerAdvisorAgent',
    'MarketResearcherAgent',
    'WeatherStationAgent',
    'AgriculturalExpertAgent',
    'DatabaseManager',
    'SustainabilityScorer',
    'CarbonFootprintCalculator',
    'WaterOptimizationSystem',
    'SoilHealthMonitor',
    'CONFIG'
]
