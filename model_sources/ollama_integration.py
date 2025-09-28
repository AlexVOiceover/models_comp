"""
Ollama Registry Integration

Fetches model information from Ollama's registry and API to provide
up-to-date model information for local deployment scenarios.
"""

import requests
from typing import List, Dict, Optional, Tuple

from model_database_standalone import ModelInfo, ModelSource, TaskType


class OllamaIntegration:
    """Integration with Ollama registry for local model deployment."""

    def __init__(self):
        self.registry_url = "https://ollama.ai/api"
        self.library_url = "https://ollama.ai/library"

    def fetch_available_models(self, limit: int = 50) -> List[ModelInfo]:
        """Fetch available models from Ollama registry."""
        print(f"🔍 Fetching Ollama models...")
        models = []

        # Try to fetch from API first, then fallback to static data
        try:
            api_models = self._fetch_from_api(limit)
            if api_models:
                print(f"✅ Found {len(api_models)} Ollama models from API")
                return api_models
        except Exception as e:
            print(f"❌ API fetch failed, using static data: {e}")

        # Fallback: Enhanced model list with more recent and popular models
        ollama_models = {
            # LLaMA variants
            "llama2": {
                "name": "LLaMA 2 7B",
                "parameters": 7_000_000_000,
                "memory_gb_fp16": 8.0,
                "memory_gb_int8": 4.0,
                "memory_gb_int4": 2.0,
                "task_types": [TaskType.TEXT_GENERATION, TaskType.CONVERSATIONAL],
                "description": "Meta's LLaMA 2 optimized for local deployment",
                "license": "Custom Commercial"
            },
            "llama2:13b": {
                "name": "LLaMA 2 13B",
                "parameters": 13_000_000_000,
                "memory_gb_fp16": 16.0,
                "memory_gb_int8": 8.0,
                "memory_gb_int4": 4.0,
                "task_types": [TaskType.TEXT_GENERATION, TaskType.CONVERSATIONAL],
                "description": "Larger LLaMA 2 model for better performance",
                "license": "Custom Commercial"
            },
            "llama2:70b": {
                "name": "LLaMA 2 70B",
                "parameters": 70_000_000_000,
                "memory_gb_fp16": 80.0,
                "memory_gb_int8": 40.0,
                "memory_gb_int4": 20.0,
                "task_types": [TaskType.TEXT_GENERATION, TaskType.CONVERSATIONAL],
                "description": "Largest LLaMA 2 model for maximum capability",
                "license": "Custom Commercial"
            },

            # Code Llama variants
            "codellama": {
                "name": "Code Llama 7B",
                "parameters": 7_000_000_000,
                "memory_gb_fp16": 8.0,
                "memory_gb_int8": 4.0,
                "memory_gb_int4": 2.0,
                "task_types": [TaskType.CODE_GENERATION, TaskType.TEXT_GENERATION],
                "description": "Code-specialized LLaMA model for programming tasks",
                "license": "Custom Commercial"
            },
            "codellama:13b": {
                "name": "Code Llama 13B",
                "parameters": 13_000_000_000,
                "memory_gb_fp16": 16.0,
                "memory_gb_int8": 8.0,
                "memory_gb_int4": 4.0,
                "task_types": [TaskType.CODE_GENERATION, TaskType.TEXT_GENERATION],
                "description": "Larger Code Llama for complex programming tasks",
                "license": "Custom Commercial"
            },
            "codellama:34b": {
                "name": "Code Llama 34B",
                "parameters": 34_000_000_000,
                "memory_gb_fp16": 40.0,
                "memory_gb_int8": 20.0,
                "memory_gb_int4": 10.0,
                "task_types": [TaskType.CODE_GENERATION, TaskType.TEXT_GENERATION],
                "description": "Large Code Llama for professional development",
                "license": "Custom Commercial"
            },

            # Mistral variants
            "mistral": {
                "name": "Mistral 7B",
                "parameters": 7_000_000_000,
                "memory_gb_fp16": 8.0,
                "memory_gb_int8": 4.0,
                "memory_gb_int4": 2.0,
                "task_types": [TaskType.TEXT_GENERATION, TaskType.CONVERSATIONAL],
                "description": "Mistral AI's efficient 7B model with excellent performance",
                "license": "Apache 2.0"
            },
            "mixtral": {
                "name": "Mixtral 8x7B",
                "parameters": 46_700_000_000,
                "memory_gb_fp16": 48.0,
                "memory_gb_int8": 24.0,
                "memory_gb_int4": 12.0,
                "task_types": [TaskType.TEXT_GENERATION, TaskType.CONVERSATIONAL, TaskType.CODE_GENERATION],
                "description": "Mixture of Experts model with 8x7B architecture",
                "license": "Apache 2.0"
            },

            # Gemma variants
            "gemma:2b": {
                "name": "Gemma 2B",
                "parameters": 2_000_000_000,
                "memory_gb_fp16": 2.5,
                "memory_gb_int8": 1.25,
                "memory_gb_int4": 0.625,
                "task_types": [TaskType.TEXT_GENERATION, TaskType.CONVERSATIONAL],
                "description": "Google's lightweight Gemma model for edge deployment",
                "license": "Gemma Terms of Use"
            },
            "gemma:7b": {
                "name": "Gemma 7B",
                "parameters": 7_000_000_000,
                "memory_gb_fp16": 8.0,
                "memory_gb_int8": 4.0,
                "memory_gb_int4": 2.0,
                "task_types": [TaskType.TEXT_GENERATION, TaskType.CONVERSATIONAL],
                "description": "Google's Gemma 7B model with strong performance",
                "license": "Gemma Terms of Use"
            },

            # Phi variants
            "phi": {
                "name": "Phi 2.7B",
                "parameters": 2_700_000_000,
                "memory_gb_fp16": 3.0,
                "memory_gb_int8": 1.5,
                "memory_gb_int4": 0.75,
                "task_types": [TaskType.TEXT_GENERATION, TaskType.CODE_GENERATION],
                "description": "Microsoft's efficient small language model",
                "license": "MIT"
            },

            # Neural Chat
            "neural-chat": {
                "name": "Neural Chat 7B",
                "parameters": 7_000_000_000,
                "memory_gb_fp16": 8.0,
                "memory_gb_int8": 4.0,
                "memory_gb_int4": 2.0,
                "task_types": [TaskType.CONVERSATIONAL, TaskType.TEXT_GENERATION],
                "description": "Intel's optimized chat model",
                "license": "Apache 2.0"
            },

            # Orca variants
            "orca-mini": {
                "name": "Orca Mini 3B",
                "parameters": 3_000_000_000,
                "memory_gb_fp16": 3.5,
                "memory_gb_int8": 1.75,
                "memory_gb_int4": 0.875,
                "task_types": [TaskType.TEXT_GENERATION, TaskType.CONVERSATIONAL],
                "description": "Compact Orca model for efficient local deployment",
                "license": "MIT"
            },

            # Vicuna variants
            "vicuna": {
                "name": "Vicuna 7B",
                "parameters": 7_000_000_000,
                "memory_gb_fp16": 8.0,
                "memory_gb_int8": 4.0,
                "memory_gb_int4": 2.0,
                "task_types": [TaskType.CONVERSATIONAL, TaskType.TEXT_GENERATION],
                "description": "Fine-tuned LLaMA model for conversation",
                "license": "Non-commercial"
            },
            "vicuna:13b": {
                "name": "Vicuna 13B",
                "parameters": 13_000_000_000,
                "memory_gb_fp16": 16.0,
                "memory_gb_int8": 8.0,
                "memory_gb_int4": 4.0,
                "task_types": [TaskType.CONVERSATIONAL, TaskType.TEXT_GENERATION],
                "description": "Larger Vicuna model with improved capabilities",
                "license": "Non-commercial"
            },

            # Zephyr
            "zephyr": {
                "name": "Zephyr 7B Beta",
                "parameters": 7_000_000_000,
                "memory_gb_fp16": 8.0,
                "memory_gb_int8": 4.0,
                "memory_gb_int4": 2.0,
                "task_types": [TaskType.TEXT_GENERATION, TaskType.CONVERSATIONAL],
                "description": "HuggingFace's fine-tuned Mistral model",
                "license": "Apache 2.0"
            },

            # OpenHermes
            "openhermes": {
                "name": "OpenHermes 2.5 7B",
                "parameters": 7_000_000_000,
                "memory_gb_fp16": 8.0,
                "memory_gb_int8": 4.0,
                "memory_gb_int4": 2.0,
                "task_types": [TaskType.TEXT_GENERATION, TaskType.CONVERSATIONAL],
                "description": "OpenHermes fine-tuned model for chat and instruction following",
                "license": "Apache 2.0"
            },

            # Starling
            "starling-lm": {
                "name": "Starling LM 7B Alpha",
                "parameters": 7_000_000_000,
                "memory_gb_fp16": 8.0,
                "memory_gb_int8": 4.0,
                "memory_gb_int4": 2.0,
                "task_types": [TaskType.TEXT_GENERATION, TaskType.CONVERSATIONAL],
                "description": "Starling language model optimized for helpful responses",
                "license": "Apache 2.0"
            }
        }

        # Convert to ModelInfo objects
        for model_id, data in ollama_models.items():
            if len(models) >= limit:
                break

            model_info = ModelInfo(
                id=f"ollama-{model_id.replace(':', '-')}",
                name=data["name"],
                source=ModelSource.OLLAMA,
                model_id=model_id,
                parameters=data["parameters"],
                memory_gb_fp16=data["memory_gb_fp16"],
                memory_gb_int8=data["memory_gb_int8"],
                memory_gb_int4=data["memory_gb_int4"],
                task_types=data["task_types"],
                license=data["license"],
                access_type="free",
                deployment_options={"local": True, "cloud": False, "edge": data["parameters"] < 5_000_000_000},
                description=data["description"],
                download_url=f"https://ollama.ai/library/{model_id}",
                documentation_url=f"https://ollama.ai/library/{model_id}"
            )
            models.append(model_info)

        print(f"✅ Found {len(models)} Ollama models from static data")
        return models

    def _fetch_from_api(self, limit: int) -> List[ModelInfo]:
        """Fetch models from Ollama's public API or registry."""
        models = []

        # Try different API endpoints
        api_endpoints = [
            "https://registry.ollama.ai/v2/_catalog",
            "https://ollama.com/api/tags",
            "https://api.ollama.ai/v1/models"
        ]

        for endpoint in api_endpoints:
            try:
                response = requests.get(endpoint, timeout=10)
                if response.status_code == 200:
                    data = response.json()
                    models = self._process_api_response(data, limit)
                    if models:
                        return models
            except Exception as e:
                print(f"  Failed to fetch from {endpoint}: {e}")

        # If API fails, try scraping popular models from known registry
        return self._fetch_popular_models(limit)

    def _fetch_popular_models(self, limit: int) -> List[ModelInfo]:
        """Fetch popular models using known model names."""
        popular_models = [
            # LLaMA family
            "llama2", "llama2:7b", "llama2:13b", "llama2:70b",
            "llama2-uncensored", "llama2-chinese",

            # Code models
            "codellama", "codellama:7b", "codellama:13b", "codellama:34b",
            "code-booga", "wizardcoder",

            # Mistral family
            "mistral", "mistral:7b", "mixtral", "mixtral:8x7b",
            "openhermes", "starling-lm", "zephyr",

            # Google models
            "gemma:2b", "gemma:7b",

            # Microsoft models
            "phi", "orca-mini", "neural-chat",

            # Chat optimized
            "vicuna", "vicuna:7b", "vicuna:13b",
            "alpaca", "wizard-vicuna-uncensored",

            # Specialized models
            "deepseek-coder", "magicoder", "solar",
            "dolphin-mistral", "openchat", "nous-hermes",

            # Multi-modal
            "llava", "bakllava",

            # Newer models
            "qwen", "qwen:7b", "qwen:14b",
            "yi", "yi:6b", "yi:34b"
        ]

        models = []
        for model_name in popular_models[:limit]:
            try:
                model_info = self._create_model_from_name(model_name)
                if model_info:
                    models.append(model_info)
            except Exception as e:
                print(f"  Error creating model {model_name}: {e}")

        return models

    def _create_model_from_name(self, model_name: str) -> Optional[ModelInfo]:
        """Create ModelInfo from model name with intelligent defaults."""
        try:
            # Extract size from name
            parameters = self._extract_parameters({}, model_name)
            memory_fp16, memory_int8, memory_int4 = self._calculate_memory_requirements(parameters)

            # Determine display name
            display_name = self._generate_display_name(model_name)

            # Determine task types
            task_types = self._determine_task_types(model_name, {})

            # Determine license based on model family
            license_type = self._determine_license(model_name)

            return ModelInfo(
                id=f"ollama-{model_name.replace(':', '-')}",
                name=display_name,
                source=ModelSource.OLLAMA,
                model_id=model_name,
                parameters=parameters,
                memory_gb_fp16=memory_fp16,
                memory_gb_int8=memory_int8,
                memory_gb_int4=memory_int4,
                task_types=task_types,
                license=license_type,
                access_type="free",
                deployment_options={
                    "local": True,
                    "cloud": False,
                    "edge": parameters < 5_000_000_000 if parameters else False
                },
                description=f"Ollama model: {display_name}",
                download_url=f"https://ollama.ai/library/{model_name}",
                documentation_url=f"https://ollama.ai/library/{model_name}"
            )
        except Exception as e:
            print(f"Error creating model info for {model_name}: {e}")
            return None

    def _generate_display_name(self, model_name: str) -> str:
        """Generate a human-readable display name."""
        name_map = {
            "llama2": "LLaMA 2 7B",
            "llama2:7b": "LLaMA 2 7B",
            "llama2:13b": "LLaMA 2 13B",
            "llama2:70b": "LLaMA 2 70B",
            "codellama": "Code Llama 7B",
            "codellama:7b": "Code Llama 7B",
            "codellama:13b": "Code Llama 13B",
            "codellama:34b": "Code Llama 34B",
            "mistral": "Mistral 7B",
            "mixtral": "Mixtral 8x7B",
            "gemma:2b": "Gemma 2B",
            "gemma:7b": "Gemma 7B",
            "phi": "Phi 2.7B",
            "vicuna": "Vicuna 7B",
            "vicuna:7b": "Vicuna 7B",
            "vicuna:13b": "Vicuna 13B",
            "neural-chat": "Neural Chat 7B",
            "orca-mini": "Orca Mini 3B",
            "zephyr": "Zephyr 7B Beta",
            "openhermes": "OpenHermes 2.5 7B",
            "starling-lm": "Starling LM 7B Alpha",
            "llava": "LLaVA 7B",
            "qwen": "Qwen 7B",
            "yi": "Yi 6B"
        }

        if model_name in name_map:
            return name_map[model_name]

        # Generate name from model_name
        parts = model_name.replace("-", " ").replace(":", " ").split()
        return " ".join(word.capitalize() for word in parts)

    def _determine_license(self, model_name: str) -> str:
        """Determine license based on model family."""
        name_lower = model_name.lower()

        if "llama" in name_lower:
            return "Custom Commercial (LLaMA)"
        elif "mistral" in name_lower or "mixtral" in name_lower:
            return "Apache 2.0"
        elif "gemma" in name_lower:
            return "Gemma Terms of Use"
        elif "phi" in name_lower:
            return "MIT"
        elif "vicuna" in name_lower:
            return "Non-commercial"
        elif "qwen" in name_lower:
            return "Tongyi Qianwen License"
        elif "yi" in name_lower:
            return "Apache 2.0"
        else:
            return "Various"

    def _process_api_response(self, data: Dict, limit: int) -> List[ModelInfo]:
        """Process API response and convert to ModelInfo objects."""
        models = []

        # Handle different API response formats
        if 'repositories' in data:
            # Docker registry format
            repos = data['repositories'][:limit]
            for repo in repos:
                model_info = self._create_model_from_name(repo)
                if model_info:
                    models.append(model_info)
        elif 'models' in data:
            # Standard models format
            model_list = data['models'][:limit]
            for model_data in model_list:
                model_name = model_data.get('name', model_data.get('id', ''))
                if model_name:
                    model_info = self._create_model_from_name(model_name)
                    if model_info:
                        models.append(model_info)

        return models

    def fetch_model_details(self, model_name: str) -> Optional[ModelInfo]:
        """Fetch detailed information for a specific Ollama model."""
        try:
            # Try to get details from registry API
            url = f"{self.registry_url}/models/{model_name}"
            response = requests.get(url, timeout=10)

            if response.status_code == 200:
                data = response.json()
                return self._process_ollama_model(model_name, data)

        except Exception as e:
            print(f"Error fetching Ollama model {model_name}: {e}")

        # Fallback to static data
        models = self.fetch_available_models()
        for model in models:
            if model.model_id == model_name:
                return model

        return None

    def _process_ollama_model(self, model_id: str, data: Dict) -> Optional[ModelInfo]:
        """Process model data from Ollama API."""
        try:
            name = data.get('name', model_id)

            # Extract parameters and size info
            parameters = self._extract_parameters(data, model_id)
            memory_fp16, memory_int8, memory_int4 = self._calculate_memory_requirements(parameters)

            # Determine task types
            task_types = self._determine_task_types(model_id, data)

            return ModelInfo(
                id=f"ollama-{model_id.replace(':', '-')}",
                name=name,
                source=ModelSource.OLLAMA,
                model_id=model_id,
                parameters=parameters,
                memory_gb_fp16=memory_fp16,
                memory_gb_int8=memory_int8,
                memory_gb_int4=memory_int4,
                task_types=task_types,
                license=data.get('license', 'Various'),
                access_type="free",
                deployment_options={"local": True, "cloud": False, "edge": parameters < 5_000_000_000},
                description=data.get('description', f"Ollama model: {name}"),
                download_url=f"https://ollama.ai/library/{model_id}",
                documentation_url=f"https://ollama.ai/library/{model_id}"
            )

        except Exception as e:
            print(f"Error processing Ollama model {model_id}: {e}")
            return None

    def _extract_parameters(self, data: Dict, model_id: str) -> Optional[int]:
        """Extract parameter count from model data or estimate from name."""
        # Try to get from model info
        if 'parameters' in data:
            return int(data['parameters'])

        # Estimate from model name
        name_lower = model_id.lower()

        # Size indicators in model names
        if any(x in name_lower for x in ['2b', '2.7b']):
            return 2_700_000_000
        elif any(x in name_lower for x in ['3b']):
            return 3_000_000_000
        elif any(x in name_lower for x in ['7b']):
            return 7_000_000_000
        elif any(x in name_lower for x in ['13b']):
            return 13_000_000_000
        elif any(x in name_lower for x in ['30b', '34b']):
            return 34_000_000_000
        elif any(x in name_lower for x in ['70b']):
            return 70_000_000_000
        elif 'mixtral' in name_lower:
            return 46_700_000_000  # 8x7B MoE
        else:
            # Default estimate for unknown models
            return 7_000_000_000

    def _determine_task_types(self, model_id: str, data: Dict) -> List[TaskType]:
        """Determine task types based on model name and metadata."""
        task_types = []
        name_lower = model_id.lower()

        # Code models
        if any(x in name_lower for x in ['code', 'codellama']):
            task_types.extend([TaskType.CODE_GENERATION, TaskType.TEXT_GENERATION])

        # Chat/conversational models
        if any(x in name_lower for x in ['chat', 'vicuna', 'neural-chat', 'hermes', 'zephyr']):
            task_types.extend([TaskType.CONVERSATIONAL, TaskType.TEXT_GENERATION])

        # Instruction models
        if any(x in name_lower for x in ['instruct', 'orca', 'starling']):
            task_types.extend([TaskType.TEXT_GENERATION, TaskType.CONVERSATIONAL])

        # Default to text generation if no specific type identified
        if not task_types:
            task_types.append(TaskType.TEXT_GENERATION)

        return list(set(task_types))  # Remove duplicates

    def _calculate_memory_requirements(self, parameters: Optional[int]) -> Tuple[Optional[float], Optional[float], Optional[float]]:
        """Calculate memory requirements for different precisions."""
        if not parameters:
            return None, None, None

        # Memory calculation (GB) - Ollama models are typically well-optimized
        # FP16: 2 bytes per parameter + 10% overhead (Ollama is efficient)
        # INT8: 1 byte per parameter + 10% overhead
        # INT4: 0.5 bytes per parameter + 10% overhead

        fp16_gb = (parameters * 2 * 1.1) / (1024**3)
        int8_gb = (parameters * 1 * 1.1) / (1024**3)
        int4_gb = (parameters * 0.5 * 1.1) / (1024**3)

        return round(fp16_gb, 2), round(int8_gb, 2), round(int4_gb, 2)

    def get_recommended_models_for_hardware(self, max_memory_gb: float) -> List[ModelInfo]:
        """Get models that fit within specified memory constraints."""
        all_models = self.fetch_available_models()
        recommended = []

        for model in all_models:
            # Check if model fits in memory (using INT4 as most efficient)
            if model.memory_gb_int4 and model.memory_gb_int4 <= max_memory_gb:
                recommended.append(model)

        # Sort by parameter count (larger models first among those that fit)
        recommended.sort(key=lambda x: x.parameters or 0, reverse=True)
        return recommended

    def get_models_by_category(self, category: str) -> List[ModelInfo]:
        """Get models filtered by category/use case."""
        all_models = self.fetch_available_models()

        category_filters = {
            'code': lambda m: any(task_type == TaskType.CODE_GENERATION for task_type in m.task_types),
            'chat': lambda m: any(task_type == TaskType.CONVERSATIONAL for task_type in m.task_types),
            'small': lambda m: m.parameters and m.parameters < 5_000_000_000,
            'medium': lambda m: m.parameters and 5_000_000_000 <= m.parameters < 15_000_000_000,
            'large': lambda m: m.parameters and m.parameters >= 15_000_000_000,
            'edge': lambda m: m.deployment_options.get('edge', False)
        }

        filter_func = category_filters.get(category.lower())
        if not filter_func:
            return all_models

        return [model for model in all_models if filter_func(model)]


