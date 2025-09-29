"""
Supabase-integrated Model Database

Combines live API data fetching with Supabase storage for persistence,
caching, and analytics.
"""

import os
import json
from typing import List, Dict, Optional, Tuple
from datetime import datetime, timedelta
from dataclasses import asdict

try:
    from supabase import create_client, Client
    SUPABASE_AVAILABLE = True
except ImportError:
    SUPABASE_AVAILABLE = False
    print("⚠️  Supabase client not available. Install with: pip install supabase")

from model_database_enhanced import EnhancedModelDatabase
from model_database_standalone import ModelInfo, ModelSource, TaskType


class SupabaseModelDatabase(EnhancedModelDatabase):
    """Enhanced model database with Supabase integration for persistence."""

    def __init__(self, cache_duration_hours: int = 24):
        # Initialize Supabase connection BEFORE parent init
        self.supabase_client: Optional[Client] = None
        self.supabase_enabled = False
        self._init_supabase()

        # Initialize the enhanced database after Supabase is ready
        super().__init__(cache_duration_hours)

    def _init_supabase(self):
        """Initialize Supabase connection."""
        if not SUPABASE_AVAILABLE:
            print("📦 Supabase not available, using local cache only")
            return

        # Load Supabase credentials
        url = os.getenv('SUPABASE_URL')
        key = os.getenv('SUPABASE_ANON_KEY')

        if not url or not key:
            print("⚠️  Supabase credentials not found in .env file")
            print("   Add SUPABASE_URL and SUPABASE_ANON_KEY to enable database storage")
            return

        try:
            self.supabase_client = create_client(url, key)
            self.supabase_enabled = True
            print("✅ Connected to Supabase database")

            # Test connection
            self._test_connection()

        except Exception as e:
            print(f"❌ Failed to connect to Supabase: {e}")
            print("   Falling back to local cache only")

    def _test_connection(self):
        """Test Supabase connection."""
        try:
            # Try a simple query to test connection
            result = self.supabase_client.table('models').select('count').limit(1).execute()
            print(f"🔍 Database connection verified")
        except Exception as e:
            print(f"⚠️  Database tables may not exist yet: {e}")
            print("   Run database/supabase_setup.py to create tables")

    def get_all_models(self) -> List[ModelInfo]:
        """Get all models, prioritizing Supabase if available."""
        if self.supabase_enabled:
            # Try to get models from Supabase first
            supabase_models = self._load_models_from_supabase()
            if supabase_models:
                print(f"📊 Loaded {len(supabase_models)} models from Supabase")
                return supabase_models

        # Fallback to enhanced database (APIs + local cache)
        models = super().get_all_models()

        # If we have Supabase enabled, save models there for next time
        if self.supabase_enabled and models:
            self._save_models_to_supabase(models)

        return models

    def _load_models_from_supabase(self) -> List[ModelInfo]:
        """Load models from Supabase database."""
        try:
            # Check if we have recent data (within cache duration)
            cutoff_time = datetime.now() - timedelta(hours=self.cache_duration_hours)

            result = self.supabase_client.table('models')\
                .select('*')\
                .gte('updated_at', cutoff_time.isoformat())\
                .execute()

            if not result.data:
                print("📅 No recent models in Supabase, will fetch from APIs")
                return []

            models = []
            for row in result.data:
                try:
                    model = self._supabase_row_to_model(row)
                    if model:
                        models.append(model)
                except Exception as e:
                    print(f"⚠️  Error parsing model {row.get('name', 'Unknown')}: {e}")
                    continue

            return models

        except Exception as e:
            print(f"❌ Error loading models from Supabase: {e}")
            return []

    def _save_models_to_supabase(self, models: List[ModelInfo]):
        """Save models to Supabase database."""
        try:
            print(f"💾 Saving {len(models)} models to Supabase...")

            # Note: Using upsert below, so no need to clear old models
            # They will be updated if they exist or inserted if new

            # Convert models to Supabase format and insert
            batch_size = 100  # Supabase batch limit
            total_saved = 0
            for i in range(0, len(models), batch_size):
                batch = models[i:i + batch_size]
                rows = [self._model_to_supabase_row(model) for model in batch]

                # Filter out None values (invalid models)
                valid_rows = [row for row in rows if row is not None]

                # Remove duplicates within the batch based on (source, model_id)
                seen = set()
                unique_rows = []
                for row in valid_rows:
                    key = (row['source'], row['model_id'])
                    if key not in seen:
                        seen.add(key)
                        unique_rows.append(row)

                valid_rows = unique_rows

                if valid_rows:
                    try:
                        result = self.supabase_client.table('models').upsert(valid_rows, on_conflict='source,model_id').execute()
                        total_saved += len(valid_rows)
                        print(f"  💾 Saved batch {i//batch_size + 1}/{(len(models)-1)//batch_size + 1} ({len(valid_rows)} valid models)")
                    except Exception as batch_error:
                        print(f"  ❌ Error saving batch {i//batch_size + 1}: {batch_error}")
                        # Try to save models one by one to identify the problematic one
                        for j, row in enumerate(valid_rows):
                            try:
                                single_result = self.supabase_client.table('models').upsert([row], on_conflict='source,model_id').execute()
                                total_saved += 1
                            except Exception as single_error:
                                print(f"    ❌ Failed to save model {j}: {single_error}")
                                print(f"       Model data: {row.get('name', 'Unknown')} - {row.get('model_id', 'No ID')}")
                                break  # Stop after first error
                else:
                    print(f"  ⚠️  Skipped batch {i//batch_size + 1} (no valid models)")

            print(f"✅ Successfully saved {total_saved}/{len(models)} models to Supabase")

        except Exception as e:
            print(f"❌ Error saving models to Supabase: {e}")

    def _model_to_supabase_row(self, model: ModelInfo) -> Optional[Dict]:
        """Convert ModelInfo to Supabase row format."""
        # Validate required fields more strictly
        if not model.name or not model.model_id or model.name.strip() == '' or model.model_id.strip() == '':
            print(f"⚠️  Skipping model with invalid name/id: '{model.name}' / '{model.model_id}'")
            return None

        # Validate that we have a proper source
        if not hasattr(model, 'source') or not model.source:
            print(f"⚠️  Skipping model {model.name} with invalid source")
            return None

        try:
            # Don't include 'id' field - let Supabase generate UUID automatically
            row_data = {
                'name': str(model.name).strip(),
                'source': model.source.value,
                'model_id': str(model.model_id).strip(),  # This is the original ID from the source
                'parameters': model.parameters,
                'memory_gb_fp16': model.memory_gb_fp16,
                'memory_gb_int8': model.memory_gb_int8,
                'memory_gb_int4': model.memory_gb_int4,
                'task_types': [task.value for task in model.task_types] if model.task_types else [],
                'license': model.license,
                'access_type': model.access_type,
                'deployment_options': model.deployment_options or {},
                'metadata': {
                    'description': model.description,
                    'download_url': model.download_url,
                    'documentation_url': model.documentation_url,
                    'context_length': model.context_length,
                    **(model.metadata or {})
                },
                'updated_at': datetime.now().isoformat()
            }

            return row_data

        except Exception as e:
            print(f"⚠️  Error converting model {model.name} to Supabase format: {e}")
            return None

    def _supabase_row_to_model(self, row: Dict) -> Optional[ModelInfo]:
        """Convert Supabase row to ModelInfo."""
        try:
            # Extract metadata
            metadata = row.get('metadata', {})

            return ModelInfo(
                id=row.get('model_id', ''),
                name=row['name'],
                source=ModelSource(row['source']),
                model_id=row['model_id'],
                parameters=row.get('parameters'),
                memory_gb_fp16=row.get('memory_gb_fp16'),
                memory_gb_int8=row.get('memory_gb_int8'),
                memory_gb_int4=row.get('memory_gb_int4'),
                task_types=[TaskType(task) for task in row.get('task_types', [])],
                license=row.get('license'),
                access_type=row.get('access_type'),
                deployment_options=row.get('deployment_options', {}),
                description=metadata.get('description'),
                download_url=metadata.get('download_url'),
                documentation_url=metadata.get('documentation_url'),
                context_length=metadata.get('context_length'),
                metadata=metadata
            )
        except Exception as e:
            print(f"Error converting row to model: {e}")
            return None

    def refresh_external_sources(self) -> Dict[str, int]:
        """Refresh from external sources and save to Supabase."""
        print("🔄 Refreshing from external sources...")

        # Use parent class to fetch from APIs
        results = super().refresh_external_sources()

        # Get updated models and save to Supabase
        if self.supabase_enabled:
            models = super().get_all_models()
            self._save_models_to_supabase(models)

        return results

    def get_database_status(self) -> Dict:
        """Get database status including Supabase info."""
        # Get base status from enhanced database
        try:
            status = super().get_database_status()
        except Exception:
            # Fallback status if parent method fails
            status = {
                'total_models': len(self.get_all_models()),
                'live_data_available': True,
                'cache_age_hours': 0
            }

        if self.supabase_enabled:
            try:
                # Get Supabase model count
                result = self.supabase_client.table('models').select('*', count='exact').execute()
                supabase_count = result.count if hasattr(result, 'count') else len(result.data) if result.data else 0

                # Get source breakdown
                source_result = self.supabase_client.table('models').select('source').execute()
                source_counts = {}
                if source_result.data:
                    for row in source_result.data:
                        source = row.get('source', 'unknown')
                        source_counts[source] = source_counts.get(source, 0) + 1

                status.update({
                    'supabase_enabled': True,
                    'supabase_models': supabase_count,
                    'storage_type': 'supabase + local_cache',
                    'source_breakdown': source_counts
                })
            except Exception as e:
                status.update({
                    'supabase_enabled': True,
                    'supabase_error': str(e),
                    'storage_type': 'local_cache_only'
                })
        else:
            status.update({
                'supabase_enabled': False,
                'storage_type': 'local_cache_only'
            })

        return status

    def save_calculation_result(self, scores: Dict, final_score: float,
                              recommendations: List, enabled_dimensions: Dict = None) -> Optional[str]:
        """Save calculation result to Supabase for analytics."""
        if not self.supabase_enabled:
            return None

        try:
            # Prepare calculation data - don't include model UUIDs since we can't map them yet
            calculation_data = {
                'dimension_scores': scores,
                'weighted_score': final_score,
                'final_score': final_score,
                'recommended_models': [],  # Will populate after models are saved
                'metadata': {
                    'enabled_dimensions': enabled_dimensions,
                    'total_recommendations': len(recommendations),
                    'top_model': recommendations[0].model.name if recommendations else None,
                    'top_models': [rec.model.name for rec in recommendations[:5]]  # Store names instead
                }
            }

            result = self.supabase_client.table('calculations').insert(calculation_data).execute()

            if result.data:
                calculation_id = result.data[0]['id']
                print(f"💾 Saved calculation result to database: {calculation_id}")
                return calculation_id

        except Exception as e:
            print(f"⚠️  Could not save calculation to database: {e}")

        return None

    def get_popular_models(self, limit: int = 10) -> List[Dict]:
        """Get most frequently recommended models from Supabase."""
        if not self.supabase_enabled:
            return []

        try:
            # This would require a more complex query in production
            # For now, just return recent models
            result = self.supabase_client.table('models')\
                .select('name, source, parameters, task_types')\
                .order('updated_at', desc=True)\
                .limit(limit)\
                .execute()

            return result.data if result.data else []

        except Exception as e:
            print(f"❌ Error getting popular models: {e}")
            return []


def main():
    """Test Supabase model database."""
    print("🗄️  Testing Supabase Model Database")
    print("=" * 40)

    db = SupabaseModelDatabase()

    # Test basic functionality
    models = db.get_all_models()
    print(f"Found {len(models)} total models")

    # Show database status
    status = db.get_database_status()
    print("\nDatabase Status:")
    for key, value in status.items():
        print(f"  {key}: {value}")

    # Test a simple calculation
    if models:
        test_scores = {
            'task_domain': 5, 'customization': 5, 'latency': 5, 'deployment': 5,
            'model_format': 5, 'accuracy': 5, 'context_length': 5, 'quantization': 5
        }
        enabled_dimensions = {dim: True for dim in test_scores.keys()}

        # This would normally use the calculator, but we'll just test saving
        print(f"\n🧪 Testing calculation save...")
        calc_id = db.save_calculation_result(test_scores, 0.75, [], enabled_dimensions)
        if calc_id:
            print(f"✅ Calculation saved with ID: {calc_id}")

    print("\n✅ Supabase integration test complete!")


if __name__ == "__main__":
    main()