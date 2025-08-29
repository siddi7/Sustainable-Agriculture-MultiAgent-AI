"""
Farmer Advisor Agent
===================

Specialized AI agent that provides personalized farming advice based on:
- Farmer's land characteristics and preferences
- Financial goals and constraints
- Environmental sustainability requirements
- Integration with other agents for comprehensive recommendations
"""

import json
import logging
from typing import Dict, List, Optional, Any
from datetime import datetime, date
import sys
from pathlib import Path

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from core.base_agent import BaseAgent, Message, coordinator
from database.models import DatabaseManager
from config import CONFIG

logger = logging.getLogger(__name__)

class FarmerAdvisorAgent(BaseAgent):
    """AI agent specialized in providing farmer-specific advice and recommendations."""

    def __init__(self, name: str = "farmer_advisor"):
        super().__init__(name, "farmer_advisor")
        self.expertise_areas = [
            "crop_selection",
            "land_management",
            "financial_planning",
            "sustainability_practices",
            "risk_assessment"
        ]

    async def process_message(self, message: Message) -> Optional[Message]:
        """Process incoming messages and provide appropriate responses."""
        try:
            if message.message_type == "farmer_query":
                return await self.handle_farmer_query(message)
            elif message.message_type == "market_analysis_request":
                return await self.handle_market_analysis_request(message)
            elif message.message_type == "weather_alert":
                return await self.handle_weather_alert(message)
            elif message.message_type == "sustainability_check":
                return await self.handle_sustainability_check(message)
            else:
                return await self.handle_general_message(message)
        except Exception as e:
            logger.error(f"Error processing message: {e}")
            return Message(
                sender=self.name,
                receiver=message.sender,
                message_type="error",
                content=f"Error processing request: {str(e)}"
            )

    async def handle_farmer_query(self, message: Message) -> Message:
        """Handle farmer's specific questions and requests."""
        query_data = message.content if isinstance(message.content, dict) else {"query": message.content}

        farmer_id = query_data.get("farmer_id")
        query = query_data.get("query", "")
        context = query_data.get("context", {})

        # Get farmer profile
        farmer_profile = self.get_farmer_profile(farmer_id) if farmer_id else None

        # Generate comprehensive advice
        advice = await self.generate_comprehensive_advice(query, farmer_profile, context)

        return Message(
            sender=self.name,
            receiver=message.sender,
            message_type="farmer_advice",
            content={
                "farmer_id": farmer_id,
                "original_query": query,
                "advice": advice,
                "recommendations": advice.get("recommendations", []),
                "risk_assessment": advice.get("risk_assessment", {}),
                "sustainability_score": advice.get("sustainability_score", 0)
            },
            metadata={"confidence": advice.get("confidence", 0.8)}
        )

    async def handle_market_analysis_request(self, message: Message) -> Message:
        """Handle requests for market analysis integration."""
        # Forward request to market researcher agent
        await coordinator.send_message(
            sender=self.name,
            receiver="market_researcher",
            message_type="market_analysis",
            content=message.content
        )

        return Message(
            sender=self.name,
            receiver=message.sender,
            message_type="acknowledgment",
            content="Market analysis request forwarded to Market Researcher Agent"
        )

    async def handle_weather_alert(self, message: Message) -> Message:
        """Handle weather-related alerts and provide appropriate advice."""
        weather_data = message.content

        # Get affected farmers in the region
        affected_farmers = self.get_farmers_in_region(weather_data.get("location", ""))

        advice_list = []
        for farmer in affected_farmers:
            farmer_advice = await self.generate_weather_advice(weather_data, farmer)
            advice_list.append({
                "farmer_id": farmer["id"],
                "farmer_name": farmer["name"],
                "advice": farmer_advice
            })

        return Message(
            sender=self.name,
            receiver=message.sender,
            message_type="weather_advice",
            content={
                "weather_alert": weather_data,
                "affected_farmers": len(affected_farmers),
                "advice_list": advice_list
            }
        )

    async def handle_sustainability_check(self, message: Message) -> Message:
        """Handle sustainability assessment requests."""
        farmer_id = message.content.get("farmer_id")
        crop_id = message.content.get("crop_id")

        if not farmer_id or not crop_id:
            return Message(
                sender=self.name,
                receiver=message.sender,
                message_type="error",
                content="Missing farmer_id or crop_id for sustainability check"
            )

        # Calculate sustainability score
        score = self.db.calculate_sustainability_score(farmer_id, crop_id)

        # Generate improvement recommendations
        recommendations = await self.generate_sustainability_recommendations(score)

        return Message(
            sender=self.name,
            receiver=message.sender,
            message_type="sustainability_report",
            content={
                "farmer_id": farmer_id,
                "crop_id": crop_id,
                "sustainability_score": score,
                "recommendations": recommendations
            }
        )

    async def generate_comprehensive_advice(self, query: str, farmer_profile: Dict = None,
                                          context: Dict = None) -> Dict:
        """Generate comprehensive farming advice using AI."""
        system_message = """You are an expert agricultural advisor specializing in sustainable farming practices.
        Provide actionable, practical advice that considers environmental impact, economic viability, and long-term sustainability.
        Always include specific, measurable recommendations with timelines and expected outcomes."""

        prompt = f"""
        Farmer Query: {query}

        Farmer Profile: {json.dumps(farmer_profile) if farmer_profile else 'Not provided'}
        Additional Context: {json.dumps(context) if context else 'None'}

        Please provide comprehensive farming advice that includes:
        1. Immediate actionable recommendations
        2. Long-term strategic planning
        3. Risk assessment and mitigation strategies
        4. Sustainability considerations
        5. Economic analysis and ROI projections
        6. Timeline for implementation

        Format your response as a JSON object with the following structure:
        {{
            "recommendations": ["list", "of", "specific", "recommendations"],
            "risk_assessment": {{"high": [], "medium": [], "low": []}},
            "sustainability_score": 0-100,
            "economic_projection": {{"initial_investment": 0, "expected_roi": 0, "payback_period": "X months"}},
            "timeline": {{"immediate": [], "short_term": [], "long_term": []}},
            "confidence": 0-1.0
        }}
        """

        response = await self.call_ai_model(prompt, system_message)
        try:
            return json.loads(response)
        except json.JSONDecodeError:
            # Fallback parsing if JSON fails
            return {
                "recommendations": [response],
                "risk_assessment": {"high": [], "medium": [], "low": []},
                "sustainability_score": 70,
                "economic_projection": {"initial_investment": 0, "expected_roi": 0, "payback_period": "Unknown"},
                "timeline": {"immediate": [], "short_term": [], "long_term": []},
                "confidence": 0.7
            }

    def get_farmer_profile(self, farmer_id: int) -> Dict:
        """Retrieve farmer profile from database."""
        conn = self.db.get_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM farmers WHERE id = ?", (farmer_id,))
        row = cursor.fetchone()

        if row:
            profile = dict(row)
            profile['preferences'] = json.loads(profile['preferences']) if profile['preferences'] else {}
            return profile

        return {}

    def get_farmers_in_region(self, location: str) -> List[Dict]:
        """Get all farmers in a specific region."""
        conn = self.db.get_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT id, name, location FROM farmers WHERE location LIKE ?",
                      (f"%{location}%",))

        return [dict(row) for row in cursor.fetchall()]

    async def generate_weather_advice(self, weather_data: Dict, farmer: Dict) -> Dict:
        """Generate weather-specific advice for a farmer."""
        system_message = "You are a weather-aware agricultural advisor. Provide specific, actionable advice based on weather conditions."

        prompt = f"""
        Weather Conditions: {json.dumps(weather_data)}
        Farmer Profile: {json.dumps(farmer)}

        Provide immediate weather-related farming advice including:
        1. Crop protection measures
        2. Irrigation adjustments
        3. Harvest timing changes
        4. Equipment and labor adjustments

        Keep recommendations practical and specific to the weather conditions.
        """

        advice = await self.call_ai_model(prompt, system_message)

        return {
            "weather_conditions": weather_data,
            "advice": advice,
            "urgency": self.assess_weather_urgency(weather_data),
            "generated_at": datetime.now().isoformat()
        }

    async def generate_sustainability_recommendations(self, score: Dict) -> List[str]:
        """Generate recommendations to improve sustainability scores."""
        low_scores = []
        if score['carbon_score'] < 70:
            low_scores.append("carbon footprint")
        if score['water_score'] < 70:
            low_scores.append("water usage")
        if score['soil_score'] < 70:
            low_scores.append("soil health")
        if score['biodiversity_score'] < 70:
            low_scores.append("biodiversity")

        if not low_scores:
            return ["Continue current sustainable practices - all metrics are strong"]

        system_message = "You are a sustainability expert. Provide specific, actionable recommendations."

        prompt = f"""
        Current sustainability scores: {json.dumps(score)}
        Areas needing improvement: {', '.join(low_scores)}

        Provide 5-7 specific recommendations to improve these sustainability metrics.
        Each recommendation should be:
        1. Specific and actionable
        2. Include expected impact
        3. Have a reasonable timeline
        4. Consider cost implications
        """

        response = await self.call_ai_model(prompt, system_message)
        return response.split('\n')

    def assess_weather_urgency(self, weather_data: Dict) -> str:
        """Assess the urgency level of weather conditions for farming."""
        # Simple urgency assessment based on weather conditions
        if weather_data.get('rainfall', 0) > 100:  # Heavy rain
            return "high"
        elif weather_data.get('temperature', 25) > 35:  # Heat wave
            return "high"
        elif weather_data.get('wind_speed', 0) > 30:  # High winds
            return "medium"
        else:
            return "low"

    async def perform_task(self, task_data: Dict) -> Dict:
        """Perform farmer advisor specific tasks."""
        task_type = task_data.get('task_type', 'general_advice')

        if task_type == 'crop_recommendation':
            return await self.recommend_crops(task_data)
        elif task_type == 'financial_planning':
            return await self.financial_planning_advice(task_data)
        elif task_type == 'sustainability_audit':
            return await self.sustainability_audit(task_data)
        else:
            return {"error": f"Unknown task type: {task_type}"}

    async def recommend_crops(self, task_data: Dict) -> Dict:
        """Recommend suitable crops based on farmer profile and conditions."""
        farmer_id = task_data.get('farmer_id')

        if not farmer_id:
            return {"error": "Farmer ID required for crop recommendations"}

        farmer_profile = self.get_farmer_profile(farmer_id)

        # Get market data from market researcher agent
        await coordinator.send_message(
            sender=self.name,
            receiver="market_researcher",
            message_type="crop_market_analysis",
            content={"farmer_profile": farmer_profile}
        )

        # Generate crop recommendations
        system_message = "You are an expert in crop selection for sustainable agriculture."

        prompt = f"""
        Farmer Profile: {json.dumps(farmer_profile)}

        Recommend suitable crops considering:
        1. Local climate and soil conditions
        2. Water availability
        3. Financial goals
        4. Sustainability requirements
        5. Market demand

        Provide 3-5 crop recommendations with detailed reasoning.
        """

        recommendations = await self.call_ai_model(prompt, system_message)

        return {
            "farmer_id": farmer_id,
            "crop_recommendations": recommendations,
            "considerations": {
                "climate_suitability": "Analyzed",
                "water_requirements": "Evaluated",
                "market_potential": "Assessed",
                "sustainability_impact": "Calculated"
            }
        }

    async def financial_planning_advice(self, task_data: Dict) -> Dict:
        """Provide financial planning advice for farming operations."""
        farmer_id = task_data.get('farmer_id')
        budget = task_data.get('budget', 0)
        goals = task_data.get('goals', [])

        farmer_profile = self.get_farmer_profile(farmer_id) if farmer_id else {}

        system_message = "You are a financial advisor specializing in agricultural investments."

        prompt = f"""
        Farmer Profile: {json.dumps(farmer_profile)}
        Budget: ${budget}
        Goals: {', '.join(goals)}

        Provide financial planning advice including:
        1. Budget allocation recommendations
        2. Investment priorities
        3. Risk management strategies
        4. Expected returns and timelines
        5. Funding options if needed
        """

        advice = await self.call_ai_model(prompt, system_message)

        return {
            "farmer_id": farmer_id,
            "financial_advice": advice,
            "budget_analysis": {
                "total_budget": budget,
                "recommended_allocation": "To be detailed in AI response"
            }
        }

    async def sustainability_audit(self, task_data: Dict) -> Dict:
        """Perform comprehensive sustainability audit."""
        farmer_id = task_data.get('farmer_id')

        if not farmer_id:
            return {"error": "Farmer ID required for sustainability audit"}

        # Get all environmental metrics for the farmer
        conn = self.db.get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT metric_type, AVG(value) as avg_value, COUNT(*) as count
            FROM environmental_metrics
            WHERE farmer_id = ?
            GROUP BY metric_type
        """, (farmer_id,))

        metrics = {row['metric_type']: {'value': row['avg_value'], 'count': row['count']}
                  for row in cursor.fetchall()}

        # Calculate overall sustainability score
        overall_score = self.calculate_overall_sustainability(metrics)

        return {
            "farmer_id": farmer_id,
            "sustainability_audit": {
                "metrics": metrics,
                "overall_score": overall_score,
                "assessment_date": date.today().isoformat(),
                "recommendations": await self.generate_sustainability_recommendations(overall_score)
            }
        }

    def calculate_overall_sustainability(self, metrics: Dict) -> Dict:
        """Calculate overall sustainability score from metrics."""
        carbon_score = max(0, 100 - (metrics.get('carbon', {}).get('value', 0) * 40))
        water_score = max(0, 100 - (metrics.get('water', {}).get('value', 0) / 15))
        soil_score = min(100, metrics.get('soil_health', {}).get('value', 50))
        biodiversity_score = min(100, metrics.get('biodiversity', {}).get('value', 50))

        overall = (carbon_score + water_score + soil_score + biodiversity_score) / 4

        return {
            'overall_score': overall,
            'carbon_score': carbon_score,
            'water_score': water_score,
            'soil_score': soil_score,
            'biodiversity_score': biodiversity_score
        }
