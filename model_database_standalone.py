"""
Standalone Model Database (No Supabase Required)

This is a simplified version of the model database that works without Supabase
for testing and development purposes.
"""

import json
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from enum import Enum


class ModelSource(Enum):
    """Supported model sources."""
    HUGGINGFACE = "huggingface"
    OLLAMA = "ollama"
    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    GOOGLE = "google"
    META = "meta"
    STABILITY = "stability"


class TaskType(Enum):
    """AI task types."""
    TEXT_CLASSIFICATION = "text-classification"
    TEXT_GENERATION = "text-generation"
    CONVERSATIONAL = "conversational"
    TRANSLATION = "translation"
    SUMMARIZATION = "summarization"
    QUESTION_ANSWERING = "question-answering"
    CODE_GENERATION = "code-generation"
    IMAGE_GENERATION = "image-generation"
    IMAGE_CLASSIFICATION = "image-classification"
    SPEECH_TO_TEXT = "speech-to-text"
    TEXT_TO_SPEECH = "text-to-speech"
    TEXT_TO_IMAGE = "text-to-image"
    AUDIO_TRANSCRIPTION = "audio-transcription"
    EMBEDDING = "embedding"


@dataclass
class ModelInfo:
    """Standardized model information."""
    id: str
    name: str
    source: ModelSource
    model_id: str  # Source-specific ID
    parameters: Optional[int] = None
    memory_gb_fp16: Optional[float] = None
    memory_gb_int8: Optional[float] = None
    memory_gb_int4: Optional[float] = None
    task_types: List[TaskType] = None
    license: Optional[str] = None
    access_type: str = "free"  # free, api, commercial
    deployment_options: Dict = None
    description: Optional[str] = None
    download_url: Optional[str] = None
    documentation_url: Optional[str] = None
    context_length: Optional[int] = None
    metadata: Optional[Dict] = None

    def __post_init__(self):
        if self.task_types is None:
            self.task_types = []
        if self.deployment_options is None:
            self.deployment_options = {"local": True, "cloud": False, "edge": False}
        if self.metadata is None:
            self.metadata = {}


