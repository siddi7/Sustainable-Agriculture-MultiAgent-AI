"""
Soil Health Monitoring System
============================

Advanced soil health assessment and monitoring system that tracks soil quality,
provides recommendations for soil improvement, and predicts soil health trends.
"""

import json
from typing import Dict, List, Optional, Any
from datetime import datetime, date, timedelta
import statistics
import sys
from pathlib import Path

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from config import CONFIG

class SoilHealthMonitor:
    """Comprehensive soil health monitoring and assessment system."""

    def __init__(self):
        self.soil_parameters = {
            'physical': ['bulk_density', 'porosity', 'aggregation', 'structure'],
            'chemical': ['ph', 'organic_matter', 'nutrients', 'salinity', 'cec'],
            'biological': ['microbial_biomass', 'enzyme_activity', 'earthworms', 'mycorrhiza']
        }

        self.optimal_ranges = {
            'ph': {'min': 6.0, 'max': 7.5, 'optimal': 6.5},
            'organic_matter': {'min': 3.0, 'max': 6.0, 'optimal': 4.5},
            'bulk_density': {'min': 1.0, 'max': 1.6, 'optimal': 1.3},
            'porosity': {'min': 40, 'max': 60, 'optimal': 50},
            'microbial_biomass': {'min': 200, 'max': 800, 'optimal': 500},
            'nitrogen': {'min': 20, 'max': 50, 'optimal': 35},
            'phosphorus': {'min': 15, 'max': 30, 'optimal': 22},
            'potassium': {'min': 100, 'max': 200, 'optimal': 150}
        }

        self.health_indicators = {
            'excellent': {'min_score': 85, 'description': 'Optimal soil conditions'},
            'good': {'min_score': 70, 'max_score': 84, 'description': 'Good soil health with minor issues'},
            'fair': {'min_score': 55, 'max_score': 69, 'description': 'Average soil health needing improvement'},
            'poor': {'min_score': 40, 'max_score': 54, 'description': 'Poor soil health requiring intervention'},
            'critical': {'max_score': 39, 'description': 'Critical soil health issues'}
        }

    def assess_soil_health(self, soil_tests: Dict, field_history: Dict = None,
                          environmental_factors: Dict = None) -> Dict:
        """Perform comprehensive soil health assessment."""

        assessment = {
            'assessment_date': datetime.now().isoformat(),
            'soil_parameters': soil_tests,
            'health_scores': {},
            'overall_health_score': 0,
            'health_rating': '',
            'limiting_factors': [],
            'recommendations': [],
            'improvement_plan': {},
            'monitoring_schedule': {}
        }

        # Calculate individual parameter scores
        assessment['health_scores'] = self.calculate_parameter_scores(soil_tests)

        # Calculate overall health score
        assessment['overall_health_score'] = self.calculate_overall_score(assessment['health_scores'])

        # Determine health rating
        assessment['health_rating'] = self.determine_health_rating(assessment['overall_health_score'])

        # Identify limiting factors
        assessment['limiting_factors'] = self.identify_limiting_factors(assessment['health_scores'])

        # Generate recommendations
        assessment['recommendations'] = self.generate_soil_recommendations(
            assessment['limiting_factors'], soil_tests, field_history
        )

        # Create improvement plan
        assessment['improvement_plan'] = self.create_improvement_plan(
            assessment['recommendations'], assessment['health_rating']
        )

        # Set monitoring schedule
        assessment['monitoring_schedule'] = self.create_monitoring_schedule(assessment['health_rating'])

        # Add trend analysis if historical data available
        if field_history:
            assessment['trend_analysis'] = self.analyze_soil_trends(field_history, soil_tests)

        # Add environmental correlations
        if environmental_factors:
            assessment['environmental_impacts'] = self.assess_environmental_impacts(
                soil_tests, environmental_factors
            )

        return assessment

    def calculate_parameter_scores(self, soil_tests: Dict) -> Dict:
        """Calculate health scores for individual soil parameters."""

        scores = {}

        for parameter, value in soil_tests.items():
            if parameter in self.optimal_ranges:
                optimal_info = self.optimal_ranges[parameter]
                score = self.calculate_parameter_score(value, optimal_info)
                scores[parameter] = {
                    'value': value,
                    'score': score,
                    'rating': self.get_parameter_rating(score),
                    'optimal_range': f"{optimal_info['min']}-{optimal_info['max']}",
                    'optimal_value': optimal_info['optimal']
                }
            else:
                scores[parameter] = {
                    'value': value,
                    'score': 75,  # Neutral score for unclassified parameters
                    'rating': 'unknown',
                    'optimal_range': 'unknown',
                    'optimal_value': 'unknown'
                }

        return scores

    def calculate_parameter_score(self, value: float, optimal_info: Dict) -> float:
        """Calculate score for a specific soil parameter."""

        optimal = optimal_info['optimal']
        min_val = optimal_info['min']
        max_val = optimal_info['max']

        if min_val <= value <= max_val:
            # Within optimal range
            if value == optimal:
                return 100.0
            else:
                # Calculate distance from optimal
                distance_from_optimal = abs(value - optimal)
                max_distance = max(optimal - min_val, max_val - optimal)
                score_reduction = (distance_from_optimal / max_distance) * 20  # Max 20 point reduction
                return max(80.0, 100.0 - score_reduction)
        else:
            # Outside optimal range
            if value < min_val:
                deviation = (min_val - value) / min_val
            else:
                deviation = (value - max_val) / max_val

            # Exponential penalty for being outside range
            penalty = min(60.0, deviation * 100)
            return max(0.0, 100.0 - penalty)

    def get_parameter_rating(self, score: float) -> str:
        """Get rating for parameter score."""

        if score >= 90:
            return 'excellent'
        elif score >= 80:
            return 'good'
        elif score >= 70:
            return 'fair'
        elif score >= 60:
            return 'poor'
        else:
            return 'critical'

    def calculate_overall_score(self, parameter_scores: Dict) -> float:
        """Calculate overall soil health score."""

        if not parameter_scores:
            return 0.0

        # Weight different parameter types
        weights = {
            'ph': 0.15,
            'organic_matter': 0.20,
            'bulk_density': 0.10,
            'porosity': 0.10,
            'microbial_biomass': 0.15,
            'nitrogen': 0.10,
            'phosphorus': 0.10,
            'potassium': 0.10
        }

        total_weight = 0
        weighted_sum = 0

        for parameter, info in parameter_scores.items():
            weight = weights.get(parameter, 0.05)  # Default weight for unknown parameters
            weighted_sum += info['score'] * weight
            total_weight += weight

        if total_weight == 0:
            return 0.0

        return round(weighted_sum / total_weight, 1)

    def determine_health_rating(self, overall_score: float) -> str:
        """Determine overall soil health rating."""

        for rating, criteria in self.health_indicators.items():
            min_score = criteria.get('min_score', 0)
            max_score = criteria.get('max_score', 100)

            if 'max_score' in criteria:
                if min_score <= overall_score <= max_score:
                    return rating
            else:
                if overall_score >= min_score:
                    return rating

        return 'unknown'

    def identify_limiting_factors(self, parameter_scores: Dict) -> List[Dict]:
        """Identify parameters that are limiting soil health."""

        limiting_factors = []

        for parameter, info in parameter_scores.items():
            if info['score'] < 70:  # Consider scores below 70 as limiting
                limiting_factors.append({
                    'parameter': parameter,
                    'current_value': info['value'],
                    'score': info['score'],
                    'rating': info['rating'],
                    'optimal_range': info['optimal_range'],
                    'severity': 'critical' if info['score'] < 50 else 'moderate' if info['score'] < 60 else 'mild'
                })

        # Sort by severity and score
        severity_order = {'critical': 0, 'moderate': 1, 'mild': 2}
        limiting_factors.sort(key=lambda x: (severity_order.get(x['severity'], 3), x['score']))

        return limiting_factors

    def generate_soil_recommendations(self, limiting_factors: List[Dict],
                                    soil_tests: Dict, field_history: Dict = None) -> List[Dict]:
        """Generate specific recommendations for soil improvement."""

        recommendations = []

        for factor in limiting_factors:
            parameter = factor['parameter']
            severity = factor['severity']

            rec = self.get_parameter_recommendation(parameter, factor, soil_tests, severity)
            if rec:
                recommendations.append(rec)

        # Add general recommendations based on field history
        if field_history:
            history_based_recs = self.get_history_based_recommendations(field_history, soil_tests)
            recommendations.extend(history_based_recs)

        # Prioritize recommendations
        recommendations.sort(key=lambda x: self.get_recommendation_priority(x))

        return recommendations[:8]  # Limit to top 8 recommendations

    def get_parameter_recommendation(self, parameter: str, factor: Dict,
                                   soil_tests: Dict, severity: str) -> Dict:
        """Get specific recommendation for a soil parameter."""

        recommendations_db = {
            'ph': {
                'critical': {
                    'action': 'Immediate pH correction required',
                    'treatment': 'Apply lime (for acidic soil) or sulfur (for alkaline soil)',
                    'amount': 'Based on soil test recommendations',
                    'timeline': 'Immediate application, retest in 3 months'
                },
                'moderate': {
                    'action': 'pH adjustment needed',
                    'treatment': 'Gradual pH correction with appropriate amendments',
                    'amount': '50-75% of full correction amount',
                    'timeline': 'Apply now, monitor over growing season'
                }
            },
            'organic_matter': {
                'critical': {
                    'action': 'Immediate organic matter building',
                    'treatment': 'Apply compost or well-aged manure',
                    'amount': '20-40 tons per hectare',
                    'timeline': 'Immediate, followed by cover crops'
                },
                'moderate': {
                    'action': 'Increase organic matter content',
                    'treatment': 'Implement cover cropping and reduce tillage',
                    'amount': 'Ongoing soil building practices',
                    'timeline': 'Multiple growing seasons'
                }
            },
            'bulk_density': {
                'critical': {
                    'action': 'Reduce soil compaction immediately',
                    'treatment': 'Deep tillage or subsoiling, avoid heavy machinery',
                    'amount': 'As needed to break up compaction',
                    'timeline': 'Before planting, monitor soil structure'
                }
            },
            'nitrogen': {
                'critical': {
                    'action': 'Immediate nitrogen application',
                    'treatment': 'Apply nitrogen fertilizer based on crop needs',
                    'amount': 'Based on soil test and crop requirements',
                    'timeline': 'At planting or as sidedress application'
                }
            },
            'phosphorus': {
                'moderate': {
                    'action': 'Phosphorus supplementation',
                    'treatment': 'Apply phosphorus fertilizer or rock phosphate',
                    'amount': 'Based on soil test recommendations',
                    'timeline': 'Fall application for spring crops'
                }
            },
            'potassium': {
                'moderate': {
                    'action': 'Potassium fertilization',
                    'treatment': 'Apply potash or potassium sulfate',
                    'amount': 'Based on soil test and crop removal',
                    'timeline': 'Fall or spring application'
                }
            }
        }

        param_recs = recommendations_db.get(parameter, {})
        severity_rec = param_recs.get(severity, param_recs.get('moderate', {}))

        if severity_rec:
            return {
                'parameter': parameter,
                'severity': severity,
                'priority': 'high' if severity == 'critical' else 'medium',
                'action': severity_rec.get('action', ''),
                'treatment': severity_rec.get('treatment', ''),
                'amount': severity_rec.get('amount', ''),
                'timeline': severity_rec.get('timeline', ''),
                'expected_improvement': self.get_expected_improvement(parameter, severity)
            }

        return None

    def get_expected_improvement(self, parameter: str, severity: str) -> str:
        """Get expected improvement for a parameter treatment."""

        improvements = {
            'ph': {'critical': '20-30% improvement in 3-6 months', 'moderate': '10-20% improvement in 6-12 months'},
            'organic_matter': {'critical': '15-25% increase in 6-12 months', 'moderate': '5-15% increase annually'},
            'bulk_density': {'critical': 'Immediate improvement in soil structure'},
            'nitrogen': {'critical': 'Immediate crop response, sustained improvement'},
            'phosphorus': {'moderate': 'Gradual improvement over growing season'},
            'potassium': {'moderate': 'Season-long improvement in plant health'}
        }

        return improvements.get(parameter, {}).get(severity, 'Gradual improvement over time')

    def get_history_based_recommendations(self, field_history: Dict, soil_tests: Dict) -> List[Dict]:
        """Generate recommendations based on field history."""

        recommendations = []
        previous_crops = field_history.get('previous_crops', [])
        tillage_history = field_history.get('tillage_practices', [])

        # Crop rotation recommendations
        if len(previous_crops) >= 3:
            last_three_crops = previous_crops[-3:]
            if len(set(last_three_crops)) == 1:  # Same crop repeated
                recommendations.append({
                    'parameter': 'crop_rotation',
                    'severity': 'moderate',
                    'priority': 'medium',
                    'action': 'Implement proper crop rotation',
                    'treatment': 'Rotate to different crop families',
                    'timeline': 'Next planting season'
                })

        # Tillage practice recommendations
        if tillage_history and tillage_history[-1] == 'conventional_tillage':
            recommendations.append({
                'parameter': 'tillage_practice',
                'severity': 'moderate',
                'priority': 'medium',
                'action': 'Adopt conservation tillage',
                'treatment': 'Reduce tillage intensity, use no-till where possible',
                'timeline': 'Immediate implementation'
            })

        return recommendations

    def get_recommendation_priority(self, recommendation: Dict) -> int:
        """Get priority score for recommendation."""

        priority_scores = {
            'high': 0,
            'medium': 1,
            'low': 2
        }

        severity_scores = {
            'critical': 0,
            'moderate': 1,
            'mild': 2
        }

        priority = priority_scores.get(recommendation.get('priority', 'medium'), 1)
        severity = severity_scores.get(recommendation.get('severity', 'moderate'), 1)

        return priority * 10 + severity

    def create_improvement_plan(self, recommendations: List[Dict], health_rating: str) -> Dict:
        """Create comprehensive soil improvement plan."""

        plan = {
            'overall_strategy': self.get_improvement_strategy(health_rating),
            'phases': self.organize_recommendations_by_phase(recommendations),
            'timeline': self.create_improvement_timeline(recommendations),
            'budget_estimate': self.estimate_improvement_costs(recommendations),
            'success_metrics': self.define_success_metrics(health_rating),
            'monitoring_points': self.define_monitoring_points()
        }

        return plan

    def get_improvement_strategy(self, health_rating: str) -> str:
        """Get overall improvement strategy based on health rating."""

        strategies = {
            'excellent': 'Maintain current practices with minor enhancements',
            'good': 'Targeted improvements for specific parameters',
            'fair': 'Comprehensive soil health building program',
            'poor': 'Intensive soil rehabilitation program',
            'critical': 'Emergency soil rescue and rebuilding program'
        }

        return strategies.get(health_rating, 'General soil improvement approach')

    def organize_recommendations_by_phase(self, recommendations: List[Dict]) -> Dict:
        """Organize recommendations into implementation phases."""

        phases = {
            'immediate': [],  # Next 1-2 weeks
            'short_term': [],  # 1-3 months
            'medium_term': [],  # 3-6 months
            'long_term': []  # 6-12 months
        }

        timeline_keywords = {
            'immediate': ['immediate', 'now', 'urgent', 'next 1-2 weeks'],
            'short_term': ['1-3 months', 'spring', 'planting', 'growing season'],
            'medium_term': ['3-6 months', 'season', 'monitor'],
            'long_term': ['6-12 months', 'multiple seasons', 'annual', 'ongoing']
        }

        for rec in recommendations:
            timeline = rec.get('timeline', '').lower()
            assigned_phase = 'medium_term'  # Default

            for phase, keywords in timeline_keywords.items():
                if any(keyword in timeline for keyword in keywords):
                    assigned_phase = phase
                    break

            phases[assigned_phase].append(rec)

        return phases

    def create_improvement_timeline(self, recommendations: List[Dict]) -> Dict:
        """Create detailed improvement timeline."""

        timeline = {
            'week_1_2': [],
            'month_1_3': [],
            'month_3_6': [],
            'month_6_12': []
        }

        for rec in recommendations:
            timeline_desc = rec.get('timeline', '')

            if any(word in timeline_desc.lower() for word in ['immediate', 'now', 'week']):
                timeline['week_1_2'].append(rec['action'])
            elif '1-3 months' in timeline_desc or 'month' in timeline_desc:
                timeline['month_1_3'].append(rec['action'])
            elif '3-6 months' in timeline_desc:
                timeline['month_3_6'].append(rec['action'])
            else:
                timeline['month_6_12'].append(rec['action'])

        return timeline

    def estimate_improvement_costs(self, recommendations: List[Dict]) -> Dict:
        """Estimate costs for implementing recommendations."""

        # Simplified cost estimation
        cost_ranges = {
            'lime_application': {'low': 200, 'high': 500},
            'organic_amendments': {'low': 300, 'high': 800},
            'fertilizer': {'low': 150, 'high': 400},
            'tillage_changes': {'low': 100, 'high': 300},
            'soil_testing': {'low': 50, 'high': 150},
            'cover_crops': {'low': 100, 'high': 250}
        }

        total_low = 0
        total_high = 0

        for rec in recommendations:
            treatment = rec.get('treatment', '').lower()

            # Match treatment to cost category
            for category, costs in cost_ranges.items():
                if category.replace('_', ' ') in treatment:
                    total_low += costs['low']
                    total_high += costs['high']
                    break

        return {
            'estimated_range': f"${total_low}-{total_high} per hectare",
            'cost_breakdown': cost_ranges,
            'funding_options': [
                'Farm improvement grants',
                'Conservation programs',
                'Agricultural extension services',
                'Private financing options'
            ]
        }

    def define_success_metrics(self, health_rating: str) -> List[str]:
        """Define success metrics for soil improvement."""

        base_metrics = [
            'Improvement in overall soil health score',
            'Achievement of optimal parameter ranges',
            'Increase in crop yield and quality',
            'Reduction in input costs'
        ]

        if health_rating in ['poor', 'critical']:
            base_metrics.extend([
                'Recovery of soil structure and tilth',
                'Reestablishment of beneficial soil organisms',
                'Reduction in soil erosion'
            ])

        return base_metrics

    def define_monitoring_points(self) -> List[str]:
        """Define key monitoring points for soil improvement."""

        return [
            'Soil test every 3-6 months',
            'Visual assessment of soil structure',
            'Crop response and yield monitoring',
            'Weather impact on soil conditions',
            'Input usage efficiency tracking'
        ]

    def create_monitoring_schedule(self, health_rating: str) -> Dict:
        """Create monitoring schedule based on health rating."""

        base_schedule = {
            'soil_testing': 'Every 3-6 months',
            'visual_inspection': 'Weekly during growing season',
            'parameter_monitoring': 'Monthly for critical parameters'
        }

        if health_rating in ['poor', 'critical']:
            base_schedule.update({
                'frequent_testing': 'Monthly soil tests',
                'expert_consultation': 'Quarterly with soil specialist',
                'detailed_monitoring': 'Bi-weekly parameter checks'
            })

        return base_schedule

    def analyze_soil_trends(self, field_history: Dict, current_tests: Dict) -> Dict:
        """Analyze soil health trends over time."""

        trends = {
            'trend_period': 'Last 2-3 years',
            'key_changes': [],
            'improvement_areas': [],
            'concerning_trends': [],
            'recommendations': []
        }

        # Compare with historical data
        historical_tests = field_history.get('soil_tests_history', [])

        if historical_tests:
            # Analyze trends for key parameters
            for param in ['ph', 'organic_matter', 'bulk_density']:
                if param in current_tests:
                    current_value = current_tests[param]
                    historical_values = [test.get(param) for test in historical_tests if param in test]

                    if historical_values:
                        avg_historical = statistics.mean(historical_values)
                        change = current_value - avg_historical
                        percent_change = (change / avg_historical) * 100 if avg_historical != 0 else 0

                        trend_info = {
                            'parameter': param,
                            'current_value': current_value,
                            'historical_average': round(avg_historical, 2),
                            'change': round(change, 2),
                            'percent_change': round(percent_change, 1)
                        }

                        if abs(percent_change) > 10:  # Significant change
                            if percent_change > 0:
                                trends['improvement_areas'].append(trend_info)
                            else:
                                trends['concerning_trends'].append(trend_info)

                        trends['key_changes'].append(trend_info)

        # Generate trend-based recommendations
        if trends['concerning_trends']:
            trends['recommendations'].append("Address concerning trends in soil parameters")

        if not trends['improvement_areas']:
            trends['recommendations'].append("Focus on building soil health fundamentals")

        return trends

    def assess_environmental_impacts(self, soil_tests: Dict, environmental_factors: Dict) -> Dict:
        """Assess environmental impacts on soil health."""

        impacts = {
            'weather_impact': self.assess_weather_impact(soil_tests, environmental_factors),
            'management_impact': self.assess_management_impact(soil_tests, environmental_factors),
            'external_factors': self.identify_external_factors(environmental_factors)
        }

        return impacts

    def assess_weather_impact(self, soil_tests: Dict, environmental_factors: Dict) -> Dict:
        """Assess weather impact on soil health."""

        weather_data = environmental_factors.get('weather', {})
        rainfall = weather_data.get('annual_rainfall', 0)
        temperature = weather_data.get('average_temperature', 20)

        impact = {
            'rainfall_effect': 'beneficial' if 500 <= rainfall <= 1000 else 'stressful',
            'temperature_effect': 'optimal' if 15 <= temperature <= 25 else 'extreme',
            'soil_moisture_status': 'adequate' if rainfall > 600 else 'deficient'
        }

        if impact['rainfall_effect'] == 'stressful':
            impact['recommendations'] = ['Implement irrigation', 'Use drought-tolerant crops']
        if impact['temperature_effect'] == 'extreme':
            impact['recommendations'] = ['Use mulch', 'Adjust planting dates']

        return impact

    def assess_management_impact(self, soil_tests: Dict, environmental_factors: Dict) -> Dict:
        """Assess farming management impact on soil."""

        management = environmental_factors.get('management_practices', {})

        impact = {
            'tillage_effect': self.evaluate_tillage_impact(management.get('tillage', 'conventional')),
            'fertilizer_effect': self.evaluate_fertilizer_impact(management.get('fertilizer_use', {})),
            'crop_rotation_effect': self.evaluate_rotation_impact(management.get('crop_rotation', []))
        }

        return impact

    def evaluate_tillage_impact(self, tillage_type: str) -> str:
        """Evaluate tillage impact on soil health."""

        impacts = {
            'no_till': 'excellent',
            'reduced_till': 'good',
            'conventional_till': 'fair',
            'deep_till': 'poor'
        }

        return impacts.get(tillage_type, 'unknown')

    def evaluate_fertilizer_impact(self, fertilizer_use: Dict) -> str:
        """Evaluate fertilizer impact on soil."""

        # Simplified evaluation
        if fertilizer_use.get('organic_matter', 0) > 50:
            return 'beneficial'
        elif fertilizer_use.get('chemical_fertilizer', 0) > 200:
            return 'potentially_harmful'
        else:
            return 'balanced'

    def evaluate_rotation_impact(self, crop_rotation: List[str]) -> str:
        """Evaluate crop rotation impact."""

        if len(crop_rotation) >= 3 and len(set(crop_rotation)) >= 2:
            return 'excellent'
        elif len(crop_rotation) >= 2:
            return 'good'
        else:
            return 'poor'

    def identify_external_factors(self, environmental_factors: Dict) -> List[str]:
        """Identify external factors affecting soil health."""

        factors = []

        air_quality = environmental_factors.get('air_quality', {})
        if air_quality.get('pollution_level', 'low') == 'high':
            factors.append('Air pollution affecting soil deposition')

        water_quality = environmental_factors.get('water_quality', {})
        if water_quality.get('contamination', False):
            factors.append('Water contamination affecting soil')

        nearby_industries = environmental_factors.get('industrial_activity', [])
        if nearby_industries:
            factors.append('Industrial activity potentially affecting soil')

        return factors

    def generate_soil_health_report(self, soil_tests: Dict, field_history: Dict = None,
                                  environmental_factors: Dict = None) -> Dict:
        """Generate comprehensive soil health report."""

        assessment = self.assess_soil_health(soil_tests, field_history, environmental_factors)

        report = {
            'report_title': 'Comprehensive Soil Health Assessment Report',
            'field_identification': field_history.get('field_id', 'Unknown Field') if field_history else 'Unknown Field',
            'assessment_date': assessment['assessment_date'],
            'executive_summary': self.create_executive_summary(assessment),
            'detailed_assessment': assessment,
            'action_plan': assessment['improvement_plan'],
            'monitoring_plan': self.create_detailed_monitoring_plan(assessment),
            'cost_benefit_analysis': self.perform_cost_benefit_analysis(assessment),
            'recommendations_summary': self.summarize_recommendations(assessment),
            'next_steps': self.define_next_steps(assessment)
        }

        return report

    def create_executive_summary(self, assessment: Dict) -> str:
        """Create executive summary for soil health report."""

        health_rating = assessment['health_rating']
        overall_score = assessment['overall_health_score']
        limiting_factors = len(assessment['limiting_factors'])

        summary = f"""
        Soil Health Assessment Summary:

        Overall Health Rating: {health_rating.title()}
        Health Score: {overall_score}/100
        Number of Limiting Factors: {limiting_factors}

        Key Findings:
        - Soil health is rated as {health_rating} with a score of {overall_score}
        - {limiting_factors} parameters require attention
        - Primary focus areas include {', '.join([f['parameter'] for f in assessment['limiting_factors'][:3]])}

        Immediate Actions Required:
        - Address critical parameters affecting soil health
        - Implement recommended management practices
        - Establish monitoring program for continued assessment
        """

        return summary.strip()

    def create_detailed_monitoring_plan(self, assessment: Dict) -> Dict:
        """Create detailed monitoring plan."""

        health_rating = assessment['health_rating']

        plan = {
            'monitoring_frequency': {
                'excellent': 'Annual assessment',
                'good': 'Semi-annual assessment',
                'fair': 'Quarterly assessment',
                'poor': 'Monthly assessment',
                'critical': 'Bi-weekly assessment'
            }.get(health_rating, 'Monthly assessment'),

            'parameters_to_monitor': [
                'pH levels',
                'Organic matter content',
                'Nutrient levels (N, P, K)',
                'Soil structure and bulk density',
                'Microbial activity',
                'Moisture content'
            ],

            'monitoring_methods': [
                'Standard soil testing laboratory analysis',
                'On-site quick tests for pH and moisture',
                'Visual assessment of soil structure',
                'Crop response monitoring'
            ],

            'data_collection_points': [
                'Before planting',
                'Mid-growing season',
                'After harvest',
                'End of season assessment'
            ]
        }

        return plan

    def perform_cost_benefit_analysis(self, assessment: Dict) -> Dict:
        """Perform cost-benefit analysis for soil improvement."""

        health_rating = assessment['health_rating']
        recommendations = assessment['recommendations']

        # Simplified cost-benefit calculation
        investment_levels = {
            'excellent': {'cost': 100, 'benefit': 150},
            'good': {'cost': 500, 'benefit': 800},
            'fair': {'cost': 1500, 'benefit': 2500},
            'poor': {'cost': 3000, 'benefit': 5000},
            'critical': {'cost': 5000, 'benefit': 8000}
        }

        investment = investment_levels.get(health_rating, {'cost': 1000, 'benefit': 1500})

        return {
            'estimated_investment': f"${investment['cost']}-${investment['cost'] * 1.5} per hectare",
            'expected_benefits': f"${investment['benefit']}-${investment['benefit'] * 1.5} per hectare annually",
            'roi_estimate': f"{((investment['benefit'] / investment['cost']) * 100):.1f}% annually",
            'payback_period': f"{investment['cost'] / (investment['benefit'] - investment['cost'] * 0.1):.1f} years",
            'benefit_categories': [
                'Increased crop yields (30-50%)',
                'Reduced input costs (20-40%)',
                'Improved soil resilience',
                'Long-term sustainability benefits'
            ]
        }

    def summarize_recommendations(self, assessment: Dict) -> Dict:
        """Summarize recommendations by priority and category."""

        recommendations = assessment['recommendations']

        summary = {
            'by_priority': {
                'high': [rec for rec in recommendations if rec.get('priority') == 'high'],
                'medium': [rec for rec in recommendations if rec.get('priority') == 'medium'],
                'low': [rec for rec in recommendations if rec.get('priority') == 'low']
            },
            'by_parameter': {},
            'implementation_timeline': assessment['improvement_plan']['timeline']
        }

        # Group by parameter
        for rec in recommendations:
            param = rec.get('parameter', 'general')
            if param not in summary['by_parameter']:
                summary['by_parameter'][param] = []
            summary['by_parameter'][param].append(rec)

        return summary

    def define_next_steps(self, assessment: Dict) -> List[str]:
        """Define next steps for soil health improvement."""

        next_steps = [
            "Review and prioritize recommendations with farm management team",
            "Develop detailed implementation plan with timelines and responsibilities",
            "Arrange for necessary soil testing and expert consultations",
            "Secure funding for recommended improvements",
            "Establish baseline measurements for monitoring progress",
            "Schedule follow-up assessments at recommended intervals"
        ]

        if assessment['health_rating'] in ['poor', 'critical']:
            next_steps.insert(0, "URGENT: Address critical soil health issues immediately")
            next_steps.insert(1, "Consult with soil science experts for emergency interventions")

        return next_steps
