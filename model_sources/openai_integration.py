"""
OpenAI API Integration

Fetches real model information from OpenAI's API to provide
up-to-date model listings and capabilities.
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


class OpenAIIntegration:
    """Integration with OpenAI API for real model data."""

    def __init__(self):
        self.api_base = "https://api.openai.com/v1"

        # Load OpenAI API key from environment
        self.api_key = os.getenv('OPENAI_API_KEY')

        if self.api_key:
            print(f"🔑 Using OpenAI API key for authenticated access")
            self.headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
        else:
            print(f"⚠️  No OpenAI API key found in .env file")
            self.headers = {}

    def fetch_available_models(self, limit: int = 50) -> List[ModelInfo]:
        """Fetch available models from OpenAI API."""
        print(f"🔍 Fetching OpenAI models from API...")

        if not self.api_key:
            print("❌ No OpenAI API key found, falling back to basic model list")
            return self._fetch_fallback_models(limit)

        try:
            # Fetch models from OpenAI API
            response = requests.get(
                f"{self.api_base}/models",
                headers=self.headers,
                timeout=10
            )

            if response.status_code != 200:
                print(f"❌ OpenAI API error: {response.status_code}")
                return self._fetch_fallback_models(limit)

            data = response.json()
            models = []

            for model_data in data.get('data', []):
                model_id = model_data.get('id', '')

                # Skip if not a useful model for our calculator
                if any(skip in model_id for skip in [':', 'ft-', 'canary', 'eval']):
                    continue

                model_info = self._process_openai_model(model_id, model_data)
                if model_info:
                    models.append(model_info)

            # Sort by relevance (GPT models first, then others)
            models.sort(key=lambda x: (
                0 if 'gpt-4' in x.model_id else
                1 if 'gpt-3.5' in x.model_id else
                2 if 'dall-e' in x.model_id else
                3 if 'whisper' in x.model_id else
                4 if 'embedding' in x.model_id else 5
            ))

            print(f"✅ Found {len(models)} OpenAI models from API")
            return models[:limit]

        except Exception as e:
            print(f"❌ Error fetching OpenAI models: {e}")
            return self._fetch_fallback_models(limit)

    def _process_openai_model(self, model_id: str, model_data: dict) -> Optional[ModelInfo]:
        """Process a model from OpenAI API response."""
        try:
            # Extract basic info
            name = self._get_model_display_name(model_id)
            parameters = self._estimate_parameters(model_id)
            task_types = self._get_task_types(model_id)
            context_length = self._get_context_length(model_id)

            # Create model info
            model_info = ModelInfo(
                id=f"openai-{model_id}",
                name=name,
                source=ModelSource.OPENAI,
                model_id=model_id,
                parameters=parameters,
                task_types=task_types,
                license="Commercial",
                access_type="api",
                deployment_options={"local": False, "cloud": True, "edge": False},
                description=f"OpenAI {name} - {model_data.get('owned_by', 'openai')}",
                download_url=f"https://platform.openai.com/docs/models",
                context_length=context_length,
                metadata={
                    "owned_by": model_data.get('owned_by', 'openai'),
                    "created": model_data.get('created'),
                    "api_endpoint": self._get_api_endpoint(model_id)
                }
            )

            return model_info

        except Exception as e:
            print(f"  ❌ Error processing OpenAI model {model_id}: {e}")
            return None

    def _get_model_display_name(self, model_id: str) -> str:
        """Get display name for model."""
        name_mapping = {
            'gpt-4-turbo': 'GPT-4 Turbo',
            'gpt-4': 'GPT-4',
            'gpt-3.5-turbo': 'GPT-3.5 Turbo',
            'gpt-3.5-turbo-instruct': 'GPT-3.5 Turbo Instruct',
            'dall-e-3': 'DALL·E 3',
            'dall-e-2': 'DALL·E 2',
            'whisper-1': 'Whisper',
            'text-embedding-3-large': 'Text Embedding 3 Large',
            'text-embedding-3-small': 'Text Embedding 3 Small',
            'text-embedding-ada-002': 'Text Embedding Ada 002',
        }

        # Check for exact match first
        if model_id in name_mapping:
            return name_mapping[model_id]

        # Check for partial matches
        for key, name in name_mapping.items():
            if model_id.startswith(key):
                return name

        # Default formatting
        return model_id.replace('-', ' ').title()

    def _estimate_parameters(self, model_id: str) -> Optional[int]:
        """Estimate parameters based on model ID."""
        if 'gpt-4' in model_id:
            return 1_760_000_000_000  # 1.76T parameters
        elif 'gpt-3.5' in model_id:
            return 175_000_000_000  # 175B parameters
        elif 'whisper' in model_id:
            return 1_550_000_000  # 1.55B parameters
        elif 'davinci' in model_id:
            return 175_000_000_000
        elif 'curie' in model_id:
            return 6_700_000_000
        elif 'babbage' in model_id:
            return 1_300_000_000
        elif 'ada' in model_id:
            return 350_000_000
        else:
            return None

    def _get_task_types(self, model_id: str) -> List[TaskType]:
        """Get task types for model."""
        if any(x in model_id for x in ['gpt-4', 'gpt-3.5']):
            return [TaskType.TEXT_GENERATION, TaskType.CONVERSATIONAL, TaskType.CODE_GENERATION]
        elif 'dall-e' in model_id:
            return [TaskType.TEXT_TO_IMAGE]
        elif 'whisper' in model_id:
            return [TaskType.AUDIO_TRANSCRIPTION]
        elif 'embedding' in model_id:
            return [TaskType.EMBEDDING]
        elif any(x in model_id for x in ['davinci', 'curie', 'babbage', 'ada']):
            return [TaskType.TEXT_GENERATION]
        else:
            return [TaskType.TEXT_GENERATION]

    def _get_context_length(self, model_id: str) -> Optional[int]:
        """Get context length for model."""
        if 'gpt-4-turbo' in model_id:
            return 128000
        elif 'gpt-4' in model_id:
            return 8192
        elif 'gpt-3.5-turbo' in model_id and 'instruct' not in model_id:
            return 16385
        elif 'gpt-3.5-turbo-instruct' in model_id:
            return 4096
        elif 'embedding' in model_id:
            return 8191
        else:
            return None

    def _get_api_endpoint(self, model_id: str) -> str:
        """Get appropriate API endpoint for model."""
        if any(x in model_id for x in ['gpt-4', 'gpt-3.5']):
            if 'instruct' in model_id:
                return f"{self.api_base}/completions"
            else:
                return f"{self.api_base}/chat/completions"
        elif 'dall-e' in model_id:
            return f"{self.api_base}/images/generations"
        elif 'whisper' in model_id:
            return f"{self.api_base}/audio/transcriptions"
        elif 'embedding' in model_id:
            return f"{self.api_base}/embeddings"
        else:
            return f"{self.api_base}/completions"

    def _fetch_fallback_models(self, limit: int) -> List[ModelInfo]:
        """Fallback to basic model list if API fails."""
        print("📦 Using fallback OpenAI model list")

        basic_models = {
            "gpt-4-turbo": "GPT-4 Turbo",
            "gpt-4": "GPT-4",
            "gpt-3.5-turbo": "GPT-3.5 Turbo",
            "dall-e-3": "DALL·E 3",
            "dall-e-2": "DALL·E 2",
            "whisper-1": "Whisper",
            "text-embedding-3-large": "Text Embedding 3 Large",
            "text-embedding-3-small": "Text Embedding 3 Small"
        }

        models = []
        for model_id, name in basic_models.items():
            model_info = self._process_openai_model(model_id, {"owned_by": "openai"})
            if model_info:
                models.append(model_info)

        return models[:limit]

    def get_model_pricing(self, model_id: str) -> Optional[Dict]:
        """Get pricing information for a specific model."""
        # This could be expanded to fetch real-time pricing from OpenAI API
        pass