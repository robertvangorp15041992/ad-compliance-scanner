"""
Database module for Ad-Compliance Scanner
Handles PostgreSQL connection and CSV data import
"""

import pandas as pd
import psycopg2
from psycopg2.extras import RealDictCursor
import os
from typing import List, Dict, Optional
import logging

logger = logging.getLogger(__name__)

class DatabaseManager:
    def __init__(self):
        self.connection_params = {
            'host': os.getenv('DB_HOST', 'localhost'),
            'database': os.getenv('DB_NAME', 'ad_compliance'),
            'user': os.getenv('DB_USER', 'rob'),
            'password': os.getenv('DB_PASSWORD', ''),
            'port': os.getenv('DB_PORT', '5432')
        }
    
    def get_connection(self):
        """Get database connection"""
        try:
            return psycopg2.connect(**self.connection_params)
        except Exception as e:
            logger.warning(f"Database connection failed: {e}. Using mock data.")
            return None
    
    def create_tables(self):
        """Create the claims table if it doesn't exist"""
        create_table_sql = """
        CREATE TABLE IF NOT EXISTS claims (
            id SERIAL PRIMARY KEY,
            ingredient TEXT NOT NULL,
            country TEXT NOT NULL,
            claim TEXT NOT NULL,
            dosage TEXT,
            on_hold BOOLEAN DEFAULT FALSE,
            disclaimer TEXT,
            category TEXT,
            market_overview TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        
        CREATE INDEX IF NOT EXISTS idx_claims_country ON claims(country);
        CREATE INDEX IF NOT EXISTS idx_claims_ingredient ON claims(ingredient);
        CREATE INDEX IF NOT EXISTS idx_claims_claim ON claims(claim);
        """
        
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute(create_table_sql)
            conn.commit()
            cursor.close()
            conn.close()
            logger.info("Database tables created successfully")
        except Exception as e:
            logger.error(f"Error creating tables: {e}")
            raise
    
    def import_csv_data(self, csv_file_path: str):
        """
        Import claims data from CSV file
        Expected CSV columns:
        - ingredient
        - country
        - claim
        - dosage
        - Health claim pending European authorisation (→ on-hold flag)
        - claim use notes / disclaimers
        - category
        - market overview
        """
        try:
            # Read CSV file
            df = pd.read_csv(csv_file_path)
            
            # Clean column names (remove spaces, special characters)
            df.columns = df.columns.str.strip().str.lower().str.replace(' ', '_').str.replace('(', '').str.replace(')', '')
            
            # Map column names to expected format
            column_mapping = {
                'health_claim_pending_european_authorisation': 'on_hold',
                'claim_use_notes_/_disclaimers': 'disclaimer',
                'market_overview': 'market_overview'
            }
            
            df = df.rename(columns=column_mapping)
            
            # Ensure required columns exist
            required_columns = ['ingredient', 'country', 'claim']
            missing_columns = [col for col in required_columns if col not in df.columns]
            if missing_columns:
                raise ValueError(f"Missing required columns: {missing_columns}")
            
            # Fill missing values
            df['dosage'] = df.get('dosage', '')
            df['on_hold'] = df.get('on_hold', False)
            df['disclaimer'] = df.get('disclaimer', '')
            df['category'] = df.get('category', '')
            df['market_overview'] = df.get('market_overview', '')
            
            # Convert on_hold to boolean
            if 'on_hold' in df.columns:
                df['on_hold'] = df['on_hold'].astype(str).str.lower().isin(['true', '1', 'yes', 'on'])
            
            # Clear existing data
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute("DELETE FROM claims")
            
            # Insert new data
            insert_sql = """
            INSERT INTO claims (ingredient, country, claim, dosage, on_hold, disclaimer, category, market_overview)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """
            
            for _, row in df.iterrows():
                cursor.execute(insert_sql, (
                    row['ingredient'],
                    row['country'],
                    row['claim'],
                    row['dosage'],
                    row['on_hold'],
                    row['disclaimer'],
                    row['category'],
                    row['market_overview']
                ))
            
            conn.commit()
            cursor.close()
            conn.close()
            
            logger.info(f"Successfully imported {len(df)} claims from {csv_file_path}")
            return len(df)
            
        except Exception as e:
            logger.error(f"Error importing CSV data: {e}")
            raise
    
    def get_claims_by_country(self, countries: List[str]) -> List[Dict]:
        """Get all claims for specified countries"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            
            placeholders = ','.join(['%s'] * len(countries))
            query = f"""
            SELECT * FROM claims 
            WHERE country IN ({placeholders})
            ORDER BY ingredient, claim
            """
            
            cursor.execute(query, countries)
            results = cursor.fetchall()
            
            cursor.close()
            conn.close()
            
            return [dict(row) for row in results]
            
        except Exception as e:
            logger.error(f"Error fetching claims by country: {e}")
            raise
    
    def get_all_countries(self) -> List[str]:
        """Get list of all unique countries in the database"""
        try:
            conn = self.get_connection()
            if conn is None:
                # Return mock countries if no database connection
                return ["Netherlands", "Germany", "France", "Italy", "Spain", "Belgium", "Austria", "Sweden", "Denmark", "Finland"]
            
            cursor = conn.cursor()
            
            cursor.execute("SELECT DISTINCT country FROM claims ORDER BY country")
            results = cursor.fetchall()
            
            cursor.close()
            conn.close()
            
            return [row[0] for row in results]
            
        except Exception as e:
            logger.error(f"Error fetching countries: {e}")
            # Return mock countries as fallback
            return ["Netherlands", "Germany", "France", "Italy", "Spain", "Belgium", "Austria", "Sweden", "Denmark", "Finland"]
    
    def search_claims(self, search_term: str, countries: List[str] = None) -> List[Dict]:
        """Search claims by text similarity"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            
            base_query = """
            SELECT *, 
                   similarity(claim, %s) as similarity_score
            FROM claims 
            WHERE claim ILIKE %s
            """
            
            params = [search_term, f'%{search_term}%']
            
            if countries:
                placeholders = ','.join(['%s'] * len(countries))
                base_query += f" AND country IN ({placeholders})"
                params.extend(countries)
            
            base_query += " ORDER BY similarity_score DESC LIMIT 10"
            
            cursor.execute(base_query, params)
            results = cursor.fetchall()
            
            cursor.close()
            conn.close()
            
            return [dict(row) for row in results]
            
        except Exception as e:
            logger.error(f"Error searching claims: {e}")
            raise

# Initialize database manager
db_manager = DatabaseManager()
