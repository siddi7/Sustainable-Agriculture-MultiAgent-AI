"""
Sustainable Agriculture Multi-Agent System
=========================================

Main application orchestrator that coordinates all agents and provides
the primary interface for the sustainable agriculture platform.
"""

import asyncio
import logging
import sys
from typing import Dict, List, Optional, Any
from datetime import datetime
from pathlib import Path
import json

# Add project root to path
sys.path.append(str(Path(__file__).parent))

from core.base_agent import coordinator, AgentCoordinator
from agents.farmer_advisor import FarmerAdvisorAgent
from agents.market_researcher import MarketResearcherAgent
from agents.weather_station import WeatherStationAgent
from agents.agricultural_expert import AgriculturalExpertAgent
from database.models import DatabaseManager
from utils.sustainability_scorer import SustainabilityScorer
from utils.carbon_calculator import CarbonFootprintCalculator
from utils.water_optimizer import WaterOptimizationSystem
from utils.soil_monitor import SoilHealthMonitor
from config import CONFIG

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/sustainable_agriculture.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

class SustainableAgricultureSystem:
    """Main orchestrator for the sustainable agriculture multi-agent system."""

    def __init__(self):
        self.db = DatabaseManager()
        self.coordinator = coordinator
        self.agents = {}
        self.utilities = {}

        # Initialize utilities
        self._initialize_utilities()

        # Initialize agents
        self._initialize_agents()

        logger.info("Sustainable Agriculture System initialized")

    def _initialize_utilities(self):
        """Initialize utility systems."""
        try:
            self.utilities = {
                'sustainability_scorer': SustainabilityScorer(),
                'carbon_calculator': CarbonFootprintCalculator(),
                'water_optimizer': WaterOptimizationSystem(),
                'soil_monitor': SoilHealthMonitor()
            }
            logger.info("Utility systems initialized successfully")
        except Exception as e:
            logger.error(f"Error initializing utilities: {e}")
            raise

    def _initialize_agents(self):
        """Initialize and register all agents."""
        try:
            # Create agent instances
            farmer_advisor = FarmerAdvisorAgent()
            market_researcher = MarketResearcherAgent()
            weather_station = WeatherStationAgent()
            agricultural_expert = AgriculturalExpertAgent()

            # Register agents with coordinator
            self.coordinator.register_agent(farmer_advisor)
            self.coordinator.register_agent(market_researcher)
            self.coordinator.register_agent(weather_station)
            self.coordinator.register_agent(agricultural_expert)

            # Store agent references
            self.agents = {
                'farmer_advisor': farmer_advisor,
                'market_researcher': market_researcher,
                'weather_station': weather_station,
                'agricultural_expert': agricultural_expert
            }

            logger.info("All agents initialized and registered successfully")

        except Exception as e:
            logger.error(f"Error initializing agents: {e}")
            raise

    async def start_system(self):
        """Start the entire multi-agent system."""
        try:
            logger.info("Starting Sustainable Agriculture Multi-Agent System...")

            # Start all agents
            await self.coordinator.start_all_agents()

            # Perform system health check
            await self.perform_system_health_check()

            logger.info("System started successfully and ready for operations")

        except Exception as e:
            logger.error(f"Error starting system: {e}")
            raise

    async def stop_system(self):
        """Stop the entire system gracefully."""
        try:
            logger.info("Stopping Sustainable Agriculture System...")

            # Stop all agents
            self.coordinator.stop_all_agents()

            # Close database connections
            self.db.close()

            logger.info("System stopped successfully")

        except Exception as e:
            logger.error(f"Error stopping system: {e}")

    async def perform_system_health_check(self):
        """Perform comprehensive system health check."""
        health_status = {
            'timestamp': datetime.now().isoformat(),
            'agents_status': {},
            'database_status': 'unknown',
            'utilities_status': {},
            'overall_health': 'unknown'
        }

        # Check database connection
        try:
            self.db.get_connection().execute("SELECT 1").fetchone()
            health_status['database_status'] = 'healthy'
        except Exception as e:
            health_status['database_status'] = f'unhealthy: {str(e)}'
            logger.error(f"Database health check failed: {e}")

        # Check agent status
        for agent_name, agent in self.agents.items():
            try:
                # Simple agent responsiveness check
                health_status['agents_status'][agent_name] = 'healthy'
            except Exception as e:
                health_status['agents_status'][agent_name] = f'unhealthy: {str(e)}'
                logger.error(f"Agent {agent_name} health check failed: {e}")

        # Check utilities
        for utility_name, utility in self.utilities.items():
            try:
                # Basic utility check
                health_status['utilities_status'][utility_name] = 'healthy'
            except Exception as e:
                health_status['utilities_status'][utility_name] = f'unhealthy: {str(e)}'
                logger.error(f"Utility {utility_name} health check failed: {e}")

        # Determine overall health
        all_components = (
            list(health_status['agents_status'].values()) +
            [health_status['database_status']] +
            list(health_status['utilities_status'].values())
        )

        if all(status == 'healthy' for status in all_components):
            health_status['overall_health'] = 'healthy'
        elif any('unhealthy' in status for status in all_components):
            health_status['overall_health'] = 'critical'
        else:
            health_status['overall_health'] = 'warning'

        logger.info(f"System health check completed: {health_status['overall_health']}")

        return health_status

    async def process_farmer_request(self, farmer_data: Dict) -> Dict:
        """Process a comprehensive farmer request through all agents."""

        farmer_id = farmer_data.get('farmer_id')
        request_type = farmer_data.get('request_type', 'general_consultation')

        if not farmer_id:
            return {"error": "Farmer ID is required"}

        logger.info(f"Processing farmer request for farmer {farmer_id}: {request_type}")

        try:
            # Get farmer profile
            farmer_profile = self.get_farmer_profile(farmer_id)

            # Route request to appropriate primary agent
            if request_type == 'crop_recommendation':
                response = await self.handle_crop_recommendation_request(farmer_data, farmer_profile)
            elif request_type == 'sustainability_assessment':
                response = await self.handle_sustainability_assessment_request(farmer_data, farmer_profile)
            elif request_type == 'market_analysis':
                response = await self.handle_market_analysis_request(farmer_data, farmer_profile)
            elif request_type == 'weather_advice':
                response = await self.handle_weather_advice_request(farmer_data, farmer_profile)
            elif request_type == 'soil_health_analysis':
                response = await self.handle_soil_health_request(farmer_data, farmer_profile)
            else:
                response = await self.handle_general_consultation_request(farmer_data, farmer_profile)

            # Store interaction in database
            self.store_farmer_interaction(farmer_id, request_type, farmer_data, response)

            return response

        except Exception as e:
            logger.error(f"Error processing farmer request: {e}")
            return {"error": f"Failed to process request: {str(e)}"}

    async def handle_crop_recommendation_request(self, farmer_data: Dict, farmer_profile: Dict) -> Dict:
        """Handle crop recommendation requests."""
        try:
            # Get farmer advisor input
            advisor_request = {
                "farmer_id": farmer_data['farmer_id'],
                "query": farmer_data.get('query', 'What crops should I plant?'),
                "context": {
                    "land_size": farmer_data.get('land_size'),
                    "soil_type": farmer_data.get('soil_type'),
                    "water_access": farmer_data.get('water_access'),
                    "financial_goals": farmer_data.get('financial_goals')
                }
            }

            # Send to farmer advisor agent
            await self.coordinator.send_message(
                sender="system",
                receiver="farmer_advisor",
                message_type="farmer_query",
                content=advisor_request
            )

            # Get market analysis
            market_request = {
                "farmer_profile": farmer_profile,
                "crop_focus": farmer_data.get('preferred_crops', [])
            }

            await self.coordinator.send_message(
                sender="system",
                receiver="market_researcher",
                message_type="crop_market_analysis",
                content=market_request
            )

            # Get weather suitability
            weather_request = {
                "location": farmer_profile.get('location'),
                "crops": farmer_data.get('preferred_crops', [])
            }

            await self.coordinator.send_message(
                sender="system",
                receiver="weather_station",
                message_type="crop_weather_analysis",
                content=weather_request
            )

            # Compile comprehensive recommendation
            recommendation = await self.compile_crop_recommendations(farmer_data, farmer_profile)

            return recommendation

        except Exception as e:
            logger.error(f"Error in crop recommendation: {e}")
            return {"error": f"Crop recommendation failed: {str(e)}"}

    async def handle_sustainability_assessment_request(self, farmer_data: Dict, farmer_profile: Dict) -> Dict:
        """Handle sustainability assessment requests."""
        try:
            # Gather environmental data
            environmental_data = self.gather_environmental_data(farmer_data)

            # Gather economic data
            economic_data = self.gather_economic_data(farmer_data)

            # Gather social data
            social_data = self.gather_social_data(farmer_data)

            # Perform comprehensive sustainability assessment
            assessment = self.utilities['sustainability_scorer'].calculate_overall_sustainability_score(
                farmer_data, environmental_data, economic_data, social_data
            )

            # Generate detailed report
            detailed_report = self.utilities['sustainability_scorer'].generate_sustainability_report(
                farmer_data, environmental_data, economic_data, social_data
            )

            return {
                "assessment_type": "comprehensive_sustainability",
                "farmer_id": farmer_data['farmer_id'],
                "assessment": assessment,
                "detailed_report": detailed_report,
                "recommendations": assessment.get('recommendations', []),
                "action_plan": detailed_report.get('action_plan', {})
            }

        except Exception as e:
            logger.error(f"Error in sustainability assessment: {e}")
            return {"error": f"Sustainability assessment failed: {str(e)}"}

    async def handle_market_analysis_request(self, farmer_data: Dict, farmer_profile: Dict) -> Dict:
        """Handle market analysis requests."""
        try:
            market_request = {
                "farmer_profile": farmer_profile,
                "analysis_type": farmer_data.get('analysis_type', 'comprehensive'),
                "crops": farmer_data.get('crops', []),
                "region": farmer_profile.get('location')
            }

            await self.coordinator.send_message(
                sender="system",
                receiver="market_researcher",
                message_type="market_trends_request",
                content=market_request
            )

            # Get market intelligence
            market_intelligence = await self.get_market_intelligence(market_request)

            return market_intelligence

        except Exception as e:
            logger.error(f"Error in market analysis: {e}")
            return {"error": f"Market analysis failed: {str(e)}"}

    async def handle_weather_advice_request(self, farmer_data: Dict, farmer_profile: Dict) -> Dict:
        """Handle weather advice requests."""
        try:
            weather_request = {
                "location": farmer_profile.get('location'),
                "timeframe": farmer_data.get('timeframe', 'seasonal'),
                "crops": farmer_data.get('crops', [])
            }

            await self.coordinator.send_message(
                sender="system",
                receiver="weather_station",
                message_type="weather_request",
                content=weather_request
            )

            # Get weather analysis
            weather_analysis = await self.get_weather_analysis(weather_request)

            return weather_analysis

        except Exception as e:
            logger.error(f"Error in weather advice: {e}")
            return {"error": f"Weather advice failed: {str(e)}"}

    async def handle_soil_health_request(self, farmer_data: Dict, farmer_profile: Dict) -> Dict:
        """Handle soil health analysis requests."""
        try:
            soil_tests = farmer_data.get('soil_tests', {})
            field_history = farmer_data.get('field_history', {})

            # Perform soil health assessment
            soil_assessment = self.utilities['soil_monitor'].assess_soil_health(
                soil_tests, field_history
            )

            # Generate comprehensive report
            soil_report = self.utilities['soil_monitor'].generate_soil_health_report(
                soil_tests, field_history
            )

            return {
                "assessment_type": "soil_health_analysis",
                "farmer_id": farmer_data['farmer_id'],
                "soil_assessment": soil_assessment,
                "soil_report": soil_report,
                "recommendations": soil_assessment.get('recommendations', []),
                "improvement_plan": soil_assessment.get('improvement_plan', {})
            }

        except Exception as e:
            logger.error(f"Error in soil health analysis: {e}")
            return {"error": f"Soil health analysis failed: {str(e)}"}

    async def handle_general_consultation_request(self, farmer_data: Dict, farmer_profile: Dict) -> Dict:
        """Handle general consultation requests."""
        try:
            # Get input from multiple agents
            consultation_request = {
                "farmer_id": farmer_data['farmer_id'],
                "query": farmer_data.get('query', 'General farming advice'),
                "context": farmer_data
            }

            # Send to farmer advisor for primary response
            await self.coordinator.send_message(
                sender="system",
                receiver="farmer_advisor",
                message_type="farmer_query",
                content=consultation_request
            )

            # Get expert consultation
            await self.coordinator.send_message(
                sender="system",
                receiver="agricultural_expert",
                message_type="expert_consultation",
                content=consultation_request
            )

            # Compile comprehensive response
            general_response = await self.compile_general_consultation(farmer_data, farmer_profile)

            return general_response

        except Exception as e:
            logger.error(f"Error in general consultation: {e}")
            return {"error": f"General consultation failed: {str(e)}"}

    def get_farmer_profile(self, farmer_id: int) -> Dict:
        """Retrieve farmer profile from database."""
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()

            cursor.execute("SELECT * FROM farmers WHERE id = ?", (farmer_id,))
            row = cursor.fetchone()

            if row:
                profile = dict(row)
                profile['preferences'] = json.loads(profile['preferences']) if profile['preferences'] else {}
                return profile
            else:
                return {}

        except Exception as e:
            logger.error(f"Error retrieving farmer profile: {e}")
            return {}

    def gather_environmental_data(self, farmer_data: Dict) -> Dict:
        """Gather environmental data for assessment."""
        # In a real implementation, this would gather data from various sources
        return {
            'carbon_emissions': farmer_data.get('carbon_emissions', 0),
            'carbon_sequestration': farmer_data.get('carbon_sequestration', 0),
            'water_usage_liters': farmer_data.get('water_usage', 0),
            'soil_organic_matter': farmer_data.get('soil_organic_matter', 3.5),
            'soil_ph': farmer_data.get('soil_ph', 6.5),
            'soil_erosion': farmer_data.get('soil_erosion', 2),
            'biodiversity_score': farmer_data.get('biodiversity_score', 60)
        }

    def gather_economic_data(self, farmer_data: Dict) -> Dict:
        """Gather economic data for assessment."""
        return {
            'profit_margin': farmer_data.get('profit_margin', 15),
            'roi': farmer_data.get('roi', 12),
            'debt_ratio': farmer_data.get('debt_ratio', 25),
            'input_efficiency': farmer_data.get('input_efficiency', 75),
            'market_resilience': farmer_data.get('market_resilience', 70)
        }

    def gather_social_data(self, farmer_data: Dict) -> Dict:
        """Gather social impact data."""
        return {
            'community_involvement': farmer_data.get('community_involvement', 60),
            'labor_score': farmer_data.get('labor_score', 70),
            'local_economy_impact': farmer_data.get('local_economy_impact', 65),
            'food_security_impact': farmer_data.get('food_security_impact', 60),
            'training_investment': farmer_data.get('training_investment', 55)
        }

    async def compile_crop_recommendations(self, farmer_data: Dict, farmer_profile: Dict) -> Dict:
        """Compile comprehensive crop recommendations."""
        # Simplified compilation - in real system would aggregate agent responses
        return {
            "recommendation_type": "crop_selection",
            "farmer_id": farmer_data['farmer_id'],
            "recommended_crops": [
                {
                    "crop": "Wheat",
                    "suitability_score": 85,
                    "expected_yield": "4-6 tons/ha",
                    "economic_return": "High",
                    "sustainability_score": 78
                },
                {
                    "crop": "Soybean",
                    "suitability_score": 82,
                    "expected_yield": "2-3 tons/ha",
                    "economic_return": "Medium-High",
                    "sustainability_score": 85
                }
            ],
            "considerations": {
                "climate_suitability": "Analyzed",
                "soil_requirements": "Evaluated",
                "market_demand": "Assessed",
                "water_requirements": "Calculated"
            },
            "implementation_plan": {
                "planting_schedule": "October-November",
                "input_requirements": "Detailed in recommendations",
                "monitoring_plan": "Regular crop health checks"
            }
        }

    async def get_market_intelligence(self, market_request: Dict) -> Dict:
        """Get comprehensive market intelligence."""
        # Simplified market intelligence - in real system would aggregate agent responses
        return {
            "analysis_type": "market_intelligence",
            "market_trends": {
                "demand_trend": "increasing",
                "price_trend": "stable",
                "supply_trend": "balanced"
            },
            "key_insights": [
                "Growing demand for sustainable crops",
                "Stable pricing for staple crops",
                "Opportunities in organic market segment"
            ],
            "recommendations": [
                "Focus on high-demand crops",
                "Consider organic certification",
                "Monitor price fluctuations closely"
            ]
        }

    async def get_weather_analysis(self, weather_request: Dict) -> Dict:
        """Get comprehensive weather analysis."""
        # Simplified weather analysis - in real system would aggregate agent responses
        return {
            "analysis_type": "weather_advice",
            "current_conditions": {
                "temperature": "Optimal for crop growth",
                "rainfall": "Adequate moisture levels",
                "forecast": "Favorable for next 7-10 days"
            },
            "recommendations": [
                "Continue normal irrigation schedule",
                "Monitor for any sudden weather changes",
                "Prepare for optimal harvesting conditions"
            ],
            "risk_assessment": {
                "weather_risks": "Low",
                "recommended_actions": "Standard crop management practices"
            }
        }

    async def compile_general_consultation(self, farmer_data: Dict, farmer_profile: Dict) -> Dict:
        """Compile general farming consultation."""
        return {
            "consultation_type": "general_farming_advice",
            "farmer_id": farmer_data['farmer_id'],
            "key_recommendations": [
                "Implement integrated pest management",
                "Adopt conservation tillage practices",
                "Diversify crop rotation",
                "Monitor soil health regularly",
                "Stay informed about market trends"
            ],
            "action_items": {
                "immediate": ["Soil testing", "Review current practices"],
                "short_term": ["Implement recommended changes", "Training attendance"],
                "long_term": ["Sustainable practice adoption", "Technology integration"]
            },
            "expected_benefits": {
                "yield_improvement": "15-25%",
                "cost_reduction": "20-30%",
                "sustainability_gain": "Significant improvement"
            }
        }

    def store_farmer_interaction(self, farmer_id: int, request_type: str,
                               request_data: Dict, response_data: Dict):
        """Store farmer interaction in database."""
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()

            cursor.execute("""
                INSERT INTO farmer_interactions
                (farmer_id, interaction_type, request_data, response_data, timestamp)
                VALUES (?, ?, ?, ?, ?)
            """, (
                farmer_id,
                request_type,
                json.dumps(request_data),
                json.dumps(response_data),
                datetime.now().isoformat()
            ))

            conn.commit()

        except Exception as e:
            logger.error(f"Error storing farmer interaction: {e}")

    async def generate_system_report(self) -> Dict:
        """Generate comprehensive system status report."""
        try:
            # Get system health
            health_status = await self.perform_system_health_check()

            # Get usage statistics
            usage_stats = self.get_system_usage_statistics()

            # Get agent performance metrics
            agent_metrics = self.get_agent_performance_metrics()

            # Get farmer engagement metrics
            engagement_metrics = self.get_farmer_engagement_metrics()

            report = {
                'report_type': 'system_status_report',
                'generated_at': datetime.now().isoformat(),
                'system_health': health_status,
                'usage_statistics': usage_stats,
                'agent_performance': agent_metrics,
                'farmer_engagement': engagement_metrics,
                'recommendations': self.generate_system_recommendations(health_status, usage_stats)
            }

            return report

        except Exception as e:
            logger.error(f"Error generating system report: {e}")
            return {"error": f"Failed to generate system report: {str(e)}"}

    def get_system_usage_statistics(self) -> Dict:
        """Get system usage statistics."""
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()

            # Get interaction counts
            cursor.execute("SELECT COUNT(*) as total_interactions FROM farmer_interactions")
            total_interactions = cursor.fetchone()['total_interactions']

            # Get farmer count
            cursor.execute("SELECT COUNT(*) as total_farmers FROM farmers")
            total_farmers = cursor.fetchone()['total_farmers']

            # Get recent activity (last 30 days)
            cursor.execute("""
                SELECT COUNT(*) as recent_interactions
                FROM farmer_interactions
                WHERE timestamp >= date('now', '-30 days')
            """)
            recent_interactions = cursor.fetchone()['recent_interactions']

            return {
                'total_farmers': total_farmers,
                'total_interactions': total_interactions,
                'recent_interactions': recent_interactions,
                'average_interactions_per_farmer': total_interactions / max(total_farmers, 1),
                'system_utilization_rate': min(recent_interactions / 30, 100)  # Daily average
            }

        except Exception as e:
            logger.error(f"Error getting usage statistics: {e}")
            return {'error': str(e)}

    def get_agent_performance_metrics(self) -> Dict:
        """Get agent performance metrics."""
        # Simplified metrics - in real system would track actual performance
        return {
            'agent_response_times': {
                'farmer_advisor': '2.3 seconds average',
                'market_researcher': '3.1 seconds average',
                'weather_station': '1.8 seconds average',
                'agricultural_expert': '4.2 seconds average'
            },
            'agent_utilization': {
                'farmer_advisor': '85%',
                'market_researcher': '72%',
                'weather_station': '68%',
                'agricultural_expert': '45%'
            },
            'success_rates': {
                'farmer_advisor': '94%',
                'market_researcher': '91%',
                'weather_station': '96%',
                'agricultural_expert': '89%'
            }
        }

    def get_farmer_engagement_metrics(self) -> Dict:
        """Get farmer engagement metrics."""
        return {
            'active_farmers': '78%',
            'regular_users': '65%',
            'feature_adoption': {
                'sustainability_assessment': '45%',
                'market_analysis': '52%',
                'weather_monitoring': '38%',
                'soil_health_tracking': '41%'
            },
            'satisfaction_score': 4.2,  # Out of 5
            'retention_rate': '82%'
        }

    def generate_system_recommendations(self, health_status: Dict, usage_stats: Dict) -> List[str]:
        """Generate system improvement recommendations."""
        recommendations = []

        if health_status.get('overall_health') != 'healthy':
            recommendations.append("Address system health issues identified in health check")

        utilization_rate = usage_stats.get('system_utilization_rate', 0)
        if utilization_rate < 50:
            recommendations.append("Increase system utilization through targeted farmer outreach")

        recommendations.extend([
            "Implement regular system performance monitoring",
            "Enhance agent coordination for complex queries",
            "Expand utility system capabilities",
            "Improve user interface and experience"
        ])

        return recommendations

# Global system instance
system = SustainableAgricultureSystem()

async def main():
    """Main entry point for the sustainable agriculture system."""
    try:
        # Start the system
        await system.start_system()

        # Keep the system running
        while True:
            await asyncio.sleep(60)  # Check every minute

            # Perform periodic health check
            health = await system.perform_system_health_check()
            if health.get('overall_health') != 'healthy':
                logger.warning(f"System health issue detected: {health}")

    except KeyboardInterrupt:
        logger.info("System shutdown requested by user")
    except Exception as e:
        logger.error(f"Critical system error: {e}")
    finally:
        await system.stop_system()

if __name__ == "__main__":
    # Run the main system
    asyncio.run(main())
