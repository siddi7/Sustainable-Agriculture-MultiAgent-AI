"""
Weather Station Agent
====================

Specialized AI agent that monitors weather conditions, provides forecasts,
and offers weather-based farming recommendations for optimal crop management.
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

class WeatherStationAgent(BaseAgent):
    """AI agent specialized in weather monitoring and agricultural meteorology."""

    def __init__(self, name: str = "weather_station"):
        super().__init__(name, "weather_station")
        self.weather_api_key = CONFIG['api_keys'].get('weather_api')
        self.monitoring_locations = []
        self.alert_thresholds = {
            'temperature': {'min': 5, 'max': 35},
            'rainfall': {'min': 0, 'max': 50},  # mm/day
            'humidity': {'min': 30, 'max': 90},
            'wind_speed': {'max': 25}  # km/h
        }

    async def process_message(self, message: Message) -> Optional[Message]:
        """Process incoming weather-related messages."""
        try:
            if message.message_type == "weather_request":
                return await self.handle_weather_request(message)
            elif message.message_type == "forecast_request":
                return await self.handle_forecast_request(message)
            elif message.message_type == "weather_alert_check":
                return await self.handle_weather_alert_check(message)
            elif message.message_type == "crop_weather_analysis":
                return await self.handle_crop_weather_analysis(message)
            else:
                return await self.handle_general_weather_query(message)
        except Exception as e:
            logger.error(f"Error processing weather message: {e}")
            return Message(
                sender=self.name,
                receiver=message.sender,
                message_type="error",
                content=f"Weather analysis error: {str(e)}"
            )

    async def handle_weather_request(self, message: Message) -> Message:
        """Handle current weather data requests."""
        location = message.content.get("location")
        include_historical = message.content.get("include_historical", False)

        if not location:
            return Message(
                sender=self.name,
                receiver=message.sender,
                message_type="error",
                content="Location is required for weather data"
            )

        # Get current weather
        current_weather = await self.get_current_weather(location)

        # Get historical data if requested
        historical_data = None
        if include_historical:
            historical_data = self.get_historical_weather(location, days=7)

        # Store weather data
        self.store_weather_data(location, current_weather)

        return Message(
            sender=self.name,
            receiver=message.sender,
            message_type="weather_response",
            content={
                "location": location,
                "current_weather": current_weather,
                "historical_data": historical_data,
                "farming_implications": self.analyze_farming_implications(current_weather),
                "recommendations": self.generate_weather_recommendations(current_weather)
            },
            metadata={"data_source": "weather_api", "timestamp": datetime.now().isoformat()}
        )

    async def handle_forecast_request(self, message: Message) -> Message:
        """Handle weather forecast requests."""
        location = message.content.get("location")
        forecast_days = message.content.get("forecast_days", 7)

        if not location:
            return Message(
                sender=self.name,
                receiver=message.sender,
                message_type="error",
                content="Location is required for forecast"
            )

        forecast = await self.get_weather_forecast(location, forecast_days)

        # Analyze forecast for farming
        farming_analysis = self.analyze_forecast_for_farming(forecast)

        return Message(
            sender=self.name,
            receiver=message.sender,
            message_type="forecast_response",
            content={
                "location": location,
                "forecast_days": forecast_days,
                "forecast": forecast,
                "farming_analysis": farming_analysis,
                "risk_assessment": self.assess_forecast_risks(forecast),
                "actionable_insights": farming_analysis.get("actionable_insights", [])
            }
        )

    async def handle_weather_alert_check(self, message: Message) -> Message:
        """Check for weather alerts that may affect farming."""
        locations = message.content.get("locations", [])

        alerts = []
        for location in locations:
            location_alerts = await self.check_weather_alerts(location)
            if location_alerts:
                alerts.extend(location_alerts)

        # Generate alert responses
        alert_responses = self.generate_alert_responses(alerts)

        return Message(
            sender=self.name,
            receiver=message.sender,
            message_type="weather_alerts_response",
            content={
                "monitored_locations": locations,
                "active_alerts": alerts,
                "alert_responses": alert_responses,
                "urgency_level": self.calculate_alert_urgency(alerts)
            }
        )

    async def handle_crop_weather_analysis(self, message: Message) -> Message:
        """Analyze weather conditions specifically for crop requirements."""
        crop_data = message.content

        crop_name = crop_data.get("crop_name")
        location = crop_data.get("location")
        growth_stage = crop_data.get("growth_stage", "general")

        if not crop_name or not location:
            return Message(
                sender=self.name,
                receiver=message.sender,
                message_type="error",
                content="Crop name and location are required for weather analysis"
            )

        # Get current weather
        current_weather = await self.get_current_weather(location)

        # Analyze crop-specific weather requirements
        crop_analysis = await self.analyze_crop_weather_requirements(
            crop_name, current_weather, growth_stage
        )

        return Message(
            sender=self.name,
            receiver=message.sender,
            message_type="crop_weather_analysis_response",
            content={
                "crop_name": crop_name,
                "location": location,
                "growth_stage": growth_stage,
                "current_weather": current_weather,
                "crop_analysis": crop_analysis,
                "recommendations": crop_analysis.get("recommendations", []),
                "risk_factors": crop_analysis.get("risk_factors", [])
            }
        )

    async def get_current_weather(self, location: str) -> Dict:
        """Get current weather data for a location."""
        try:
            # In a real implementation, this would call a weather API
            # For now, simulate weather data
            import random

            weather_data = {
                "location": location,
                "temperature": round(random.uniform(15, 35), 1),
                "humidity": random.randint(40, 80),
                "rainfall": round(random.uniform(0, 10), 1),
                "wind_speed": round(random.uniform(5, 25), 1),
                "wind_direction": random.choice(["N", "NE", "E", "SE", "S", "SW", "W", "NW"]),
                "pressure": random.randint(990, 1030),
                "visibility": random.randint(5, 15),
                "uv_index": random.randint(1, 11),
                "condition": random.choice([
                    "Sunny", "Partly Cloudy", "Cloudy", "Light Rain",
                    "Heavy Rain", "Thunderstorm", "Clear", "Overcast"
                ]),
                "timestamp": datetime.now().isoformat()
            }

            return weather_data

        except Exception as e:
            logger.error(f"Error fetching weather data: {e}")
            return {
                "location": location,
                "error": f"Unable to fetch weather data: {str(e)}",
                "timestamp": datetime.now().isoformat()
            }

    async def get_weather_forecast(self, location: str, days: int) -> Dict:
        """Get weather forecast for specified number of days."""
        try:
            # Simulate forecast data
            import random

            forecast = {
                "location": location,
                "forecast_period_days": days,
                "daily_forecasts": []
            }

            for i in range(days):
                forecast_date = date.today() + timedelta(days=i)
                daily_forecast = {
                    "date": forecast_date.isoformat(),
                    "temperature_max": round(random.uniform(20, 40), 1),
                    "temperature_min": round(random.uniform(10, 25), 1),
                    "humidity": random.randint(40, 80),
                    "rainfall_probability": random.randint(0, 100),
                    "expected_rainfall": round(random.uniform(0, 20), 1),
                    "wind_speed": round(random.uniform(5, 30), 1),
                    "condition": random.choice([
                        "Sunny", "Partly Cloudy", "Cloudy", "Light Rain",
                        "Heavy Rain", "Thunderstorm", "Clear", "Overcast"
                    ])
                }
                forecast["daily_forecasts"].append(daily_forecast)

            return forecast

        except Exception as e:
            logger.error(f"Error fetching forecast: {e}")
            return {
                "location": location,
                "error": f"Unable to fetch forecast: {str(e)}",
                "forecast_period_days": days
            }

    def get_historical_weather(self, location: str, days: int) -> List[Dict]:
        """Get historical weather data."""
        # Query database for historical weather data
        conn = self.db.get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT * FROM weather_data
            WHERE location = ? AND date_recorded >= date('now', '-{} days')
            ORDER BY date_recorded DESC
        """.format(days), (location,))

        return [dict(row) for row in cursor.fetchall()]

    def store_weather_data(self, location: str, weather_data: Dict):
        """Store weather data in database."""
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()

            cursor.execute("""
                INSERT INTO weather_data
                (location, temperature, humidity, rainfall, wind_speed, date_recorded)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                location,
                weather_data.get('temperature'),
                weather_data.get('humidity'),
                weather_data.get('rainfall'),
                weather_data.get('wind_speed'),
                date.today().isoformat()
            ))

            conn.commit()

        except Exception as e:
            logger.error(f"Error storing weather data: {e}")

    def analyze_farming_implications(self, weather_data: Dict) -> Dict:
        """Analyze weather conditions for farming implications."""
        implications = {
            "irrigation_needs": "normal",
            "pest_risk": "low",
            "disease_risk": "low",
            "growth_conditions": "optimal",
            "harvest_conditions": "good",
            "warnings": []
        }

        temp = weather_data.get('temperature', 25)
        humidity = weather_data.get('humidity', 60)
        rainfall = weather_data.get('rainfall', 5)

        # Temperature analysis
        if temp > 35:
            implications["irrigation_needs"] = "high"
            implications["growth_conditions"] = "stressed"
            implications["warnings"].append("High temperature may stress crops")
        elif temp < 10:
            implications["growth_conditions"] = "slowed"
            implications["warnings"].append("Low temperature may slow growth")

        # Humidity analysis
        if humidity > 80:
            implications["disease_risk"] = "high"
            implications["warnings"].append("High humidity increases disease risk")
        elif humidity < 40:
            implications["irrigation_needs"] = "increased"

        # Rainfall analysis
        if rainfall > 15:
            implications["irrigation_needs"] = "reduced"
            implications["warnings"].append("Heavy rainfall - monitor drainage")
        elif rainfall < 2:
            implications["irrigation_needs"] = "increased"

        return implications

    def generate_weather_recommendations(self, weather_data: Dict) -> List[str]:
        """Generate actionable recommendations based on weather conditions."""
        recommendations = []

        implications = self.analyze_farming_implications(weather_data)

        if implications["irrigation_needs"] == "high":
            recommendations.append("Increase irrigation frequency due to high temperatures")
        elif implications["irrigation_needs"] == "reduced":
            recommendations.append("Reduce irrigation - sufficient rainfall expected")

        if implications["disease_risk"] == "high":
            recommendations.append("Monitor crops for fungal diseases - consider preventive spraying")

        if implications["growth_conditions"] == "stressed":
            recommendations.append("Provide shade or misting for heat-sensitive crops")

        if not recommendations:
            recommendations.append("Weather conditions are favorable for normal farming operations")

        return recommendations

    async def check_weather_alerts(self, location: str) -> List[Dict]:
        """Check for weather alerts in a location."""
        # Get current weather
        current_weather = await self.get_current_weather(location)

        alerts = []

        # Check against thresholds
        temp = current_weather.get('temperature')
        if temp and (temp < self.alert_thresholds['temperature']['min'] or
                     temp > self.alert_thresholds['temperature']['max']):
            alerts.append({
                "type": "temperature",
                "severity": "high" if abs(temp - 25) > 15 else "medium",
                "message": f"Temperature alert: {temp}°C",
                "location": location,
                "timestamp": datetime.now().isoformat()
            })

        rainfall = current_weather.get('rainfall')
        if rainfall and rainfall > self.alert_thresholds['rainfall']['max']:
            alerts.append({
                "type": "rainfall",
                "severity": "high",
                "message": f"Heavy rainfall alert: {rainfall}mm",
                "location": location,
                "timestamp": datetime.now().isoformat()
            })

        wind_speed = current_weather.get('wind_speed')
        if wind_speed and wind_speed > self.alert_thresholds['wind_speed']['max']:
            alerts.append({
                "type": "wind",
                "severity": "medium",
                "message": f"High wind alert: {wind_speed} km/h",
                "location": location,
                "timestamp": datetime.now().isoformat()
            })

        return alerts

    def generate_alert_responses(self, alerts: List[Dict]) -> Dict:
        """Generate response recommendations for weather alerts."""
        responses = {
            "immediate_actions": [],
            "preventive_measures": [],
            "monitoring_schedule": "every 2-4 hours",
            "communication_plan": "Notify all field workers"
        }

        for alert in alerts:
            if alert['type'] == 'temperature':
                if 'high' in alert['message'].lower():
                    responses["immediate_actions"].extend([
                        "Activate irrigation systems",
                        "Provide shade for sensitive crops",
                        "Monitor crop stress indicators"
                    ])
                else:
                    responses["immediate_actions"].extend([
                        "Protect crops from frost",
                        "Delay sensitive operations",
                        "Monitor soil temperature"
                    ])

            elif alert['type'] == 'rainfall':
                responses["immediate_actions"].extend([
                    "Check drainage systems",
                    "Monitor soil moisture levels",
                    "Prepare for potential flooding"
                ])

            elif alert['type'] == 'wind':
                responses["immediate_actions"].extend([
                    "Secure loose equipment and structures",
                    "Protect young plants with windbreaks",
                    "Monitor for wind damage"
                ])

        return responses

    def calculate_alert_urgency(self, alerts: List[Dict]) -> str:
        """Calculate overall urgency level from alerts."""
        if not alerts:
            return "low"

        high_severity = sum(1 for alert in alerts if alert.get('severity') == 'high')
        medium_severity = sum(1 for alert in alerts if alert.get('severity') == 'medium')

        if high_severity > 0:
            return "high"
        elif medium_severity > 2:
            return "high"
        elif medium_severity > 0:
            return "medium"
        else:
            return "low"

    def analyze_forecast_for_farming(self, forecast: Dict) -> Dict:
        """Analyze weather forecast specifically for farming decisions."""
        daily_forecasts = forecast.get('daily_forecasts', [])

        analysis = {
            "irrigation_planning": self.plan_irrigation_forecast(daily_forecasts),
            "pest_disease_risk": self.assess_pest_risk_forecast(daily_forecasts),
            "optimal_operations": self.identify_optimal_operations(daily_forecasts),
            "risk_periods": self.identify_risk_periods(daily_forecasts),
            "actionable_insights": []
        }

        # Generate actionable insights
        analysis["actionable_insights"] = self.generate_forecast_insights(analysis)

        return analysis

    def plan_irrigation_forecast(self, daily_forecasts: List[Dict]) -> Dict:
        """Plan irrigation based on forecast."""
        total_rainfall = sum(day.get('expected_rainfall', 0) for day in daily_forecasts)
        high_temp_days = sum(1 for day in daily_forecasts if day.get('temperature_max', 0) > 30)

        if total_rainfall > 50:
            return {"recommendation": "reduce_irrigation", "reason": "sufficient_rainfall"}
        elif high_temp_days > 3:
            return {"recommendation": "increase_irrigation", "reason": "high_temperatures"}
        else:
            return {"recommendation": "normal_irrigation", "reason": "balanced_conditions"}

    def assess_pest_risk_forecast(self, daily_forecasts: List[Dict]) -> Dict:
        """Assess pest and disease risk from forecast."""
        high_humidity_days = sum(1 for day in daily_forecasts if day.get('humidity', 0) > 75)
        rainy_days = sum(1 for day in daily_forecasts if day.get('rainfall_probability', 0) > 60)

        risk_score = (high_humidity_days + rainy_days) / len(daily_forecasts)

        if risk_score > 0.6:
            return {"risk_level": "high", "recommendations": ["Monitor crops daily", "Prepare fungicides"]}
        elif risk_score > 0.3:
            return {"risk_level": "medium", "recommendations": ["Regular scouting", "Preventive measures"]}
        else:
            return {"risk_level": "low", "recommendations": ["Normal monitoring schedule"]}

    def identify_optimal_operations(self, daily_forecasts: List[Dict]) -> List[Dict]:
        """Identify optimal days for farming operations."""
        optimal_days = []

        for i, day in enumerate(daily_forecasts):
            operation_date = date.today() + timedelta(days=i)

            if (day.get('rainfall_probability', 0) < 30 and
                day.get('wind_speed', 0) < 20 and
                15 <= day.get('temperature_max', 0) <= 30):

                optimal_days.append({
                    "date": operation_date.isoformat(),
                    "suitable_operations": ["planting", "spraying", "harvesting"],
                    "confidence": "high"
                })

        return optimal_days

    def identify_risk_periods(self, daily_forecasts: List[Dict]) -> List[Dict]:
        """Identify periods with weather-related risks."""
        risk_periods = []

        for i, day in enumerate(daily_forecasts):
            operation_date = date.today() + timedelta(days=i)
            risks = []

            if day.get('rainfall_probability', 0) > 70:
                risks.append("heavy_rain")
            if day.get('wind_speed', 0) > 25:
                risks.append("high_winds")
            if day.get('temperature_max', 0) > 35:
                risks.append("extreme_heat")

            if risks:
                risk_periods.append({
                    "date": operation_date.isoformat(),
                    "risks": risks,
                    "severity": "high" if len(risks) > 1 else "medium"
                })

        return risk_periods

    def generate_forecast_insights(self, analysis: Dict) -> List[str]:
        """Generate actionable insights from forecast analysis."""
        insights = []

        irrigation = analysis.get('irrigation_planning', {})
        if irrigation.get('recommendation') == 'reduce_irrigation':
            insights.append("Reduce irrigation - sufficient rainfall expected in forecast")
        elif irrigation.get('recommendation') == 'increase_irrigation':
            insights.append("Increase irrigation frequency due to forecasted high temperatures")

        pest_risk = analysis.get('pest_disease_risk', {})
        if pest_risk.get('risk_level') == 'high':
            insights.append("High pest/disease risk forecasted - implement monitoring and preventive measures")

        optimal_days = analysis.get('optimal_operations', [])
        if optimal_days:
            insights.append(f"{len(optimal_days)} optimal days identified for field operations")

        return insights

    async def analyze_crop_weather_requirements(self, crop_name: str,
                                              weather_data: Dict,
                                              growth_stage: str) -> Dict:
        """Analyze weather conditions against specific crop requirements."""
        system_message = "You are an agricultural meteorologist specializing in crop-weather interactions."

        prompt = f"""
        Analyze weather conditions for {crop_name} during {growth_stage} growth stage.

        Current Weather: {json.dumps(weather_data)}

        Evaluate:
        1. Temperature suitability for growth stage
        2. Moisture requirements and current conditions
        3. Potential stress factors
        4. Optimal conditions for this crop
        5. Risk factors and mitigation strategies

        Provide detailed analysis with specific recommendations.
        """

        analysis = await self.call_ai_model(prompt, system_message)

        return {
            "crop_name": crop_name,
            "growth_stage": growth_stage,
            "weather_analysis": analysis,
            "recommendations": self.extract_recommendations_from_analysis(analysis),
            "risk_factors": self.extract_risks_from_analysis(analysis)
        }

    def extract_recommendations_from_analysis(self, analysis: str) -> List[str]:
        """Extract actionable recommendations from AI analysis."""
        # Simple extraction - in real implementation, would use better NLP
        recommendations = []
        lines = analysis.split('\n')

        for line in lines:
            line = line.strip()
            if any(keyword in line.lower() for keyword in ['recommend', 'suggest', 'should', 'consider']):
                if len(line) > 10:  # Filter out very short lines
                    recommendations.append(line)

        return recommendations[:5]  # Limit to top 5 recommendations

    def extract_risks_from_analysis(self, analysis: str) -> List[str]:
        """Extract risk factors from AI analysis."""
        risks = []
        lines = analysis.split('\n')

        for line in lines:
            line = line.strip()
            if any(keyword in line.lower() for keyword in ['risk', 'danger', 'warning', 'concern', 'problem']):
                if len(line) > 10:
                    risks.append(line)

        return risks[:5]

    def assess_forecast_risks(self, forecast: Dict) -> Dict:
        """Assess overall risks from weather forecast."""
        daily_forecasts = forecast.get('daily_forecasts', [])

        risk_levels = {
            'extreme_weather': 0,
            'unfavorable_conditions': 0,
            'optimal_conditions': 0
        }

        for day in daily_forecasts:
            temp_max = day.get('temperature_max', 25)
            rainfall_prob = day.get('rainfall_probability', 50)
            wind_speed = day.get('wind_speed', 15)

            if temp_max > 35 or temp_max < 5 or rainfall_prob > 80 or wind_speed > 30:
                risk_levels['extreme_weather'] += 1
            elif temp_max > 30 or temp_max < 10 or rainfall_prob > 60 or wind_speed > 20:
                risk_levels['unfavorable_conditions'] += 1
            else:
                risk_levels['optimal_conditions'] += 1

        total_days = len(daily_forecasts)
        risk_assessment = {
            'extreme_weather_percentage': (risk_levels['extreme_weather'] / total_days) * 100,
            'unfavorable_conditions_percentage': (risk_levels['unfavorable_conditions'] / total_days) * 100,
            'optimal_conditions_percentage': (risk_levels['optimal_conditions'] / total_days) * 100,
            'overall_risk_level': 'high' if risk_levels['extreme_weather'] > total_days * 0.3 else
                                'medium' if risk_levels['unfavorable_conditions'] > total_days * 0.5 else 'low'
        }

        return risk_assessment

    async def perform_task(self, task_data: Dict) -> Dict:
        """Perform weather station specific tasks."""
        task_type = task_data.get('task_type', 'monitoring')

        if task_type == 'weather_monitoring':
            return await self.perform_weather_monitoring(task_data)
        elif task_type == 'climate_analysis':
            return await self.perform_climate_analysis(task_data)
        elif task_type == 'irrigation_optimization':
            return await self.optimize_irrigation(task_data)
        else:
            return {"error": f"Unknown weather task: {task_type}"}

    async def perform_weather_monitoring(self, task_data: Dict) -> Dict:
        """Perform comprehensive weather monitoring."""
        locations = task_data.get('locations', [])
        monitoring_period = task_data.get('period_hours', 24)

        monitoring_results = {}

        for location in locations:
            # Get current and historical data
            current_weather = await self.get_current_weather(location)
            historical_data = self.get_historical_weather(location, days=7)

            # Check for alerts
            alerts = await self.check_weather_alerts(location)

            monitoring_results[location] = {
                "current_weather": current_weather,
                "historical_trends": self.analyze_weather_trends(historical_data),
                "active_alerts": alerts,
                "recommendations": self.generate_weather_recommendations(current_weather)
            }

        return {
            "monitoring_period_hours": monitoring_period,
            "locations_monitored": locations,
            "monitoring_results": monitoring_results,
            "summary": self.generate_monitoring_summary(monitoring_results)
        }

    def analyze_weather_trends(self, historical_data: List[Dict]) -> Dict:
        """Analyze weather trends from historical data."""
        if not historical_data:
            return {"trend_analysis": "insufficient_data"}

        # Simple trend analysis
        temperatures = [data.get('temperature', 0) for data in historical_data if data.get('temperature')]
        rainfall = [data.get('rainfall', 0) for data in historical_data if data.get('rainfall')]

        trends = {}

        if temperatures:
            temp_trend = "increasing" if temperatures[0] < temperatures[-1] else "decreasing" if temperatures[0] > temperatures[-1] else "stable"
            trends["temperature_trend"] = temp_trend
            trends["avg_temperature"] = sum(temperatures) / len(temperatures)

        if rainfall:
            total_rainfall = sum(rainfall)
            trends["total_rainfall"] = total_rainfall
            trends["rainfall_pattern"] = "wet" if total_rainfall > 50 else "dry"

        return trends

    def generate_monitoring_summary(self, monitoring_results: Dict) -> Dict:
        """Generate summary of monitoring results."""
        total_locations = len(monitoring_results)
        locations_with_alerts = sum(1 for result in monitoring_results.values()
                                   if result.get('active_alerts'))

        return {
            "total_locations": total_locations,
            "locations_with_alerts": locations_with_alerts,
            "alert_percentage": (locations_with_alerts / total_locations) * 100 if total_locations > 0 else 0,
            "overall_status": "critical" if locations_with_alerts > total_locations * 0.5 else
                           "warning" if locations_with_alerts > 0 else "normal"
        }

    async def perform_climate_analysis(self, task_data: Dict) -> Dict:
        """Perform climate analysis for long-term planning."""
        location = task_data.get('location')
        analysis_period = task_data.get('period_years', 5)

        if not location:
            return {"error": "Location required for climate analysis"}

        # Get long-term weather data
        historical_data = self.get_historical_weather(location, days=analysis_period * 365)

        climate_analysis = {
            "location": location,
            "analysis_period_years": analysis_period,
            "climate_patterns": self.analyze_climate_patterns(historical_data),
            "seasonal_variability": self.assess_seasonal_variability(historical_data),
            "climate_risks": self.identify_climate_risks(historical_data),
            "adaptation_strategies": await self.generate_climate_adaptation_strategies(location, historical_data)
        }

        return climate_analysis

    def analyze_climate_patterns(self, historical_data: List[Dict]) -> Dict:
        """Analyze long-term climate patterns."""
        if not historical_data:
            return {"analysis": "insufficient_data"}

        # Group by month for seasonal analysis
        monthly_data = {}
        for data in historical_data:
            try:
                record_date = date.fromisoformat(data.get('date_recorded', ''))
                month = record_date.month

                if month not in monthly_data:
                    monthly_data[month] = []

                monthly_data[month].append(data)
            except:
                continue

        patterns = {}
        for month, data_list in monthly_data.items():
            if data_list:
                avg_temp = sum(d.get('temperature', 0) for d in data_list) / len(data_list)
                total_rainfall = sum(d.get('rainfall', 0) for d in data_list)

                patterns[month] = {
                    "average_temperature": round(avg_temp, 1),
                    "total_rainfall": round(total_rainfall, 1),
                    "data_points": len(data_list)
                }

        return patterns

    def assess_seasonal_variability(self, historical_data: List[Dict]) -> Dict:
        """Assess seasonal variability in weather patterns."""
        # This would involve more sophisticated statistical analysis
        return {
            "temperature_variability": "moderate",
            "rainfall_variability": "high",
            "extreme_weather_frequency": "occasional",
            "seasonal_reliability": "moderate"
        }

    def identify_climate_risks(self, historical_data: List[Dict]) -> List[Dict]:
        """Identify climate-related risks."""
        risks = []

        # Analyze extreme weather events
        extreme_events = self.analyze_extreme_events(historical_data)

        for event_type, frequency in extreme_events.items():
            if frequency > 0.1:  # More than 10% of days
                risks.append({
                    "risk_type": event_type,
                    "frequency": frequency,
                    "severity": "high" if frequency > 0.2 else "medium",
                    "impact": "significant" if frequency > 0.2 else "moderate"
                })

        return risks

    def analyze_extreme_events(self, historical_data: List[Dict]) -> Dict:
        """Analyze frequency of extreme weather events."""
        if not historical_data:
            return {}

        total_days = len(historical_data)
        extreme_counts = {
            'heat_wave': 0,
            'cold_snap': 0,
            'heavy_rain': 0,
            'drought': 0
        }

        for data in historical_data:
            temp = data.get('temperature', 25)
            rainfall = data.get('rainfall', 0)

            if temp > 35:
                extreme_counts['heat_wave'] += 1
            elif temp < 5:
                extreme_counts['cold_snap'] += 1

            if rainfall > 20:
                extreme_counts['heavy_rain'] += 1

        # Calculate drought periods (consecutive low rainfall days)
        # This is a simplified analysis
        drought_periods = self.calculate_drought_periods(historical_data)
        extreme_counts['drought'] = len(drought_periods)

        # Convert to frequency
        return {event: count / total_days for event, count in extreme_counts.items()}

    def calculate_drought_periods(self, historical_data: List[Dict]) -> List[Dict]:
        """Calculate drought periods from rainfall data."""
        drought_periods = []
        current_drought = None

        for data in historical_data:
            rainfall = data.get('rainfall', 0)

            if rainfall < 2:  # Low rainfall threshold
                if current_drought is None:
                    current_drought = {
                        'start_date': data.get('date_recorded'),
                        'duration_days': 1
                    }
                else:
                    current_drought['duration_days'] += 1
            else:
                if current_drought and current_drought['duration_days'] >= 7:  # At least a week
                    current_drought['end_date'] = data.get('date_recorded')
                    drought_periods.append(current_drought)
                current_drought = None

        return drought_periods

    async def generate_climate_adaptation_strategies(self, location: str,
                                                   historical_data: List[Dict]) -> List[str]:
        """Generate climate adaptation strategies."""
        system_message = "You are a climate adaptation specialist for agriculture."

        prompt = f"""
        Based on climate analysis for {location}, generate adaptation strategies for farmers.

        Historical patterns: {len(historical_data)} data points analyzed

        Provide specific, actionable strategies for:
        1. Water management during droughts
        2. Heat stress mitigation
        3. Flood prevention and management
        4. Crop selection for changing climate
        5. Long-term planning and resilience building

        Focus on practical, implementable solutions.
        """

        strategies_text = await self.call_ai_model(prompt, system_message)

        # Split into individual strategies
        strategies = [line.strip() for line in strategies_text.split('\n')
                     if line.strip() and len(line.strip()) > 10]

        return strategies[:8]  # Limit to top 8 strategies

    async def optimize_irrigation(self, task_data: Dict) -> Dict:
        """Optimize irrigation based on weather conditions and crop needs."""
        location = task_data.get('location')
        crop_name = task_data.get('crop_name')
        field_area = task_data.get('field_area', 1)  # hectares
        soil_type = task_data.get('soil_type', 'loam')

        if not location or not crop_name:
            return {"error": "Location and crop name required for irrigation optimization"}

        # Get current weather and forecast
        current_weather = await self.get_current_weather(location)
        forecast = await self.get_weather_forecast(location, 7)

        # Calculate irrigation needs
        irrigation_plan = self.calculate_irrigation_requirements(
            crop_name, current_weather, forecast, field_area, soil_type
        )

        return {
            "location": location,
            "crop_name": crop_name,
            "field_area_hectares": field_area,
            "soil_type": soil_type,
            "current_weather": current_weather,
            "irrigation_plan": irrigation_plan,
            "water_savings_potential": irrigation_plan.get('water_savings_percentage', 0),
            "implementation_schedule": irrigation_plan.get('schedule', [])
        }

    def calculate_irrigation_requirements(self, crop_name: str, current_weather: Dict,
                                        forecast: Dict, field_area: float, soil_type: str) -> Dict:
        """Calculate detailed irrigation requirements."""
        # Base irrigation requirements by crop (mm/day)
        crop_water_needs = {
            'wheat': 4.5,
            'rice': 7.0,
            'corn': 5.5,
            'soybean': 4.0,
            'cotton': 6.0,
            'tomato': 5.0,
            'potato': 4.5,
            'lettuce': 3.5
        }

        base_requirement = crop_water_needs.get(crop_name.lower(), 5.0)

        # Adjust for current weather
        temp = current_weather.get('temperature', 25)
        humidity = current_weather.get('humidity', 60)

        # Temperature adjustment
        temp_factor = 1.0 + (temp - 25) * 0.02  # 2% increase per degree above 25°C

        # Humidity adjustment
        humidity_factor = 1.0 + (70 - humidity) * 0.005  # Adjustment based on humidity deficit

        # Soil type adjustment
        soil_factors = {
            'sand': 1.2,
            'loam': 1.0,
            'clay': 0.8
        }
        soil_factor = soil_factors.get(soil_type.lower(), 1.0)

        # Calculate adjusted requirement
        adjusted_requirement = base_requirement * temp_factor * humidity_factor * soil_factor

        # Check forecast for upcoming rainfall
        daily_forecasts = forecast.get('daily_forecasts', [])
        expected_rainfall = sum(day.get('expected_rainfall', 0) for day in daily_forecasts[:3])  # Next 3 days

        # Adjust for expected rainfall
        rainfall_adjustment = max(0, expected_rainfall - 10) * 0.5  # Reduce irrigation for rainfall > 10mm
        final_requirement = max(0, adjusted_requirement - rainfall_adjustment)

        # Calculate total water needed
        total_water_liters = final_requirement * field_area * 10000  # Convert mm to liters for hectare

        # Generate irrigation schedule
        schedule = self.generate_irrigation_schedule(final_requirement, daily_forecasts)

        return {
            "base_requirement_mm_day": base_requirement,
            "adjusted_requirement_mm_day": round(adjusted_requirement, 2),
            "final_requirement_mm_day": round(final_requirement, 2),
            "total_water_needed_liters_day": round(total_water_liters),
            "expected_rainfall_mm": round(expected_rainfall, 1),
            "water_savings_percentage": round((1 - final_requirement / base_requirement) * 100, 1) if base_requirement > 0 else 0,
            "schedule": schedule,
            "efficiency_recommendations": self.get_irrigation_efficiency_recommendations(soil_type)
        }

    def generate_irrigation_schedule(self, daily_requirement: float,
                                   forecast: List[Dict]) -> List[Dict]:
        """Generate optimal irrigation schedule."""
        schedule = []

        for i, day in enumerate(forecast[:7]):  # Next 7 days
            forecast_date = date.today() + timedelta(days=i)
            rainfall_prob = day.get('rainfall_probability', 0)
            temp_max = day.get('temperature_max', 25)

            # Adjust irrigation based on conditions
            if rainfall_prob > 60:
                irrigation_amount = daily_requirement * 0.3  # Reduce irrigation
                timing = "early_morning"
                reason = "High rainfall probability"
            elif temp_max > 32:
                irrigation_amount = daily_requirement * 1.2  # Increase irrigation
                timing = "early_morning"
                reason = "High temperature"
            else:
                irrigation_amount = daily_requirement
                timing = "early_morning"
                reason = "Optimal conditions"

            schedule.append({
                "date": forecast_date.isoformat(),
                "irrigation_mm": round(irrigation_amount, 2),
                "timing": timing,
                "reason": reason,
                "rainfall_probability": rainfall_prob
            })

        return schedule

    def get_irrigation_efficiency_recommendations(self, soil_type: str) -> List[str]:
        """Get irrigation efficiency recommendations based on soil type."""
        recommendations = [
            "Use drip irrigation for water conservation",
            "Install soil moisture sensors",
            "Monitor weather forecasts for irrigation timing"
        ]

        if soil_type.lower() == 'sand':
            recommendations.extend([
                "Use mulch to reduce evaporation",
                "Irrigate more frequently with smaller amounts"
            ])
        elif soil_type.lower() == 'clay':
            recommendations.extend([
                "Ensure proper drainage to prevent waterlogging",
                "Irrigate less frequently but with larger amounts"
            ])

        return recommendations
