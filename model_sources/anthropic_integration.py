"""
Anthropic API Integration

Fetches real model information from Anthropic's Models API
to provide up-to-date Claude model listings and capabilities.
"""

import requests
import os
from typing import List, Dict, Optional



from model_database_standalone import ModelInfo, ModelSource, TaskType


class AnthropicIntegration:
    """Integration with Anthropic for real Claude model data."""

    def __init__(self):
        self.api_base = "https://api.anthropic.com/v1"

        # Load Anthropic API key from environment
        self.api_key = os.getenv('ANTHROPIC_API_KEY')

        if self.api_key:
            print(f"🔑 Using Anthropic API key for authenticated access")
            self.headers = {
                "x-api-key": self.api_key,
                "anthropic-version": "2023-06-01",
                "Content-Type": "application/json"
            }
        else:
            print(f"⚠️  No Anthropic API key found in .env file")
            self.headers = {}

    def fetch_available_models(self, limit: int = 50) -> List[ModelInfo]:
        """Fetch available models from Anthropic Models API."""
        print(f"🔍 Fetching Anthropic Claude models from API...")

        if not self.api_key:
            print("❌ No Anthropic API key found - cannot fetch models")
            return []

        try:
            # Fetch models from Anthropic API
            response = requests.get(
                f"{self.api_base}/models",
                headers=self.headers,
                timeout=10
            )

            if response.status_code != 200:
                print(f"❌ Anthropic API error: {response.status_code}")
                return []

            data = response.json()
            models = []

            for model_data in data.get('data', []):
                model_id = model_data.get('id', '')
                if not model_id:
                    continue

                model_info = self._process_anthropic_model(model_id, model_data)
                if model_info:
                    models.append(model_info)

            print(f"✅ Found {len(models)} Anthropic Claude models from API")
            return models[:limit]

        except Exception as e:
            print(f"❌ Error fetching Anthropic models: {e}")
            return []

    def _process_anthropic_model(self, model_id: str, model_data: dict) -> Optional[ModelInfo]:
        """Process a model from Anthropic API response."""
        try:
            # Extract basic info
            name = self._get_model_display_name(model_id)
            context_length = self._get_context_length(model_id)
            task_types = self._get_task_types(model_id)
            pricing_info = self._get_pricing_info(model_id)

            # Create model info
            model_info = ModelInfo(
                id=f"anthropic-{model_id}",
                name=name,
                source=ModelSource.ANTHROPIC,
                model_id=model_id,
                parameters=None,  # Anthropic doesn't disclose parameter counts
                task_types=task_types,
                license="Commercial",
                access_type="api",
                deployment_options={"local": False, "cloud": True, "edge": False},
                description=f"Anthropic Claude model - {model_data.get('description', name)}",
                download_url="https://docs.anthropic.com/claude/reference/models",
                context_length=context_length,
                metadata={
                    "pricing_input": pricing_info.get("input"),
                    "pricing_output": pricing_info.get("output"),
                    "max_output_tokens": self._get_max_output(model_id),
                    "api_endpoint": f"{self.api_base}/messages",
                    "model_family": self._get_model_family(model_id),
                    "created": model_data.get('created'),
                    "type": model_data.get('type', 'model')
                }
            )

            return model_info

        except Exception as e:
            print(f"  ❌ Error processing Anthropic model {model_id}: {e}")
            return None

    def _get_model_display_name(self, model_id: str) -> str:
        """Get display name for model - purely dynamic formatting."""
        # Convert model ID to display name dynamically without hardcoded mappings
        parts = model_id.split('-')
        formatted_parts = []

        for part in parts:
            if part.lower() == 'claude':
                formatted_parts.append('Claude')
            elif part.replace('.', '').isdigit():  # Version numbers like 3.5, 4, etc.
                formatted_parts.append(part)
            else:
                formatted_parts.append(part.capitalize())

        return ' '.join(formatted_parts)

    def _get_context_length(self, model_id: str) -> Optional[int]:
        """Get context length for model."""
        if any(x in model_id for x in ['claude-4', 'claude-3']):
            return 200000  # 200K tokens for Claude 3+ models
        elif 'claude-2' in model_id:
            return 100000  # 100K tokens for Claude 2.x
        elif 'instant' in model_id:
            return 100000  # 100K tokens for Instant
        else:
            return None

    def _get_task_types(self, model_id: str) -> List[TaskType]:
        """Get task types for model."""
        # All Claude models support these core tasks
        base_tasks = [TaskType.TEXT_GENERATION, TaskType.CONVERSATIONAL]

        # Add additional capabilities based on model
        if any(x in model_id for x in ['sonnet', 'opus']):
            base_tasks.extend([TaskType.CODE_GENERATION, TaskType.SUMMARIZATION])

        return base_tasks

    def _get_pricing_info(self, model_id: str) -> Dict[str, float]:
        """Get pricing information - no hardcoded values, use API data when available."""
        # Return None values - pricing should come from API response if available
        return {"input": None, "output": None}

    def _get_max_output(self, model_id: str) -> int:
        """Get maximum output tokens for model."""
        if 'claude-4' in model_id or 'claude-3-5' in model_id:
            return 8192
        else:
            return 4096

    def _get_model_family(self, model_id: str) -> str:
        """Get model family."""
        if 'claude-4' in model_id:
            return 'claude-4'
        elif 'claude-3' in model_id:
            return 'claude-3'
        elif 'claude-2' in model_id:
            return 'claude-2'
        elif 'instant' in model_id:
            return 'claude-instant'
        else:
            return 'unknown'

    def get_model_capabilities(self, model_id: str) -> Optional[Dict]:
        """Get capabilities for a specific Claude model."""
        # Return None - capabilities should come from API if available
        return None