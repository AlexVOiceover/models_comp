"""
Enhanced Model Database with Multi-Source Integration

Combines the standalone database with live data from HuggingFace, Ollama,
and other sources to provide comprehensive, up-to-date model recommendations.
"""

import json
import time
import os
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Set
from dataclasses import dataclass, asdict

from model_database_standalone import StandaloneModelDatabase, ModelInfo, ModelSource, TaskType

try:
    from model_sources.huggingface_integration import HuggingFaceIntegration
    HF_INTEGRATION_AVAILABLE = True
except ImportError:
    HF_INTEGRATION_AVAILABLE = False

try:
    from model_sources.ollama_integration import OllamaIntegration
    OLLAMA_INTEGRATION_AVAILABLE = True
except ImportError:
    OLLAMA_INTEGRATION_AVAILABLE = False


@dataclass
class ModelCacheEntry:
    """Cache entry for model data with timestamp."""
    model: ModelInfo
    last_updated: datetime
    source_type: str


class EnhancedModelDatabase:
    """Enhanced model database with multi-source integration and caching."""

    def __init__(self, cache_duration_hours: int = 24, auto_update: bool = True):
        self.cache_duration_hours = cache_duration_hours
        self.auto_update = auto_update
        self.cache_file = "model_cache.json"

        # Initialize base database
        self.standalone_db = StandaloneModelDatabase()

        # Initialize integrations
        self.hf_integration = HuggingFaceIntegration() if HF_INTEGRATION_AVAILABLE else None
        self.ollama_integration = OllamaIntegration() if OLLAMA_INTEGRATION_AVAILABLE else None

        # NEW INTEGRATIONS - Import and initialize new API sources
        try:
            from model_sources.openai_integration import OpenAIIntegration
            self.openai_integration = OpenAIIntegration()
        except ImportError as e:
            print(f"⚠️  OpenAI integration not available: {e}")
            self.openai_integration = None

        try:
            from model_sources.anthropic_integration import AnthropicIntegration
            self.anthropic_integration = AnthropicIntegration()
        except ImportError as e:
            print(f"⚠️  Anthropic integration not available: {e}")
            self.anthropic_integration = None

        try:
            from model_sources.google_integration import GoogleIntegration
            self.google_integration = GoogleIntegration()
        except ImportError as e:
            print(f"⚠️  Google integration not available: {e}")
            self.google_integration = None

        try:
            from model_sources.meta_integration import MetaIntegration
            self.meta_integration = MetaIntegration()
        except ImportError as e:
            print(f"⚠️  Meta integration not available: {e}")
            self.meta_integration = None

        # Cache for external models
        self.external_cache: Dict[str, ModelCacheEntry] = {}

        # Load existing cache
        self._load_cache()

        # Update cache if needed
        if auto_update:
            self._update_cache_if_needed()

    def get_all_models(self, refresh: bool = False) -> List[ModelInfo]:
        """Get all models from all sources."""
        if refresh:
            self._force_refresh_cache()

        all_models = []

        # Add standalone models (always fresh)
        standalone_models = list(self.standalone_db.local_cache.values())
        all_models.extend(standalone_models)

        # Add cached external models
        external_models = [entry.model for entry in self.external_cache.values()]
        all_models.extend(external_models)

        # Remove duplicates by model ID
        seen_ids = set()
        unique_models = []
        for model in all_models:
            if model.id not in seen_ids:
                unique_models.append(model)
                seen_ids.add(model.id)

        return unique_models

    def search_models(self,
                     min_params: Optional[int] = None,
                     max_params: Optional[int] = None,
                     task_types: Optional[List[TaskType]] = None,
                     sources: Optional[List[ModelSource]] = None,
                     access_type: Optional[str] = None,
                     local_deployment: Optional[bool] = None,
                     max_memory_gb: Optional[float] = None) -> List[ModelInfo]:
        """Enhanced search with additional filtering options."""
        all_models = self.get_all_models()
        results = []

        for model in all_models:
            # Apply all existing filters from standalone database
            if min_params and model.parameters and model.parameters < min_params:
                continue
            if max_params and model.parameters and model.parameters > max_params:
                continue
            if task_types and not any(task in model.task_types for task in task_types):
                continue
            if sources and model.source not in sources:
                continue
            if access_type and model.access_type != access_type:
                continue
            if local_deployment is not None and model.deployment_options.get("local") != local_deployment:
                continue

            # New filter: memory constraint
            if max_memory_gb is not None:
                # Use most efficient memory format available
                memory_required = None
                if model.memory_gb_int4:
                    memory_required = model.memory_gb_int4
                elif model.memory_gb_int8:
                    memory_required = model.memory_gb_int8
                elif model.memory_gb_fp16:
                    memory_required = model.memory_gb_fp16

                if memory_required and memory_required > max_memory_gb:
                    continue

            results.append(model)

        # Sort by compatibility: free local models first, then by parameter count
        results.sort(key=lambda x: (
            x.access_type != "free",
            not x.deployment_options.get("local", False),
            -(x.parameters or 0)  # Negative for descending order
        ))

        return results

    def get_models_by_use_case(self, use_case: str, limit: int = 10) -> List[ModelInfo]:
        """Get models recommended for specific use cases."""
        use_case_mapping = {
            'edge': {
                'max_params': 5_000_000_000,
                'max_memory_gb': 4.0,
                'local_deployment': True,
                'task_types': [TaskType.TEXT_CLASSIFICATION, TaskType.TEXT_GENERATION]
            },
            'mobile': {
                'max_params': 3_000_000_000,
                'max_memory_gb': 2.0,
                'local_deployment': True,
                'task_types': [TaskType.TEXT_CLASSIFICATION, TaskType.TEXT_GENERATION]
            },
            'server': {
                'min_params': 7_000_000_000,
                'task_types': [TaskType.TEXT_GENERATION, TaskType.CONVERSATIONAL, TaskType.CODE_GENERATION]
            },
            'code': {
                'task_types': [TaskType.CODE_GENERATION],
                'min_params': 1_000_000_000
            },
            'chat': {
                'task_types': [TaskType.CONVERSATIONAL],
                'min_params': 3_000_000_000
            },
            'api': {
                'access_type': 'api',
                'task_types': [TaskType.TEXT_GENERATION, TaskType.CONVERSATIONAL]
            },
            'local': {
                'local_deployment': True,
                'access_type': 'free'
            }
        }

        criteria = use_case_mapping.get(use_case.lower(), {})
        if not criteria:
            return self.get_all_models()[:limit]

        return self.search_models(**criteria)[:limit]

    def get_trending_models(self, days: int = 7, limit: int = 20) -> List[ModelInfo]:
        """Get trending models from HuggingFace if available."""
        if not self.hf_integration:
            # Fallback to recent models from all sources
            all_models = self.get_all_models()
            # Sort by parameter count as a proxy for "trending"
            all_models.sort(key=lambda x: x.parameters or 0, reverse=True)
            return all_models[:limit]

        try:
            return self.hf_integration.get_trending_models(days=days, limit=limit)
        except Exception as e:
            print(f"Error fetching trending models: {e}")
            return []

    def refresh_external_sources(self) -> Dict[str, int]:
        """Manually refresh all external sources."""
        results = {
            'huggingface': 0,
            'ollama': 0,
            'openai': 0,
            'anthropic': 0,
            'google': 0,
            'meta': 0,
            'errors': []
        }

        # Refresh HuggingFace models
        if self.hf_integration:
            try:
                print("Fetching HuggingFace models...")
                hf_models = self.hf_integration.fetch_popular_models(limit=100)  # Reasonable limit to avoid rate limiting
                for model in hf_models:
                    self._cache_model(model, 'huggingface')
                results['huggingface'] = len(hf_models)
                if len(hf_models) > 0:
                    print(f"✅ Cached {len(hf_models)} HuggingFace models from API")
                else:
                    print("⚠️  HuggingFace API rate limited, using cached/fallback data")
            except Exception as e:
                error_msg = f"HuggingFace integration error: {e}"
                results['errors'].append(error_msg)
                print(f"❌ {error_msg}")

        # Refresh Ollama models
        if self.ollama_integration:
            try:
                print("Fetching Ollama models...")
                ollama_models = self.ollama_integration.fetch_available_models(limit=0)  # 0 = no limit, get all models
                for model in ollama_models:
                    self._cache_model(model, 'ollama')
                results['ollama'] = len(ollama_models)
                print(f"✅ Cached {len(ollama_models)} Ollama models")
            except Exception as e:
                error_msg = f"Ollama integration error: {e}"
                results['errors'].append(error_msg)
                print(f"❌ {error_msg}")

        # Refresh OpenAI models
        if self.openai_integration:
            try:
                print("Fetching OpenAI models...")
                openai_models = self.openai_integration.fetch_available_models(limit=20)
                for model in openai_models:
                    self._cache_model(model, 'openai')
                results['openai'] = len(openai_models)
                print(f"✅ Cached {len(openai_models)} OpenAI models")
            except Exception as e:
                error_msg = f"OpenAI integration error: {e}"
                results['errors'].append(error_msg)
                print(f"❌ {error_msg}")

        # Refresh Anthropic models
        if self.anthropic_integration:
            try:
                print("Fetching Anthropic models...")
                anthropic_models = self.anthropic_integration.fetch_available_models(limit=20)
                for model in anthropic_models:
                    self._cache_model(model, 'anthropic')
                results['anthropic'] = len(anthropic_models)
                print(f"✅ Cached {len(anthropic_models)} Anthropic models")
            except Exception as e:
                error_msg = f"Anthropic integration error: {e}"
                results['errors'].append(error_msg)
                print(f"❌ {error_msg}")

        # Refresh Google models
        if self.google_integration:
            try:
                print("Fetching Google models...")
                google_models = self.google_integration.fetch_available_models(limit=20)
                for model in google_models:
                    self._cache_model(model, 'google')
                results['google'] = len(google_models)
                print(f"✅ Cached {len(google_models)} Google models")
            except Exception as e:
                error_msg = f"Google integration error: {e}"
                results['errors'].append(error_msg)
                print(f"❌ {error_msg}")

        # Refresh Meta models
        if self.meta_integration:
            try:
                print("Fetching Meta models...")
                meta_models = self.meta_integration.fetch_available_models(limit=30)
                for model in meta_models:
                    self._cache_model(model, 'meta')
                results['meta'] = len(meta_models)
                print(f"✅ Cached {len(meta_models)} Meta models")
            except Exception as e:
                error_msg = f"Meta integration error: {e}"
                results['errors'].append(error_msg)
                print(f"❌ {error_msg}")

        # Save cache
        self._save_cache()

        return results

    def get_cache_stats(self) -> Dict:
        """Get statistics about the current cache."""
        all_models = self.get_all_models()

        # Debug info
        print(f"📊 Cache Stats Debug:")
        print(f"   Total models: {len(all_models)}")
        print(f"   External cache: {len(self.external_cache)} models")
        print(f"   Standalone cache: {len(self.standalone_db.local_cache)} models")

        # Count by source
        source_counts = {}
        for model in all_models:
            source = model.source.value
            source_counts[source] = source_counts.get(source, 0) + 1

        print(f"   Source breakdown: {source_counts}")

        # Count by access type
        access_counts = {}
        for model in all_models:
            access_type = model.access_type
            access_counts[access_type] = access_counts.get(access_type, 0) + 1

        # Cache freshness
        cache_age = None
        if self.external_cache:
            oldest_entry = min(self.external_cache.values(), key=lambda x: x.last_updated)
            cache_age = (datetime.now() - oldest_entry.last_updated).total_seconds() / 3600  # hours

        return {
            'total_models': len(all_models),
            'source_breakdown': source_counts,
            'access_type_breakdown': access_counts,
            'cache_age_hours': cache_age,
            'last_updated': max([entry.last_updated for entry in self.external_cache.values()]) if self.external_cache else None,
            'integrations_available': {
                'huggingface': HF_INTEGRATION_AVAILABLE,
                'ollama': OLLAMA_INTEGRATION_AVAILABLE
            }
        }

    def _cache_model(self, model: ModelInfo, source_type: str):
        """Add a model to the cache."""
        cache_entry = ModelCacheEntry(
            model=model,
            last_updated=datetime.now(),
            source_type=source_type
        )
        self.external_cache[model.id] = cache_entry

    def _update_cache_if_needed(self):
        """Update cache if it's older than cache_duration_hours."""
        if not self.external_cache:
            # No cache exists, do initial population
            print("🔄 Initializing model cache...")
            self.refresh_external_sources()
            return

        # Check if cache is stale
        now = datetime.now()
        oldest_entry = min(self.external_cache.values(), key=lambda x: x.last_updated)
        cache_age = now - oldest_entry.last_updated

        if cache_age.total_seconds() > (self.cache_duration_hours * 3600):
            print(f"🔄 Cache is {cache_age.total_seconds() / 3600:.1f} hours old, refreshing...")
            self.refresh_external_sources()

    def _force_refresh_cache(self):
        """Force refresh of all external sources."""
        print("🔄 Force refreshing model cache...")
        self.external_cache.clear()
        self.refresh_external_sources()

    def _load_cache(self):
        """Load cache from disk."""
        if not os.path.exists(self.cache_file):
            return

        try:
            with open(self.cache_file, 'r') as f:
                cache_data = json.load(f)

            for model_id, entry_data in cache_data.items():
                # Convert back to objects
                model_data = entry_data['model']

                # Convert task types back to enum
                task_types = [TaskType(task) for task in model_data['task_types']]
                model_data['task_types'] = task_types

                # Convert source back to enum
                model_data['source'] = ModelSource(model_data['source'])

                # Create ModelInfo object
                model = ModelInfo(**model_data)

                # Create cache entry
                cache_entry = ModelCacheEntry(
                    model=model,
                    last_updated=datetime.fromisoformat(entry_data['last_updated']),
                    source_type=entry_data['source_type']
                )

                self.external_cache[model_id] = cache_entry

            print(f"📦 Loaded {len(self.external_cache)} models from cache")

        except Exception as e:
            print(f"Error loading cache: {e}")
            self.external_cache = {}

    def _save_cache(self):
        """Save cache to disk."""
        try:
            cache_data = {}
            for model_id, entry in self.external_cache.items():
                # Convert to serializable format
                model_dict = asdict(entry.model)

                # Convert enums to strings
                model_dict['task_types'] = [task.value for task in entry.model.task_types]
                model_dict['source'] = entry.model.source.value

                cache_data[model_id] = {
                    'model': model_dict,
                    'last_updated': entry.last_updated.isoformat(),
                    'source_type': entry.source_type
                }

            with open(self.cache_file, 'w') as f:
                json.dump(cache_data, f, indent=2)

            print(f"💾 Saved {len(cache_data)} models to cache")

        except Exception as e:
            print(f"Error saving cache: {e}")


