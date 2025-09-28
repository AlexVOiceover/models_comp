"""
Enhanced Model Calculator - Standalone Version

This version works without external dependencies like Supabase or HuggingFace Hub.
It provides real model recommendations using a curated local database.
"""

from typing import Dict, List, Tuple
from dataclasses import dataclass
from enum import Enum

from model_calculator import ModelCalculator
from model_database_standalone import StandaloneModelDatabase, ModelInfo, TaskType, ModelSource
from dimensions import get_recommendation_for_score


class CompatibilityLevel(Enum):
    """Model compatibility levels."""
    EXCELLENT = "excellent"
    GOOD = "good"
    ADEQUATE = "adequate"
    POOR = "poor"


@dataclass
class ModelRecommendation:
    """A model recommendation with compatibility analysis."""
    model: ModelInfo
    compatibility_score: float  # 0.0 to 1.0
    compatibility_level: CompatibilityLevel
    reasoning: List[str]
    warnings: List[str]
    deployment_instructions: str
    estimated_performance: str

    def __lt__(self, other):
        return self.compatibility_score < other.compatibility_score


class StandaloneModelMatcher:
    """Simplified model matcher for standalone operation."""

    def __init__(self):
        self.model_db = StandaloneModelDatabase()

    def calculate_compatibility(self, model: ModelInfo, dimension_scores: Dict[str, int],
                              final_score: float) -> Tuple[float, List[str], List[str]]:
        """Calculate model compatibility."""
        reasoning = []
        warnings = []
        compatibility_factors = []

        # Factor 1: Parameter count match (40% weight)
        param_score = self._score_parameter_match(model, final_score)
        compatibility_factors.append(param_score * 0.4)

        if param_score > 0.8:
            reasoning.append(f"Excellent parameter count match ({model.parameters:,} params)")
        elif param_score > 0.6:
            reasoning.append(f"Good parameter count for your needs")
        else:
            warnings.append(f"Parameter count may not be optimal")

        # Factor 2: Task compatibility (25% weight)
        task_score = self._score_task_compatibility(model, dimension_scores)
        compatibility_factors.append(task_score * 0.25)

        if task_score > 0.8:
            reasoning.append("Excellent task type match")
        elif task_score > 0.6:
            reasoning.append("Good task compatibility")
        else:
            warnings.append("Model may not be optimized for your task")

        # Factor 3: Deployment compatibility (20% weight)
        deployment_score = self._score_deployment_match(model, dimension_scores)
        compatibility_factors.append(deployment_score * 0.2)

        if deployment_score > 0.8:
            reasoning.append("Perfect deployment match")
        elif deployment_score > 0.6:
            reasoning.append("Compatible with your deployment needs")
        else:
            warnings.append("May not be suitable for your deployment")

        # Factor 4: Memory efficiency (15% weight)
        memory_score = self._score_memory_efficiency(model, dimension_scores)
        compatibility_factors.append(memory_score * 0.15)

        if memory_score > 0.8:
            reasoning.append("Excellent memory efficiency")
        elif memory_score > 0.6:
            reasoning.append("Good memory requirements")
        else:
            warnings.append("High memory requirements")

        total_score = sum(compatibility_factors)
        return total_score, reasoning, warnings

    def _score_parameter_match(self, model: ModelInfo, final_score: float) -> float:
        """Score parameter count match."""
        if not model.parameters:
            return 0.5

        # Score ranges to parameter ranges
        ranges = {
            (0, 25): (0, 500_000_000),
            (25, 45): (500_000_000, 3_000_000_000),
            (45, 65): (3_000_000_000, 13_000_000_000),
            (65, 85): (13_000_000_000, 70_000_000_000),
            (85, 100): (70_000_000_000, float('inf'))
        }

        for (score_min, score_max), (param_min, param_max) in ranges.items():
            if score_min <= final_score < score_max:
                if param_min <= model.parameters <= param_max:
                    return 1.0
                elif model.parameters < param_min:
                    return max(0.1, model.parameters / param_min * 0.7)
                else:
                    return max(0.1, param_max / model.parameters * 0.6)

        return 0.5

    def _score_task_compatibility(self, model: ModelInfo, dimension_scores: Dict[str, int]) -> float:
        """Score task compatibility."""
        task_domain = dimension_scores.get('task_domain', 5)

        if task_domain <= 4:
            preferred = [TaskType.TEXT_CLASSIFICATION, TaskType.QUESTION_ANSWERING]
        elif task_domain <= 6:
            preferred = [TaskType.TEXT_GENERATION, TaskType.TRANSLATION]
        else:
            preferred = [TaskType.TEXT_GENERATION, TaskType.CONVERSATIONAL, TaskType.CODE_GENERATION]

        overlap = len(set(model.task_types).intersection(set(preferred)))
        if overlap > 0:
            return min(1.0, overlap / len(preferred) + 0.3)

        if TaskType.TEXT_GENERATION in model.task_types:
            return 0.6

        return 0.3

    def _score_deployment_match(self, model: ModelInfo, dimension_scores: Dict[str, int]) -> float:
        """Score deployment compatibility."""
        deployment_score = dimension_scores.get('deployment', 5)
        needs_local = deployment_score >= 7

        score = 0.0
        if needs_local and model.deployment_options.get("local", False):
            score += 0.6
        elif not needs_local:
            score += 0.4

        if model.access_type == "free":
            score += 0.4
        elif model.access_type == "api":
            score += 0.2

        return min(1.0, score)

    def _score_memory_efficiency(self, model: ModelInfo, dimension_scores: Dict[str, int]) -> float:
        """Score memory efficiency."""
        deployment_score = dimension_scores.get('deployment', 5)

        if deployment_score >= 9:
            max_memory = 4.0
        elif deployment_score >= 7:
            max_memory = 16.0
        else:
            max_memory = 32.0

        memory_needed = model.memory_gb_int4 or model.memory_gb_int8 or model.memory_gb_fp16
        if not memory_needed:
            return 0.5

        if memory_needed <= max_memory * 0.7:
            return 1.0
        elif memory_needed <= max_memory:
            return 0.8
        else:
            return 0.3

    def find_matching_models(self, dimension_scores: Dict[str, int],
                           final_score: float, limit: int = 10) -> List[ModelRecommendation]:
        """Find matching models."""
        recommendations = []

        for model in self.model_db.local_cache.values():
            compatibility, reasoning, warnings = self.calculate_compatibility(
                model, dimension_scores, final_score
            )

            # Determine level
            if compatibility >= 0.8:
                level = CompatibilityLevel.EXCELLENT
            elif compatibility >= 0.6:
                level = CompatibilityLevel.GOOD
            elif compatibility >= 0.4:
                level = CompatibilityLevel.ADEQUATE
            else:
                level = CompatibilityLevel.POOR

            # Generate instructions
            instructions = self._generate_deployment_instructions(model, dimension_scores)

            # Estimate performance
            performance = self._estimate_performance(compatibility)

            recommendation = ModelRecommendation(
                model=model,
                compatibility_score=compatibility,
                compatibility_level=level,
                reasoning=reasoning,
                warnings=warnings,
                deployment_instructions=instructions,
                estimated_performance=performance
            )

            recommendations.append(recommendation)

        recommendations.sort(key=lambda x: x.compatibility_score, reverse=True)
        return recommendations[:limit]

    def _generate_deployment_instructions(self, model: ModelInfo,
                                        dimension_scores: Dict[str, int]) -> str:
        """Generate deployment instructions."""
        instructions = []

        if model.source == ModelSource.OLLAMA:
            instructions.append(f"ollama pull {model.model_id}")
            instructions.append(f"ollama run {model.model_id}")
        elif model.access_type == "api":
            instructions.append("Access via API key")
        else:
            instructions.append("Download from source")

        format_score = dimension_scores.get('model_format', 5)
        if format_score <= 4:
            instructions.append("Use INT4 quantization")
        elif format_score <= 6:
            instructions.append("Use FP16 format")

        return " | ".join(instructions)

    def _estimate_performance(self, compatibility: float) -> str:
        """Estimate performance."""
        if compatibility >= 0.9:
            return "Excellent performance expected"
        elif compatibility >= 0.7:
            return "Good performance expected"
        elif compatibility >= 0.5:
            return "Adequate performance expected"
        else:
            return "Limited performance expected"


