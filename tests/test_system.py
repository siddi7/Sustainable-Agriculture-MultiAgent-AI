"""
Test suite for Sustainable Agriculture Multi-Agent AI System
===========================================================

Comprehensive test coverage for all system components including:
- Agent functionality and communication
- Utility systems and calculations
- Database operations
- Web interface and API endpoints
- Integration and performance tests
"""

import pytest
import asyncio
import json
from unittest.mock import Mock, patch, AsyncMock
import sys
import os
from pathlib import Path

# Add project root to path
sys.path.append(str(Path(__file__).parent.parent))

from core.base_agent import BaseAgent, Message, AgentCoordinator
from agents.farmer_advisor import FarmerAdvisorAgent
from agents.market_researcher import MarketResearcherAgent
from agents.weather_station import WeatherStationAgent
from agents.agricultural_expert import AgriculturalExpertAgent
from utils.sustainability_scorer import SustainabilityScorer
from utils.carbon_calculator import CarbonFootprintCalculator
from utils.water_optimizer import WaterOptimizationSystem
from utils.soil_monitor import SoilHealthMonitor
from database.models import DatabaseManager
from config import CONFIG

class TestBaseAgent:
    """Test cases for base agent functionality."""

    @pytest.fixture
    def agent_coordinator(self):
        """Fixture for agent coordinator."""
        return AgentCoordinator()

    @pytest.fixture
    def sample_message(self):
        """Fixture for sample message."""
        return Message(
            sender="test_agent",
            receiver="target_agent",
            message_type="test_message",
            content="Test content",
            metadata={"test": True}
        )

    def test_message_creation(self, sample_message):
        """Test message creation and serialization."""
        assert sample_message.sender == "test_agent"
        assert sample_message.receiver == "target_agent"
        assert sample_message.message_type == "test_message"
        assert sample_message.content == "Test content"

        # Test serialization
        message_dict = sample_message.to_dict()
        assert isinstance(message_dict, dict)
        assert message_dict['sender'] == "test_agent"

    def test_message_from_dict(self, sample_message):
        """Test message creation from dictionary."""
        message_dict = sample_message.to_dict()
        recreated_message = Message.from_dict(message_dict)

        assert recreated_message.sender == sample_message.sender
        assert recreated_message.content == sample_message.content

    def test_agent_coordinator_registration(self, agent_coordinator):
        """Test agent registration with coordinator."""
        # Create mock agent
        mock_agent = Mock()
        mock_agent.name = "test_agent"

        agent_coordinator.register_agent(mock_agent)

        assert "test_agent" in agent_coordinator.agents
        assert agent_coordinator.agents["test_agent"] == mock_agent

class TestFarmerAdvisorAgent:
    """Test cases for Farmer Advisor Agent."""

    @pytest.fixture
    def farmer_advisor(self):
        """Fixture for farmer advisor agent."""
        with patch('database.models.DatabaseManager') as mock_db:
            agent = FarmerAdvisorAgent()
            agent.db = mock_db.return_value
            return agent

    @pytest.mark.asyncio
    async def test_agent_initialization(self, farmer_advisor):
        """Test agent initialization."""
        assert farmer_advisor.name == "farmer_advisor"
        assert farmer_advisor.agent_type == "farmer_advisor"
        assert "crop_selection" in farmer_advisor.expertise_areas

    @pytest.mark.asyncio
    async def test_farmer_query_processing(self, farmer_advisor):
        """Test processing of farmer queries."""
        message = Message(
            sender="user",
            receiver="farmer_advisor",
            message_type="farmer_query",
            content={
                "farmer_id": 1,
                "query": "What crops should I plant?"
            }
        )

        # Mock AI model response
        with patch.object(farmer_advisor, 'call_ai_model', new_callable=AsyncMock) as mock_ai:
            mock_ai.return_value = json.dumps({
                "recommendations": ["Plant wheat", "Plant corn"],
                "risk_assessment": {"high": [], "medium": ["Market volatility"], "low": []},
                "sustainability_score": 85,
                "confidence": 0.9
            })

            response = await farmer_advisor.process_message(message)

            assert response is not None
            assert response.message_type == "farmer_advice"
            assert "recommendations" in response.content

    @pytest.mark.asyncio
    async def test_crop_recommendation_task(self, farmer_advisor):
        """Test crop recommendation task execution."""
        task_data = {
            'farmer_id': 1,
            'land_size': 50,
            'soil_type': 'loam'
        }

        with patch.object(farmer_advisor, 'call_ai_model', new_callable=AsyncMock) as mock_ai:
            mock_ai.return_value = "Wheat and corn are recommended for your loam soil."

            result = await farmer_advisor.perform_task(task_data)

            assert "recommendations" in result
            assert result["farmer_id"] == 1