class StandaloneModelDatabase:
    """Standalone model database without external dependencies."""

    def __init__(self):
        self.local_cache = {}
        self._load_static_models()

    def _load_static_models(self):
        """Load static model definitions."""
        self._load_openai_models()
        self._load_anthropic_models()
        self._load_google_models()
        self._load_meta_models()
        self._load_ollama_models()

    def _load_openai_models(self):
        """Load OpenAI model definitions."""
        models = [
            ModelInfo(
                id="openai-gpt-4",
                name="GPT-4",
                source=ModelSource.OPENAI,
                model_id="gpt-4",
                parameters=1_760_000_000_000,
                task_types=[TaskType.TEXT_GENERATION, TaskType.CONVERSATIONAL, TaskType.CODE_GENERATION],
                license="Commercial",
                access_type="api",
                deployment_options={"local": False, "cloud": True, "edge": False},
                description="Most capable GPT-4 model with broad general knowledge"
            ),
            ModelInfo(
                id="openai-gpt-3.5-turbo",
                name="GPT-3.5 Turbo",
                source=ModelSource.OPENAI,
                model_id="gpt-3.5-turbo",
                parameters=175_000_000_000,
                task_types=[TaskType.TEXT_GENERATION, TaskType.CONVERSATIONAL],
                license="Commercial",
                access_type="api",
                deployment_options={"local": False, "cloud": True, "edge": False},
                description="Fast, efficient model for most tasks"
            )
        ]
        for model in models:
            self.local_cache[model.id] = model

    def _load_anthropic_models(self):
        """Load Anthropic model definitions."""
        models = [
            ModelInfo(
                id="anthropic-claude-3-sonnet",
                name="Claude 3 Sonnet",
                source=ModelSource.ANTHROPIC,
                model_id="claude-3-sonnet-20240229",
                task_types=[TaskType.TEXT_GENERATION, TaskType.CONVERSATIONAL, TaskType.CODE_GENERATION],
                license="Commercial",
                access_type="api",
                deployment_options={"local": False, "cloud": True, "edge": False},
                description="Balanced model for a wide range of tasks"
            )
        ]
        for model in models:
            self.local_cache[model.id] = model

    def _load_google_models(self):
        """Load Google model definitions."""
        models = [
            ModelInfo(
                id="google-gemini-pro",
                name="Gemini Pro",
                source=ModelSource.GOOGLE,
                model_id="gemini-pro",
                task_types=[TaskType.TEXT_GENERATION, TaskType.CONVERSATIONAL, TaskType.CODE_GENERATION],
                license="Commercial",
                access_type="api",
                deployment_options={"local": False, "cloud": True, "edge": False},
                description="Google's most capable model"
            )
        ]
        for model in models:
            self.local_cache[model.id] = model

    def _load_meta_models(self):
        """Load Meta model definitions."""
        models = [
            ModelInfo(
                id="meta-llama-2-7b",
                name="LLaMA 2 7B",
                source=ModelSource.META,
                model_id="llama-2-7b",
                parameters=7_000_000_000,
                memory_gb_fp16=14.0,
                memory_gb_int8=7.0,
                memory_gb_int4=3.5,
                task_types=[TaskType.TEXT_GENERATION, TaskType.CONVERSATIONAL],
                license="Custom Commercial",
                access_type="free",
                deployment_options={"local": True, "cloud": True, "edge": False},
                description="Meta's 7B parameter language model"
            ),
            ModelInfo(
                id="meta-llama-2-13b",
                name="LLaMA 2 13B",
                source=ModelSource.META,
                model_id="llama-2-13b",
                parameters=13_000_000_000,
                memory_gb_fp16=26.0,
                memory_gb_int8=13.0,
                memory_gb_int4=6.5,
                task_types=[TaskType.TEXT_GENERATION, TaskType.CONVERSATIONAL],
                license="Custom Commercial",
                access_type="free",
                deployment_options={"local": True, "cloud": True, "edge": False},
                description="Meta's 13B parameter language model"
            )
        ]
        for model in models:
            self.local_cache[model.id] = model

    def _load_ollama_models(self):
        """Load popular Ollama models."""
        models_data = {
            "llama2": {
                "name": "LLaMA 2 7B",
                "parameters": 7_000_000_000,
                "memory_gb_fp16": 8.0,
                "memory_gb_int8": 4.0,
                "memory_gb_int4": 2.0,
                "task_types": [TaskType.TEXT_GENERATION, TaskType.CONVERSATIONAL],
                "description": "Meta's LLaMA 2 optimized for local deployment"
            },
            "mistral": {
                "name": "Mistral 7B",
                "parameters": 7_000_000_000,
                "memory_gb_fp16": 8.0,
                "memory_gb_int8": 4.0,
                "memory_gb_int4": 2.0,
                "task_types": [TaskType.TEXT_GENERATION, TaskType.CONVERSATIONAL],
                "description": "Mistral AI's efficient 7B model"
            },
            "codellama": {
                "name": "Code Llama 7B",
                "parameters": 7_000_000_000,
                "memory_gb_fp16": 8.0,
                "memory_gb_int8": 4.0,
                "memory_gb_int4": 2.0,
                "task_types": [TaskType.CODE_GENERATION, TaskType.TEXT_GENERATION],
                "description": "Code-specialized LLaMA model"
            },
            "phi": {
                "name": "Phi 2B",
                "parameters": 2_700_000_000,
                "memory_gb_fp16": 3.0,
                "memory_gb_int8": 1.5,
                "memory_gb_int4": 0.75,
                "task_types": [TaskType.TEXT_GENERATION, TaskType.CODE_GENERATION],
                "description": "Microsoft's efficient small language model"
            },
            "gemma:2b": {
                "name": "Gemma 2B",
                "parameters": 2_000_000_000,
                "memory_gb_fp16": 2.5,
                "memory_gb_int8": 1.25,
                "memory_gb_int4": 0.625,
                "task_types": [TaskType.TEXT_GENERATION, TaskType.CONVERSATIONAL],
                "description": "Google's lightweight Gemma model"
            }
        }

        for model_id, data in models_data.items():
            model = ModelInfo(
                id=f"ollama-{model_id.replace(':', '-')}",
                name=data["name"],
                source=ModelSource.OLLAMA,
                model_id=model_id,
                parameters=data["parameters"],
                memory_gb_fp16=data["memory_gb_fp16"],
                memory_gb_int8=data["memory_gb_int8"],
                memory_gb_int4=data["memory_gb_int4"],
                task_types=data["task_types"],
                license="Various",
                access_type="free",
                deployment_options={"local": True, "cloud": False, "edge": True},
                description=data["description"],
                download_url=f"https://ollama.ai/library/{model_id}",
                documentation_url=f"https://ollama.ai/library/{model_id}"
            )
            self.local_cache[model.id] = model

    def search_models(self,
                     min_params: Optional[int] = None,
                     max_params: Optional[int] = None,
                     task_types: Optional[List[TaskType]] = None,
                     sources: Optional[List[ModelSource]] = None,
                     access_type: Optional[str] = None,
                     local_deployment: Optional[bool] = None) -> List[ModelInfo]:
        """Search for models based on criteria."""
        results = []

        for model in self.local_cache.values():
            # Filter by parameters
            if min_params and model.parameters and model.parameters < min_params:
                continue
            if max_params and model.parameters and model.parameters > max_params:
                continue

            # Filter by task types
            if task_types and not any(task in model.task_types for task in task_types):
                continue

            # Filter by sources
            if sources and model.source not in sources:
                continue

            # Filter by access type
            if access_type and model.access_type != access_type:
                continue

            # Filter by local deployment
            if local_deployment is not None and model.deployment_options.get("local") != local_deployment:
                continue

            results.append(model)

        # Sort by parameters (ascending)
        results.sort(key=lambda x: x.parameters or 0)
        return results

    def get_models_for_score_range(self, min_score: float, max_score: float) -> List[ModelInfo]:
        """Get models appropriate for a score range."""
        # Map score ranges to parameter ranges
        score_to_params = {
            (0, 15): (10_000_000, 50_000_000),
            (15, 25): (50_000_000, 200_000_000),
            (25, 35): (200_000_000, 500_000_000),
            (35, 45): (500_000_000, 1_500_000_000),
            (45, 55): (1_500_000_000, 3_000_000_000),
            (55, 65): (3_000_000_000, 7_000_000_000),
            (65, 75): (7_000_000_000, 13_000_000_000),
            (75, 85): (13_000_000_000, 30_000_000_000),
            (85, 95): (30_000_000_000, 70_000_000_000),
            (95, 100): (70_000_000_000, None)
        }

        # Find appropriate parameter range
        min_params, max_params = None, None
        for (score_min, score_max), (param_min, param_max) in score_to_params.items():
            if score_min <= min_score < score_max:
                min_params, max_params = param_min, param_max
                break

        if min_params is None:
            if min_score >= 95:
                min_params = 70_000_000_000
                max_params = None
            else:
                min_params = 10_000_000
                max_params = 50_000_000

        return self.search_models(min_params=min_params, max_params=max_params)


def main():
    """Test the standalone database."""
    print("🗄️  Testing Standalone Model Database")
    print("=" * 40)

    db = StandaloneModelDatabase()
    print(f"\n📊 Loaded {len(db.local_cache)} models")

    # Test searches
    small_models = db.search_models(max_params=5_000_000_000)
    print(f"Small models: {len(small_models)}")

    conv_models = db.search_models(task_types=[TaskType.CONVERSATIONAL])
    print(f"Conversational models: {len(conv_models)}")

    local_models = db.search_models(local_deployment=True)
    print(f"Locally deployable: {len(local_models)}")

    # Show some examples
    print("\nExample models:")
    for model in list(db.local_cache.values())[:5]:
        params = f"{model.parameters:,}" if model.parameters else "Unknown"
        print(f"  {model.name} ({model.source.value}): {params} params")

    print("\n✅ Standalone database test complete!")


if __name__ == "__main__":
    main()