class StandaloneEnhancedCalculator:
    """Enhanced calculator that works without external dependencies."""

    def __init__(self):
        self.base_calculator = ModelCalculator()
        self.model_matcher = StandaloneModelMatcher()

    def calculate_with_models(self, scores: Dict[str, int], enabled_dimensions: Dict[str, bool] = None) -> Dict:
        """Calculate with model recommendations."""
        # Base calculation
        calc_result = self.base_calculator.calculate(scores, enabled_dimensions)
        if len(calc_result) == 4:
            weighted_score, adjusted_score, final_score, adjusted_weights = calc_result
        else:
            # Backward compatibility
            weighted_score, adjusted_score, final_score = calc_result
            adjusted_weights = None
        base_recommendation = get_recommendation_for_score(final_score)

        # Model recommendations
        model_recommendations = self.model_matcher.find_matching_models(scores, final_score, limit=5)

        # Group by level
        excellent = [r for r in model_recommendations if r.compatibility_level == CompatibilityLevel.EXCELLENT]
        good = [r for r in model_recommendations if r.compatibility_level == CompatibilityLevel.GOOD]
        adequate = [r for r in model_recommendations if r.compatibility_level == CompatibilityLevel.ADEQUATE]

        return {
            'weighted_score': weighted_score,
            'adjusted_score': adjusted_score,
            'final_score': final_score,
            'base_recommendation': base_recommendation,
            'model_recommendations': model_recommendations,
            'top_model': model_recommendations[0] if model_recommendations else None,
            'excellent_models': excellent,
            'good_models': good,
            'adequate_models': adequate,
            'total_models_found': len(model_recommendations),
            'dimension_scores': scores,
            'enabled_dimensions': enabled_dimensions,
            'adjusted_weights': adjusted_weights
        }

    def print_results(self, result: Dict):
        """Print enhanced results."""
        print("\n" + "=" * 80)
        print("🎯 ENHANCED MODEL RECOMMENDATIONS")
        print("=" * 80)

        print(f"\n📊 Your Score: {result['final_score']:.1f}/100")
        base_rec = result['base_recommendation']
        print(f"📋 General Category: {base_rec['params']}")

        if result['model_recommendations']:
            print(f"\n🎯 SPECIFIC RECOMMENDATIONS ({result['total_models_found']} found)")
            print("-" * 60)

            # Top recommendation
            if result['top_model']:
                top = result['top_model']
                self._print_model(top, "⭐ TOP CHOICE")

            # Show excellent matches
            for i, model_rec in enumerate(result['excellent_models'][:2], 1):
                if model_rec != result['top_model']:
                    self._print_model(model_rec, f"🌟 EXCELLENT #{i}")

            # Show good matches
            for i, model_rec in enumerate(result['good_models'][:2], 1):
                self._print_model(model_rec, f"✅ GOOD OPTION #{i}")

        else:
            print("\n⚠️  No specific models found")

        self._print_deployment_guidance(result)

    def _print_model(self, rec: ModelRecommendation, label: str):
        """Print a model recommendation."""
        model = rec.model
        source_emoji = {"huggingface": "🤗", "ollama": "🦙", "openai": "🤖",
                       "anthropic": "🔹", "google": "🌐", "meta": "📘"}.get(model.source.value, "📦")

        params = f"{model.parameters:,}" if model.parameters else "Unknown"
        memory = f"{model.memory_gb_int4 or 'N/A'}GB INT4" if model.memory_gb_int4 else "Memory: Unknown"

        print(f"\n{label}:")
        print(f"   {source_emoji} {model.name}")
        print(f"   Parameters: {params} | {memory}")
        print(f"   Match: {rec.compatibility_score:.1%} ({rec.compatibility_level.value})")
        print(f"   Performance: {rec.estimated_performance}")
        print(f"   Deploy: {rec.deployment_instructions}")

        if rec.reasoning:
            print(f"   ✅ {rec.reasoning[0]}")
        if rec.warnings:
            print(f"   ⚠️  {rec.warnings[0]}")

    def _print_deployment_guidance(self, result: Dict):
        """Print deployment guidance."""
        scores = result['dimension_scores']
        deployment = scores.get('deployment', 5)
        latency = scores.get('latency', 5)

        print(f"\n🚀 DEPLOYMENT GUIDANCE")
        print("-" * 30)

        if deployment >= 9:
            print("📱 Target: Mobile/Edge → Use Ollama with aggressive quantization")
        elif deployment >= 7:
            print("💻 Target: Desktop → Use Ollama or GGUF models")
        else:
            print("🖥️  Target: Server → Any model that fits your hardware")

        if latency >= 8:
            print("⚡ Speed: Critical → Local deployment essential")
        elif latency >= 6:
            print("🏃 Speed: Interactive → Local or fast APIs")


def main():
    """Demo of standalone enhanced calculator."""
    print("🎯 Enhanced Model Calculator (Standalone)")
    print("Real model recommendations without external dependencies!")
    print("=" * 65)

    calc = StandaloneEnhancedCalculator()

    # Demo scenarios
    scenarios = [
        {
            "name": "🤖 Customer Service Chatbot",
            "scores": {
                'task_domain': 7, 'customization': 3, 'latency': 6, 'deployment': 6,
                'model_format': 9, 'accuracy': 6, 'context_length': 5, 'quantization': 5
            }
        },
        {
            "name": "📱 Mobile Text Classification",
            "scores": {
                'task_domain': 2, 'customization': 2, 'latency': 9, 'deployment': 9,
                'model_format': 3, 'accuracy': 3, 'context_length': 3, 'quantization': 2
            }
        }
    ]

    for scenario in scenarios:
        print(f"\n{'='*20} {scenario['name']} {'='*20}")
        result = calc.calculate_with_models(scenario['scores'])
        calc.print_results(result)


if __name__ == "__main__":
    main()