def main():
    """Test enhanced model database."""
    print("🚀 Testing Enhanced Model Database")
    print("=" * 50)

    # Create enhanced database
    db = EnhancedModelDatabase(cache_duration_hours=1, auto_update=True)

    # Get cache stats
    stats = db.get_cache_stats()
    print(f"\n📊 Database Statistics:")
    print(f"Total models: {stats['total_models']}")
    print(f"Source breakdown: {stats['source_breakdown']}")
    print(f"Integrations: HF={stats['integrations_available']['huggingface']}, Ollama={stats['integrations_available']['ollama']}")

    # Test searches
    print(f"\n🔍 Search Tests:")

    # Small models for edge deployment
    edge_models = db.get_models_by_use_case('edge', limit=5)
    print(f"Edge models: {len(edge_models)}")
    for model in edge_models[:3]:
        params = f"{model.parameters:,}" if model.parameters else "Unknown"
        memory = f"{model.memory_gb_int4}GB INT4" if model.memory_gb_int4 else "Unknown"
        print(f"  • {model.name} ({params} params, {memory}) - {model.source.value}")

    # Code generation models
    code_models = db.get_models_by_use_case('code', limit=5)
    print(f"\nCode models: {len(code_models)}")
    for model in code_models[:3]:
        print(f"  • {model.name} - {model.source.value}")

    # Memory-constrained search
    constrained_models = db.search_models(max_memory_gb=4.0, local_deployment=True)
    print(f"\nModels fitting in 4GB: {len(constrained_models)}")
    for model in constrained_models[:3]:
        memory = f"{model.memory_gb_int4}GB INT4" if model.memory_gb_int4 else "Unknown"
        print(f"  • {model.name} ({memory}) - {model.source.value}")

    # Test trending models
    if HF_INTEGRATION_AVAILABLE:
        print(f"\n📈 Trending models:")
        trending = db.get_trending_models(limit=3)
        for model in trending:
            print(f"  • {model.name} - {model.source.value}")

    print("\n✅ Enhanced database test complete!")


if __name__ == "__main__":
    main()