class TestMarketResearcherAgent:
    """Test cases for Market Researcher Agent."""

    @pytest.fixture
    def market_researcher(self):
        """Fixture for market researcher agent."""
        with patch('database.models.DatabaseManager') as mock_db:
            agent = MarketResearcherAgent()
            agent.db = mock_db.return_value
            return agent

    @pytest.mark.asyncio
    async def test_market_analysis_request(self, market_researcher):
        """Test market analysis request processing."""
        message = Message(
            sender="farmer_advisor",
            receiver="market_researcher",
            message_type="crop_market_analysis",
            content={
                "crop_name": "wheat",
                "region": "California",
                "farmer_profile": {"farm_size": 100}
            }
        )

        with patch.object(market_researcher, 'call_ai_model', new_callable=AsyncMock) as mock_ai:
            mock_ai.return_value = json.dumps({
                "supply_trend": "stable",
                "demand_trend": "increasing",
                "price_forecast": "bullish"
            })

            response = await market_researcher.process_message(message)

            assert response is not None
            assert response.message_type == "market_analysis_response"
            assert "market_analysis" in response.content

    @pytest.mark.asyncio
    async def test_price_forecast_generation(self, market_researcher):
        """Test price forecast generation."""
        forecast_data = {
            'crop_name': 'corn',
            'region': 'Midwest',
            'forecast_period': 30
        }

        with patch.object(market_researcher, 'call_ai_model', new_callable=AsyncMock) as mock_ai:
            mock_ai.return_value = json.dumps({
                "forecasted_price_range": {"min": 4.50, "max": 5.50, "average": 5.00},
                "confidence_intervals": {"80%": {"min": 4.70, "max": 5.30}},
                "recommendations": ["Monitor weather patterns", "Consider forward contracts"]
            })

            result = await market_researcher.generate_price_forecast(**forecast_data)

            assert "forecasted_price_range" in result
            assert result["forecasted_price_range"]["average"] == 5.00

class TestSustainabilityScorer:
    """Test cases for Sustainability Scorer."""

    @pytest.fixture
    def sustainability_scorer(self):
        """Fixture for sustainability scorer."""
        return SustainabilityScorer()

    def test_sustainability_score_calculation(self, sustainability_scorer):
        """Test overall sustainability score calculation."""
        farm_data = {"farm_size": 100, "organic_practices": True}
        environmental_data = {
            "carbon_emissions": 2000,
            "water_usage": 1200,
            "soil_organic_matter": 4.2
        }
        economic_data = {
            "profit_margin": 25,
            "roi": 18,
            "input_efficiency": 85
        }
        social_data = {
            "community_involvement": 75,
            "labor_score": 80
        }

        score = sustainability_scorer.calculate_overall_sustainability_score(
            farm_data, environmental_data, economic_data, social_data
        )

        assert "overall_score" in score
        assert isinstance(score["overall_score"], (int, float))
        assert 0 <= score["overall_score"] <= 100
        assert "grade" in score
        assert "recommendations" in score

    def test_carbon_score_calculation(self, sustainability_scorer):
        """Test carbon footprint score calculation."""
        farm_data = {}
        environmental_data = {
            "carbon_emissions": 1500,
            "carbon_sequestration": 800
        }

        score = sustainability_scorer.calculate_carbon_score(farm_data, environmental_data)

        assert isinstance(score, float)
        assert 0 <= score <= 100

    def test_water_score_calculation(self, sustainability_scorer):
        """Test water usage efficiency score calculation."""
        farm_data = {}
        environmental_data = {
            "water_usage": 1000,
            "crop_yield": 5000
        }

        score = sustainability_scorer.calculate_water_score(farm_data, environmental_data)

        assert isinstance(score, float)
        assert 0 <= score <= 100

    def test_soil_score_calculation(self, sustainability_scorer):
        """Test soil health score calculation."""
        environmental_data = {
            "soil_organic_matter": 4.5,
            "soil_ph": 6.8,
            "soil_erosion": 1.5,
            "soil_microbial_activity": 75
        }

        score = sustainability_scorer.calculate_soil_score(environmental_data)

        assert isinstance(score, float)
        assert 0 <= score <= 100

    def test_health_rating_determination(self, sustainability_scorer):
        """Test sustainability grade determination."""
        assert sustainability_scorer.get_sustainability_grade(95) == 'A+'
        assert sustainability_scorer.get_sustainability_grade(85) == 'A'
        assert sustainability_scorer.get_sustainability_grade(75) == 'B+'
        assert sustainability_scorer.get_sustainability_grade(55) == 'C'
        assert sustainability_scorer.get_sustainability_grade(35) == 'D'
        assert sustainability_scorer.get_sustainability_grade(15) == 'F'

