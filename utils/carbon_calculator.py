"""
Carbon Footprint Calculator
==========================

Advanced calculator for measuring and analyzing carbon footprint in agricultural systems.
Calculates emissions from various farming activities and provides reduction strategies.
"""

import json
from typing import Dict, List, Optional, Any
from datetime import datetime
import sys
from pathlib import Path

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from config import CONFIG

class CarbonFootprintCalculator:
    """Comprehensive carbon footprint calculator for agricultural operations."""

    def __init__(self):
        # Emission factors (kg CO2 per unit)
        self.emission_factors = {
            # Energy sources
            'diesel': 2.68,  # kg CO2 per liter
            'electricity': 0.429,  # kg CO2 per kWh (global average)
            'gasoline': 2.31,  # kg CO2 per liter

            # Fertilizers (kg CO2 per kg)
            'urea': 1.8,
            'ammonium_nitrate': 2.4,
            'superphosphate': 0.4,
            'potassium_chloride': 0.2,
            'organic_fertilizer': 0.1,

            # Pesticides (kg CO2 per kg active ingredient)
            'herbicide': 5.0,
            'insecticide': 4.5,
            'fungicide': 4.0,
            'biological_control': 0.5,

            # Machinery operations (kg CO2 per hour)
            'tractor': 12.5,
            'combine_harvester': 15.0,
            'irrigation_pump': 8.0,

            # Irrigation (kg CO2 per cubic meter)
            'flood_irrigation': 0.3,
            'sprinkler_irrigation': 0.2,
            'drip_irrigation': 0.1,

            # Tillage practices (kg CO2 per hectare)
            'conventional_tillage': 250,
            'reduced_tillage': 150,
            'no_till': 50,

            # Land use change (kg CO2 per hectare per year)
            'forest_to_crop': 1000,
            'grassland_to_crop': 500,
            'crop_to_grassland': -200,  # Sequestration

            # Livestock (if applicable)
            'cattle': 45,  # kg CO2 per kg meat
            'poultry': 6.1,  # kg CO2 per kg meat
            'milk': 3.2,  # kg CO2 per liter
        }

        # Sequestration factors
        self.sequestration_factors = {
            'cover_crops': 1.5,  # tons CO2 per hectare per year
            'agroforestry': 3.0,
            'grassland_restoration': 2.5,
            'organic_matter_increase': 0.5,  # per 1% increase
            'no_till_practice': 0.8,
            'composting': 0.3
        }

    def calculate_carbon_footprint(self, farm_activities: Dict,
                                  time_period: str = 'annual') -> Dict:
        """Calculate comprehensive carbon footprint for farm activities."""
        emissions = {
            'energy_use': self.calculate_energy_emissions(farm_activities),
            'fertilizer_use': self.calculate_fertilizer_emissions(farm_activities),
            'pesticide_use': self.calculate_pesticide_emissions(farm_activities),
            'machinery_use': self.calculate_machinery_emissions(farm_activities),
            'irrigation': self.calculate_irrigation_emissions(farm_activities),
            'tillage_practices': self.calculate_tillage_emissions(farm_activities),
            'land_use_change': self.calculate_land_use_emissions(farm_activities),
            'transportation': self.calculate_transportation_emissions(farm_activities)
        }

        sequestration = self.calculate_carbon_sequestration(farm_activities)

        total_emissions = sum(emissions.values())
        net_footprint = total_emissions - sequestration

        # Calculate per unit metrics
        farm_size = farm_activities.get('farm_size_ha', 1)
        crop_yield = farm_activities.get('crop_yield_kg', 1)

        footprint_per_hectare = total_emissions / farm_size if farm_size > 0 else 0
        footprint_per_yield = total_emissions / crop_yield if crop_yield > 0 else 0

        return {
            'total_emissions': round(total_emissions, 2),
            'total_sequestration': round(sequestration, 2),
            'net_carbon_footprint': round(net_footprint, 2),
            'emissions_breakdown': {k: round(v, 2) for k, v in emissions.items()},
            'per_hectare': round(footprint_per_hectare, 2),
            'per_yield_unit': round(footprint_per_yield, 2),
            'carbon_intensity': self.assess_carbon_intensity(net_footprint),
            'reduction_opportunities': self.identify_reduction_opportunities(emissions),
            'calculation_date': datetime.now().isoformat(),
            'time_period': time_period
        }

    def calculate_energy_emissions(self, activities: Dict) -> float:
        """Calculate emissions from energy use."""
        energy_use = activities.get('energy_use', {})

        emissions = 0

        # Fuel consumption
        diesel_liters = energy_use.get('diesel_liters', 0)
        emissions += diesel_liters * self.emission_factors['diesel']

        gasoline_liters = energy_use.get('gasoline_liters', 0)
        emissions += gasoline_liters * self.emission_factors['gasoline']

        # Electricity consumption
        electricity_kwh = energy_use.get('electricity_kwh', 0)
        emissions += electricity_kwh * self.emission_factors['electricity']

        return emissions

    def calculate_fertilizer_emissions(self, activities: Dict) -> float:
        """Calculate emissions from fertilizer use."""
        fertilizer_use = activities.get('fertilizer_use', {})

        emissions = 0

        for fertilizer_type, amount_kg in fertilizer_use.items():
            factor = self.emission_factors.get(fertilizer_type, 1.0)  # Default factor
            emissions += amount_kg * factor

        return emissions

    def calculate_pesticide_emissions(self, activities: Dict) -> float:
        """Calculate emissions from pesticide use."""
        pesticide_use = activities.get('pesticide_use', {})

        emissions = 0

        for pesticide_type, amount_kg in pesticide_use.items():
            factor = self.emission_factors.get(pesticide_type, 4.0)  # Default factor
            emissions += amount_kg * factor

        return emissions

    def calculate_machinery_emissions(self, activities: Dict) -> float:
        """Calculate emissions from machinery use."""
        machinery_use = activities.get('machinery_use', {})

        emissions = 0

        for machine_type, hours_used in machinery_use.items():
            factor = self.emission_factors.get(machine_type, 10.0)  # Default factor
            emissions += hours_used * factor

        return emissions

    def calculate_irrigation_emissions(self, activities: Dict) -> float:
        """Calculate emissions from irrigation systems."""
        irrigation_data = activities.get('irrigation', {})

        emissions = 0

        for irrigation_type, water_volume in irrigation_data.items():
            factor = self.emission_factors.get(irrigation_type, 0.2)  # Default factor
            emissions += water_volume * factor

        return emissions

    def calculate_tillage_emissions(self, activities: Dict) -> float:
        """Calculate emissions from tillage practices."""
        tillage_data = activities.get('tillage_practices', {})

        emissions = 0

        for practice, hectares in tillage_data.items():
            factor = self.emission_factors.get(practice, 200)  # Default factor
            emissions += hectares * factor

        return emissions

    def calculate_land_use_emissions(self, activities: Dict) -> float:
        """Calculate emissions from land use changes."""
        land_use = activities.get('land_use_change', {})

        emissions = 0

        for change_type, hectares in land_use.items():
            factor = self.emission_factors.get(change_type, 0)
            emissions += hectares * factor

        return emissions

    def calculate_transportation_emissions(self, activities: Dict) -> float:
        """Calculate emissions from transportation."""
        transport = activities.get('transportation', {})

        emissions = 0

        # Calculate based on distance and vehicle type
        for vehicle_type, km_traveled in transport.items():
            if vehicle_type == 'truck':
                emissions += km_traveled * 0.8  # kg CO2 per km for diesel truck
            elif vehicle_type == 'tractor':
                emissions += km_traveled * 0.6  # kg CO2 per km for tractor
            else:
                emissions += km_traveled * 0.5  # Default factor

        return emissions

    def calculate_carbon_sequestration(self, activities: Dict) -> float:
        """Calculate carbon sequestration from sustainable practices."""
        sequestration = 0

        # Cover crops
        cover_crop_area = activities.get('cover_crop_area', 0)
        sequestration += cover_crop_area * self.sequestration_factors['cover_crops']

        # Agroforestry
        agroforestry_area = activities.get('agroforestry_area', 0)
        sequestration += agroforestry_area * self.sequestration_factors['agroforestry']

        # Grassland restoration
        grassland_area = activities.get('grassland_restoration', 0)
        sequestration += grassland_area * self.sequestration_factors['grassland_restoration']

        # No-till practices
        no_till_area = activities.get('no_till_area', 0)
        sequestration += no_till_area * self.sequestration_factors['no_till_practice']

        # Organic matter increase
        organic_matter_increase = activities.get('organic_matter_increase', 0)
        sequestration += organic_matter_increase * self.sequestration_factors['organic_matter_increase']

        # Composting
        compost_produced = activities.get('compost_produced_tons', 0)
        sequestration += compost_produced * self.sequestration_factors['composting']

        return sequestration

    def assess_carbon_intensity(self, net_footprint: float) -> Dict:
        """Assess carbon intensity relative to industry benchmarks."""
        # Benchmarks (kg CO2 per hectare per year)
        benchmarks = {
            'conventional_farming': 5000,
            'sustainable_farming': 3500,
            'regenerative_farming': 2000,
            'organic_farming': 3000,
            'precision_agriculture': 2500
        }

        assessment = {}
        for benchmark_type, benchmark_value in benchmarks.items():
            if net_footprint < benchmark_value:
                assessment[benchmark_type] = f"{((benchmark_value - net_footprint) / benchmark_value * 100):.1f}% better than {benchmark_type}"
            else:
                assessment[benchmark_type] = f"{((net_footprint - benchmark_value) / benchmark_value * 100):.1f}% worse than {benchmark_type}"

        # Overall rating
        if net_footprint < 2000:
            rating = 'Excellent'
        elif net_footprint < 3500:
            rating = 'Good'
        elif net_footprint < 5000:
            rating = 'Average'
        else:
            rating = 'Poor'

        return {
            'rating': rating,
            'benchmark_comparison': assessment,
            'industry_percentile': self.calculate_percentile(net_footprint)
        }

    def calculate_percentile(self, footprint: float) -> str:
        """Calculate percentile ranking based on carbon footprint."""
        if footprint < 2000:
            return 'Top 10%'
        elif footprint < 3000:
            return 'Top 25%'
        elif footprint < 4000:
            return 'Top 50%'
        elif footprint < 5000:
            return 'Bottom 50%'
        else:
            return 'Bottom 25%'

    def identify_reduction_opportunities(self, emissions: Dict) -> List[Dict]:
        """Identify opportunities for carbon footprint reduction."""
        opportunities = []

        # Sort emissions by impact
        sorted_emissions = sorted(emissions.items(), key=lambda x: x[1], reverse=True)

        for category, emission_amount in sorted_emissions:
            if emission_amount > 100:  # Only consider significant emissions
                opportunity = self.get_reduction_strategy(category, emission_amount)
                if opportunity:
                    opportunities.append(opportunity)

        # Add sequestration opportunities
        opportunities.extend([
            {
                'category': 'sequestration',
                'strategy': 'Implement cover cropping',
                'potential_reduction': '1.5 tons CO2/ha/year',
                'implementation_cost': 'Low',
                'timeline': '1 growing season'
            },
            {
                'category': 'sequestration',
                'strategy': 'Adopt no-till practices',
                'potential_reduction': '0.8 tons CO2/ha/year',
                'implementation_cost': 'Medium',
                'timeline': 'Immediate'
            }
        ])

        return opportunities[:5]  # Return top 5 opportunities

    def get_reduction_strategy(self, category: str, emission_amount: float) -> Dict:
        """Get specific reduction strategy for emission category."""
        strategies = {
            'energy_use': {
                'strategy': 'Switch to electric machinery and renewable energy',
                'potential_reduction': '30-50%',
                'implementation_cost': 'High',
                'timeline': '1-2 years'
            },
            'fertilizer_use': {
                'strategy': 'Optimize fertilizer application with precision agriculture',
                'potential_reduction': '20-40%',
                'implementation_cost': 'Medium',
                'timeline': '1 growing season'
            },
            'pesticide_use': {
                'strategy': 'Implement integrated pest management',
                'potential_reduction': '25-35%',
                'implementation_cost': 'Low',
                'timeline': 'Immediate'
            },
            'machinery_use': {
                'strategy': 'Use fuel-efficient machinery and optimize field operations',
                'potential_reduction': '15-25%',
                'implementation_cost': 'Medium',
                'timeline': 'Equipment replacement cycle'
            },
            'irrigation': {
                'strategy': 'Upgrade to drip irrigation systems',
                'potential_reduction': '40-60%',
                'implementation_cost': 'High',
                'timeline': '1 growing season'
            },
            'tillage_practices': {
                'strategy': 'Adopt reduced or no-till practices',
                'potential_reduction': '50-70%',
                'implementation_cost': 'Low',
                'timeline': 'Immediate'
            }
        }

        return strategies.get(category)

    def calculate_offsetting_requirements(self, net_footprint: float) -> Dict:
        """Calculate carbon offsetting requirements."""
        if net_footprint <= 0:
            return {
                'offsetting_needed': False,
                'message': 'Carbon footprint is neutral or negative - no offsetting required'
            }

        # Carbon offset cost (approximate $ per ton CO2)
        offset_cost_per_ton = 25

        annual_offset_cost = net_footprint * offset_cost_per_ton / 1000  # Convert to tons

        return {
            'offsetting_needed': True,
            'tons_to_offset': round(net_footprint / 1000, 2),
            'estimated_cost': round(annual_offset_cost, 2),
            'offsetting_methods': [
                'Reforestation projects',
                'Renewable energy certificates',
                'Methane capture projects',
                'Soil carbon sequestration programs'
            ],
            'recommended_approach': 'Combine direct emission reductions with targeted offsetting'
        }

    def generate_carbon_report(self, farm_activities: Dict) -> Dict:
        """Generate comprehensive carbon footprint report."""
        footprint_analysis = self.calculate_carbon_footprint(farm_activities)

        # Add trend analysis
        trend_analysis = self.analyze_emission_trends(farm_activities)

        # Add regulatory compliance
        compliance_status = self.check_regulatory_compliance(footprint_analysis)

        report = {
            'farm_activities': farm_activities,
            'carbon_analysis': footprint_analysis,
            'trend_analysis': trend_analysis,
            'regulatory_compliance': compliance_status,
            'action_plan': self.create_carbon_action_plan(footprint_analysis),
            'monitoring_recommendations': self.create_carbon_monitoring_plan()
        }

        return report

    def analyze_emission_trends(self, activities: Dict) -> Dict:
        """Analyze trends in carbon emissions."""
        # This would typically use historical data
        return {
            'emission_trend': 'decreasing',
            'key_improvements': ['Reduced fertilizer use', 'Improved irrigation efficiency'],
            'areas_of_concern': ['Machinery fuel consumption'],
            'projected_reduction': '15-20% over next year',
            'benchmark_progress': 'On track for carbon neutrality by 2030'
        }

    def check_regulatory_compliance(self, analysis: Dict) -> Dict:
        """Check compliance with carbon regulations."""
        net_footprint = analysis.get('net_carbon_footprint', 0)

        # Simplified compliance check
        if net_footprint < 3000:  # kg CO2 per hectare
            compliance_status = 'Compliant'
            requirements = 'No additional requirements'
        else:
            compliance_status = 'Non-compliant'
            requirements = 'Implement carbon reduction measures or purchase offsets'

        return {
            'status': compliance_status,
            'requirements': requirements,
            'reporting_frequency': 'Annual',
            'upcoming_deadlines': 'End of current fiscal year'
        }

    def create_carbon_action_plan(self, analysis: Dict) -> Dict:
        """Create action plan for carbon footprint reduction."""
        return {
            'immediate_actions': [
                'Conduct detailed energy audit',
                'Implement no-till practices where possible',
                'Optimize fertilizer application timing'
            ],
            'short_term_goals': {
                '6_months': 'Reduce emissions by 10-15%',
                '12_months': 'Achieve carbon neutral status'
            },
            'long_term_vision': {
                '2_years': 'Become carbon negative',
                '5_years': 'Achieve net-zero agriculture status'
            },
            'investment_requirements': {
                'low_cost': ['$0-5,000', ['Precision agriculture software', 'Basic training']],
                'medium_cost': ['$5,000-20,000', ['Drip irrigation systems', 'Electric machinery']],
                'high_cost': ['$20,000+', ['Solar power systems', 'Advanced automation']]
            },
            'success_metrics': [
                'Annual emission reduction percentage',
                'Cost per ton of CO2 reduced',
                'ROI on carbon reduction investments',
                'Progress toward carbon neutrality goals'
            ]
        }

    def create_carbon_monitoring_plan(self) -> Dict:
        """Create monitoring plan for carbon emissions."""
        return {
            'monitoring_frequency': {
                'daily': ['Energy consumption tracking'],
                'weekly': ['Fuel usage monitoring', 'Equipment efficiency checks'],
                'monthly': ['Emission calculation', 'Sequestration measurement'],
                'quarterly': ['Comprehensive carbon audit', 'Offset portfolio review'],
                'annually': ['Full carbon footprint assessment', 'Regulatory reporting']
            },
            'key_metrics': [
                'Total CO2 emissions (kg)',
                'Carbon sequestration (kg)',
                'Net carbon footprint (kg)',
                'Emission intensity (kg/ha)',
                'Reduction progress (%)'
            ],
            'data_collection_methods': [
                'Fuel consumption logs',
                'Electricity meter readings',
                'Input usage records',
                'Soil carbon measurements',
                'Satellite imagery for land use'
            ],
            'reporting_requirements': [
                'Monthly internal reports',
                'Quarterly stakeholder updates',
                'Annual regulatory filings',
                'Certification audit data'
            ]
        }

    def calculate_life_cycle_assessment(self, crop_type: str, farm_size: float) -> Dict:
        """Calculate full life cycle carbon assessment for a crop."""
        # Simplified LCA for demonstration
        lca_factors = {
            'wheat': {
                'land_preparation': 0.3,
                'cultivation': 0.25,
                'harvesting': 0.15,
                'processing': 0.2,
                'transport': 0.1
            },
            'rice': {
                'land_preparation': 0.4,
                'cultivation': 0.35,
                'harvesting': 0.1,
                'processing': 0.1,
                'transport': 0.05
            },
            'corn': {
                'land_preparation': 0.35,
                'cultivation': 0.3,
                'harvesting': 0.15,
                'processing': 0.15,
                'transport': 0.05
            }
        }

        crop_factors = lca_factors.get(crop_type, lca_factors['wheat'])

        # Calculate emissions for each stage
        base_emission = 1000  # kg CO2 per hectare (example)
        lca_emissions = {}

        for stage, factor in crop_factors.items():
            lca_emissions[stage] = base_emission * factor * farm_size

        total_lca_emission = sum(lca_emissions.values())

        return {
            'crop_type': crop_type,
            'farm_size_ha': farm_size,
            'life_cycle_emissions': {k: round(v, 2) for k, v in lca_emissions.items()},
            'total_lca_emission': round(total_lca_emission, 2),
            'emission_per_hectare': round(total_lca_emission / farm_size, 2),
            'hotspots': sorted(lca_emissions.items(), key=lambda x: x[1], reverse=True)[:3],
            'improvement_opportunities': self.get_lca_improvements(crop_type, lca_emissions)
        }

    def get_lca_improvements(self, crop_type: str, emissions: Dict) -> List[Dict]:
        """Get improvement opportunities for life cycle emissions."""
        improvements = []

        max_emission_stage = max(emissions.items(), key=lambda x: x[1])[0]

        if max_emission_stage == 'land_preparation':
            improvements.append({
                'stage': 'land_preparation',
                'improvement': 'Adopt minimum tillage practices',
                'potential_reduction': '40-60%',
                'difficulty': 'Medium'
            })

        elif max_emission_stage == 'cultivation':
            improvements.append({
                'stage': 'cultivation',
                'improvement': 'Implement precision fertilizer application',
                'potential_reduction': '25-35%',
                'difficulty': 'Medium'
            })

        elif max_emission_stage == 'processing':
            improvements.append({
                'stage': 'processing',
                'improvement': 'Use energy-efficient processing equipment',
                'potential_reduction': '30-45%',
                'difficulty': 'High'
            })

        return improvements
