"""
Database Schema and Models for Sustainable Agriculture System
=============================================================

This module defines the SQLite database schema and models for storing:
- Farmer profiles and preferences
- Crop data and recommendations
- Environmental impact metrics
- Market data and trends
- Weather information
- Sustainability scores
"""

import sqlite3
import json
from datetime import datetime, date
from typing import Dict, List, Optional, Any
from pathlib import Path
import logging

logger = logging.getLogger(__name__)

class DatabaseManager:
    """SQLite database manager for the sustainable agriculture system."""

    def __init__(self, db_path: str = None):
        if db_path is None:
            db_path = Path(__file__).parent.parent / 'database' / 'sustainable_agriculture.db'
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.conn = None
        self.initialize_database()

    def get_connection(self):
        """Get database connection with row factory."""
        if self.conn is None:
            self.conn = sqlite3.connect(str(self.db_path))
            self.conn.row_factory = sqlite3.Row
        return self.conn

    def initialize_database(self):
        """Initialize database tables."""
        conn = self.get_connection()
        cursor = conn.cursor()

        # Create tables
        cursor.executescript('''
            -- Farmers table
            CREATE TABLE IF NOT EXISTS farmers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                location TEXT,
                farm_size REAL,
                soil_type TEXT,
                water_access TEXT,
                financial_goals TEXT,
                preferences TEXT, -- JSON string
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );

            -- Crops table
            CREATE TABLE IF NOT EXISTS crops (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                category TEXT,
                season TEXT,
                water_requirement REAL,
                carbon_footprint REAL,
                nutritional_value TEXT, -- JSON string
                market_price REAL,
                sustainability_score REAL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );

            -- Recommendations table
            CREATE TABLE IF NOT EXISTS recommendations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                farmer_id INTEGER,
                crop_id INTEGER,
                recommendation_type TEXT, -- 'planting', 'watering', 'fertilizer', etc.
                recommendation_text TEXT,
                sustainability_impact TEXT, -- JSON string
                economic_impact TEXT, -- JSON string
                confidence_score REAL,
                agent_name TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (farmer_id) REFERENCES farmers (id),
                FOREIGN KEY (crop_id) REFERENCES crops (id)
            );

            -- Environmental metrics table
            CREATE TABLE IF NOT EXISTS environmental_metrics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                farmer_id INTEGER,
                crop_id INTEGER,
                metric_type TEXT, -- 'carbon', 'water', 'soil_health', 'biodiversity'
                value REAL,
                unit TEXT,
                date_recorded DATE,
                location TEXT,
                notes TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (farmer_id) REFERENCES farmers (id),
                FOREIGN KEY (crop_id) REFERENCES crops (id)
            );

            -- Market data table
            CREATE TABLE IF NOT EXISTS market_data (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                crop_name TEXT,
                region TEXT,
                price_per_kg REAL,
                demand_level TEXT,
                supply_level TEXT,
                seasonal_trend TEXT,
                date_recorded DATE,
                source TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );

            -- Weather data table
            CREATE TABLE IF NOT EXISTS weather_data (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                location TEXT,
                temperature REAL,
                humidity REAL,
                rainfall REAL,
                wind_speed REAL,
                soil_moisture REAL,
                date_recorded DATE,
                forecast TEXT, -- JSON string
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );

            -- Agent conversations table
            CREATE TABLE IF NOT EXISTS agent_conversations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT,
                agent_name TEXT,
                message_type TEXT, -- 'user_input', 'agent_response', 'agent_to_agent'
                message_content TEXT,
                metadata TEXT, -- JSON string
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );

            -- Sustainability scores table
            CREATE TABLE IF NOT EXISTS sustainability_scores (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                farmer_id INTEGER,
                crop_id INTEGER,
                overall_score REAL,
                carbon_score REAL,
                water_score REAL,
                soil_score REAL,
                biodiversity_score REAL,
                economic_score REAL,
                date_calculated DATE,
                recommendations TEXT, -- JSON string
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (farmer_id) REFERENCES farmers (id),
                FOREIGN KEY (crop_id) REFERENCES crops (id)
            );

            -- Create indexes for better performance
            CREATE INDEX IF NOT EXISTS idx_farmers_location ON farmers(location);
            CREATE INDEX IF NOT EXISTS idx_recommendations_farmer ON recommendations(farmer_id);
            CREATE INDEX IF NOT EXISTS idx_environmental_farmer ON environmental_metrics(farmer_id);
            CREATE INDEX IF NOT EXISTS idx_market_crop_region ON market_data(crop_name, region);
            CREATE INDEX IF NOT EXISTS idx_weather_location ON weather_data(location);
        ''')

        conn.commit()
        logger.info("Database initialized successfully")

    def add_farmer(self, name: str, location: str = None, farm_size: float = None,
                   soil_type: str = None, water_access: str = None,
                   financial_goals: str = None, preferences: Dict = None) -> int:
        """Add a new farmer to the database."""
        conn = self.get_connection()
        cursor = conn.cursor()

        cursor.execute('''
            INSERT INTO farmers (name, location, farm_size, soil_type, water_access,
                               financial_goals, preferences, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
        ''', (name, location, farm_size, soil_type, water_access,
              financial_goals, json.dumps(preferences) if preferences else None))

        farmer_id = cursor.lastrowid
        conn.commit()
        return farmer_id

    def add_crop(self, name: str, category: str, season: str, water_requirement: float,
                 carbon_footprint: float, nutritional_value: Dict = None,
                 market_price: float = None, sustainability_score: float = None) -> int:
        """Add a new crop to the database."""
        conn = self.get_connection()
        cursor = conn.cursor()

        cursor.execute('''
            INSERT INTO crops (name, category, season, water_requirement, carbon_footprint,
                             nutritional_value, market_price, sustainability_score)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (name, category, season, water_requirement, carbon_footprint,
              json.dumps(nutritional_value) if nutritional_value else None,
              market_price, sustainability_score))

        crop_id = cursor.lastrowid
        conn.commit()
        return crop_id

    def add_recommendation(self, farmer_id: int, crop_id: int, recommendation_type: str,
                          recommendation_text: str, sustainability_impact: Dict = None,
                          economic_impact: Dict = None, confidence_score: float = None,
                          agent_name: str = None) -> int:
        """Add a recommendation to the database."""
        conn = self.get_connection()
        cursor = conn.cursor()

        cursor.execute('''
            INSERT INTO recommendations (farmer_id, crop_id, recommendation_type,
                                       recommendation_text, sustainability_impact,
                                       economic_impact, confidence_score, agent_name)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (farmer_id, crop_id, recommendation_type, recommendation_text,
              json.dumps(sustainability_impact) if sustainability_impact else None,
              json.dumps(economic_impact) if economic_impact else None,
              confidence_score, agent_name))

        rec_id = cursor.lastrowid
        conn.commit()
        return rec_id

    def get_farmer_recommendations(self, farmer_id: int) -> List[Dict]:
        """Get all recommendations for a specific farmer."""
        conn = self.get_connection()
        cursor = conn.cursor()

        cursor.execute('''
            SELECT r.*, c.name as crop_name, f.name as farmer_name
            FROM recommendations r
            JOIN crops c ON r.crop_id = c.id
            JOIN farmers f ON r.farmer_id = f.id
            WHERE r.farmer_id = ?
            ORDER BY r.created_at DESC
        ''', (farmer_id,))

        recommendations = []
        for row in cursor.fetchall():
            rec = dict(row)
            rec['sustainability_impact'] = json.loads(rec['sustainability_impact']) if rec['sustainability_impact'] else None
            rec['economic_impact'] = json.loads(rec['economic_impact']) if rec['economic_impact'] else None
            recommendations.append(rec)

        return recommendations

    def calculate_sustainability_score(self, farmer_id: int, crop_id: int) -> Dict:
        """Calculate comprehensive sustainability score for a farmer-crop combination."""
        conn = self.get_connection()
        cursor = conn.cursor()

        # Get environmental metrics
        cursor.execute('''
            SELECT metric_type, AVG(value) as avg_value
            FROM environmental_metrics
            WHERE farmer_id = ? AND crop_id = ?
            GROUP BY metric_type
        ''', (farmer_id, crop_id))

        metrics = {row['metric_type']: row['avg_value'] for row in cursor.fetchall()}

        # Calculate individual scores (0-100 scale)
        carbon_score = max(0, 100 - (metrics.get('carbon', 0) * 40))  # Lower carbon is better
        water_score = max(0, 100 - (metrics.get('water', 0) / 15))  # Lower water usage is better
        soil_score = min(100, metrics.get('soil_health', 50))  # Higher soil health is better
        biodiversity_score = min(100, metrics.get('biodiversity', 50))  # Higher biodiversity is better

        # Overall sustainability score
        overall_score = (carbon_score * 0.3 + water_score * 0.3 +
                        soil_score * 0.2 + biodiversity_score * 0.2)

        # Store the score
        cursor.execute('''
            INSERT INTO sustainability_scores (farmer_id, crop_id, overall_score,
                                             carbon_score, water_score, soil_score,
                                             biodiversity_score, date_calculated)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (farmer_id, crop_id, overall_score, carbon_score, water_score,
              soil_score, biodiversity_score, date.today()))

        conn.commit()

        return {
            'overall_score': overall_score,
            'carbon_score': carbon_score,
            'water_score': water_score,
            'soil_score': soil_score,
            'biodiversity_score': biodiversity_score,
            'date_calculated': date.today().isoformat()
        }

    def get_market_trends(self, crop_name: str, region: str = None, days: int = 30) -> List[Dict]:
        """Get market trends for a specific crop."""
        conn = self.get_connection()
        cursor = conn.cursor()

        query = '''
            SELECT * FROM market_data
            WHERE crop_name = ? AND date_recorded >= date('now', '-{} days')
        '''.format(days)

        params = [crop_name]
        if region:
            query += ' AND region = ?'
            params.append(region)

        query += ' ORDER BY date_recorded DESC'

        cursor.execute(query, params)

        return [dict(row) for row in cursor.fetchall()]

    def close(self):
        """Close database connection."""
        if self.conn:
            self.conn.close()
            self.conn = None