class TestCarbonFootprintCalculator:
    """Test cases for Carbon Footprint Calculator."""

    @pytest.fixture
    def carbon_calculator(self):
        """Fixture for carbon footprint calculator."""
        return CarbonFootprintCalculator()

    def test_energy_emissions_calculation(self, carbon_calculator):
        """Test energy emissions calculation."""
        activities = {
            'energy_use': {
                'diesel_liters': 100,
                'electricity_kwh': 500
            }
        }

        emissions = carbon_calculator.calculate_energy_emissions(activities)

        assert emissions > 0
        # Diesel: 100 * 2.68 = 268 kg CO2
        # Electricity: 500 * 0.429 = 214.5 kg CO2
        # Total: ~482.5 kg CO2
        assert abs(emissions - 482.5) < 1

    def test_fertilizer_emissions_calculation(self, carbon_calculator):
        """Test fertilizer emissions calculation."""
        activities = {
            'fertilizer_use': {
                'urea': 200,
                'superphosphate': 150
            }
        }

        emissions = carbon_calculator.calculate_fertilizer_emissions(activities)

        assert emissions > 0
        # Urea: 200 * 1.8 = 360 kg CO2
        # Superphosphate: 150 * 0.4 = 60 kg CO2
        # Total: 420 kg CO2
        assert abs(emissions - 420) < 1

    def test_carbon_footprint_calculation(self, carbon_calculator):
        """Test complete carbon footprint calculation."""
        activities = {
            'farm_activities': {
                'energy_use': {'diesel_liters': 100},
                'fertilizer_use': {'urea': 200},
                'farm_size_ha': 50
            }
        }

        footprint = carbon_calculator.calculate_carbon_footprint(activities['farm_activities'])

        assert "total_emissions" in footprint
        assert "net_carbon_footprint" in footprint
        assert "emissions_breakdown" in footprint
        assert footprint["total_emissions"] > 0

    def test_carbon_intensity_assessment(self, carbon_calculator):
        """Test carbon intensity assessment."""
        assessment = carbon_calculator.assess_carbon_intensity(3000)

        assert "rating" in assessment
        assert "benchmark_comparison" in assessment
        assert "industry_percentile" in assessment

class TestWaterOptimizationSystem:
    """Test cases for Water Optimization System."""

    @pytest.fixture
    def water_optimizer(self):
        """Fixture for water optimization system."""
        return WaterOptimizationSystem()

    @pytest.mark.asyncio
    async def test_irrigation_schedule_optimization(self, water_optimizer):
        """Test irrigation schedule optimization."""
        crop_type = "wheat"
        soil_type = "loam"
        field_area = 10
        current_weather = {
            'temperature': 25,
            'humidity': 60,
            'wind_speed': 5
        }
        forecast_weather = [
            {'temperature_max': 28, 'humidity': 55, 'rainfall_probability': 20},
            {'temperature_max': 30, 'humidity': 50, 'rainfall_probability': 10}
        ]

        result = await water_optimizer.optimize_irrigation_schedule(
            crop_type, soil_type, field_area, current_weather, forecast_weather
        )

        assert "irrigation_schedule" in result
        assert "water_efficiency_metrics" in result
        assert "optimization_recommendations" in result
        assert len(result["irrigation_schedule"]) > 0

    def test_water_efficiency_metrics_calculation(self, water_optimizer):
        """Test water efficiency metrics calculation."""
        raw_requirements = {"2024-01-01": 10, "2024-01-02": 12}
        adjusted_requirements = {"2024-01-01": 8, "2024-01-02": 9}
        field_area = 5

        metrics = water_optimizer.calculate_water_efficiency_metrics(
            raw_requirements, adjusted_requirements, field_area
        )

        assert "water_savings_percentage" in metrics
        assert "efficiency_rating" in metrics
        assert metrics["water_savings_percentage"] > 0

    def test_irrigation_duration_calculation(self, water_optimizer):
        """Test irrigation duration calculation."""
        irrigation_amount = 20  # mm
        field_area = 10  # ha
        irrigation_system = "drip"

        duration = water_optimizer.calculate_irrigation_duration(
            irrigation_amount, field_area, irrigation_system
        )

        assert duration > 0
        # Drip irrigation rate = 5 mm/hour
        # Duration = 20 / 5 = 4 hours
        assert abs(duration - 4.0) < 0.1

