"""
Meta/LLaMA API Integration

Fetches model information from Meta's LLaMA family and other Meta AI models
through public APIs and model registries.
"""

import requests
from typing import List, Dict, Optional
from model_database_standalone import ModelInfo, ModelSource, TaskType


class MetaIntegration:
    """Integration with Meta AI for LLaMA and other Meta models."""

    def __init__(self):
        self.api_base = "https://ai.meta.com/api"
        self.huggingface_base = "https://huggingface.co/api"

    def fetch_available_models(self, limit: int = 50) -> List[ModelInfo]:
        """Fetch available models from Meta AI."""
        print(f"🔍 Fetching Meta AI models...")

        models = []

        # Meta's current model lineup
        meta_models = {
            # LLaMA 2 family
            "llama-2-7b": {
                "name": "LLaMA 2 7B",
                "parameters": 7_000_000_000,
                "context_length": 4096,
                "task_types": [TaskType.TEXT_GENERATION, TaskType.CONVERSATIONAL],
                "description": "Meta's foundation model for general text tasks",
                "license": "Custom Commercial (LLaMA 2)",
                "memory_gb_fp16": 14.0,
                "memory_gb_int8": 7.0,
                "memory_gb_int4": 3.5,
            },
            "llama-2-7b-chat": {
                "name": "LLaMA 2 7B Chat",
                "parameters": 7_000_000_000,
                "context_length": 4096,
                "task_types": [TaskType.CONVERSATIONAL, TaskType.TEXT_GENERATION],
                "description": "Fine-tuned LLaMA 2 for dialogue use cases",
                "license": "Custom Commercial (LLaMA 2)",
                "memory_gb_fp16": 14.0,
                "memory_gb_int8": 7.0,
                "memory_gb_int4": 3.5,
            },
            "llama-2-13b": {
                "name": "LLaMA 2 13B",
                "parameters": 13_000_000_000,
                "context_length": 4096,
                "task_types": [TaskType.TEXT_GENERATION, TaskType.CONVERSATIONAL],
                "description": "Larger LLaMA 2 model with improved capabilities",
                "license": "Custom Commercial (LLaMA 2)",
                "memory_gb_fp16": 26.0,
                "memory_gb_int8": 13.0,
                "memory_gb_int4": 6.5,
            },
            "llama-2-13b-chat": {
                "name": "LLaMA 2 13B Chat",
                "parameters": 13_000_000_000,
                "context_length": 4096,
                "task_types": [TaskType.CONVERSATIONAL, TaskType.TEXT_GENERATION],
                "description": "Chat-optimized LLaMA 2 13B model",
                "license": "Custom Commercial (LLaMA 2)",
                "memory_gb_fp16": 26.0,
                "memory_gb_int8": 13.0,
                "memory_gb_int4": 6.5,
            },
            "llama-2-70b": {
                "name": "LLaMA 2 70B",
                "parameters": 70_000_000_000,
                "context_length": 4096,
                "task_types": [TaskType.TEXT_GENERATION, TaskType.CONVERSATIONAL, TaskType.CODE_GENERATION],
                "description": "Largest LLaMA 2 model with state-of-the-art performance",
                "license": "Custom Commercial (LLaMA 2)",
                "memory_gb_fp16": 140.0,
                "memory_gb_int8": 70.0,
                "memory_gb_int4": 35.0,
            },
            "llama-2-70b-chat": {
                "name": "LLaMA 2 70B Chat",
                "parameters": 70_000_000_000,
                "context_length": 4096,
                "task_types": [TaskType.CONVERSATIONAL, TaskType.TEXT_GENERATION, TaskType.CODE_GENERATION],
                "description": "Chat-optimized LLaMA 2 70B model",
                "license": "Custom Commercial (LLaMA 2)",
                "memory_gb_fp16": 140.0,
                "memory_gb_int8": 70.0,
                "memory_gb_int4": 35.0,
            },

            # Code Llama family
            "code-llama-7b": {
                "name": "Code Llama 7B",
                "parameters": 7_000_000_000,
                "context_length": 16384,
                "task_types": [TaskType.CODE_GENERATION, TaskType.TEXT_GENERATION],
                "description": "Code-specialized LLaMA model for programming tasks",
                "license": "Custom Commercial (LLaMA 2)",
                "memory_gb_fp16": 14.0,
                "memory_gb_int8": 7.0,
                "memory_gb_int4": 3.5,
            },
            "code-llama-7b-instruct": {
                "name": "Code Llama 7B Instruct",
                "parameters": 7_000_000_000,
                "context_length": 16384,
                "task_types": [TaskType.CODE_GENERATION, TaskType.TEXT_GENERATION],
                "description": "Instruction-tuned Code Llama for code assistance",
                "license": "Custom Commercial (LLaMA 2)",
                "memory_gb_fp16": 14.0,
                "memory_gb_int8": 7.0,
                "memory_gb_int4": 3.5,
            },
            "code-llama-13b": {
                "name": "Code Llama 13B",
                "parameters": 13_000_000_000,
                "context_length": 16384,
                "task_types": [TaskType.CODE_GENERATION, TaskType.TEXT_GENERATION],
                "description": "Larger Code Llama for complex programming tasks",
                "license": "Custom Commercial (LLaMA 2)",
                "memory_gb_fp16": 26.0,
                "memory_gb_int8": 13.0,
                "memory_gb_int4": 6.5,
            },
            "code-llama-13b-instruct": {
                "name": "Code Llama 13B Instruct",
                "parameters": 13_000_000_000,
                "context_length": 16384,
                "task_types": [TaskType.CODE_GENERATION, TaskType.TEXT_GENERATION],
                "description": "Instruction-tuned Code Llama 13B model",
                "license": "Custom Commercial (LLaMA 2)",
                "memory_gb_fp16": 26.0,
                "memory_gb_int8": 13.0,
                "memory_gb_int4": 6.5,
            },
            "code-llama-34b": {
                "name": "Code Llama 34B",
                "parameters": 34_000_000_000,
                "context_length": 16384,
                "task_types": [TaskType.CODE_GENERATION, TaskType.TEXT_GENERATION],
                "description": "Largest Code Llama for professional development",
                "license": "Custom Commercial (LLaMA 2)",
                "memory_gb_fp16": 68.0,
                "memory_gb_int8": 34.0,
                "memory_gb_int4": 17.0,
            },
            "code-llama-34b-instruct": {
                "name": "Code Llama 34B Instruct",
                "parameters": 34_000_000_000,
                "context_length": 16384,
                "task_types": [TaskType.CODE_GENERATION, TaskType.TEXT_GENERATION],
                "description": "Instruction-tuned Code Llama 34B model",
                "license": "Custom Commercial (LLaMA 2)",
                "memory_gb_fp16": 68.0,
                "memory_gb_int8": 34.0,
                "memory_gb_int4": 17.0,
            },

            # Purple Llama (Safety models)
            "purple-llama-cybersecurity": {
                "name": "Purple Llama CyberSecurity",
                "parameters": 7_000_000_000,
                "context_length": 4096,
                "task_types": [TaskType.TEXT_CLASSIFICATION, TaskType.TEXT_GENERATION],
                "description": "Cybersecurity evaluation model for responsible AI",
                "license": "Custom Commercial (LLaMA 2)",
                "memory_gb_fp16": 14.0,
                "memory_gb_int8": 7.0,
                "memory_gb_int4": 3.5,
            },

            # SeamlessM4T (Multimodal)
            "seamless-m4t-large": {
                "name": "SeamlessM4T Large",
                "parameters": 2_300_000_000,
                "context_length": 1024,
                "task_types": [TaskType.TRANSLATION, TaskType.SPEECH_TO_TEXT, TaskType.TEXT_TO_SPEECH],
                "description": "Multimodal machine translation and speech model",
                "license": "CC BY-NC 4.0",
                "memory_gb_fp16": 4.6,
                "memory_gb_int8": 2.3,
                "memory_gb_int4": 1.15,
            },

            # AudioCraft models
            "musicgen-small": {
                "name": "MusicGen Small",
                "parameters": 300_000_000,
                "context_length": 512,
                "task_types": [TaskType.TEXT_TO_SPEECH],
                "description": "Text-to-music generation model",
                "license": "CC BY-NC 4.0",
                "memory_gb_fp16": 0.6,
                "memory_gb_int8": 0.3,
                "memory_gb_int4": 0.15,
            },
            "musicgen-medium": {
                "name": "MusicGen Medium",
                "parameters": 1_500_000_000,
                "context_length": 512,
                "task_types": [TaskType.TEXT_TO_SPEECH],
                "description": "Medium-sized text-to-music generation model",
                "license": "CC BY-NC 4.0",
                "memory_gb_fp16": 3.0,
                "memory_gb_int8": 1.5,
                "memory_gb_int4": 0.75,
            },
            "musicgen-large": {
                "name": "MusicGen Large",
                "parameters": 3_300_000_000,
                "context_length": 512,
                "task_types": [TaskType.TEXT_TO_SPEECH],
                "description": "Large text-to-music generation model",
                "license": "CC BY-NC 4.0",
                "memory_gb_fp16": 6.6,
                "memory_gb_int8": 3.3,
                "memory_gb_int4": 1.65,
            },

            # ImageBind
            "imagebind": {
                "name": "ImageBind",
                "parameters": 600_000_000,
                "context_length": None,
                "task_types": [TaskType.IMAGE_CLASSIFICATION, TaskType.EMBEDDING],
                "description": "Multimodal embedding model binding multiple modalities",
                "license": "CC BY-NC 4.0",
                "memory_gb_fp16": 1.2,
                "memory_gb_int8": 0.6,
                "memory_gb_int4": 0.3,
            },
        }

        for model_id, model_data in meta_models.items():
            try:
                model_info = ModelInfo(
                    id=f"meta-{model_id}",
                    name=model_data["name"],
                    source=ModelSource.META,
                    model_id=model_id,
                    parameters=model_data.get("parameters"),
                    task_types=model_data["task_types"],
                    license=model_data["license"],
                    access_type="free",
                    deployment_options={
                        "local": True,
                        "cloud": True,
                        "edge": model_data.get("parameters", 0) < 5_000_000_000
                    },
                    description=model_data["description"],
                    download_url=f"https://ai.meta.com/llama/",
                    context_length=model_data.get("context_length"),
                    metadata={
                        "memory_gb_fp16": model_data.get("memory_gb_fp16"),
                        "memory_gb_int8": model_data.get("memory_gb_int8"),
                        "memory_gb_int4": model_data.get("memory_gb_int4"),
                        "model_family": self._get_model_family(model_id),
                        "specialized": "code" in model_id or "music" in model_id or "cyber" in model_id,
                        "huggingface_id": f"meta-llama/{model_id.replace('-', '_')}" if "llama" in model_id else None
                    }
                )
                models.append(model_info)

            except Exception as e:
                print(f"  ❌ Error processing Meta model {model_id}: {e}")

        print(f"✅ Found {len(models)} Meta AI models")
        return models[:limit]

    def _get_model_family(self, model_id: str) -> str:
        """Determine the model family based on model ID."""
        if "llama-2" in model_id:
            return "llama-2"
        elif "code-llama" in model_id:
            return "code-llama"
        elif "purple-llama" in model_id:
            return "purple-llama"
        elif "seamless" in model_id:
            return "seamless-m4t"
        elif "musicgen" in model_id:
            return "audiocraft"
        elif "imagebind" in model_id:
            return "imagebind"
        else:
            return "other"

    def get_model_capabilities(self, model_id: str) -> Optional[Dict]:
        """Get capabilities for a specific Meta model."""
        capabilities = {
            "llama-2-70b": {
                "reasoning": "Expert",
                "coding": "Advanced",
                "mathematics": "Advanced",
                "creative_writing": "Expert",
                "multilingual": "Good",
                "safety": "High"
            },
            "llama-2-13b": {
                "reasoning": "Advanced",
                "coding": "Good",
                "mathematics": "Good",
                "creative_writing": "Advanced",
                "multilingual": "Good",
                "safety": "High"
            },
            "llama-2-7b": {
                "reasoning": "Good",
                "coding": "Good",
                "mathematics": "Good",
                "creative_writing": "Good",
                "multilingual": "Fair",
                "safety": "High"
            },
            "code-llama-34b": {
                "reasoning": "Advanced",
                "coding": "Expert",
                "mathematics": "Advanced",
                "languages": "Python, JavaScript, C++, Java, Go, Rust, etc.",
                "context_length": "16K tokens"
            },
            "code-llama-13b": {
                "reasoning": "Good",
                "coding": "Advanced",
                "mathematics": "Good",
                "languages": "Python, JavaScript, C++, Java, Go, etc.",
                "context_length": "16K tokens"
            },
            "code-llama-7b": {
                "reasoning": "Good",
                "coding": "Advanced",
                "mathematics": "Fair",
                "languages": "Python, JavaScript, C++, Java, etc.",
                "context_length": "16K tokens"
            }
        }

        return capabilities.get(model_id.replace("meta-", ""))

    def fetch_huggingface_variants(self, limit: int = 20) -> List[ModelInfo]:
        """Fetch Meta model variants from HuggingFace."""
        models = []

        # Meta models available on HuggingFace
        hf_models = [
            "meta-llama/Llama-2-7b-hf",
            "meta-llama/Llama-2-7b-chat-hf",
            "meta-llama/Llama-2-13b-hf",
            "meta-llama/Llama-2-13b-chat-hf",
            "meta-llama/Llama-2-70b-hf",
            "meta-llama/Llama-2-70b-chat-hf",
            "meta-llama/CodeLlama-7b-hf",
            "meta-llama/CodeLlama-7b-Instruct-hf",
            "meta-llama/CodeLlama-13b-hf",
            "meta-llama/CodeLlama-13b-Instruct-hf",
            "meta-llama/CodeLlama-34b-hf",
            "meta-llama/CodeLlama-34b-Instruct-hf"
        ]

        for hf_id in hf_models[:limit]:
            try:
                # Try to get model info from HuggingFace API
                response = requests.get(
                    f"https://huggingface.co/api/models/{hf_id}",
                    timeout=5
                )

                if response.status_code == 200:
                    hf_data = response.json()
                    model_info = self._process_hf_model(hf_id, hf_data)
                    if model_info:
                        models.append(model_info)

            except Exception as e:
                print(f"  Error fetching HF model {hf_id}: {e}")

        return models

    def _process_hf_model(self, hf_id: str, hf_data: Dict) -> Optional[ModelInfo]:
        """Process HuggingFace model data into ModelInfo."""
        try:
            model_name = hf_data.get('modelId', hf_id).split('/')[-1]

            # Extract parameters from model card or estimate
            parameters = self._estimate_parameters_from_name(model_name)

            # Determine task types
            task_types = []
            if 'code' in model_name.lower():
                task_types = [TaskType.CODE_GENERATION, TaskType.TEXT_GENERATION]
            elif 'chat' in model_name.lower():
                task_types = [TaskType.CONVERSATIONAL, TaskType.TEXT_GENERATION]
            else:
                task_types = [TaskType.TEXT_GENERATION]

            return ModelInfo(
                id=f"meta-hf-{model_name.lower().replace('-', '_')}",
                name=f"Meta {model_name}",
                source=ModelSource.META,
                model_id=hf_id,
                parameters=parameters,
                task_types=task_types,
                license="Custom Commercial (LLaMA 2)",
                access_type="free",
                deployment_options={"local": True, "cloud": True, "edge": False},
                description=f"Meta's {model_name} available via HuggingFace",
                download_url=f"https://huggingface.co/{hf_id}",
                metadata={
                    "huggingface_id": hf_id,
                    "downloads": hf_data.get('downloads', 0),
                    "likes": hf_data.get('likes', 0)
                }
            )

        except Exception as e:
            print(f"Error processing HF model {hf_id}: {e}")
            return None

    def _estimate_parameters_from_name(self, name: str) -> Optional[int]:
        """Estimate parameter count from model name."""
        name_lower = name.lower()

        if '7b' in name_lower:
            return 7_000_000_000
        elif '13b' in name_lower:
            return 13_000_000_000
        elif '34b' in name_lower:
            return 34_000_000_000
        elif '70b' in name_lower:
            return 70_000_000_000
        else:
            return None


def main():
    """Test Meta integration."""
    print("🦙 Testing Meta AI Integration")
    print("=" * 40)

    meta = MetaIntegration()

    # Fetch Meta models
    print("Fetching Meta AI models...")
    models = meta.fetch_available_models(limit=15)

    print(f"Found {len(models)} models:")
    for model in models:
        params = f"{model.parameters:,}" if model.parameters else "Unknown"
        tasks = ", ".join(task.value for task in model.task_types[:2])
        print(f"  • {model.name} ({params} params, {tasks})")

    # Test capabilities
    print(f"\nLLaMA 2 70B capabilities:")
    caps = meta.get_model_capabilities("llama-2-70b")
    if caps:
        for key, value in caps.items():
            print(f"  {key}: {value}")

    # Test HuggingFace variants
    print(f"\nFetching HuggingFace variants...")
    hf_models = meta.fetch_huggingface_variants(limit=5)
    print(f"Found {len(hf_models)} HF variants:")
    for model in hf_models:
        print(f"  • {model.name}")

    print("\n✅ Meta integration test complete!")


if __name__ == "__main__":
    main()