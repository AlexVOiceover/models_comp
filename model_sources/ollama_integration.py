"""
Ollama Integration

Fetches real model information from Ollama's library page
to provide up-to-date model listings from their registry.
"""

import requests
import re
from typing import List, Dict, Optional
from model_database_standalone import ModelInfo, ModelSource, TaskType


class OllamaIntegration:
    """Integration with Ollama for real model data."""

    def __init__(self):
        self.registry_url = "https://ollama.ai/api"
        self.library_url = "https://ollama.com/library"

    def fetch_available_models(self, limit: int = 50) -> List[ModelInfo]:
        """Fetch available models from Ollama registry."""
        print(f"🔍 Fetching Ollama models from library scraping...")

        try:
            models = self._fetch_from_api(limit)
            if models:
                print(f"✅ Found {len(models)} Ollama models from library scraping")
                return models
            else:
                print("❌ No Ollama models found from library scraping")
                return []
        except Exception as e:
            print(f"❌ Error fetching Ollama models: {e}")
            return []

    def _fetch_from_api(self, limit: int) -> List[ModelInfo]:
        """Fetch models from Ollama's library page."""
        models = []

        try:
            # Scrape the Ollama library page for model list
            response = requests.get(self.library_url, timeout=10)
            if response.status_code == 200:
                # Extract model names from library links
                model_links = re.findall(r'href="/library/([^"]*)"', response.text)
                unique_models = list(set(model_links))  # Remove duplicates

                print(f"📊 Found {len(unique_models)} unique models on Ollama library")

                # Convert to ModelInfo objects (use all models, ignore limit)
                for i, model_name in enumerate(unique_models):
                    if model_name and model_name != "":
                        model_info = self._create_model_from_name(model_name)
                        if model_info:
                            models.append(model_info)

                        # Optional: Apply limit if specified and greater than 0
                        if limit > 0 and len(models) >= limit:
                            break

                return models
            else:
                print(f"❌ Failed to fetch Ollama library page: {response.status_code}")
                return []

        except Exception as e:
            print(f"❌ Error scraping Ollama library: {e}")
            return []

    def _create_model_from_name(self, model_name: str) -> Optional[ModelInfo]:
        """Create ModelInfo from scraped model name."""
        try:
            # Extract useful information from model name
            display_name = self._format_model_name(model_name)
            parameters = self._estimate_parameters_from_name(model_name)
            task_types = self._determine_task_types(model_name)
            memory_requirements = self._calculate_memory_requirements(parameters)

            model_info = ModelInfo(
                id=f"ollama-{model_name}",
                name=display_name,
                source=ModelSource.OLLAMA,
                model_id=model_name,
                parameters=parameters,
                memory_gb_fp16=memory_requirements[0],
                memory_gb_int8=memory_requirements[1],
                memory_gb_int4=memory_requirements[2],
                task_types=task_types,
                license=self._determine_license(model_name),
                access_type="free",
                deployment_options={
                    "local": True,
                    "cloud": False,
                    "edge": parameters and parameters < 5_000_000_000
                },
                description=f"Ollama model: {display_name}",
                download_url=f"https://ollama.com/library/{model_name}",
                documentation_url=f"https://ollama.com/library/{model_name}",
                context_length=self._estimate_context_length(model_name)
            )

            return model_info

        except Exception as e:
            print(f"❌ Error creating model info for {model_name}: {e}")
            return None

    def _format_model_name(self, model_name: str) -> str:
        """Format model name for display."""
        # Replace common patterns
        name = model_name.replace("-", " ").replace("_", " ")

        # Capitalize first letter of each word
        words = name.split()
        formatted_words = []

        for word in words:
            if word.lower() in ['llama', 'mistral', 'gemma', 'qwen', 'phi', 'yi']:
                formatted_words.append(word.upper())
            elif word.isdigit() or word.replace('.', '').replace('b', '').isdigit():
                formatted_words.append(word.upper())
            else:
                formatted_words.append(word.capitalize())

        return " ".join(formatted_words)

    def _estimate_parameters_from_name(self, model_name: str) -> Optional[int]:
        """Estimate parameter count from model name."""
        name_lower = model_name.lower()

        # Look for size indicators
        if '0.5b' in name_lower:
            return 500_000_000
        elif '1b' in name_lower or '1.5b' in name_lower:
            return 1_000_000_000
        elif '2b' in name_lower:
            return 2_000_000_000
        elif '3b' in name_lower:
            return 3_000_000_000
        elif '6b' in name_lower or '7b' in name_lower:
            return 7_000_000_000
        elif '8b' in name_lower:
            return 8_000_000_000
        elif '9b' in name_lower:
            return 9_000_000_000
        elif '11b' in name_lower:
            return 11_000_000_000
        elif '13b' in name_lower:
            return 13_000_000_000
        elif '14b' in name_lower:
            return 14_000_000_000
        elif '15b' in name_lower:
            return 15_000_000_000
        elif '20b' in name_lower:
            return 20_000_000_000
        elif '27b' in name_lower:
            return 27_000_000_000
        elif '32b' in name_lower:
            return 32_000_000_000
        elif '34b' in name_lower:
            return 34_000_000_000
        elif '40b' in name_lower:
            return 40_000_000_000
        elif '70b' in name_lower:
            return 70_000_000_000
        elif '72b' in name_lower:
            return 72_000_000_000
        elif '405b' in name_lower:
            return 405_000_000_000
        else:
            # Default estimate based on model family
            if any(x in name_lower for x in ['llama', 'mistral', 'gemma']):
                return 7_000_000_000  # Default to 7B
            else:
                return 3_000_000_000  # Conservative default

    def _determine_task_types(self, model_name: str) -> List[TaskType]:
        """Determine task types from model name."""
        name_lower = model_name.lower()
        task_types = [TaskType.TEXT_GENERATION]  # All models can generate text

        if any(x in name_lower for x in ['chat', 'instruct', 'assistant']):
            task_types.append(TaskType.CONVERSATIONAL)

        if any(x in name_lower for x in ['code', 'coder', 'coding']):
            task_types.append(TaskType.CODE_GENERATION)

        # Most models support conversation by default
        if TaskType.CONVERSATIONAL not in task_types:
            task_types.append(TaskType.CONVERSATIONAL)

        return task_types

    def _determine_license(self, model_name: str) -> str:
        """Determine license from model name/family."""
        name_lower = model_name.lower()

        if 'llama' in name_lower:
            return "Custom Commercial (Llama)"
        elif 'mistral' in name_lower:
            return "Apache 2.0"
        elif 'gemma' in name_lower:
            return "Gemma Terms of Use"
        elif 'phi' in name_lower:
            return "MIT"
        elif 'qwen' in name_lower:
            return "Apache 2.0"
        else:
            return "Various (check model page)"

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

    def _estimate_context_length(self, model_name: str) -> Optional[int]:
        """Estimate context length from model name."""
        name_lower = model_name.lower()

        if any(x in name_lower for x in ['llama3', 'llama-3', 'mistral', 'gemma']):
            return 8192  # 8K tokens for newer models
        elif 'llama2' in name_lower or 'llama-2' in name_lower:
            return 4096  # 4K tokens for Llama 2
        else:
            return 4096  # Default to 4K

    def get_model_info(self, model_name: str) -> Optional[ModelInfo]:
        """Get detailed info for a specific model."""
        return self._create_model_from_name(model_name)


def main():
    """Test Ollama integration."""
    print("🦙 Testing Ollama Integration")
    print("=" * 40)

    ollama = OllamaIntegration()

    # Fetch models with no limit to get ALL models
    print("Fetching ALL Ollama models...")
    models = ollama.fetch_available_models(limit=0)  # 0 = no limit

    print(f"Found {len(models)} models:")
    for i, model in enumerate(models[:10]):  # Show first 10 for brevity
        params = f"{model.parameters:,}" if model.parameters else "Unknown"
        memory = f"{model.memory_gb_int4}GB INT4" if model.memory_gb_int4 else "Unknown"
        tasks = ", ".join(task.value for task in model.task_types[:2])
        print(f"  {i+1:2d}. {model.name} ({params} params, {memory}, {tasks})")

    if len(models) > 10:
        print(f"     ... and {len(models) - 10} more models")

    print(f"\n✅ Ollama integration test complete! Found {len(models)} total models")


if __name__ == "__main__":
    main()