"""
Google AI Integration

Fetches real model information from Google AI Gemini API
to provide up-to-date model listings and capabilities.
"""

import requests
import os
from typing import List, Dict, Optional



from model_database_standalone import ModelInfo, ModelSource, TaskType


class GoogleIntegration:
    """Integration with Google AI for real model data."""

    def __init__(self):
        self.api_base = "https://generativelanguage.googleapis.com/v1"

        # Load Google AI API key from environment
        self.api_key = os.getenv('GOOGLE_AI_API_KEY')

        if self.api_key:
            print(f"🔑 Using Google AI API key for authenticated access")
        else:
            print(f"⚠️  No Google AI API key found in .env file")

    def fetch_available_models(self, limit: int = 50) -> List[ModelInfo]:
        """Fetch available models from Google AI Gemini API."""
        print(f"🔍 Fetching Google AI models from API...")

        if not self.api_key:
            print("❌ No Google AI API key found - cannot fetch models")
            return []

        try:
            # Fetch models from Google AI API
            response = requests.get(
                f"{self.api_base}/models",
                params={"key": self.api_key},
                timeout=10
            )

            if response.status_code != 200:
                print(f"❌ Google AI API error: {response.status_code}")
                return []

            data = response.json()
            models = []

            for model_data in data.get('models', []):
                model_name = model_data.get('name', '')
                if not model_name:
                    continue

                # Extract model ID from the full name (e.g., "models/gemini-pro" -> "gemini-pro")
                model_id = model_name.split('/')[-1] if '/' in model_name else model_name

                model_info = self._process_google_model(model_id, model_data)
                if model_info:
                    models.append(model_info)

            print(f"✅ Found {len(models)} Google AI models from API")
            return models[:limit]

        except Exception as e:
            print(f"❌ Error fetching Google AI models: {e}")
            return []

    def _process_google_model(self, model_id: str, model_data: dict) -> Optional[ModelInfo]:
        """Process a model from Google AI API response."""
        try:
            # Extract basic info
            name = self._get_model_display_name(model_id)
            context_length = self._extract_context_length(model_data)
            task_types = self._get_task_types(model_id)

            # Create model info
            model_info = ModelInfo(
                id=f"google-{model_id}",
                name=name,
                source=ModelSource.GOOGLE,
                model_id=model_id,
                parameters=None,  # Google doesn't disclose parameter counts
                task_types=task_types,
                license="Commercial",
                access_type="api",
                deployment_options={"local": False, "cloud": True, "edge": False},
                description=model_data.get('description', f"Google {name} model"),
                download_url="https://ai.google.dev/models",
                context_length=context_length,
                metadata={
                    "api_endpoint": f"{self.api_base}/models/{model_id}:generateContent",
                    "model_family": self._get_model_family(model_id),
                    "supported_generation_methods": model_data.get('supportedGenerationMethods', []),
                    "input_token_limit": model_data.get('inputTokenLimit'),
                    "output_token_limit": model_data.get('outputTokenLimit'),
                    "temperature_supported": self._supports_temperature(model_data),
                    "top_p_supported": self._supports_top_p(model_data),
                    "top_k_supported": self._supports_top_k(model_data)
                }
            )

            return model_info

        except Exception as e:
            print(f"  ❌ Error processing Google model {model_id}: {e}")
            return None

    def _get_model_display_name(self, model_id: str) -> str:
        """Get display name for model."""
        name_mapping = {
            'gemini-2.5-pro': 'Gemini 2.5 Pro',
            'gemini-2.5-flash': 'Gemini 2.5 Flash',
            'gemini-2.5-flash-lite': 'Gemini 2.5 Flash Lite',
            'gemini-2.0-flash': 'Gemini 2.0 Flash',
            'gemini-1.5-pro': 'Gemini 1.5 Pro',
            'gemini-1.5-flash': 'Gemini 1.5 Flash',
            'gemini-1.0-pro': 'Gemini 1.0 Pro',
            'gemini-pro': 'Gemini Pro',
            'gemini-pro-vision': 'Gemini Pro Vision',
            'text-bison': 'PaLM 2 Text Bison',
            'chat-bison': 'PaLM 2 Chat Bison',
            'code-bison': 'PaLM 2 Code Bison',
            'textembedding-gecko': 'Text Embedding Gecko'
        }

        # Check for exact match first
        if model_id in name_mapping:
            return name_mapping[model_id]

        # Check for partial matches
        for key, name in name_mapping.items():
            if key in model_id:
                return name

        # Default formatting
        return model_id.replace('-', ' ').title()

    def _extract_context_length(self, model_data: dict) -> Optional[int]:
        """Extract context length from model metadata."""
        # Try to get from input token limit
        input_limit = model_data.get('inputTokenLimit')
        if input_limit:
            return int(input_limit)

        # Fallback to model ID patterns
        model_name = model_data.get('name', '')
        if 'gemini-2.5' in model_name or 'gemini-1.5' in model_name:
            return 2_097_152  # 2M tokens for latest Gemini models
        elif 'gemini' in model_name:
            return 32768  # 32K tokens for older Gemini models
        elif any(x in model_name for x in ['bison', 'gecko']):
            return 8192  # 8K tokens for PaLM models
        else:
            return None

    def _get_task_types(self, model_id: str) -> List[TaskType]:
        """Get task types for model."""
        base_tasks = [TaskType.TEXT_GENERATION]

        if 'vision' in model_id or 'gemini-2' in model_id or 'gemini-1.5' in model_id:
            base_tasks.extend([TaskType.IMAGE_CLASSIFICATION, TaskType.CONVERSATIONAL])
        elif 'chat' in model_id:
            base_tasks.append(TaskType.CONVERSATIONAL)
        elif 'code' in model_id:
            base_tasks.append(TaskType.CODE_GENERATION)
        elif 'embedding' in model_id or 'gecko' in model_id:
            base_tasks = [TaskType.EMBEDDING]
        else:
            base_tasks.append(TaskType.CONVERSATIONAL)

        return base_tasks

    def _get_model_family(self, model_id: str) -> str:
        """Get model family."""
        if 'gemini-2.5' in model_id:
            return 'gemini-2.5'
        elif 'gemini-2' in model_id:
            return 'gemini-2'
        elif 'gemini-1.5' in model_id:
            return 'gemini-1.5'
        elif 'gemini-1' in model_id or 'gemini-pro' in model_id:
            return 'gemini-1'
        elif any(x in model_id for x in ['bison', 'gecko']):
            return 'palm-2'
        else:
            return 'other'

    def _supports_temperature(self, model_data: dict) -> bool:
        """Check if model supports temperature parameter."""
        # Most generation models support temperature
        methods = model_data.get('supportedGenerationMethods', [])
        return 'generateContent' in methods

    def _supports_top_p(self, model_data: dict) -> bool:
        """Check if model supports top_p parameter."""
        methods = model_data.get('supportedGenerationMethods', [])
        return 'generateContent' in methods

    def _supports_top_k(self, model_data: dict) -> bool:
        """Check if model supports top_k parameter."""
        methods = model_data.get('supportedGenerationMethods', [])
        return 'generateContent' in methods

    def get_model_capabilities(self, model_id: str) -> Optional[Dict]:
        """Get capabilities for a specific Google model."""
        # This could be enhanced with real-time capability detection
        return None


def main():
    """Test Google AI integration."""
    print("🤖 Testing Google AI Integration")
    print("=" * 40)

    google = GoogleIntegration()

    # Fetch Google models
    print("Fetching Google AI models...")
    models = google.fetch_available_models(limit=10)

    print(f"Found {len(models)} models:")
    for model in models:
        context = f"{model.context_length:,}" if model.context_length else "Unknown"
        tasks = ", ".join(task.value for task in model.task_types[:2])
        print(f"  • {model.name} ({context} tokens, {tasks})")

    print("\n✅ Google AI integration test complete!")


if __name__ == "__main__":
    main()