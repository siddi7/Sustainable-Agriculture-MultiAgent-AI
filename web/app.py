"""
Web Dashboard for Sustainable Agriculture Multi-Agent System
==========================================================

Modern, responsive web interface for farmers to interact with the AI system,
view sustainability metrics, and manage their agricultural operations.
"""

import asyncio
import json
import os
import sys
from datetime import datetime, date
from pathlib import Path
from flask import Flask, render_template, request, jsonify, session, redirect, url_for
import logging

# Add project root to path
sys.path.append(str(Path(__file__).parent))

from main import system
from database.models import DatabaseManager
from utils.sustainability_scorer import SustainabilityScorer
from utils.carbon_calculator import CarbonFootprintCalculator
from utils.water_optimizer import WaterOptimizationSystem
from utils.soil_monitor import SoilHealthMonitor

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'sustainable-agriculture-secret-key')

# Initialize database
db = DatabaseManager()

# HTML Templates (embedded for simplicity)
DASHBOARD_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Sustainable Agriculture Dashboard</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <script src="https://unpkg.com/lucide@latest/dist/umd/lucide.js"></script>
</head>
<body class="bg-gray-50">
    <!-- Navigation -->
    <nav class="bg-green-600 text-white shadow-lg">
        <div class="max-w-7xl mx-auto px-4">
            <div class="flex justify-between items-center py-4">
                <div class="flex items-center space-x-4">
                    <i data-lucide="sprout" class="w-8 h-8"></i>
                    <h1 class="text-xl font-bold">Sustainable Agriculture Hub</h1>
                </div>
                <div class="flex space-x-4">
                    <a href="#dashboard" class="hover:bg-green-700 px-3 py-2 rounded">Dashboard</a>
                    <a href="#agents" class="hover:bg-green-700 px-3 py-2 rounded">AI Agents</a>
                    <a href="#analytics" class="hover:bg-green-700 px-3 py-2 rounded">Analytics</a>
                    <a href="#profile" class="hover:bg-green-700 px-3 py-2 rounded">Profile</a>
                </div>
            </div>
        </div>
    </nav>

    <!-- Main Content -->
    <div class="max-w-7xl mx-auto px-4 py-8">
        <!-- Welcome Section -->
        <div class="bg-white rounded-lg shadow-md p-6 mb-8">
            <h2 class="text-2xl font-bold text-gray-800 mb-4">Welcome to Your Sustainable Farming Dashboard</h2>
            <p class="text-gray-600">Get personalized AI-powered recommendations for sustainable agriculture practices.</p>
        </div>

        <!-- Quick Stats -->
        <div class="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
            <div class="bg-white rounded-lg shadow-md p-6">
                <div class="flex items-center">
                    <i data-lucide="leaf" class="w-8 h-8 text-green-600 mr-3"></i>
                    <div>
                        <p class="text-sm text-gray-600">Sustainability Score</p>
                        <p class="text-2xl font-bold text-green-600">{{ sustainability_score }}</p>
                    </div>
                </div>
            </div>
            <div class="bg-white rounded-lg shadow-md p-6">
                <div class="flex items-center">
                    <i data-lucide="droplets" class="w-8 h-8 text-blue-600 mr-3"></i>
                    <div>
                        <p class="text-sm text-gray-600">Water Efficiency</p>
                        <p class="text-2xl font-bold text-blue-600">{{ water_efficiency }}%</p>
                    </div>
                </div>
            </div>
            <div class="bg-white rounded-lg shadow-md p-6">
                <div class="flex items-center">
                    <i data-lucide="cloud" class="w-8 h-8 text-gray-600 mr-3"></i>
                    <div>
                        <p class="text-sm text-gray-600">Carbon Footprint</p>
                        <p class="text-2xl font-bold text-gray-600">{{ carbon_footprint }} kg CO2</p>
                    </div>
                </div>
            </div>
            <div class="bg-white rounded-lg shadow-md p-6">
                <div class="flex items-center">
                    <i data-lucide="trending-up" class="w-8 h-8 text-purple-600 mr-3"></i>
                    <div>
                        <p class="text-sm text-gray-600">Yield Optimization</p>
                        <p class="text-2xl font-bold text-purple-600">+{{ yield_increase }}%</p>
                    </div>
                </div>
            </div>
        </div>

        <!-- AI Agent Interaction -->
        <div class="bg-white rounded-lg shadow-md p-6 mb-8">
            <h3 class="text-xl font-bold text-gray-800 mb-4">AI Agent Consultation</h3>
            <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 mb-6">
                <div class="bg-green-50 p-4 rounded-lg">
                    <i data-lucide="user-check" class="w-6 h-6 text-green-600 mb-2"></i>
                    <h4 class="font-semibold text-green-800">Farmer Advisor</h4>
                    <p class="text-sm text-green-600">Personalized farming advice</p>
                    <button onclick="consultAgent('farmer_advisor')" class="mt-2 bg-green-600 text-white px-4 py-2 rounded text-sm hover:bg-green-700">Consult</button>
                </div>
                <div class="bg-blue-50 p-4 rounded-lg">
                    <i data-lucide="trending-up" class="w-6 h-6 text-blue-600 mb-2"></i>
                    <h4 class="font-semibold text-blue-800">Market Researcher</h4>
                    <p class="text-sm text-blue-600">Market trends & pricing</p>
                    <button onclick="consultAgent('market_researcher')" class="mt-2 bg-blue-600 text-white px-4 py-2 rounded text-sm hover:bg-blue-700">Consult</button>
                </div>
                <div class="bg-yellow-50 p-4 rounded-lg">
                    <i data-lucide="cloud-rain" class="w-6 h-6 text-yellow-600 mb-2"></i>
                    <h4 class="font-semibold text-yellow-800">Weather Station</h4>
                    <p class="text-sm text-yellow-600">Weather forecasts & alerts</p>
                    <button onclick="consultAgent('weather_station')" class="mt-2 bg-yellow-600 text-white px-4 py-2 rounded text-sm hover:bg-yellow-700">Consult</button>
                </div>
                <div class="bg-purple-50 p-4 rounded-lg">
                    <i data-lucide="graduation-cap" class="w-6 h-6 text-purple-600 mb-2"></i>
                    <h4 class="font-semibold text-purple-800">Agricultural Expert</h4>
                    <p class="text-sm text-purple-600">Expert disease & soil analysis</p>
                    <button onclick="consultAgent('agricultural_expert')" class="mt-2 bg-purple-600 text-white px-4 py-2 rounded text-sm hover:bg-purple-700">Consult</button>
                </div>
            </div>

            <!-- Agent Consultation Form -->
            <div id="consultation-form" class="hidden bg-gray-50 p-4 rounded-lg">
                <h4 class="font-semibold mb-3">Consult AI Agent</h4>
                <form id="agent-form">
                    <div class="grid grid-cols-1 md:grid-cols-2 gap-4 mb-4">
                        <div>
                            <label class="block text-sm font-medium text-gray-700 mb-1">Agent</label>
                            <select id="selected-agent" name="agent" class="w-full p-2 border border-gray-300 rounded">
                                <option value="farmer_advisor">Farmer Advisor</option>
                                <option value="market_researcher">Market Researcher</option>
                                <option value="weather_station">Weather Station</option>
                                <option value="agricultural_expert">Agricultural Expert</option>
                            </select>
                        </div>
                        <div>
                            <label class="block text-sm font-medium text-gray-700 mb-1">Query Type</label>
                            <select id="query-type" name="query_type" class="w-full p-2 border border-gray-300 rounded">
                                <option value="general_consultation">General Consultation</option>
                                <option value="crop_recommendation">Crop Recommendation</option>
                                <option value="sustainability_assessment">Sustainability Assessment</option>
                                <option value="market_analysis">Market Analysis</option>
                                <option value="weather_advice">Weather Advice</option>
                                <option value="soil_health_analysis">Soil Health Analysis</option>
                            </select>
                        </div>
                    </div>
                    <div class="mb-4">
                        <label class="block text-sm font-medium text-gray-700 mb-1">Your Question/Query</label>
                        <textarea id="query-text" name="query" rows="4" class="w-full p-2 border border-gray-300 rounded" placeholder="Describe your farming question or request..."></textarea>
                    </div>
                    <div class="flex space-x-4">
                        <button type="button" onclick="submitConsultation()" class="bg-green-600 text-white px-6 py-2 rounded hover:bg-green-700">Submit Consultation</button>
                        <button type="button" onclick="cancelConsultation()" class="bg-gray-500 text-white px-6 py-2 rounded hover:bg-gray-600">Cancel</button>
                    </div>
                </form>
            </div>

            <!-- Consultation Response -->
            <div id="consultation-response" class="hidden bg-blue-50 p-4 rounded-lg mt-4">
                <h4 class="font-semibold mb-3">AI Agent Response</h4>
                <div id="response-content" class="text-gray-700"></div>
            </div>
        </div>

        <!-- Sustainability Analytics -->
        <div class="bg-white rounded-lg shadow-md p-6 mb-8">
            <h3 class="text-xl font-bold text-gray-800 mb-4">Sustainability Analytics</h3>
            <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">
                <div>
                    <h4 class="font-semibold text-gray-700 mb-3">Sustainability Score Trend</h4>
                    <canvas id="sustainabilityChart" width="400" height="200"></canvas>
                </div>
                <div>
                    <h4 class="font-semibold text-gray-700 mb-3">Environmental Impact</h4>
                    <canvas id="environmentalChart" width="400" height="200"></canvas>
                </div>
            </div>
        </div>

        <!-- Recommendations -->
        <div class="bg-white rounded-lg shadow-md p-6">
            <h3 class="text-xl font-bold text-gray-800 mb-4">AI Recommendations</h3>
            <div id="recommendations-list" class="space-y-4">
                <div class="flex items-start space-x-3 p-3 bg-green-50 rounded-lg">
                    <i data-lucide="lightbulb" class="w-5 h-5 text-green-600 mt-0.5"></i>
                    <div>
                        <h4 class="font-semibold text-green-800">Implement Cover Cropping</h4>
                        <p class="text-green-700 text-sm">Plant cover crops to improve soil health and reduce erosion by 40%.</p>
                    </div>
                </div>
                <div class="flex items-start space-x-3 p-3 bg-blue-50 rounded-lg">
                    <i data-lucide="droplets" class="w-5 h-5 text-blue-600 mt-0.5"></i>
                    <div>
                        <h4 class="font-semibold text-blue-800">Optimize Irrigation</h4>
                        <p class="text-blue-700 text-sm">Switch to drip irrigation to save up to 30% water usage.</p>
                    </div>
                </div>
                <div class="flex items-start space-x-3 p-3 bg-yellow-50 rounded-lg">
                    <i data-lucide="leaf" class="w-5 h-5 text-yellow-600 mt-0.5"></i>
                    <div>
                        <h4 class="font-semibold text-yellow-800">Adopt Conservation Tillage</h4>
                        <p class="text-yellow-700 text-sm">Reduce tillage to preserve soil structure and organic matter.</p>
                    </div>
                </div>
            </div>
        </div>
    </div>

    <!-- Footer -->
    <footer class="bg-gray-800 text-white mt-12">
        <div class="max-w-7xl mx-auto px-4 py-8">
            <div class="text-center">
                <p>&copy; 2024 Sustainable Agriculture Multi-Agent AI System. Powered by Advanced AI Technology.</p>
            </div>
        </div>
    </footer>

    <script>
        // Initialize Lucide icons
        lucide.createIcons();

        // Chart.js initialization
        const ctx1 = document.getElementById('sustainabilityChart').getContext('2d');
        const sustainabilityChart = new Chart(ctx1, {
            type: 'line',
            data: {
                labels: ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun'],
                datasets: [{
                    label: 'Sustainability Score',
                    data: [65, 68, 72, 75, 78, 82],
                    borderColor: 'rgb(34, 197, 94)',
                    backgroundColor: 'rgba(34, 197, 94, 0.1)',
                    tension: 0.4
                }]
            },
            options: {
                responsive: true,
                plugins: {
                    legend: { display: false }
                }
            }
        });

        const ctx2 = document.getElementById('environmentalChart').getContext('2d');
        const environmentalChart = new Chart(ctx2, {
            type: 'doughnut',
            data: {
                labels: ['Carbon Sequestration', 'Water Savings', 'Soil Health', 'Biodiversity'],
                datasets: [{
                    data: [35, 25, 20, 20],
                    backgroundColor: [
                        'rgb(34, 197, 94)',
                        'rgb(59, 130, 246)',
                        'rgb(245, 158, 11)',
                        'rgb(168, 85, 247)'
                    ]
                }]
            },
            options: {
                responsive: true,
                plugins: {
                    legend: { position: 'bottom' }
                }
            }
        });

        // Agent consultation functions
        function consultAgent(agentType) {
            document.getElementById('selected-agent').value = agentType;
            document.getElementById('consultation-form').classList.remove('hidden');
            document.getElementById('consultation-response').classList.add('hidden');
        }

        function cancelConsultation() {
            document.getElementById('consultation-form').classList.add('hidden');
            document.getElementById('agent-form').reset();
        }

        async function submitConsultation() {
            const formData = new FormData(document.getElementById('agent-form'));
            const data = {
                agent: formData.get('agent'),
                query_type: formData.get('query_type'),
                query: formData.get('query'),
                farmer_id: 1  // In real app, get from session
            };

            try {
                const response = await fetch('/api/consult-agent', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify(data)
                });

                const result = await response.json();

                document.getElementById('response-content').innerHTML = `
                    <div class="mb-3">
                        <strong>Agent:</strong> ${result.agent || data.agent}<br>
                        <strong>Query Type:</strong> ${result.query_type || data.query_type}
                    </div>
                    <div class="bg-white p-3 rounded border">
                        ${result.response || result.error || 'No response received'}
                    </div>
                `;

                document.getElementById('consultation-form').classList.add('hidden');
                document.getElementById('consultation-response').classList.remove('hidden');

            } catch (error) {
                console.error('Error:', error);
                alert('Error submitting consultation. Please try again.');
            }
        }

        // Load dashboard data on page load
        window.onload = function() {
            loadDashboardData();
        };

        async function loadDashboardData() {
            try {
                const response = await fetch('/api/dashboard-data');
                const data = await response.json();

                // Update stats if data is available
                if (data.sustainability_score) {
                    // Update dashboard stats dynamically
                }
            } catch (error) {
                console.error('Error loading dashboard data:', error);
            }
        }
    </script>
