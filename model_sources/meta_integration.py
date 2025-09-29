"""
Meta AI LLaMA API Integration

Fetches real model information from Meta's Llama API
to provide up-to-date model listings and capabilities.
"""

import requests
import os
from typing import List, Dict, Optional

try:
    from dotenv import load_dotenv
    load_dotenv()  # Load .env file
except ImportError:
    pass

from model_database_standalone import ModelInfo, ModelSource, TaskType


class MetaIntegration:
    """Integration with Meta AI for real Llama model data."""

    def __init__(self):
        self.api_base = "https://api.llama.com/v1"

        # Load Meta AI API key from environment
        self.api_key = os.getenv('META_AI_API_KEY')

        if self.api_key:
            print(f"🔑 Using Meta AI API key for authenticated access")
            self.headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
        else:
            print(f"⚠️  No Meta AI API key found in .env file")
            self.headers = {}

    def fetch_available_models(self, limit: int = 50) -> List[ModelInfo]:
        """Fetch available models from Meta Llama API."""
        print(f"🔍 Fetching Meta AI Llama models from API...")

        if not self.api_key:
            print("❌ No Meta AI API key found - cannot fetch models")
            return []

        try:
            # Fetch models from Meta Llama API
            response = requests.get(
                f"{self.api_base}/models",
                headers=self.headers,
                timeout=10
            )

            if response.status_code != 200:
                print(f"❌ Meta AI API error: {response.status_code}")
                return []

            data = response.json()
            models = []

            for model_data in data.get('data', []):
                model_id = model_data.get('id', '')
                if not model_id:
                    continue

                model_info = self._process_meta_model(model_id, model_data)
                if model_info:
                    models.append(model_info)

            print(f"✅ Found {len(models)} Meta AI Llama models from API")
            return models[:limit]

        except Exception as e:
            print(f"❌ Error fetching Meta AI models: {e}")
            return []

    def _process_meta_model(self, model_id: str, model_data: dict) -> Optional[ModelInfo]:
        """Process a model from Meta API response."""
        try:
            # Extract basic info
            name = self._get_model_display_name(model_id)
            parameters = self._estimate_parameters(model_id)
            context_length = self._get_context_length(model_id)
            task_types = self._get_task_types(model_id)
            memory_requirements = self._calculate_memory_requirements(parameters)

            # Create model info
            model_info = ModelInfo(
                id=f"meta-{model_id}",
                name=name,
                source=ModelSource.META,
                model_id=model_id,
                parameters=parameters,
                memory_gb_fp16=memory_requirements[0],
                memory_gb_int8=memory_requirements[1],
                memory_gb_int4=memory_requirements[2],
                task_types=task_types,
                license=self._get_license(model_id),
                access_type="api",
                deployment_options={
                    "local": True,  # Llama models can be downloaded
                    "cloud": True,  # Available via API
                    "edge": parameters and parameters < 5_000_000_000  # Small models can run on edge
                },
                description=f"Meta {name} - {model_data.get('description', 'Llama family model')}",
                download_url="https://llama.com/llama-downloads/",
                context_length=context_length,
                metadata={
                    "api_endpoint": f"{self.api_base}/chat/completions",
                    "model_family": self._get_model_family(model_id),
                    "created": model_data.get('created'),
                    "owned_by": model_data.get('owned_by', 'meta'),
                    "object": model_data.get('object', 'model'),
                    "multimodal": self._is_multimodal(model_id),
                    "architecture": self._get_architecture(model_id)
                }
            )

            return model_info

        except Exception as e:
            print(f"  ❌ Error processing Meta model {model_id}: {e}")
            return None

    def _get_model_display_name(self, model_id: str) -> str:
        """Get display name for model."""
        name_mapping = {
            'llama-4-scout': 'Llama 4 Scout',
            'llama-4-maverick': 'Llama 4 Maverick',
            'llama-3.3-70b': 'Llama 3.3 70B',
            'llama-3.3-8b': 'Llama 3.3 8B',
            'llama-3.2-90b': 'Llama 3.2 90B Vision',
            'llama-3.2-11b': 'Llama 3.2 11B Vision',
            'llama-3.2-3b': 'Llama 3.2 3B',
            'llama-3.2-1b': 'Llama 3.2 1B',
            'llama-3.1-405b': 'Llama 3.1 405B',
            'llama-3.1-70b': 'Llama 3.1 70B',
            'llama-3.1-8b': 'Llama 3.1 8B',
            'llama-3-70b': 'Llama 3 70B',
            'llama-3-8b': 'Llama 3 8B',
            'code-llama': 'Code Llama'
        }

        # Check for partial matches
        for key, name in name_mapping.items():
            if key in model_id.lower():
                return name

        # Default formatting
        return model_id.replace('-', ' ').title()

    def _estimate_parameters(self, model_id: str) -> Optional[int]:
        """Estimate parameters based on model ID."""
        model_lower = model_id.lower()

        if '405b' in model_lower:
            return 405_000_000_000
        elif '90b' in model_lower:
            return 90_000_000_000
        elif '70b' in model_lower:
            return 70_000_000_000
        elif '11b' in model_lower:
            return 11_000_000_000
        elif '8b' in model_lower:
            return 8_000_000_000
        elif '3b' in model_lower:
            return 3_000_000_000
        elif '1b' in model_lower:
            return 1_000_000_000
        elif 'scout' in model_lower:
            return 17_000_000_000  # Scout has 17B active parameters
        elif 'maverick' in model_lower:
            return 17_000_000_000  # Maverick has 17B active out of 400B total
        else:
            return None

    def _get_context_length(self, model_id: str) -> Optional[int]:
        """Get context length for model."""
        if any(x in model_id.lower() for x in ['llama-4', 'llama-3']):
            return 128000  # 128K tokens for Llama 3+ models
        elif 'code-llama' in model_id.lower():
            return 16384  # 16K tokens for Code Llama
        else:
            return 4096  # 4K tokens default

    def _get_task_types(self, model_id: str) -> List[TaskType]:
        """Get task types for model."""
        base_tasks = [TaskType.TEXT_GENERATION, TaskType.CONVERSATIONAL]

        if 'code' in model_id.lower():
            base_tasks.append(TaskType.CODE_GENERATION)

        if any(x in model_id.lower() for x in ['vision', 'scout', 'maverick', '11b', '90b']):
            base_tasks.append(TaskType.IMAGE_CLASSIFICATION)

        return base_tasks

    def _get_license(self, model_id: str) -> str:
        """Get license for model."""
        return "Custom Commercial (Llama 2/3)"

    def _get_model_family(self, model_id: str) -> str:
        """Get model family."""
        if 'llama-4' in model_id.lower():
            return 'llama-4'
        elif 'llama-3.3' in model_id.lower():
            return 'llama-3.3'
        elif 'llama-3.2' in model_id.lower():
            return 'llama-3.2'
        elif 'llama-3.1' in model_id.lower():
            return 'llama-3.1'
        elif 'llama-3' in model_id.lower():
            return 'llama-3'
        elif 'code-llama' in model_id.lower():
            return 'code-llama'
        else:
            return 'other'

    def _is_multimodal(self, model_id: str) -> bool:
        """Check if model is multimodal."""
        return any(x in model_id.lower() for x in ['vision', 'scout', 'maverick', '11b', '90b'])

    def _get_architecture(self, model_id: str) -> str:
        """Get model architecture."""
        if any(x in model_id.lower() for x in ['scout', 'maverick']):
            return 'Mixture-of-Experts (MoE)'
        else:
            return 'Transformer'

    def _calculate_memory_requirements(self, parameters: Optional[int]) -> tuple:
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

    def get_model_capabilities(self, model_id: str) -> Optional[Dict]:
        """Get capabilities for a specific Meta model."""
        # This could be enhanced with real-time capability detection
        return None


def main():
    """Test Meta AI integration."""
    print("🦙 Testing Meta AI Integration")
    print("=" * 40)

    meta = MetaIntegration()

    # Fetch Meta models
    print("Fetching Meta AI Llama models...")
    models = meta.fetch_available_models(limit=10)

    print(f"Found {len(models)} models:")
    for model in models:
        params = f"{model.parameters:,}" if model.parameters else "Unknown"
        memory = f"{model.memory_gb_int4}GB INT4" if model.memory_gb_int4 else "Unknown"
        tasks = ", ".join(task.value for task in model.task_types[:2])
        print(f"  • {model.name} ({params} params, {memory}, {tasks})")

    print("\n✅ Meta AI integration test complete!")


if __name__ == "__main__":
    main()