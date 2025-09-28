"""
Supabase Database Setup for AI Model Calculator

This module handles database initialization and schema creation.
"""

import os
from typing import Dict, List, Optional
from supabase import create_client, Client
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class SupabaseManager:
    """Manages Supabase database connections and operations."""

    def __init__(self):
        self.url = os.getenv('SUPABASE_URL')
        self.key = os.getenv('SUPABASE_ANON_KEY')
        self.client: Optional[Client] = None

        if not self.url or not self.key:
            print("⚠️  Supabase credentials not found in environment variables.")
            print("   Create a .env file with:")
            print("   SUPABASE_URL=your_supabase_url")
            print("   SUPABASE_ANON_KEY=your_anon_key")
            return

        self._connect()

    def _connect(self):
        """Connect to Supabase."""
        try:
            self.client = create_client(self.url, self.key)
            print("✅ Connected to Supabase successfully!")
        except Exception as e:
            print(f"❌ Failed to connect to Supabase: {e}")
            self.client = None

    def is_connected(self) -> bool:
        """Check if connected to database."""
        return self.client is not None

    def create_tables(self):
        """Create database tables if they don't exist."""
        if not self.is_connected():
            print("❌ Not connected to database")
            return False

        # Note: In a real setup, you'd run these SQL commands in the Supabase SQL editor
        # or use migrations. For now, we'll just return the SQL to run manually.

        sql_commands = self._get_table_creation_sql()

        print("📋 Run these SQL commands in your Supabase SQL editor:")
        print("=" * 60)
        for command in sql_commands:
            print(command)
            print()

        return True

    def _get_table_creation_sql(self) -> List[str]:
        """Get SQL commands to create all tables."""
        return [
            # Core model registry
            """
            CREATE TABLE IF NOT EXISTS models (
                id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
                name TEXT NOT NULL,
                source TEXT NOT NULL, -- 'huggingface', 'ollama', 'openai', etc.
                model_id TEXT NOT NULL, -- source-specific identifier
                parameters BIGINT,
                memory_gb_fp16 DECIMAL,
                memory_gb_int8 DECIMAL,
                memory_gb_int4 DECIMAL,
                task_types TEXT[],
                license TEXT,
                access_type TEXT, -- 'free', 'api', 'commercial'
                deployment_options JSONB, -- {'local': true, 'cloud': true, 'edge': false}
                metadata JSONB,
                created_at TIMESTAMP DEFAULT NOW(),
                updated_at TIMESTAMP DEFAULT NOW()
            );
            """,

            # User calculation sessions
            """
            CREATE TABLE IF NOT EXISTS calculations (
                id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
                dimension_scores JSONB NOT NULL,
                weighted_score DECIMAL,
                final_score DECIMAL,
                recommended_models UUID[],
                created_at TIMESTAMP DEFAULT NOW()
            );
            """,

            # Model compatibility and recommendations
            """
            CREATE TABLE IF NOT EXISTS model_recommendations (
                id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
                calculation_id UUID REFERENCES calculations(id),
                model_id UUID REFERENCES models(id),
                compatibility_score DECIMAL, -- 0-1 score
                rank INTEGER, -- 1st choice, 2nd choice, etc.
                reasoning TEXT, -- why this model was recommended
                created_at TIMESTAMP DEFAULT NOW()
            );
            """,

            # Indexes for performance
            """
            CREATE INDEX IF NOT EXISTS idx_models_source ON models(source);
            CREATE INDEX IF NOT EXISTS idx_models_parameters ON models(parameters);
            CREATE INDEX IF NOT EXISTS idx_models_task_types ON models USING GIN(task_types);
            CREATE INDEX IF NOT EXISTS idx_calculations_final_score ON calculations(final_score);
            CREATE INDEX IF NOT EXISTS idx_model_recommendations_calculation ON model_recommendations(calculation_id);
            """,

            # Enable Row Level Security (optional but recommended)
            """
            ALTER TABLE models ENABLE ROW LEVEL SECURITY;
            ALTER TABLE calculations ENABLE ROW LEVEL SECURITY;
            ALTER TABLE model_recommendations ENABLE ROW LEVEL SECURITY;

            -- Allow read access to models for everyone
            CREATE POLICY "Models are viewable by everyone" ON models
                FOR SELECT USING (true);

            -- Allow insert/update for calculations (you might want to restrict this)
            CREATE POLICY "Allow calculations" ON calculations
                FOR ALL USING (true);

            CREATE POLICY "Allow recommendations" ON model_recommendations
                FOR ALL USING (true);
            """
        ]

    def insert_model(self, model_data: Dict) -> Optional[str]:
        """Insert a model into the database."""
        if not self.is_connected():
            return None

        try:
            result = self.client.table('models').insert(model_data).execute()
            if result.data:
                return result.data[0]['id']
            return None
        except Exception as e:
            print(f"❌ Error inserting model: {e}")
            return None

    def get_models_by_parameters(self, min_params: int = None, max_params: int = None,
                                source: str = None, task_types: List[str] = None) -> List[Dict]:
        """Get models filtered by parameters and other criteria."""
        if not self.is_connected():
            return []

        try:
            query = self.client.table('models').select('*')

            if min_params:
                query = query.gte('parameters', min_params)
            if max_params:
                query = query.lte('parameters', max_params)
            if source:
                query = query.eq('source', source)
            if task_types:
                # This is a simplified query - in practice you'd use array operators
                pass

            result = query.execute()
            return result.data if result.data else []
        except Exception as e:
            print(f"❌ Error querying models: {e}")
            return []

    def save_calculation(self, dimension_scores: Dict, weighted_score: float,
                        final_score: float, recommended_models: List[str] = None) -> Optional[str]:
        """Save a calculation result to the database."""
        if not self.is_connected():
            return None

        try:
            calculation_data = {
                'dimension_scores': dimension_scores,
                'weighted_score': weighted_score,
                'final_score': final_score,
                'recommended_models': recommended_models or []
            }

            result = self.client.table('calculations').insert(calculation_data).execute()
            if result.data:
                return result.data[0]['id']
            return None
        except Exception as e:
            print(f"❌ Error saving calculation: {e}")
            return None

    def get_calculation_history(self, limit: int = 10) -> List[Dict]:
        """Get recent calculation history."""
        if not self.is_connected():
            return []

        try:
            result = self.client.table('calculations')\
                .select('*')\
                .order('created_at', desc=True)\
                .limit(limit)\
                .execute()
            return result.data if result.data else []
        except Exception as e:
            print(f"❌ Error getting calculation history: {e}")
            return []


