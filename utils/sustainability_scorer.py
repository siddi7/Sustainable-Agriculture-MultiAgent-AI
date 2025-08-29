"""
Sustainability Scoring System
============================

Comprehensive sustainability assessment for agricultural practices including:
- Carbon footprint analysis
- Water usage efficiency
- Soil health metrics
- Biodiversity impact
- Economic sustainability
- Social impact assessment
"""

import json
import math
from typing import Dict, List, Optional, Any
from datetime import datetime, date
import sys
from pathlib import Path

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from config import CONFIG

class SustainabilityScorer:
    """Advanced sustainability scoring system for agricultural practices."""

    def __init__(self):
        self.weights = {
            'carbon_footprint': 0.25,
            'water_usage': 0.20,
            'soil_health': 0.20,
            'biodiversity': 0.15,
            'economic_viability': 0.10,
            'social_impact': 0.10
        }

        self.baselines = CONFIG.get('sustainability_thresholds', {
            'carbon_footprint_max': 2.5,
            'water_usage_max': 1500,
            'soil_health_min': 70,
            'biodiversity_score_min': 60
        })

        self.carbon_factors = {
            'conventional_tillage': 1.2,
            'no_till': 0.8,
            'organic_amendment': 0.7,
            'cover_crops': 0.6,
            'synthetic_fertilizer': 1.5,
            'organic_fertilizer': 0.9,
            'flood_irrigation': 1.3,
            'drip_irrigation': 0.7,
            'pesticide_use': 1.4,
            'biological_control': 0.8
        }

    def calculate_overall_sustainability_score(self, farm_data: Dict,
                                              environmental_data: Dict,
                                              economic_data: Dict,
                                              social_data: Dict) -> Dict:
        """Calculate comprehensive sustainability score."""
        scores = {}

        # Calculate individual component scores
        scores['carbon_score'] = self.calculate_carbon_score(farm_data, environmental_data)
        scores['water_score'] = self.calculate_water_score(farm_data, environmental_data)
        scores['soil_score'] = self.calculate_soil_score(environmental_data)
        scores['biodiversity_score'] = self.calculate_biodiversity_score(environmental_data, farm_data)
        scores['economic_score'] = self.calculate_economic_score(economic_data)
        scores['social_score'] = self.calculate_social_score(social_data)

        # Calculate weighted overall score
        overall_score = sum(scores[component] * self.weights[component.replace('_score', '_footprint') if 'carbon' in component else component.replace('_score', '_usage') if 'water' in component else component.replace('_score', '_health') if 'soil' in component else component.replace('_score', '')]
                           for component in scores.keys())

        # Generate recommendations for improvement
        recommendations = self.generate_improvement_recommendations(scores)

        return {
            'overall_score': round(overall_score, 1),
            'component_scores': scores,
            'grade': self.get_sustainability_grade(overall_score),
            'recommendations': recommendations,
            'improvement_potential': self.calculate_improvement_potential(scores),
            'benchmark_comparison': self.compare_to_benchmarks(overall_score),
            'timestamp': datetime.now().isoformat()
        }

    def calculate_carbon_score(self, farm_data: Dict, environmental_data: Dict) -> float:
        """Calculate carbon footprint score (0-100)."""
        carbon_emissions = environmental_data.get('carbon_emissions', 0)
        sequestration = environmental_data.get('carbon_sequestration', 0)

        # Net carbon impact
        net_carbon = carbon_emissions - sequestration

        # Calculate score based on baseline
        max_emissions = self.baselines['carbon_footprint_max']

        if net_carbon <= 0:
            score = 100  # Net carbon positive
        elif net_carbon <= max_emissions * 0.5:
            score = 90 - (net_carbon / (max_emissions * 0.5)) * 20
        elif net_carbon <= max_emissions:
            score = 70 - ((net_carbon - max_emissions * 0.5) / (max_emissions * 0.5)) * 30
        else:
            score = max(0, 40 - ((net_carbon - max_emissions) / max_emissions) * 40)

        return round(score, 1)

    def calculate_water_score(self, farm_data: Dict, environmental_data: Dict) -> float:
        """Calculate water usage efficiency score (0-100)."""
        water_usage = environmental_data.get('water_usage_liters', 0)
        crop_yield = environmental_data.get('crop_yield', 1)  # kg per hectare

        # Water productivity (liters per kg crop)
        if crop_yield > 0:
            water_productivity = water_usage / crop_yield
        else:
            water_productivity = float('inf')

        # Calculate score based on baseline
        max_water = self.baselines['water_usage_max']

        if water_productivity <= max_water * 0.5:
            score = 100
        elif water_productivity <= max_water:
            score = 80 - ((water_productivity - max_water * 0.5) / (max_water * 0.5)) * 20
        else:
            score = max(0, 60 - ((water_productivity - max_water) / max_water) * 60)

        return round(score, 1)

    def calculate_soil_score(self, environmental_data: Dict) -> float:
        """Calculate soil health score (0-100)."""
        soil_health_indicators = {
            'organic_matter': environmental_data.get('soil_organic_matter', 0),
            'ph_level': environmental_data.get('soil_ph', 7),
            'erosion_rate': environmental_data.get('soil_erosion', 0),
            'microbial_activity': environmental_data.get('soil_microbial_activity', 50),
            'structure_score': environmental_data.get('soil_structure', 50)
        }

        # Weight different indicators
        weights = {
            'organic_matter': 0.3,
            'ph_level': 0.2,
            'erosion_rate': 0.2,
            'microbial_activity': 0.15,
            'structure_score': 0.15
        }

        score = 0

        # Organic matter score (ideal: 3-5%)
        if 3 <= soil_health_indicators['organic_matter'] <= 5:
            score += 100 * weights['organic_matter']
        elif 2 <= soil_health_indicators['organic_matter'] <= 6:
            score += 80 * weights['organic_matter']
        else:
            score += max(0, 60 - abs(4 - soil_health_indicators['organic_matter']) * 20) * weights['organic_matter']

        # pH score (ideal: 6.0-7.5)
        if 6.0 <= soil_health_indicators['ph_level'] <= 7.5:
            score += 100 * weights['ph_level']
        elif 5.5 <= soil_health_indicators['ph_level'] <= 8.0:
            score += 80 * weights['ph_level']
        else:
            score += max(0, 60 - abs(6.5 - soil_health_indicators['ph_level']) * 40) * weights['ph_level']

        # Erosion score (lower is better)
        erosion_score = max(0, 100 - soil_health_indicators['erosion_rate'] * 10)
        score += erosion_score * weights['erosion_rate']

        # Microbial activity score
        score += soil_health_indicators['microbial_activity'] * weights['microbial_activity']

        # Soil structure score
        score += soil_health_indicators['structure_score'] * weights['structure_score']

        return round(score, 1)

    def calculate_biodiversity_score(self, environmental_data: Dict, farm_data: Dict) -> float:
        """Calculate biodiversity impact score (0-100)."""
        biodiversity_indicators = {
            'species_richness': environmental_data.get('species_count', 10),
            'habitat_diversity': environmental_data.get('habitat_types', 1),
            'pesticide_use': farm_data.get('pesticide_intensity', 0),
            'monoculture_index': farm_data.get('crop_diversity', 1),
            'wildlife_habitats': environmental_data.get('wildlife_habitats', 0)
        }

        score = 0

        # Species richness (more species = higher score)
        species_score = min(100, biodiversity_indicators['species_richness'] * 5)
        score += species_score * 0.3

        # Habitat diversity
        habitat_score = min(100, biodiversity_indicators['habitat_diversity'] * 25)
        score += habitat_score * 0.2

        # Pesticide impact (lower pesticide use = higher score)
        pesticide_score = max(0, 100 - biodiversity_indicators['pesticide_use'] * 20)
        score += pesticide_score * 0.2

        # Crop diversity (more diverse = higher score)
        diversity_score = min(100, biodiversity_indicators['monoculture_index'] * 20)
        score += diversity_score * 0.15

        # Wildlife habitats
        wildlife_score = min(100, biodiversity_indicators['wildlife_habitats'] * 10)
        score += wildlife_score * 0.15

        return round(score, 1)

    def calculate_economic_score(self, economic_data: Dict) -> float:
        """Calculate economic sustainability score (0-100)."""
        economic_indicators = {
            'profit_margin': economic_data.get('profit_margin', 0),
            'roi': economic_data.get('roi', 0),
            'debt_ratio': economic_data.get('debt_ratio', 0),
            'input_cost_efficiency': economic_data.get('input_efficiency', 50),
            'market_resilience': economic_data.get('market_resilience', 50)
        }

        score = 0

        # Profit margin (higher is better)
        if economic_indicators['profit_margin'] >= 20:
            score += 100 * 0.25
        elif economic_indicators['profit_margin'] >= 10:
            score += 80 * 0.25
        elif economic_indicators['profit_margin'] >= 5:
            score += 60 * 0.25
        else:
            score += max(0, economic_indicators['profit_margin'] * 3) * 0.25

        # ROI (higher is better)
        if economic_indicators['roi'] >= 15:
            score += 100 * 0.2
        elif economic_indicators['roi'] >= 10:
            score += 80 * 0.2
        elif economic_indicators['roi'] >= 5:
            score += 60 * 0.2
        else:
            score += max(0, economic_indicators['roi'] * 4) * 0.2

        # Debt ratio (lower is better)
        debt_score = max(0, 100 - economic_indicators['debt_ratio'] * 2)
        score += debt_score * 0.2

        # Input efficiency
        score += economic_indicators['input_cost_efficiency'] * 0.2

        # Market resilience
        score += economic_indicators['market_resilience'] * 0.15

        return round(score, 1)

    def calculate_social_score(self, social_data: Dict) -> float:
        """Calculate social impact score (0-100)."""
        social_indicators = {
            'community_engagement': social_data.get('community_involvement', 50),
            'labor_practices': social_data.get('labor_score', 50),
            'local_economy_support': social_data.get('local_economy_impact', 50),
            'food_security_contribution': social_data.get('food_security_impact', 50),
            'education_training': social_data.get('training_investment', 50)
        }

        score = sum(social_indicators.values()) / len(social_indicators)
        return round(score, 1)

    def get_sustainability_grade(self, score: float) -> str:
        """Convert numerical score to letter grade."""
        if score >= 90:
            return 'A+'
        elif score >= 85:
            return 'A'
        elif score >= 80:
            return 'A-'
        elif score >= 75:
            return 'B+'
        elif score >= 70:
            return 'B'
        elif score >= 65:
            return 'B-'
        elif score >= 60:
            return 'C+'
        elif score >= 55:
            return 'C'
        elif score >= 50:
            return 'C-'
        elif score >= 40:
            return 'D'
        else:
            return 'F'

    def generate_improvement_recommendations(self, component_scores: Dict) -> List[Dict]:
        """Generate specific recommendations for improving sustainability scores."""
        recommendations = []

        # Carbon footprint recommendations
        if component_scores['carbon_score'] < 70:
            recommendations.extend([
                {
                    'category': 'carbon_footprint',
                    'priority': 'high',
                    'action': 'Implement no-till farming practices',
                    'impact': '15-20% reduction in carbon emissions',
                    'timeline': '1-2 growing seasons'
                },
                {
                    'category': 'carbon_footprint',
                    'priority': 'high',
                    'action': 'Adopt cover cropping systems',
                    'impact': '10-15% increase in carbon sequestration',
                    'timeline': 'Immediate implementation'
                }
            ])

        # Water usage recommendations
        if component_scores['water_score'] < 70:
            recommendations.extend([
                {
                    'category': 'water_usage',
                    'priority': 'high',
                    'action': 'Install drip irrigation systems',
                    'impact': '30-50% water savings',
                    'timeline': '1 growing season'
                },
                {
                    'category': 'water_usage',
                    'priority': 'medium',
                    'action': 'Implement soil moisture monitoring',
                    'impact': '20-30% improved water efficiency',
                    'timeline': 'Immediate'
                }
            ])

        # Soil health recommendations
        if component_scores['soil_score'] < 70:
            recommendations.extend([
                {
                    'category': 'soil_health',
                    'priority': 'high',
                    'action': 'Increase organic matter through compost application',
                    'impact': '20-30% improvement in soil health',
                    'timeline': '6-12 months'
                },
                {
                    'category': 'soil_health',
                    'priority': 'medium',
                    'action': 'Implement crop rotation systems',
                    'impact': '15-25% improvement in soil structure',
                    'timeline': 'Multiple growing seasons'
                }
            ])

        # Biodiversity recommendations
        if component_scores['biodiversity_score'] < 70:
            recommendations.extend([
                {
                    'category': 'biodiversity',
                    'priority': 'medium',
                    'action': 'Create wildlife habitat corridors',
                    'impact': '25-35% increase in species diversity',
                    'timeline': '1-2 years'
                },
                {
                    'category': 'biodiversity',
                    'priority': 'low',
                    'action': 'Reduce pesticide use through integrated pest management',
                    'impact': '20-30% improvement in biodiversity',
                    'timeline': 'Immediate'
                }
            ])

        return recommendations

    def calculate_improvement_potential(self, component_scores: Dict) -> Dict:
        """Calculate potential improvement in overall score."""
        current_score = sum(component_scores.values()) / len(component_scores)

        # Estimate maximum potential improvement for each component
        max_improvements = {
            'carbon_score': min(100 - component_scores['carbon_score'], 30),
            'water_score': min(100 - component_scores['water_score'], 40),
            'soil_score': min(100 - component_scores['soil_score'], 25),
            'biodiversity_score': min(100 - component_scores['biodiversity_score'], 35),
            'economic_score': min(100 - component_scores['economic_score'], 20),
            'social_score': min(100 - component_scores['social_score'], 15)
        }

        total_potential = sum(max_improvements.values())
        achievable_score = current_score + total_potential

        return {
            'current_score': round(current_score, 1),
            'maximum_potential_improvement': round(total_potential, 1),
            'achievable_score': round(achievable_score, 1),
            'component_improvements': max_improvements,
            'effort_required': self.assess_improvement_effort(max_improvements)
        }

    def assess_improvement_effort(self, improvements: Dict) -> str:
        """Assess the level of effort required for improvements."""
        total_improvement = sum(improvements.values())

        if total_improvement >= 50:
            return 'significant_effort'
        elif total_improvement >= 30:
            return 'moderate_effort'
        elif total_improvement >= 15:
            return 'minor_effort'
        else:
            return 'minimal_effort'

    def compare_to_benchmarks(self, overall_score: float) -> Dict:
        """Compare score to industry benchmarks."""
        benchmarks = {
            'conventional_farming': 45,
            'sustainable_farming': 65,
            'regenerative_farming': 80,
            'organic_farming': 75,
            'precision_agriculture': 85
        }

        comparison = {}
        for benchmark, score in benchmarks.items():
            difference = overall_score - score
            if difference > 0:
                comparison[benchmark] = f"{difference:.1f} points above"
            elif difference < 0:
                comparison[benchmark] = f"{abs(difference):.1f} points below"
            else:
                comparison[benchmark] = "at benchmark level"

        return comparison

    def generate_sustainability_report(self, farm_data: Dict, environmental_data: Dict,
                                      economic_data: Dict, social_data: Dict) -> Dict:
        """Generate comprehensive sustainability report."""
        overall_assessment = self.calculate_overall_sustainability_score(
            farm_data, environmental_data, economic_data, social_data
        )

        # Add trend analysis
        trend_analysis = self.analyze_sustainability_trends(farm_data)

        # Add certification recommendations
        certifications = self.recommend_certifications(overall_assessment['overall_score'])

        report = {
            'farm_profile': farm_data,
            'assessment_date': date.today().isoformat(),
            'overall_assessment': overall_assessment,
            'trend_analysis': trend_analysis,
            'certification_recommendations': certifications,
            'action_plan': self.create_action_plan(overall_assessment),
            'monitoring_schedule': self.create_monitoring_schedule()
        }

        return report

    def analyze_sustainability_trends(self, farm_data: Dict) -> Dict:
        """Analyze trends in sustainability performance."""
        # This would typically use historical data
        return {
            'trend_direction': 'improving',
            'key_improvements': ['Carbon footprint reduction', 'Water efficiency gains'],
            'areas_of_concern': ['Soil erosion rates'],
            'projected_trajectory': 'positive',
            'benchmark_progress': 'ahead of schedule'
        }

    def recommend_certifications(self, score: float) -> List[Dict]:
        """Recommend appropriate certifications based on score."""
        certifications = []

        if score >= 75:
            certifications.extend([
                {
                    'certification': 'Regenerative Agriculture Certified',
                    'eligibility': 'High',
                    'requirements': 'Comprehensive sustainability practices',
                    'benefits': 'Premium market access, consumer trust'
                },
                {
                    'certification': 'Carbon Neutral Certified',
                    'eligibility': 'High',
                    'requirements': 'Demonstrated carbon sequestration',
                    'benefits': 'Climate change mitigation recognition'
                }
            ])

        if score >= 65:
            certifications.append({
                'certification': 'Sustainable Agriculture Certified',
                'eligibility': 'Medium-High',
                'requirements': 'Basic sustainability practices',
                'benefits': 'Market differentiation, consumer appeal'
            })

        if score >= 55:
            certifications.append({
                'certification': 'Good Agricultural Practices (GAP)',
                'eligibility': 'Medium',
                'requirements': 'Food safety and basic sustainability',
                'benefits': 'Access to retail markets, quality assurance'
            })

        return certifications

    def create_action_plan(self, assessment: Dict) -> Dict:
        """Create detailed action plan for sustainability improvements."""
        return {
            'immediate_actions': [rec for rec in assessment['recommendations']
                                if rec['priority'] == 'high'][:3],
            'short_term_goals': {
                '3_months': 'Implement 2-3 high-priority recommendations',
                '6_months': 'Achieve 10-15 point score improvement'
            },
            'long_term_vision': {
                '1_year': 'Reach sustainability grade B or higher',
                '2_years': 'Achieve regenerative agriculture status'
            },
            'resource_requirements': {
                'financial': '$5,000-15,000 initial investment',
                'technical': 'Basic agricultural training',
                'equipment': 'Drip irrigation, soil testing equipment'
            },
            'success_metrics': [
                'Sustainability score improvement',
                'Cost savings from efficiency gains',
                'Environmental impact reduction',
                'Market premium realization'
            ]
        }

    def create_monitoring_schedule(self) -> Dict:
        """Create monitoring schedule for sustainability metrics."""
        return {
            'daily': ['Weather monitoring', 'Irrigation efficiency'],
            'weekly': ['Crop health assessment', 'Input usage tracking'],
            'monthly': ['Sustainability score calculation', 'Economic performance review'],
            'quarterly': ['Comprehensive environmental audit', 'Soil health testing'],
            'annually': ['Full sustainability assessment', 'Certification renewal']
        }