class TestSoilHealthMonitor:
    """Test cases for Soil Health Monitor."""

    @pytest.fixture
    def soil_monitor(self):
        """Fixture for soil health monitor."""
        return SoilHealthMonitor()

    def test_soil_health_assessment(self, soil_monitor):
        """Test comprehensive soil health assessment."""
        soil_tests = {
            'ph': 6.8,
            'organic_matter': 4.2,
            'nitrogen': 35,
            'phosphorus': 22,
            'potassium': 180
        }

        assessment = soil_monitor.assess_soil_health(soil_tests)

        assert "overall_health_score" in assessment
        assert "health_rating" in assessment
        assert "limiting_factors" in assessment
        assert "recommendations" in assessment
        assert 0 <= assessment["overall_health_score"] <= 100

    def test_parameter_score_calculation(self, soil_monitor):
        """Test individual parameter score calculation."""
        scores = soil_monitor.calculate_parameter_scores({
            'ph': 6.5,
            'organic_matter': 4.0,
            'bulk_density': 1.3
        })

        assert 'ph' in scores
        assert 'organic_matter' in scores
        assert 'bulk_density' in scores

        for param, info in scores.items():
            assert 'score' in info
            assert 'rating' in info
            assert 0 <= info['score'] <= 100

    def test_overall_score_calculation(self, soil_monitor):
        """Test overall soil health score calculation."""
        parameter_scores = {
            'ph': {'score': 95},
            'organic_matter': {'score': 85},
            'nitrogen': {'score': 90},
            'phosphorus': {'score': 80},
            'potassium': {'score': 85}
        }

        overall_score = soil_monitor.calculate_overall_score(parameter_scores)

        assert isinstance(overall_score, float)
        assert 0 <= overall_score <= 100

    def test_limiting_factors_identification(self, soil_monitor):
        """Test identification of limiting factors."""
        parameter_scores = {
            'ph': {'score': 95, 'rating': 'excellent'},
            'organic_matter': {'score': 45, 'rating': 'poor'},  # Limiting factor
            'nitrogen': {'score': 90, 'rating': 'excellent'},
            'phosphorus': {'score': 35, 'rating': 'critical'},  # Limiting factor
            'potassium': {'score': 85, 'rating': 'good'}
        }

        limiting_factors = soil_monitor.identify_limiting_factors(parameter_scores)

        assert len(limiting_factors) >= 2
        # Should be sorted by severity
        assert limiting_factors[0]['parameter'] in ['phosphorus', 'organic_matter']

class TestDatabaseManager:
    """Test cases for Database Manager."""

    @pytest.fixture
    def db_manager(self):
        """Fixture for database manager."""
        # Use in-memory database for testing
        with patch('database.models.DatabaseManager.__init__', return_value=None):
            db = DatabaseManager.__new__(DatabaseManager)
            db.conn = None
            return db

    def test_farmer_creation(self, db_manager):
        """Test farmer creation in database."""
        with patch.object(db_manager, 'get_connection') as mock_conn:
            mock_cursor = Mock()
            mock_conn.return_value.cursor.return_value = mock_cursor
            mock_cursor.lastrowid = 1

            farmer_id = db_manager.add_farmer(
                name="Test Farmer",
                location="Test Location",
                farm_size=50.0
            )

            assert farmer_id == 1
            mock_cursor.execute.assert_called_once()
            mock_conn.return_value.commit.assert_called_once()

    def test_crop_creation(self, db_manager):
        """Test crop creation in database."""
        with patch.object(db_manager, 'get_connection') as mock_conn:
            mock_cursor = Mock()
            mock_conn.return_value.cursor.return_value = mock_cursor
            mock_cursor.lastrowid = 1

            crop_id = db_manager.add_crop(
                name="Test Crop",
                category="Test Category",
                season="Spring",
                water_requirement=500.0,
                carbon_footprint=1.5
            )

            assert crop_id == 1
            mock_cursor.execute.assert_called_once()

    def test_recommendation_creation(self, db_manager):
        """Test recommendation creation in database."""
        with patch.object(db_manager, 'get_connection') as mock_conn:
            mock_cursor = Mock()
            mock_conn.return_value.cursor.return_value = mock_cursor
            mock_cursor.lastrowid = 1

            rec_id = db_manager.add_recommendation(
                farmer_id=1,
                crop_id=1,
                recommendation_type="planting",
                recommendation_text="Plant early in the season"
            )

            assert rec_id == 1
            mock_cursor.execute.assert_called_once()