def create_env_template():
    """Create a .env template file."""
    template = """# Supabase Configuration
# Get these values from your Supabase project dashboard
SUPABASE_URL=your_supabase_project_url_here
SUPABASE_ANON_KEY=your_supabase_anon_key_here

# Optional: Service role key for admin operations
# SUPABASE_SERVICE_KEY=your_service_role_key_here
"""

    with open('.env.template', 'w') as f:
        f.write(template)

    print("📝 Created .env.template file")
    print("   Copy this to .env and add your Supabase credentials")


def main():
    """Main setup function."""
    print("🗄️  AI Model Calculator - Database Setup")
    print("=" * 50)

    # Create environment template
    if not os.path.exists('.env'):
        create_env_template()
        print("\n⚠️  No .env file found. Please:")
        print("1. Copy .env.template to .env")
        print("2. Add your Supabase project URL and anon key")
        print("3. Run this script again")
        return

    # Initialize database manager
    db = SupabaseManager()

    if not db.is_connected():
        print("\n❌ Cannot connect to Supabase.")
        print("   Check your .env file credentials.")
        return

    print("\n📋 Setting up database tables...")
    db.create_tables()

    print("\n✅ Database setup complete!")
    print("\nNext steps:")
    print("1. Run the SQL commands shown above in your Supabase SQL editor")
    print("2. Test the connection with: python database/supabase_setup.py")


if __name__ == "__main__":
    main()