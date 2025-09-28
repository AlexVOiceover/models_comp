"""
HuggingFace Hub Integration

Fetches model information from HuggingFace Hub API to populate the model database
with up-to-date model information including parameters, downloads, and metadata.
"""

import requests
import json
import time
import os
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass
from enum import Enum

try:
    from dotenv import load_dotenv
    load_dotenv()  # Load .env file
except ImportError:
    pass

try:
    from huggingface_hub import HfApi, ModelFilter
    HF_AVAILABLE = True
except ImportError:
    HF_AVAILABLE = False

from model_database_standalone import ModelInfo, ModelSource, TaskType


class HuggingFaceIntegration:
    """Integration with HuggingFace Hub for model discovery and metadata."""

    def __init__(self):
        """Initialize HuggingFace integration with API access."""
        if not HF_AVAILABLE:
            raise ImportError("HuggingFace Hub not available. Install with: pip install huggingface_hub")

        # Load HuggingFace token from environment
        self.hf_token = os.getenv('HUGGINGFACE_TOKEN')

        # Initialize API with token if available
        if self.hf_token:
            self.api = HfApi(token=self.hf_token)
            print(f"🔑 Using HuggingFace token for authenticated API access")
        else:
            self.api = HfApi()
            print(f"⚠️  No HuggingFace token found, using unauthenticated API (rate limited)")

        self.base_url = "https://huggingface.co/api"

    def fetch_popular_models(self, limit: int = 50) -> List[ModelInfo]:
        """Fetch popular models from HuggingFace Hub."""
        return self._fetch_with_api(limit)

    def _fetch_with_api(self, limit: int) -> List[ModelInfo]:
        """Fetch models using official HuggingFace API."""
        models = []

        print(f"🔍 Attempting to fetch {limit} models from HuggingFace API...")
        try:
            # Fetch popular models across ALL tasks
            print("  📥 Fetching text-generation models...")
            text_models = self.api.list_models(
                filter=ModelFilter(task="text-generation"),
                sort="downloads",
                direction=-1,
                limit=min(limit//3, 500)  # Get up to 500 text generation models
            )

            for model in text_models:
                model_info = self._process_hf_model(model)
                if model_info:
                    models.append(model_info)

            print(f"    ✅ Found {len([m for m in models])} text-generation models")

            # Search for conversational models
            print("  📥 Fetching conversational models...")
            conv_models = self.api.list_models(
                filter=ModelFilter(task="conversational"),
                sort="downloads",
                direction=-1,
                limit=min(limit//4, 200)
            )

            for model in conv_models:
                model_info = self._process_hf_model(model)
                if model_info:
                    models.append(model_info)

            print(f"    ✅ Found {len([m for m in models])} total models so far")

            # Search for text classification models
            print("  📥 Fetching text-classification models...")
            class_models = self.api.list_models(
                filter=ModelFilter(task="text-classification"),
                sort="downloads",
                direction=-1,
                limit=min(limit//4, 200)
            )

            for model in class_models:
                model_info = self._process_hf_model(model)
                if model_info:
                    models.append(model_info)

            # Get general popular models without task filter
            print("  📥 Fetching general popular models...")
            popular_models = self.api.list_models(
                sort="downloads",
                direction=-1,
                limit=min(limit//2, 300)
            )

            for model in popular_models:
                # Skip if we already have this model
                if any(m.model_id == model.id for m in models):
                    continue
                model_info = self._process_hf_model(model)
                if model_info:
                    models.append(model_info)

        except Exception as e:
            print(f"❌ Error fetching models with HuggingFace API: {e}")
            print(f"   Error type: {type(e)}")
            import traceback
            print(f"   Traceback: {traceback.format_exc()}")
            print(f"❌ HuggingFace API failed - no fallback available")
            return []

        print(f"✅ Successfully fetched {len(models)} models from HuggingFace API")
        return models[:limit]

    def _process_hf_model(self, model) -> Optional[ModelInfo]:
        """Process a model from HuggingFace API response."""
        try:
            model_id = model.modelId if hasattr(model, 'modelId') else str(model)

            # Skip certain model types
            if any(skip in model_id.lower() for skip in ['ggml', 'gguf', 'quantized', 'pruned']):
                return None

            # Get detailed model info
            return self._fetch_model_details(model_id)

        except Exception as e:
            print(f"Error processing model {model}: {e}")
            return None

    def _fetch_model_details(self, model_id: str) -> Optional[ModelInfo]:
        """Fetch detailed information for a specific model."""
        try:
            # Get model info from API
            url = f"{self.base_url}/models/{model_id}"
            response = requests.get(url, timeout=10)

            if response.status_code != 200:
                return None

            data = response.json()

            # Extract basic information
            name = data.get('modelId', model_id).split('/')[-1]
            downloads = data.get('downloads', 0)

            # Skip models with very low downloads
            if downloads < 100:
                return None

            # Estimate parameters from model size or config
            parameters = self._estimate_parameters(data, model_id)

            # Determine task types
            task_types = self._extract_task_types(data)

            # Calculate memory requirements
            memory_fp16, memory_int8, memory_int4 = self._calculate_memory_requirements(parameters)

            # Create model info
            model_info = ModelInfo(
                id=f"huggingface-{model_id.replace('/', '-')}",
                name=name,
                source=ModelSource.HUGGINGFACE,
                model_id=model_id,
                parameters=parameters,
                memory_gb_fp16=memory_fp16,
                memory_gb_int8=memory_int8,
                memory_gb_int4=memory_int4,
                task_types=task_types,
                license=data.get('license', 'Unknown'),
                access_type="free",
                deployment_options={"local": True, "cloud": True, "edge": parameters < 1_000_000_000},
                description=f"HuggingFace model with {downloads:,} downloads",
                download_url=f"https://huggingface.co/{model_id}",
                documentation_url=f"https://huggingface.co/{model_id}"
            )

            return model_info

        except Exception as e:
            print(f"Error fetching details for {model_id}: {e}")
            return None

    def _estimate_parameters(self, data: Dict, model_id: str) -> Optional[int]:
        """Estimate model parameters from available data."""
        # Try to get from config
        config = data.get('config', {})

        # Look for explicit parameter count
        for key in ['num_parameters', 'n_parameters', 'total_params']:
            if key in config:
                return int(config[key])

        # Estimate from model architecture
        vocab_size = config.get('vocab_size', 50000)
        hidden_size = config.get('hidden_size', config.get('d_model', 768))
        num_layers = config.get('num_hidden_layers', config.get('n_layer', 12))

        if hidden_size and num_layers:
            # Rough estimation for transformer models
            # Embedding + attention + FFN layers
            embedding_params = vocab_size * hidden_size
            attention_params = num_layers * 4 * hidden_size * hidden_size  # Q, K, V, O projections
            ffn_params = num_layers * 8 * hidden_size * hidden_size  # Typical FFN is 4x hidden size

            total_params = embedding_params + attention_params + ffn_params
            return int(total_params)

        # Fallback estimates based on model name patterns
        name_lower = model_id.lower()
        if any(x in name_lower for x in ['small', 'mini', 'tiny']):
            return 125_000_000
        elif any(x in name_lower for x in ['base', 'medium']):
            return 350_000_000
        elif 'large' in name_lower:
            return 770_000_000
        elif any(x in name_lower for x in ['xl', 'extra']):
            return 1_500_000_000
        elif any(x in name_lower for x in ['125m']):
            return 125_000_000
        elif any(x in name_lower for x in ['350m']):
            return 350_000_000
        elif any(x in name_lower for x in ['1.3b', '1b']):
            return 1_300_000_000
        elif any(x in name_lower for x in ['2.7b', '3b']):
            return 2_700_000_000
        elif any(x in name_lower for x in ['6b', '6.7b']):
            return 6_700_000_000
        else:
            return None

    def _extract_task_types(self, data: Dict) -> List[TaskType]:
        """Extract task types from model data."""
        task_types = []

        # Get from pipeline tag
        pipeline_tag = data.get('pipeline_tag', '')
        tags = data.get('tags', [])

        # Map HuggingFace tasks to our task types
        task_mapping = {
            'text-generation': TaskType.TEXT_GENERATION,
            'text2text-generation': TaskType.TEXT_GENERATION,
            'conversational': TaskType.CONVERSATIONAL,
            'text-classification': TaskType.TEXT_CLASSIFICATION,
            'translation': TaskType.TRANSLATION,
            'summarization': TaskType.SUMMARIZATION,
            'question-answering': TaskType.QUESTION_ANSWERING,
            'code-generation': TaskType.CODE_GENERATION,
            'fill-mask': TaskType.TEXT_GENERATION
        }

        # Check pipeline tag
        if pipeline_tag in task_mapping:
            task_types.append(task_mapping[pipeline_tag])

        # Check tags
        for tag in tags:
            if tag in task_mapping:
                task_types.append(task_mapping[tag])

        # Default fallback
        if not task_types:
            task_types.append(TaskType.TEXT_GENERATION)

        return list(set(task_types))  # Remove duplicates

    def _calculate_memory_requirements(self, parameters: Optional[int]) -> Tuple[Optional[float], Optional[float], Optional[float]]:
        """Calculate memory requirements for different precisions."""
        if not parameters:
            return None, None, None

        # Memory calculation (GB)
        # FP16: 2 bytes per parameter
        # INT8: 1 byte per parameter
        # INT4: 0.5 bytes per parameter
        # Add ~20% overhead for activations and buffers

        fp16_gb = (parameters * 2 * 1.2) / (1024**3)
        int8_gb = (parameters * 1 * 1.2) / (1024**3)
        int4_gb = (parameters * 0.5 * 1.2) / (1024**3)

        return round(fp16_gb, 2), round(int8_gb, 2), round(int4_gb, 2)

    def get_trending_models(self, days: int = 7, limit: int = 20) -> List[ModelInfo]:
        """Get trending models from the last N days."""
        models = []

        try:
            if self.use_api:
                # Use HF API to get recent models
                recent_models = self.api.list_models(
                    sort="lastModified",
                    direction=-1,
                    limit=limit * 2  # Get more to filter
                )

                for model in recent_models:
                    model_info = self._process_hf_model(model)
                    if model_info:
                        models.append(model_info)
                        if len(models) >= limit:
                            break

        except Exception as e:
            print(f"Error fetching trending models: {e}")

        return models

    def search_models_by_task(self, task: str, limit: int = 10) -> List[ModelInfo]:
        """Search for models by specific task."""
        models = []

        try:
            if self.use_api:
                # Search by task
                task_models = self.api.list_models(
                    filter=ModelFilter(task=task),
                    sort="downloads",
                    direction=-1,
                    limit=limit
                )

                for model in task_models:
                    model_info = self._process_hf_model(model)
                    if model_info:
                        models.append(model_info)

        except Exception as e:
            print(f"Error searching models by task {task}: {e}")

        return models


def main():
    """Test HuggingFace integration."""
    print("🤗 Testing HuggingFace Integration")
    print("=" * 40)

    print("\nTesting HuggingFace API integration:")
    hf = HuggingFaceIntegration()

        # Fetch popular models
        print("Fetching popular models...")
        models = hf.fetch_popular_models(limit=5)

        print(f"Found {len(models)} models:")
        for model in models[:3]:
            params = f"{model.parameters:,}" if model.parameters else "Unknown"
            memory = f"{model.memory_gb_int4}GB INT4" if model.memory_gb_int4 else "Unknown"
            print(f"  • {model.name} ({params} params, {memory})")

        if use_api and HF_AVAILABLE:
            # Test trending models
            print("\nFetching trending models...")
            trending = hf.get_trending_models(limit=3)
            print(f"Found {len(trending)} trending models")

            # Test task search
            print("\nSearching for text generation models...")
            task_models = hf.search_models_by_task("text-generation", limit=3)
            print(f"Found {len(task_models)} text generation models")

    print("\n✅ HuggingFace integration test complete!")


if __name__ == "__main__":
    main()