def main():
    """Test Ollama integration."""
    print("🦙 Testing Ollama Integration")
    print("=" * 40)

    ollama = OllamaIntegration()

    # Fetch all available models
    print("Fetching available models...")
    models = ollama.fetch_available_models(limit=10)

    print(f"Found {len(models)} models:")
    for model in models[:5]:
        params = f"{model.parameters:,}" if model.parameters else "Unknown"
        memory = f"{model.memory_gb_int4}GB INT4" if model.memory_gb_int4 else "Unknown"
        tasks = ", ".join(task.value for task in model.task_types[:2])
        print(f"  • {model.name} ({params} params, {memory}, {tasks})")

    # Test hardware recommendations
    print(f"\nModels for 8GB memory constraint:")
    hardware_models = ollama.get_recommended_models_for_hardware(8.0)
    for model in hardware_models[:3]:
        print(f"  • {model.name} ({model.memory_gb_int4}GB INT4)")

    # Test category filtering
    print(f"\nCode generation models:")
    code_models = ollama.get_models_by_category('code')
    for model in code_models[:3]:
        print(f"  • {model.name}")

    print(f"\nSmall models (< 5B params):")
    small_models = ollama.get_models_by_category('small')
    for model in small_models[:3]:
        params = f"{model.parameters:,}" if model.parameters else "Unknown"
        print(f"  • {model.name} ({params} params)")

    print("\n✅ Ollama integration test complete!")


if __name__ == "__main__":
    main()