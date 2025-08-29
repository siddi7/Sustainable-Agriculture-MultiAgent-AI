"""
Market Researcher Agent
======================

Specialized AI agent that analyzes market trends, crop pricing, and demand forecasts
to provide data-driven recommendations for profitable and sustainable crop selection.
"""

import json
import logging
from typing import Dict, List, Optional, Any
from datetime import datetime, date, timedelta
import sys
from pathlib import Path
import requests

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from core.base_agent import BaseAgent, Message, coordinator
from database.models import DatabaseManager
from config import CONFIG

logger = logging.getLogger(__name__)

class MarketResearcherAgent(BaseAgent):
    """AI agent specialized in market research and economic analysis for agriculture."""

    def __init__(self, name: str = "market_researcher"):
        super().__init__(name, "market_researcher")
        self.market_data_sources = [
            "internal_database",
            "external_apis",
            "historical_trends",
            "regional_reports"
        ]
        self.price_history_days = 90

    async def process_message(self, message: Message) -> Optional[Message]:
        """Process incoming messages and provide market research responses."""
        try:
            if message.message_type == "crop_market_analysis":
                return await self.handle_crop_market_analysis(message)
            elif message.message_type == "market_trends_request":
                return await self.handle_market_trends_request(message)
            elif message.message_type == "price_forecast":
                return await self.handle_price_forecast(message)
            elif message.message_type == "regional_market_analysis":
                return await self.handle_regional_market_analysis(message)
            else:
                return await self.handle_general_market_query(message)
        except Exception as e:
            logger.error(f"Error processing market research message: {e}")
            return Message(
                sender=self.name,
                receiver=message.sender,
                message_type="error",
                content=f"Market research error: {str(e)}"
            )

    async def handle_crop_market_analysis(self, message: Message) -> Message:
        """Handle crop-specific market analysis requests."""
        crop_data = message.content

        crop_name = crop_data.get("crop_name")
        region = crop_data.get("region")
        farmer_profile = crop_data.get("farmer_profile", {})

        if not crop_name:
            return Message(
                sender=self.name,
                receiver=message.sender,
                message_type="error",
                content="Crop name is required for market analysis"
            )

        # Get comprehensive market analysis
        market_analysis = await self.analyze_crop_market(crop_name, region)

        # Consider farmer's profile for personalized recommendations
        personalized_insights = await self.generate_personalized_market_insights(
            market_analysis, farmer_profile
        )

        return Message(
            sender=self.name,
            receiver=message.sender,
            message_type="market_analysis_response",
            content={
                "crop_name": crop_name,
                "region": region,
                "market_analysis": market_analysis,
                "personalized_insights": personalized_insights,
                "recommendations": self.generate_market_recommendations(market_analysis),
                "risk_assessment": self.assess_market_risks(market_analysis)
            },
            metadata={"analysis_date": date.today().isoformat()}
        )

    async def handle_market_trends_request(self, message: Message) -> Message:
        """Handle general market trends analysis requests."""
        request_data = message.content

        timeframe = request_data.get("timeframe", 30)  # days
        region = request_data.get("region")
        crop_categories = request_data.get("crop_categories", [])

        trends = await self.analyze_market_trends(timeframe, region, crop_categories)

        return Message(
            sender=self.name,
            receiver=message.sender,
            message_type="market_trends_response",
            content={
                "timeframe_days": timeframe,
                "region": region,
                "crop_categories": crop_categories,
                "market_trends": trends,
                "key_insights": self.extract_key_trends_insights(trends)
            }
        )

    async def handle_price_forecast(self, message: Message) -> Message:
        """Handle price forecasting requests."""
        forecast_data = message.content

        crop_name = forecast_data.get("crop_name")
        region = forecast_data.get("region")
        forecast_period = forecast_data.get("forecast_period", 30)  # days

        if not crop_name:
            return Message(
                sender=self.name,
                receiver=message.sender,
                message_type="error",
                content="Crop name is required for price forecasting"
            )

        forecast = await self.generate_price_forecast(crop_name, region, forecast_period)

        return Message(
            sender=self.name,
            receiver=message.sender,
            message_type="price_forecast_response",
            content={
                "crop_name": crop_name,
                "region": region,
                "forecast_period_days": forecast_period,
                "price_forecast": forecast,
                "confidence_intervals": forecast.get("confidence_intervals", {}),
                "market_factors": forecast.get("influencing_factors", [])
            }
        )

    async def handle_regional_market_analysis(self, message: Message) -> Message:
        """Handle regional market analysis requests."""
        regional_data = message.content

        region = regional_data.get("region")
        analysis_type = regional_data.get("analysis_type", "comprehensive")

        if not region:
            return Message(
                sender=self.name,
                receiver=message.sender,
                message_type="error",
                content="Region is required for regional market analysis"
            )

        regional_analysis = await self.analyze_regional_market(region, analysis_type)

        return Message(
            sender=self.name,
            receiver=message.sender,
            message_type="regional_analysis_response",
            content={
                "region": region,
                "analysis_type": analysis_type,
                "regional_analysis": regional_analysis,
                "competitive_landscape": regional_analysis.get("competition_analysis", {}),
                "opportunities": regional_analysis.get("market_opportunities", [])
            }
        )

    async def analyze_crop_market(self, crop_name: str, region: str = None) -> Dict:
        """Analyze market conditions for a specific crop."""
        # Get historical market data
        historical_data = self.db.get_market_trends(crop_name, region, self.price_history_days)

        # Get current market conditions
        current_data = self.get_current_market_data(crop_name, region)

        # Analyze supply and demand
        supply_demand = await self.analyze_supply_demand(crop_name, region)

        # Calculate market indicators
        market_indicators = self.calculate_market_indicators(historical_data, current_data)

        return {
            "crop_name": crop_name,
            "region": region,
            "historical_data": historical_data,
            "current_market": current_data,
            "supply_demand_analysis": supply_demand,
            "market_indicators": market_indicators,
            "last_updated": datetime.now().isoformat()
        }

    def get_current_market_data(self, crop_name: str, region: str = None) -> Dict:
        """Get current market data for a crop."""
        # In a real implementation, this would fetch from external APIs
        # For now, we'll use database data or simulated data

        conn = self.db.get_connection()
        cursor = conn.cursor()

        query = "SELECT * FROM market_data WHERE crop_name = ?"
        params = [crop_name]

        if region:
            query += " AND region = ?"
            params.append(region)

        query += " ORDER BY date_recorded DESC LIMIT 1"

        cursor.execute(query, params)
        row = cursor.fetchone()

        if row:
            return dict(row)
        else:
            # Return simulated current data
            return {
                "crop_name": crop_name,
                "region": region or "General",
                "price_per_kg": 2.50,
                "demand_level": "Medium",
                "supply_level": "Balanced",
                "seasonal_trend": "Stable",
                "date_recorded": date.today().isoformat()
            }

    async def analyze_supply_demand(self, crop_name: str, region: str = None) -> Dict:
        """Analyze supply and demand dynamics."""
        system_message = "You are a market analyst specializing in agricultural commodities."

        prompt = f"""
        Analyze supply and demand dynamics for {crop_name} in {region or 'general market'}.

        Consider:
        1. Current supply levels and trends
        2. Demand patterns and drivers
        3. Seasonal factors
        4. External influences (weather, policy, global markets)
        5. Price elasticity

        Provide analysis in JSON format:
        {{
            "supply_trend": "increasing/decreasing/stable",
            "demand_trend": "increasing/decreasing/stable",
            "supply_demand_balance": "surplus/shortage/balanced",
            "price_sensitivity": "high/medium/low",
            "key_factors": ["factor1", "factor2"],
            "forecast_30_days": "bullish/bearish/neutral"
        }}
        """

        response = await self.call_ai_model(prompt, system_message)
        try:
            return json.loads(response)
        except json.JSONDecodeError:
            return {
                "supply_trend": "stable",
                "demand_trend": "stable",
                "supply_demand_balance": "balanced",
                "price_sensitivity": "medium",
                "key_factors": ["Seasonal patterns", "Weather conditions"],
                "forecast_30_days": "neutral"
            }

    def calculate_market_indicators(self, historical_data: List[Dict],
                                  current_data: Dict) -> Dict:
        """Calculate key market indicators from historical and current data."""
        if not historical_data:
            return {
                "volatility_index": 0.5,
                "trend_direction": "stable",
                "price_momentum": "neutral",
                "market_strength": "moderate"
            }

        # Calculate price volatility
        prices = [item['price_per_kg'] for item in historical_data if item['price_per_kg']]
        if prices:
            avg_price = sum(prices) / len(prices)
            price_variance = sum((p - avg_price) ** 2 for p in prices) / len(prices)
            volatility = (price_variance ** 0.5) / avg_price if avg_price > 0 else 0
        else:
            volatility = 0.5

        # Determine trend direction
        if len(prices) >= 2:
            recent_avg = sum(prices[:7]) / min(7, len(prices))  # Last 7 days
            older_avg = sum(prices[-7:]) / min(7, len(prices))  # Previous 7 days
            trend = "increasing" if recent_avg > older_avg * 1.05 else "decreasing" if recent_avg < older_avg * 0.95 else "stable"
        else:
            trend = "stable"

        return {
            "volatility_index": min(volatility, 1.0),
            "trend_direction": trend,
            "average_price": avg_price if prices else current_data.get('price_per_kg', 0),
            "data_points": len(historical_data),
            "market_strength": "strong" if volatility < 0.2 else "moderate" if volatility < 0.5 else "weak"
        }

    async def generate_personalized_market_insights(self, market_analysis: Dict,
                                                  farmer_profile: Dict) -> Dict:
        """Generate personalized market insights based on farmer profile."""
        system_message = "You are a market strategist for individual farmers."

        prompt = f"""
        Market Analysis: {json.dumps(market_analysis)}
        Farmer Profile: {json.dumps(farmer_profile)}

        Provide personalized market insights considering:
        1. Farmer's risk tolerance and financial goals
        2. Farm size and scale considerations
        3. Local market access and logistics
        4. Diversification opportunities
        5. Timing recommendations for planting/harvesting

        Format as JSON:
        {{
            "risk_assessment": "high/medium/low",
            "recommended_strategy": "description",
            "optimal_timing": "best periods",
            "diversification_suggestions": ["crop1", "crop2"],
            "market_access_recommendations": ["strategy1", "strategy2"]
        }}
        """

        response = await self.call_ai_model(prompt, system_message)
        try:
            return json.loads(response)
        except json.JSONDecodeError:
            return {
                "risk_assessment": "medium",
                "recommended_strategy": "Balanced approach with market monitoring",
                "optimal_timing": "Based on seasonal trends",
                "diversification_suggestions": [],
                "market_access_recommendations": ["Local markets", "Cooperative sales"]
            }

    def generate_market_recommendations(self, market_analysis: Dict) -> List[str]:
        """Generate actionable market recommendations."""
        recommendations = []

        indicators = market_analysis.get('market_indicators', {})

        if indicators.get('trend_direction') == 'increasing':
            recommendations.append("Consider increasing production - prices are trending upward")
        elif indicators.get('trend_direction') == 'decreasing':
            recommendations.append("Monitor prices closely - consider hedging strategies")

        if indicators.get('volatility_index', 0) > 0.5:
            recommendations.append("High market volatility - consider diversification")
        else:
            recommendations.append("Stable market conditions - good for planning")

        supply_demand = market_analysis.get('supply_demand_analysis', {})
        if supply_demand.get('supply_demand_balance') == 'shortage':
            recommendations.append("Potential supply shortage - opportunity for higher prices")
        elif supply_demand.get('supply_demand_balance') == 'surplus':
            recommendations.append("Market oversupply - focus on quality differentiation")

        return recommendations

    def assess_market_risks(self, market_analysis: Dict) -> Dict:
        """Assess market-related risks."""
        indicators = market_analysis.get('market_indicators', {})
        supply_demand = market_analysis.get('supply_demand_analysis', {})

        high_risks = []
        medium_risks = []
        low_risks = []

        # Volatility risk
        if indicators.get('volatility_index', 0) > 0.7:
            high_risks.append("Extreme price volatility")
        elif indicators.get('volatility_index', 0) > 0.4:
            medium_risks.append("Moderate price volatility")

        # Supply/demand risk
        if supply_demand.get('forecast_30_days') in ['bullish', 'bearish']:
            medium_risks.append("Significant market movement expected")

        # Trend risk
        if indicators.get('trend_direction') == 'decreasing':
            medium_risks.append("Downward price trend")

        return {
            "high": high_risks,
            "medium": medium_risks,
            "low": low_risks,
            "overall_risk_level": "high" if high_risks else "medium" if medium_risks else "low"
        }

    async def analyze_market_trends(self, timeframe: int, region: str = None,
                                  crop_categories: List[str] = None) -> Dict:
        """Analyze broader market trends."""
        # This would typically involve complex data analysis
        # For now, providing a structured response

        trends = {
            "timeframe_days": timeframe,
            "region": region,
            "crop_categories": crop_categories or ["all"],
            "price_trends": {},
            "demand_patterns": {},
            "seasonal_factors": {},
            "external_factors": []
        }

        # Get data for specified categories or all crops
        categories_to_analyze = crop_categories if crop_categories else ["vegetables", "grains", "fruits"]

        for category in categories_to_analyze:
            category_trends = await self.analyze_category_trends(category, timeframe, region)
            trends["price_trends"][category] = category_trends

        return trends

    async def analyze_category_trends(self, category: str, timeframe: int,
                                    region: str = None) -> Dict:
        """Analyze trends for a specific crop category."""
        system_message = "You are a commodity market analyst."

        prompt = f"""
        Analyze market trends for {category} category over {timeframe} days in {region or 'general market'}.

        Provide trend analysis including:
        1. Price movements and volatility
        2. Demand patterns
        3. Supply chain factors
        4. Key drivers and external influences

        Format as JSON with trend metrics.
        """

        response = await self.call_ai_model(prompt, system_message)
        try:
            return json.loads(response)
        except json.JSONDecodeError:
            return {
                "trend_direction": "stable",
                "volatility": "moderate",
                "demand_growth": "steady",
                "key_drivers": ["Seasonal demand", "Weather patterns"]
            }

    async def generate_price_forecast(self, crop_name: str, region: str = None,
                                    forecast_period: int = 30) -> Dict:
        """Generate price forecast using AI and historical data."""
        # Get historical data for forecasting
        historical_data = self.db.get_market_trends(crop_name, region, 90)

        system_message = "You are a price forecasting specialist for agricultural commodities."

        prompt = f"""
        Generate price forecast for {crop_name} in {region or 'general market'} for the next {forecast_period} days.

        Historical Data Summary: {len(historical_data)} data points available

        Provide forecast including:
        1. Predicted price range
        2. Confidence intervals
        3. Key influencing factors
        4. Risk factors
        5. Recommended actions

        Format as JSON:
        {{
            "forecasted_price_range": {{"min": 0, "max": 0, "average": 0}},
            "confidence_intervals": {{"80%": {{"min": 0, "max": 0}}, "95%": {{"min": 0, "max": 0}}}},
            "influencing_factors": ["factor1", "factor2"],
            "risk_factors": ["risk1", "risk2"],
            "recommended_actions": ["action1", "action2"]
        }}
        """

        response = await self.call_ai_model(prompt, system_message)
        try:
            forecast = json.loads(response)
        except json.JSONDecodeError:
            forecast = {
                "forecasted_price_range": {"min": 2.0, "max": 3.0, "average": 2.5},
                "confidence_intervals": {"80%": {"min": 2.2, "max": 2.8}, "95%": {"min": 2.0, "max": 3.0}},
                "influencing_factors": ["Seasonal demand", "Weather conditions"],
                "risk_factors": ["Market volatility", "Supply chain disruptions"],
                "recommended_actions": ["Monitor prices weekly", "Consider forward contracts"]
            }

        return forecast

    async def analyze_regional_market(self, region: str, analysis_type: str) -> Dict:
        """Analyze market conditions for a specific region."""
        system_message = "You are a regional market analyst for agriculture."

        prompt = f"""
        Provide comprehensive regional market analysis for {region}.

        Analysis Type: {analysis_type}

        Include:
        1. Regional market characteristics
        2. Competitive landscape
        3. Trade patterns and logistics
        4. Local demand and consumption patterns
        5. Regulatory environment
        6. Infrastructure and technology adoption
        7. Market opportunities and challenges

        Format as detailed JSON analysis.
        """

        response = await self.call_ai_model(prompt, system_message)
        try:
            return json.loads(response)
        except json.JSONDecodeError:
            return {
                "regional_characteristics": f"Analysis for {region}",
                "competition_analysis": {"competition_level": "moderate"},
                "market_opportunities": ["Local niche markets", "Export potential"],
                "challenges": ["Infrastructure limitations", "Market access"]
            }

    def extract_key_trends_insights(self, trends: Dict) -> List[str]:
        """Extract key insights from market trends analysis."""
        insights = []

        price_trends = trends.get('price_trends', {})
        for category, trend_data in price_trends.items():
            if trend_data.get('trend_direction') == 'increasing':
                insights.append(f"{category.title()} prices showing upward trend")
            elif trend_data.get('trend_direction') == 'decreasing':
                insights.append(f"{category.title()} prices declining - monitor closely")

        if not insights:
            insights.append("Market conditions generally stable across categories")

        return insights

    async def perform_task(self, task_data: Dict) -> Dict:
        """Perform market research specific tasks."""
        task_type = task_data.get('task_type', 'general_analysis')

        if task_type == 'market_intelligence':
            return await self.provide_market_intelligence(task_data)
        elif task_type == 'competitive_analysis':
            return await self.perform_competitive_analysis(task_data)
        elif task_type == 'investment_opportunities':
            return await self.identify_investment_opportunities(task_data)
        else:
            return {"error": f"Unknown market research task: {task_type}"}

    async def provide_market_intelligence(self, task_data: Dict) -> Dict:
        """Provide comprehensive market intelligence."""
        focus_area = task_data.get('focus_area', 'general')
        region = task_data.get('region')

        system_message = "You are a senior market intelligence analyst."

        prompt = f"""
        Provide comprehensive market intelligence for agricultural sector.
        Focus Area: {focus_area}
        Region: {region or 'Global'}

        Include:
        1. Market size and growth projections
        2. Key trends and drivers
        3. Competitive landscape
        4. Consumer behavior insights
        5. Technology disruptions
        6. Regulatory developments
        7. Investment opportunities
        """

        intelligence = await self.call_ai_model(prompt, system_message)

        return {
            "focus_area": focus_area,
            "region": region,
            "market_intelligence": intelligence,
            "generated_at": datetime.now().isoformat()
        }

    async def perform_competitive_analysis(self, task_data: Dict) -> Dict:
        """Perform competitive analysis for agricultural markets."""
        market_segment = task_data.get('market_segment')
        region = task_data.get('region')

        system_message = "You are a competitive intelligence specialist."

        prompt = f"""
        Perform competitive analysis for {market_segment} in {region or 'target region'}.

        Analyze:
        1. Key competitors and market share
        2. Competitive advantages and disadvantages
        3. Pricing strategies
        4. Distribution channels
        5. Innovation and technology adoption
        6. Barriers to entry
        7. Strategic recommendations
        """

        analysis = await self.call_ai_model(prompt, system_message)

        return {
            "market_segment": market_segment,
            "region": region,
            "competitive_analysis": analysis,
            "analysis_date": date.today().isoformat()
        }

    async def identify_investment_opportunities(self, task_data: Dict) -> Dict:
        """Identify investment opportunities in agricultural markets."""
        investment_criteria = task_data.get('criteria', {})
        risk_tolerance = task_data.get('risk_tolerance', 'medium')

        system_message = "You are an agricultural investment strategist."

        prompt = f"""
        Identify investment opportunities in sustainable agriculture.

        Investment Criteria: {json.dumps(investment_criteria)}
        Risk Tolerance: {risk_tolerance}

        Focus on:
        1. High-growth market segments
        2. Technology-driven opportunities
        3. Sustainable farming innovations
        4. Value chain optimization
        5. Risk-adjusted returns
        6. Entry strategies and timelines
        """

        opportunities = await self.call_ai_model(prompt, system_message)

        return {
            "investment_criteria": investment_criteria,
            "risk_tolerance": risk_tolerance,
            "investment_opportunities": opportunities,
            "recommendations": "Based on market analysis and growth projections"
        }
