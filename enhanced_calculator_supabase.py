"""
Supabase-Enhanced Calculator

AI Model Calculator with Supabase integration for persistent storage,
analytics, and improved performance through database caching.
"""

from typing import Dict, List, Optional, Tuple
from model_database_supabase import SupabaseModelDatabase
from enhanced_calculator_live import LiveEnhancedCalculator
from model_database_standalone import ModelInfo


class SupabaseEnhancedCalculator(LiveEnhancedCalculator):
    """Enhanced calculator with Supabase database integration."""

    def __init__(self, cache_duration_hours: int = 24):
        # Create Supabase database
        self.supabase_database = SupabaseModelDatabase(cache_duration_hours)

        # Initialize parent class with the Supabase database
        # We need to temporarily set the database for the parent init
        super().__init__(cache_duration_hours)

        # Replace the database with our Supabase version
        self.database = self.supabase_database

        # Update model matcher to use Supabase database
        if self.model_matcher:
            self.model_matcher.model_db = self.supabase_database

        print(f"🚀 Supabase Enhanced Calculator initialized")

    def calculate_with_models(self, scores: Dict[str, int],
                            enabled_dimensions: Dict[str, bool] = None) -> Dict:
        """Calculate recommendations and save to Supabase."""

        # Get the result using parent class
        result = super().calculate_with_models(scores, enabled_dimensions)

        # Save calculation to Supabase for analytics
        if hasattr(self.database, 'save_calculation_result'):
            self.database.save_calculation_result(
                scores=scores,
                final_score=result.get('final_score', 0),
                recommendations=result.get('model_recommendations', []),
                enabled_dimensions=enabled_dimensions
            )

        return result

    def get_database_status(self) -> Dict:
        """Get enhanced database status including Supabase info."""
        return self.database.get_database_status()

    def refresh_model_data(self) -> Dict[str, int]:
        """Refresh model data and save to Supabase."""
        return self.database.refresh_external_sources()

    def get_popular_models(self, limit: int = 10) -> List[Dict]:
        """Get popular models from Supabase analytics."""
        if hasattr(self.database, 'get_popular_models'):
            return self.database.get_popular_models(limit)
        return []

    def get_calculation_history(self, limit: int = 10) -> List[Dict]:
        """Get recent calculation history from Supabase."""
        if hasattr(self.database, 'supabase_client') and self.database.supabase_enabled:
            try:
                result = self.database.supabase_client.table('calculations')\
                    .select('*')\
                    .order('created_at', desc=True)\
                    .limit(limit)\
                    .execute()
                return result.data if result.data else []
            except Exception as e:
                print(f"⚠️  Could not fetch calculation history: {e}")
        return []

    def get_model_analytics(self) -> Dict:
        """Get model usage analytics from Supabase."""
        if not (hasattr(self.database, 'supabase_client') and self.database.supabase_enabled):
            return {'analytics_available': False}

        try:
            # Get basic analytics
            models_result = self.database.supabase_client.table('models')\
                .select('source')\
                .execute()

            calculations_result = self.database.supabase_client.table('calculations')\
                .select('id')\
                .execute()

            # Count by source
            source_counts = {}
            if models_result.data:
                for model in models_result.data:
                    source = model.get('source', 'unknown')
                    source_counts[source] = source_counts.get(source, 0) + 1

            return {
                'analytics_available': True,
                'total_models': len(models_result.data) if models_result.data else 0,
                'total_calculations': len(calculations_result.data) if calculations_result.data else 0,
                'models_by_source': source_counts,
                'database_type': 'supabase'
            }

        except Exception as e:
            return {
                'analytics_available': False,
                'error': str(e)
            }


def main():
    """Test Supabase Enhanced Calculator."""
    print("🧮 Testing Supabase Enhanced Calculator")
    print("=" * 45)

    calculator = SupabaseEnhancedCalculator()

    # Test database status
    print("\n📊 Database Status:")
    status = calculator.get_database_status()
    for key, value in status.items():
        print(f"  {key}: {value}")

    # Test model analytics
    print("\n📈 Model Analytics:")
    analytics = calculator.get_model_analytics()
    for key, value in analytics.items():
        print(f"  {key}: {value}")

    # Test calculation
    print("\n🧪 Testing calculation with Supabase storage:")
    test_scores = {
        'task_domain': 8, 'customization': 3, 'latency': 7, 'deployment': 6,
        'model_format': 5, 'accuracy': 8, 'context_length': 6, 'quantization': 4
    }
    enabled_dimensions = {dim: True for dim in test_scores.keys()}

    result = calculator.calculate_with_models(test_scores, enabled_dimensions)
    print(f"✅ Found {result['total_models_found']} matching models")
    print(f"📊 Final score: {result['final_score']:.2f}")

    if result['model_recommendations']:
        top_model = result['model_recommendations'][0]
        print(f"🏆 Top recommendation: {top_model.model.name} (Score: {top_model.compatibility_score:.2f})")

    # Test calculation history
    print("\n📜 Recent Calculations:")
    history = calculator.get_calculation_history(limit=3)
    for i, calc in enumerate(history, 1):
        print(f"  {i}. Score: {calc.get('final_score', 'N/A')} - {calc.get('created_at', 'Unknown time')}")

    print("\n✅ Supabase Enhanced Calculator test complete!")


if __name__ == "__main__":
    main()