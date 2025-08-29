"""
Water Optimization System
========================

Advanced water management system for optimizing irrigation efficiency,
minimizing water waste, and ensuring sustainable water use in agriculture.
"""

import json
from typing import Dict, List, Optional, Any
from datetime import datetime, date, timedelta
import math
import sys
from pathlib import Path

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from config import CONFIG

class WaterOptimizationSystem:
    """Comprehensive water optimization system for agricultural operations."""

    def __init__(self):
        self.crop_water_requirements = {
            'wheat': {
                'kc_initial': 0.3,
                'kc_mid': 1.15,
                'kc_end': 0.25,
                'total_water_mm': 450,
                'critical_period': 'flowering'
            },
            'rice': {
                'kc_initial': 1.0,
                'kc_mid': 1.2,
                'kc_end': 0.8,
                'total_water_mm': 1200,
                'critical_period': 'reproductive'
            },
            'corn': {
                'kc_initial': 0.3,
                'kc_mid': 1.2,
                'kc_end': 0.35,
                'total_water_mm': 500,
                'critical_period': 'tasseling'
            },
            'soybean': {
                'kc_initial': 0.4,
                'kc_mid': 1.15,
                'kc_end': 0.5,
                'total_water_mm': 450,
                'critical_period': 'flowering'
            },
            'cotton': {
                'kc_initial': 0.35,
                'kc_mid': 0.95,
                'kc_end': 0.65,
                'total_water_mm': 700,
                'critical_period': 'boll_development'
            },
            'tomato': {
                'kc_initial': 0.6,
                'kc_mid': 1.15,
                'kc_end': 0.8,
                'total_water_mm': 600,
                'critical_period': 'fruit_development'
            }
        }

        self.soil_water_holding_capacity = {
            'sand': 50,      # mm/m
            'loamy_sand': 100,
            'sandy_loam': 120,
            'loam': 150,
            'silt_loam': 180,
            'clay_loam': 200,
            'clay': 220
        }

        self.irrigation_efficiency = {
            'flood': 0.6,
            'furrow': 0.7,
            'sprinkler': 0.75,
            'drip': 0.9,
            'micro_sprinkler': 0.85
        }

    def optimize_irrigation_schedule(self, crop_type: str, soil_type: str,
                                   field_area: float, current_weather: Dict,
                                   forecast_weather: List[Dict],
                                   irrigation_system: str = 'drip') -> Dict:
        """Generate optimized irrigation schedule based on crop needs and conditions."""

        if crop_type not in self.crop_water_requirements:
            return {"error": f"Crop type '{crop_type}' not found in database"}

        crop_data = self.crop_water_requirements[crop_type]
        soil_capacity = self.soil_water_holding_capacity.get(soil_type, 150)

        # Calculate daily water requirements
        daily_requirements = self.calculate_daily_water_requirements(
            crop_data, current_weather, forecast_weather, soil_capacity
        )

        # Adjust for irrigation efficiency
        efficiency = self.irrigation_efficiency.get(irrigation_system, 0.8)
        adjusted_requirements = {
            date_str: requirement / efficiency
            for date_str, requirement in daily_requirements.items()
        }

        # Generate irrigation schedule
        irrigation_schedule = self.generate_irrigation_schedule(
            adjusted_requirements, field_area, irrigation_system
        )

        # Calculate water savings and efficiency metrics
        water_metrics = self.calculate_water_efficiency_metrics(
            daily_requirements, adjusted_requirements, field_area
        )

        return {
            'crop_type': crop_type,
            'soil_type': soil_type,
            'field_area_ha': field_area,
            'irrigation_system': irrigation_system,
            'daily_water_requirements': daily_requirements,
            'adjusted_requirements': adjusted_requirements,
            'irrigation_schedule': irrigation_schedule,
            'water_efficiency_metrics': water_metrics,
            'optimization_recommendations': self.get_optimization_recommendations(
                irrigation_system, water_metrics
            ),
            'generated_at': datetime.now().isoformat()
        }

    def calculate_daily_water_requirements(self, crop_data: Dict, current_weather: Dict,
                                         forecast_weather: List[Dict], soil_capacity: float) -> Dict:
        """Calculate daily water requirements based on crop, weather, and soil conditions."""

        requirements = {}
        base_requirement = crop_data['total_water_mm'] / 120  # Approximate daily requirement

        # Current day
        today = date.today()
        et_current = self.calculate_evapotranspiration(current_weather)
        kc_current = self.determine_crop_coefficient(crop_data, 0)  # Assume mid-season

        water_need_current = et_current * kc_current
        requirements[today.isoformat()] = min(water_need_current, soil_capacity)

        # Forecast days
        for i, forecast in enumerate(forecast_weather[:7]):  # Next 7 days
            forecast_date = today + timedelta(days=i+1)
            et_forecast = self.calculate_evapotranspiration(forecast)

            # Adjust crop coefficient based on growth stage
            days_from_planting = i + 1
            kc_forecast = self.determine_crop_coefficient(crop_data, days_from_planting)

            water_need_forecast = et_forecast * kc_forecast
            requirements[forecast_date.isoformat()] = min(water_need_forecast, soil_capacity)

        return requirements

    def calculate_evapotranspiration(self, weather_data: Dict) -> float:
        """Calculate reference evapotranspiration using Hargreaves equation."""
        try:
            temp_max = weather_data.get('temperature_max', weather_data.get('temperature', 25))
            temp_min = weather_data.get('temperature_min', temp_max - 10)
            humidity = weather_data.get('humidity', 60)
            wind_speed = weather_data.get('wind_speed', 2)

            # Simplified Hargreaves equation
            temp_mean = (temp_max + temp_min) / 2
            temp_range = temp_max - temp_min

            # ET = 0.0023 * (T_mean + 17.8) * (T_max - T_min)^0.5 * Ra
            # Ra is extraterrestrial radiation (simplified)
            ra = 15  # Approximate daily Ra in mm

            et = 0.0023 * (temp_mean + 17.8) * math.sqrt(temp_range) * ra

            # Adjust for humidity and wind (simplified)
            et_adjusted = et * (1 - humidity/100) * (1 + wind_speed/10)

            return max(et_adjusted, 0)

        except Exception as e:
            # Fallback to temperature-based estimation
            temp = weather_data.get('temperature', 25)
            return max(0.1 * temp - 1, 0)  # Simple linear relationship

    def determine_crop_coefficient(self, crop_data: Dict, days_from_planting: int) -> float:
        """Determine crop coefficient based on growth stage."""
        # Simplified growth stage determination
        if days_from_planting < 30:
            return crop_data['kc_initial']
        elif days_from_planting < 90:
            return crop_data['kc_mid']
        else:
            return crop_data['kc_end']

    def generate_irrigation_schedule(self, water_requirements: Dict, field_area: float,
                                   irrigation_system: str) -> List[Dict]:
        """Generate detailed irrigation schedule."""

        schedule = []
        cumulative_deficit = 0
        max_daily_deficit = 25  # mm, maximum allowable soil water deficit

        for date_str, requirement in water_requirements.items():
            # Calculate water deficit
            deficit = requirement
            cumulative_deficit += deficit

            # Determine if irrigation is needed
            if cumulative_deficit >= max_daily_deficit:
                irrigation_amount = cumulative_deficit
                irrigation_duration = self.calculate_irrigation_duration(
                    irrigation_amount, field_area, irrigation_system
                )

                schedule_entry = {
                    'date': date_str,
                    'water_requirement_mm': round(requirement, 2),
                    'cumulative_deficit_mm': round(cumulative_deficit, 2),
                    'irrigation_amount_mm': round(irrigation_amount, 2),
                    'irrigation_duration_hours': round(irrigation_duration, 2),
                    'irrigation_method': irrigation_system,
                    'priority': 'high' if cumulative_deficit > 40 else 'normal'
                }

                schedule.append(schedule_entry)
                cumulative_deficit = 0  # Reset after irrigation

        return schedule

    def calculate_irrigation_duration(self, irrigation_amount: float, field_area: float,
                                    irrigation_system: str) -> float:
        """Calculate irrigation duration based on system capacity."""

        # Typical application rates (mm/hour)
        application_rates = {
            'flood': 20,
            'furrow': 15,
            'sprinkler': 10,
            'drip': 5,
            'micro_sprinkler': 8
        }

        rate = application_rates.get(irrigation_system, 10)
        duration = irrigation_amount / rate

        return duration

    def calculate_water_efficiency_metrics(self, raw_requirements: Dict,
                                         adjusted_requirements: Dict,
                                         field_area: float) -> Dict:
        """Calculate water efficiency and savings metrics."""

        total_raw_water = sum(raw_requirements.values()) * field_area * 10  # Convert to liters
        total_adjusted_water = sum(adjusted_requirements.values()) * field_area * 10

        water_savings = total_raw_water - total_adjusted_water
        savings_percentage = (water_savings / total_raw_water * 100) if total_raw_water > 0 else 0

        return {
            'total_raw_water_liters': round(total_raw_water, 2),
            'total_adjusted_water_liters': round(total_adjusted_water, 2),
            'water_savings_liters': round(water_savings, 2),
            'savings_percentage': round(savings_percentage, 2),
            'water_productivity_liters_per_ha': round(total_adjusted_water / field_area, 2),
            'irrigation_efficiency_rating': self.get_efficiency_rating(savings_percentage)
        }

    def get_efficiency_rating(self, savings_percentage: float) -> str:
        """Get efficiency rating based on water savings."""
        if savings_percentage >= 30:
            return 'Excellent'
        elif savings_percentage >= 20:
            return 'Very Good'
        elif savings_percentage >= 10:
            return 'Good'
        elif savings_percentage >= 0:
            return 'Fair'
        else:
            return 'Poor'

    def get_optimization_recommendations(self, current_system: str, metrics: Dict) -> List[Dict]:
        """Get recommendations for optimizing water use."""

        recommendations = []

        savings_percentage = metrics.get('savings_percentage', 0)

        if savings_percentage < 20:
            if current_system != 'drip':
                recommendations.append({
                    'type': 'system_upgrade',
                    'recommendation': 'Consider upgrading to drip irrigation system',
                    'expected_savings': '30-50%',
                    'priority': 'high',
                    'cost_category': 'high'
                })

            recommendations.append({
                'type': 'monitoring',
                'recommendation': 'Install soil moisture sensors for precision irrigation',
                'expected_savings': '15-25%',
                'priority': 'medium',
                'cost_category': 'medium'
            })

        if savings_percentage < 10:
            recommendations.append({
                'type': 'practices',
                'recommendation': 'Implement deficit irrigation during non-critical growth stages',
                'expected_savings': '20-30%',
                'priority': 'medium',
                'cost_category': 'low'
            })

        recommendations.append({
            'type': 'maintenance',
            'recommendation': 'Regular maintenance of irrigation system to prevent leaks',
            'expected_savings': '5-10%',
            'priority': 'low',
            'cost_category': 'low'
        })

        return recommendations

    def monitor_water_usage(self, field_data: Dict, sensor_data: Dict = None) -> Dict:
        """Monitor actual water usage and compare with optimal requirements."""

        crop_type = field_data.get('crop_type')
        soil_type = field_data.get('soil_type', 'loam')
        field_area = field_data.get('field_area', 1)

        # Get current weather (would typically come from weather station)
        current_weather = sensor_data.get('weather', {}) if sensor_data else {}

        # Calculate optimal requirements
        optimal_requirements = self.calculate_daily_water_requirements(
            self.crop_water_requirements.get(crop_type, {}),
            current_weather,
            [],
            self.soil_water_holding_capacity.get(soil_type, 150)
        )

        # Get actual usage (from sensors or estimates)
        actual_usage = sensor_data.get('actual_usage', 0) if sensor_data else 0

        # Calculate variance
        optimal_today = list(optimal_requirements.values())[0] if optimal_requirements else 0
        variance = actual_usage - optimal_today
        variance_percentage = (variance / optimal_today * 100) if optimal_today > 0 else 0

        status = 'optimal' if abs(variance_percentage) <= 10 else 'over_watering' if variance_percentage > 10 else 'under_watering'

        return {
            'field_id': field_data.get('field_id'),
            'monitoring_date': datetime.now().isoformat(),
            'optimal_requirement_mm': round(optimal_today, 2),
            'actual_usage_mm': round(actual_usage, 2),
            'variance_mm': round(variance, 2),
            'variance_percentage': round(variance_percentage, 2),
            'status': status,
            'alerts': self.generate_water_alerts(status, variance_percentage),
            'recommendations': self.get_monitoring_recommendations(status)
        }

    def generate_water_alerts(self, status: str, variance_percentage: float) -> List[str]:
        """Generate alerts based on water usage monitoring."""

        alerts = []

        if status == 'over_watering':
            alerts.append(f"Over-watering detected: {abs(variance_percentage):.1f}% above optimal")
            if variance_percentage > 25:
                alerts.append("CRITICAL: Excessive water usage may cause waterlogging")

        elif status == 'under_watering':
            alerts.append(f"Under-watering detected: {abs(variance_percentage):.1f}% below optimal")
            if variance_percentage < -25:
                alerts.append("CRITICAL: Water stress may affect crop yield")

        if abs(variance_percentage) > 30:
            alerts.append("RECOMMENDATION: Review irrigation system settings")

        return alerts

    def get_monitoring_recommendations(self, status: str) -> List[str]:
        """Get recommendations based on monitoring status."""

        recommendations = {
            'over_watering': [
                "Reduce irrigation duration",
                "Check for system leaks",
                "Adjust irrigation schedule based on weather forecast",
                "Implement soil moisture-based irrigation control"
            ],
            'under_watering': [
                "Increase irrigation frequency",
                "Check system pressure and nozzle performance",
                "Verify soil moisture levels",
                "Consider supplemental irrigation"
            ],
            'optimal': [
                "Continue current irrigation practices",
                "Monitor weather forecasts for adjustments",
                "Regular system maintenance",
                "Track crop response to irrigation"
            ]
        }

        return recommendations.get(status, [])

    def analyze_water_stress(self, crop_data: Dict, soil_moisture: float,
                           weather_data: Dict) -> Dict:
        """Analyze crop water stress levels."""

        crop_type = crop_data.get('crop_type')
        crop_info = self.crop_water_requirements.get(crop_type, {})

        # Calculate water stress index
        field_capacity = self.soil_water_holding_capacity.get(crop_data.get('soil_type', 'loam'), 150)
        wilting_point = field_capacity * 0.5  # Approximate

        if soil_moisture >= field_capacity * 0.8:
            stress_level = 'no_stress'
            stress_index = 0
        elif soil_moisture >= field_capacity * 0.6:
            stress_level = 'mild_stress'
            stress_index = 0.3
        elif soil_moisture >= wilting_point:
            stress_level = 'moderate_stress'
            stress_index = 0.6
        else:
            stress_level = 'severe_stress'
            stress_index = 1.0

        # Calculate potential yield impact
        yield_impact = self.calculate_yield_impact(stress_index, crop_info.get('critical_period', ''))

        return {
            'crop_type': crop_type,
            'soil_moisture_mm': soil_moisture,
            'field_capacity_mm': field_capacity,
            'stress_level': stress_level,
            'stress_index': stress_index,
            'potential_yield_impact': yield_impact,
            'recommended_actions': self.get_stress_mitigation_actions(stress_level),
            'monitoring_frequency': self.get_stress_monitoring_frequency(stress_level)
        }

    def calculate_yield_impact(self, stress_index: float, critical_period: str) -> Dict:
        """Calculate potential yield impact from water stress."""

        if critical_period == 'flowering':
            impact_multiplier = 2.0
        elif critical_period == 'grain_filling':
            impact_multiplier = 1.5
        else:
            impact_multiplier = 1.0

        yield_loss_percentage = stress_index * 30 * impact_multiplier  # Up to 30% loss per stress unit

        return {
            'yield_loss_percentage': round(min(yield_loss_percentage, 60), 1),
            'critical_period': critical_period,
            'impact_severity': 'high' if yield_loss_percentage > 30 else 'medium' if yield_loss_percentage > 15 else 'low'
        }

    def get_stress_mitigation_actions(self, stress_level: str) -> List[str]:
        """Get actions to mitigate water stress."""

        actions = {
            'no_stress': [
                "Continue monitoring soil moisture",
                "Maintain current irrigation schedule"
            ],
            'mild_stress': [
                "Increase irrigation frequency slightly",
                "Monitor crop response closely",
                "Check soil moisture sensors calibration"
            ],
            'moderate_stress': [
                "Implement immediate irrigation",
                "Reduce plant density if necessary",
                "Apply anti-transpirants if available",
                "Monitor for pest/disease outbreaks"
            ],
            'severe_stress': [
                "Immediate emergency irrigation",
                "Assess crop damage",
                "Consider crop insurance claims",
                "Plan for replanting if necessary"
            ]
        }

        return actions.get(stress_level, [])

    def get_stress_monitoring_frequency(self, stress_level: str) -> str:
        """Get recommended monitoring frequency based on stress level."""

        frequencies = {
            'no_stress': 'weekly',
            'mild_stress': 'every 2-3 days',
            'moderate_stress': 'daily',
            'severe_stress': 'multiple times daily'
        }

        return frequencies.get(stress_level, 'weekly')

    def optimize_water_distribution(self, fields_data: List[Dict],
                                  total_water_available: float) -> Dict:
        """Optimize water distribution across multiple fields."""

        if not fields_data:
            return {"error": "No field data provided"}

        # Calculate priority scores for each field
        field_priorities = []
        total_priority_weight = 0

        for field in fields_data:
            priority_score = self.calculate_field_priority(field)
            field_priorities.append({
                'field_id': field.get('field_id'),
                'crop_type': field.get('crop_type'),
                'area': field.get('area', 1),
                'priority_score': priority_score,
                'water_requirement': field.get('water_requirement', 0)
            })
            total_priority_weight += priority_score

        # Allocate water based on priorities
        water_allocation = []
        total_allocated = 0

        for field in field_priorities:
            if total_priority_weight > 0:
                allocation_percentage = field['priority_score'] / total_priority_weight
            else:
                allocation_percentage = 1 / len(field_priorities)

            allocated_water = min(
                total_water_available * allocation_percentage,
                field['water_requirement']
            )

            water_allocation.append({
                'field_id': field['field_id'],
                'allocated_water_mm': round(allocated_water, 2),
                'allocation_percentage': round(allocation_percentage * 100, 1),
                'priority_score': field['priority_score'],
                'deficit': round(max(0, field['water_requirement'] - allocated_water), 2)
            })

            total_allocated += allocated_water

        return {
            'total_water_available_mm': total_water_available,
            'total_allocated_mm': round(total_allocated, 2),
            'unallocated_water_mm': round(max(0, total_water_available - total_allocated), 2),
            'water_allocation': water_allocation,
            'optimization_efficiency': round((total_allocated / total_water_available * 100), 1) if total_water_available > 0 else 0,
            'fields_with_deficit': len([f for f in water_allocation if f['deficit'] > 0])
        }

    def calculate_field_priority(self, field_data: Dict) -> float:
        """Calculate priority score for water allocation."""

        priority_factors = {
            'crop_value': field_data.get('crop_value_per_ha', 1000) / 1000,  # Normalize
            'growth_stage_importance': self.get_growth_stage_priority(field_data.get('growth_stage', 'vegetative')),
            'soil_moisture_deficit': max(0, 100 - field_data.get('soil_moisture_percentage', 50)) / 100,
            'yield_potential': field_data.get('yield_potential_index', 0.8),
            'water_efficiency': field_data.get('irrigation_efficiency', 0.8)
        }

        # Weighted priority score
        weights = {
            'crop_value': 0.3,
            'growth_stage_importance': 0.3,
            'soil_moisture_deficit': 0.25,
            'yield_potential': 0.1,
            'water_efficiency': 0.05
        }

        priority_score = sum(
            factor * weights[name]
            for name, factor in priority_factors.items()
        )

        return round(priority_score, 2)

    def get_growth_stage_priority(self, growth_stage: str) -> float:
        """Get priority weight based on crop growth stage."""

        priorities = {
            'germination': 1.0,
            'vegetative': 0.7,
            'flowering': 1.0,
            'fruit_development': 0.9,
            'grain_filling': 0.8,
            'maturation': 0.6,
            'harvest': 0.5
        }

        return priorities.get(growth_stage.lower(), 0.7)

    def generate_water_management_report(self, fields_data: List[Dict],
                                       water_usage_data: Dict,
                                       weather_forecast: List[Dict]) -> Dict:
        """Generate comprehensive water management report."""

        total_field_area = sum(field.get('area', 0) for field in fields_data)

        # Analyze water usage patterns
        usage_analysis = self.analyze_water_usage_patterns(water_usage_data)

        # Forecast water requirements
        forecast_requirements = self.forecast_water_requirements(fields_data, weather_forecast)

        # Calculate efficiency metrics
        efficiency_metrics = self.calculate_overall_efficiency(water_usage_data, forecast_requirements)

        # Generate recommendations
        recommendations = self.generate_water_management_recommendations(
            usage_analysis, efficiency_metrics, forecast_requirements
        )

        return {
            'report_period': f"{date.today().isoformat()} to {(date.today() + timedelta(days=30)).isoformat()}",
            'total_field_area_ha': total_field_area,
            'number_of_fields': len(fields_data),
            'water_usage_analysis': usage_analysis,
            'forecast_requirements': forecast_requirements,
            'efficiency_metrics': efficiency_metrics,
            'recommendations': recommendations,
            'alerts': self.generate_water_management_alerts(efficiency_metrics),
            'generated_at': datetime.now().isoformat()
        }

    def analyze_water_usage_patterns(self, water_usage_data: Dict) -> Dict:
        """Analyze water usage patterns across the farm."""

        total_usage = water_usage_data.get('total_usage_liters', 0)
        usage_by_field = water_usage_data.get('usage_by_field', {})
        usage_by_crop = water_usage_data.get('usage_by_crop', {})

        # Calculate efficiency ratios
        avg_usage_per_ha = total_usage / max(1, sum(usage_by_field.values()))

        return {
            'total_usage_liters': total_usage,
            'average_usage_per_hectare': round(avg_usage_per_ha, 2),
            'usage_by_field': usage_by_field,
            'usage_by_crop': usage_by_crop,
            'peak_usage_period': self.identify_peak_usage_period(water_usage_data),
            'usage_trend': self.analyze_usage_trend(water_usage_data)
        }

    def forecast_water_requirements(self, fields_data: List[Dict],
                                  weather_forecast: List[Dict]) -> Dict:
        """Forecast water requirements for upcoming period."""

        forecast_requirements = {}
        total_forecast = 0

        for field in fields_data:
            crop_type = field.get('crop_type')
            field_area = field.get('area', 1)

            if crop_type in self.crop_water_requirements:
                # Calculate forecasted requirements
                forecasted = sum(
                    self.calculate_evapotranspiration(day) *
                    self.determine_crop_coefficient(self.crop_water_requirements[crop_type], i)
                    for i, day in enumerate(weather_forecast)
                )

                forecast_requirements[field.get('field_id', f'field_{len(forecast_requirements)}')] = {
                    'crop_type': crop_type,
                    'field_area_ha': field_area,
                    'forecasted_requirement_mm': round(forecasted, 2),
                    'forecasted_requirement_liters': round(forecasted * field_area * 10, 2)
                }

                total_forecast += forecasted * field_area * 10

        return {
            'field_forecasts': forecast_requirements,
            'total_forecast_liters': round(total_forecast, 2),
            'forecast_period_days': len(weather_forecast),
            'high_demand_periods': self.identify_high_demand_periods(weather_forecast)
        }

    def calculate_overall_efficiency(self, usage_data: Dict, forecast_data: Dict) -> Dict:
        """Calculate overall water use efficiency."""

        actual_usage = usage_data.get('total_usage_liters', 0)
        forecasted_usage = forecast_data.get('total_forecast_liters', 0)

        if forecasted_usage > 0:
            efficiency_ratio = actual_usage / forecasted_usage
        else:
            efficiency_ratio = 1.0

        efficiency_percentage = min(100, efficiency_ratio * 100)

        return {
            'actual_usage_liters': actual_usage,
            'forecasted_usage_liters': forecasted_usage,
            'efficiency_ratio': round(efficiency_ratio, 2),
            'efficiency_percentage': round(efficiency_percentage, 1),
            'efficiency_rating': self.get_efficiency_rating(efficiency_percentage),
            'potential_savings_liters': round(max(0, forecasted_usage - actual_usage), 2)
        }

    def generate_water_management_recommendations(self, usage_analysis: Dict,
                                                efficiency_metrics: Dict,
                                                forecast_data: Dict) -> List[Dict]:
        """Generate comprehensive water management recommendations."""

        recommendations = []

        efficiency_rating = efficiency_metrics.get('efficiency_rating', 'Fair')

        if efficiency_rating in ['Poor', 'Fair']:
            recommendations.extend([
                {
                    'category': 'system_upgrade',
                    'recommendation': 'Upgrade to more efficient irrigation systems (drip or micro-sprinkler)',
                    'priority': 'high',
                    'expected_benefit': '30-50% water savings',
                    'implementation_cost': 'High'
                },
                {
                    'category': 'monitoring',
                    'recommendation': 'Install comprehensive soil moisture monitoring system',
                    'priority': 'high',
                    'expected_benefit': '20-30% improved efficiency',
                    'implementation_cost': 'Medium'
                }
            ])

        # Add forecast-based recommendations
        high_demand_periods = forecast_data.get('high_demand_periods', [])
        if high_demand_periods:
            recommendations.append({
                'category': 'planning',
                'recommendation': f'Prepare for high water demand during {", ".join(high_demand_periods)}',
                'priority': 'medium',
                'expected_benefit': 'Prevent water stress during critical periods',
                'implementation_cost': 'Low'
            })

        # Add usage pattern recommendations
        peak_period = usage_analysis.get('peak_usage_period')
        if peak_period:
            recommendations.append({
                'category': 'scheduling',
                'recommendation': f'Optimize irrigation scheduling to avoid peak demand during {peak_period}',
                'priority': 'medium',
                'expected_benefit': 'Reduced system pressure and energy costs',
                'implementation_cost': 'Low'
            })

        return recommendations

    def generate_water_management_alerts(self, efficiency_metrics: Dict) -> List[str]:
        """Generate alerts for water management issues."""

        alerts = []
        efficiency_percentage = efficiency_metrics.get('efficiency_percentage', 100)

        if efficiency_percentage < 60:
            alerts.append("CRITICAL: Water use efficiency is below 60% - immediate action required")

        if efficiency_percentage < 75:
            alerts.append("WARNING: Water use efficiency below optimal levels")

        potential_savings = efficiency_metrics.get('potential_savings_liters', 0)
        if potential_savings > 10000:  # 10,000 liters
            alerts.append(f"OPPORTUNITY: Potential water savings of {potential_savings:,} liters identified")

        return alerts

    def identify_peak_usage_period(self, water_usage_data: Dict) -> str:
        """Identify peak water usage period."""
        # Simplified - would analyze actual usage patterns
        return "mid-morning to early afternoon"

    def analyze_usage_trend(self, water_usage_data: Dict) -> str:
        """Analyze water usage trend."""
        # Simplified trend analysis
        return "stable with seasonal variations"

    def identify_high_demand_periods(self, weather_forecast: List[Dict]) -> List[str]:
        """Identify periods of high water demand from weather forecast."""
        high_demand_periods = []

        for i, day in enumerate(weather_forecast):
            temp_max = day.get('temperature_max', 25)
            humidity = day.get('humidity', 60)

            if temp_max > 30 and humidity < 50:
                period = f"Day {i+1}"
                high_demand_periods.append(period)

        return high_demand_periods[:3]  # Top 3 periods