</body>
</html>
"""

@app.route('/')
def dashboard():
    """Main dashboard page."""
    # Mock data for demonstration
    dashboard_data = {
        'sustainability_score': '78',
        'water_efficiency': '82',
        'carbon_footprint': '2450',
        'yield_increase': '23'
    }

    return render_template_string(DASHBOARD_TEMPLATE, **dashboard_data)

@app.route('/api/consult-agent', methods=['POST'])
def consult_agent():
    """API endpoint for agent consultation."""
    try:
        data = request.get_json()

        if not data:
            return jsonify({'error': 'No data provided'}), 400

        agent_type = data.get('agent')
        query_type = data.get('query_type')
        query = data.get('query')
        farmer_id = data.get('farmer_id', 1)

        if not all([agent_type, query_type, query]):
            return jsonify({'error': 'Missing required fields'}), 400

        # Prepare farmer request
        farmer_request = {
            'farmer_id': farmer_id,
            'request_type': query_type,
            'query': query,
            'agent': agent_type
        }

        # Process request through the system
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)

        try:
            result = loop.run_until_complete(system.process_farmer_request(farmer_request))
        finally:
            loop.close()

        return jsonify({
            'agent': agent_type,
            'query_type': query_type,
            'response': result
        })

    except Exception as e:
        logger.error(f"Error in agent consultation: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/dashboard-data')
def get_dashboard_data():
    """API endpoint for dashboard data."""
    try:
        # Mock dashboard data - in real implementation, would fetch from database
        data = {
            'sustainability_score': 78,
            'water_efficiency': 82,
            'carbon_footprint': 2450,
            'yield_increase': 23,
            'recommendations': [
                {
                    'title': 'Implement Cover Cropping',
                    'description': 'Plant cover crops to improve soil health and reduce erosion by 40%.',
                    'priority': 'high'
                },
                {
                    'title': 'Optimize Irrigation',
                    'description': 'Switch to drip irrigation to save up to 30% water usage.',
                    'priority': 'medium'
                }
            ]
        }

        return jsonify(data)

    except Exception as e:
        logger.error(f"Error fetching dashboard data: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/sustainability-assessment', methods=['POST'])
def sustainability_assessment():
    """API endpoint for sustainability assessment."""
    try:
        data = request.get_json()

        if not data:
            return jsonify({'error': 'No data provided'}), 400

        farmer_id = data.get('farmer_id', 1)

        # Gather assessment data
        environmental_data = data.get('environmental_data', {})
        economic_data = data.get('economic_data', {})
        social_data = data.get('social_data', {})

        # Perform assessment
        scorer = SustainabilityScorer()
        assessment = scorer.calculate_overall_sustainability_score(
            data, environmental_data, economic_data, social_data
        )

        return jsonify(assessment)

    except Exception as e:
        logger.error(f"Error in sustainability assessment: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/carbon-footprint', methods=['POST'])
def carbon_footprint():
    """API endpoint for carbon footprint calculation."""
    try:
        data = request.get_json()

        if not data:
            return jsonify({'error': 'No data provided'}), 400

        activities = data.get('farm_activities', {})

        # Calculate carbon footprint
        calculator = CarbonFootprintCalculator()
        footprint = calculator.calculate_carbon_footprint(activities)

        return jsonify(footprint)

    except Exception as e:
        logger.error(f"Error in carbon footprint calculation: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/water-optimization', methods=['POST'])
def water_optimization():
    """API endpoint for water optimization."""
    try:
        data = request.get_json()

        if not data:
            return jsonify({'error': 'No data provided'}), 400

        crop_type = data.get('crop_type')
        soil_type = data.get('soil_type', 'loam')
        field_area = data.get('field_area', 1)
        weather_data = data.get('weather_data', {})

        # Optimize irrigation
        optimizer = WaterOptimizationSystem()

        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)

        try:
            optimization = loop.run_until_complete(
                optimizer.optimize_irrigation_schedule(
                    crop_type, soil_type, field_area, weather_data
                )
            )
        finally:
            loop.close()

        return jsonify(optimization)

    except Exception as e:
        logger.error(f"Error in water optimization: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/soil-health', methods=['POST'])
def soil_health():
    """API endpoint for soil health analysis."""
    try:
        data = request.get_json()

        if not data:
            return jsonify({'error': 'No data provided'}), 400

        soil_tests = data.get('soil_tests', {})
        field_history = data.get('field_history', {})

        # Analyze soil health
        monitor = SoilHealthMonitor()
        assessment = monitor.assess_soil_health(soil_tests, field_history)

        return jsonify(assessment)

    except Exception as e:
        logger.error(f"Error in soil health analysis: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/system-health')
def system_health():
    """API endpoint for system health check."""
    try:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)

        try:
            health_status = loop.run_until_complete(system.perform_system_health_check())
        finally:
            loop.close()

        return jsonify(health_status)

    except Exception as e:
        logger.error(f"Error checking system health: {e}")
        return jsonify({'error': str(e)}), 500

def render_template_string(template, **context):
    """Simple template rendering function."""
    # This is a basic implementation - in production, use proper Flask templates
    result = template
    for key, value in context.items():
        result = result.replace('{{ ' + key + ' }}', str(value))
    return result

def create_sample_data():
    """Create sample data for demonstration."""
    try:
        # Add sample farmer
        db.add_farmer(
            name="John Farmer",
            location="California, USA",
            farm_size=50.0,
            soil_type="Loam",
            water_access="Well water",
            financial_goals="Sustainable profit maximization",
            preferences={
                "preferred_crops": ["wheat", "corn", "soybean"],
                "sustainability_priority": "high",
                "risk_tolerance": "medium"
            }
        )

        # Add sample crops
        db.add_crop("Wheat", "Cereal", "Winter", 450.0, 0.8, {"protein": "12-15g"}, 250.0, 85.0)
        db.add_crop("Corn", "Cereal", "Summer", 600.0, 1.2, {"starch": "70-75%"}, 180.0, 78.0)
        db.add_crop("Soybean", "Legume", "Summer", 500.0, 0.6, {"protein": "35-40%"}, 400.0, 90.0)

        logger.info("Sample data created successfully")

    except Exception as e:
        logger.error(f"Error creating sample data: {e}")

if __name__ == '__main__':
    # Create sample data
    create_sample_data()

    # Start the web application
    app.run(debug=True, host='0.0.0.0', port=5000)