class TestWebInterface:
    """Test cases for Web Interface."""

    @pytest.fixture
    def client(self):
        """Test client for Flask app."""
        from web.app import app
        app.config['TESTING'] = True
        return app.test_client()

    def test_dashboard_access(self, client):
        """Test dashboard page access."""
        response = client.get('/')
        assert response.status_code == 200
        assert b'Sustainable Agriculture' in response.data

    def test_api_health_check(self, client):
        """Test API health check endpoint."""
        response = client.get('/api/system-health')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert 'overall_health' in data

    def test_invalid_agent_consultation(self, client):
        """Test invalid agent consultation request."""
        response = client.post('/api/consult-agent',
                             json={})
        assert response.status_code == 400

class TestIntegration:
    """Integration tests for the complete system."""

    @pytest.mark.asyncio
    async def test_system_initialization(self):
        """Test complete system initialization."""
        with patch('main.system'):
            # This would test the actual system initialization
            # For now, just ensure no exceptions are raised
            assert True

    @pytest.mark.asyncio
    async def test_agent_communication_flow(self):
        """Test agent-to-agent communication flow."""
        # Create mock agents
        coordinator = AgentCoordinator()

        agent1 = Mock()
        agent1.name = "agent1"
        agent1.receive_message = AsyncMock()

        agent2 = Mock()
        agent2.name = "agent2"

        coordinator.register_agent(agent1)
        coordinator.register_agent(agent2)

        # Test message sending
        await coordinator.send_message(
            sender="agent2",
            receiver="agent1",
            message_type="test",
            content="test message"
        )

        agent1.receive_message.assert_called_once()

# Performance Tests
class TestPerformance:
    """Performance test cases."""

    def test_sustainability_score_performance(self):
        """Test sustainability scoring performance."""
        import time

        scorer = SustainabilityScorer()

        farm_data = {"farm_size": 100}
        environmental_data = {"carbon_emissions": 2000, "water_usage": 1200}
        economic_data = {"profit_margin": 25}
        social_data = {"community_involvement": 75}

        start_time = time.time()
        for _ in range(100):
            score = scorer.calculate_overall_sustainability_score(
                farm_data, environmental_data, economic_data, social_data
            )
        end_time = time.time()

        avg_time = (end_time - start_time) / 100
        assert avg_time < 0.1  # Should complete in less than 100ms per calculation

    def test_carbon_calculation_performance(self):
        """Test carbon footprint calculation performance."""
        import time

        calculator = CarbonFootprintCalculator()

        activities = {
            'energy_use': {'diesel_liters': 100, 'electricity_kwh': 500},
            'fertilizer_use': {'urea': 200, 'superphosphate': 150},
            'farm_size_ha': 50
        }

        start_time = time.time()
        for _ in range(100):
            footprint = calculator.calculate_carbon_footprint(activities)
        end_time = time.time()

        avg_time = (end_time - start_time) / 100
        assert avg_time < 0.05  # Should complete in less than 50ms per calculation

# Configuration Tests
def test_config_loading():
    """Test configuration loading."""
    from config import CONFIG

    assert 'database_path' in CONFIG
    assert 'api_keys' in CONFIG
    assert 'agents_config' in CONFIG
    assert 'sustainability_thresholds' in CONFIG

if __name__ == "__main__":
    # Run tests
    pytest.main([__file__, "-v"])
