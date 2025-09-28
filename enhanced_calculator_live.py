"""
Enhanced Model Calculator with Live Data Integration

This version uses the enhanced model database to provide recommendations
from multiple live sources including HuggingFace, Ollama, and others.
"""

from typing import Dict, List
from model_calculator import ModelCalculator
from model_database_enhanced import EnhancedModelDatabase
from enhanced_calculator_standalone import (
    CompatibilityLevel, ModelRecommendation, StandaloneModelMatcher
)
from dimensions import get_recommendation_for_score


class LiveModelMatcher(StandaloneModelMatcher):
    """Enhanced model matcher using live data from multiple sources."""

    def __init__(self, cache_duration_hours: int = 24):
        # Don't call parent __init__ as we're replacing the model_db
        self.model_db = EnhancedModelDatabase(
            cache_duration_hours=cache_duration_hours,
            auto_update=True
        )

    def find_matching_models(self, dimension_scores: Dict[str, int],
                           final_score: float, limit: int = 10) -> List[ModelRecommendation]:
        """Find matching models using enhanced database."""
        recommendations = []

        # Get all models from enhanced database
        all_models = self.model_db.get_all_models()

        for model in all_models:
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

        # Sort by compatibility score (descending)
        recommendations.sort(key=lambda x: x.compatibility_score, reverse=True)

        # Apply intelligent filtering to improve results
        filtered_recommendations = self._apply_intelligent_filtering(
            recommendations, dimension_scores, limit
        )

        return filtered_recommendations[:limit]

    def _apply_intelligent_filtering(self, recommendations: List[ModelRecommendation],
                                   dimension_scores: Dict[str, int], limit: int) -> List[ModelRecommendation]:
        """Apply intelligent filtering to provide diverse, useful recommendations."""
        if len(recommendations) <= limit:
            return recommendations

        filtered = []
        seen_families = set()

        # Priority factors
        deployment_score = dimension_scores.get('deployment', 5)
        latency_score = dimension_scores.get('latency', 5)
        needs_local = deployment_score >= 7

        # First pass: Get top models with diversity
        for rec in recommendations:
            if len(filtered) >= limit:
                break

            model = rec.model

            # Get model family (e.g., "llama2", "mistral", "gpt")
            family = self._get_model_family(model.name.lower())

            # Prioritize local models if needed
            if needs_local and not model.deployment_options.get("local", False):
                continue

            # Ensure diversity by limiting models per family
            family_count = sum(1 for f in filtered if self._get_model_family(f.model.name.lower()) == family)
            if family_count >= 2:  # Max 2 models per family
                continue

            # Quality threshold
            if rec.compatibility_score < 0.3:
                continue

            filtered.append(rec)
            seen_families.add(family)

        # Second pass: Fill remaining slots with best available
        for rec in recommendations:
            if len(filtered) >= limit:
                break

            if rec not in filtered and rec.compatibility_score >= 0.2:
                filtered.append(rec)

        return filtered

    def _get_model_family(self, name_lower: str) -> str:
        """Extract model family from name for diversity filtering."""
        if 'llama' in name_lower:
            return 'llama'
        elif 'mistral' in name_lower or 'mixtral' in name_lower:
            return 'mistral'
        elif 'gpt' in name_lower:
            return 'gpt'
        elif 'gemma' in name_lower:
            return 'gemma'
        elif 'phi' in name_lower:
            return 'phi'
        elif 'code' in name_lower:
            return 'code'
        elif 'vicuna' in name_lower:
            return 'vicuna'
        elif 'bert' in name_lower:
            return 'bert'
        elif 't5' in name_lower:
            return 't5'
        else:
            return 'other'

    def get_use_case_recommendations(self, use_case: str, limit: int = 5) -> List[ModelRecommendation]:
        """Get recommendations optimized for specific use cases."""
        models = self.model_db.get_models_by_use_case(use_case, limit=limit * 2)

        # Create mock dimension scores based on use case
        use_case_scores = {
            'edge': {'deployment': 9, 'latency': 8, 'model_format': 2, 'task_domain': 3},
            'mobile': {'deployment': 10, 'latency': 9, 'model_format': 1, 'task_domain': 2},
            'server': {'deployment': 3, 'latency': 5, 'model_format': 8, 'task_domain': 8},
            'code': {'task_domain': 8, 'accuracy': 8, 'context_length': 7, 'deployment': 5},
            'chat': {'task_domain': 7, 'customization': 3, 'latency': 6, 'deployment': 6},
            'api': {'task_domain': 6, 'customization': 2, 'latency': 4, 'deployment': 2}
        }

        scores = use_case_scores.get(use_case.lower(), {
            'task_domain': 5, 'customization': 5, 'latency': 5, 'deployment': 5,
            'model_format': 5, 'accuracy': 5, 'context_length': 5, 'quantization': 5
        })

        # Fill in missing dimensions with defaults
        default_scores = {
            'task_domain': 5, 'customization': 5, 'latency': 5, 'deployment': 5,
            'model_format': 5, 'accuracy': 5, 'context_length': 5, 'quantization': 5
        }
        for key, value in default_scores.items():
            if key not in scores:
                scores[key] = value

        # Calculate compatibility for each model
        recommendations = []
        for model in models:
            compatibility, reasoning, warnings = self.calculate_compatibility(
                model, scores, 50.0  # Mock final score
            )

            level = CompatibilityLevel.EXCELLENT if compatibility >= 0.8 else \
                   CompatibilityLevel.GOOD if compatibility >= 0.6 else \
                   CompatibilityLevel.ADEQUATE if compatibility >= 0.4 else \
                   CompatibilityLevel.POOR

            recommendation = ModelRecommendation(
                model=model,
                compatibility_score=compatibility,
                compatibility_level=level,
                reasoning=reasoning,
                warnings=warnings,
                deployment_instructions=self._generate_deployment_instructions(model, scores),
                estimated_performance=self._estimate_performance(compatibility)
            )
            recommendations.append(recommendation)

        # Sort by compatibility
        recommendations.sort(key=lambda x: x.compatibility_score, reverse=True)
        return recommendations[:limit]


class LiveEnhancedCalculator:
    """Enhanced calculator with live model data integration."""

    def __init__(self, cache_duration_hours: int = 24):
        self.base_calculator = ModelCalculator()
        self.model_matcher = LiveModelMatcher(cache_duration_hours=cache_duration_hours)

    def calculate_with_models(self, scores: Dict[str, int], enabled_dimensions: Dict[str, bool] = None, use_live_data: bool = True) -> Dict:
        """Calculate with model recommendations using live data."""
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
        if use_live_data:
            model_recommendations = self.model_matcher.find_matching_models(scores, final_score, limit=8)
        else:
            # Fallback to standalone for comparison
            from enhanced_calculator_standalone import StandaloneEnhancedCalculator
            standalone_calc = StandaloneEnhancedCalculator()
            standalone_result = standalone_calc.calculate_with_models(scores)
            model_recommendations = standalone_result['model_recommendations']

        # Group by level
        excellent = [r for r in model_recommendations if r.compatibility_level == CompatibilityLevel.EXCELLENT]
        good = [r for r in model_recommendations if r.compatibility_level == CompatibilityLevel.GOOD]
        adequate = [r for r in model_recommendations if r.compatibility_level == CompatibilityLevel.ADEQUATE]

        # Get database stats
        db_stats = self.model_matcher.model_db.get_cache_stats()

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
            'database_stats': db_stats,
            'live_data_used': use_live_data
        }

    def get_use_case_recommendations(self, use_case: str, limit: int = 5) -> Dict:
        """Get recommendations for specific use cases."""
        recommendations = self.model_matcher.get_use_case_recommendations(use_case, limit)

        return {
            'use_case': use_case,
            'total_found': len(recommendations),
            'recommendations': recommendations,
            'database_stats': self.model_matcher.model_db.get_cache_stats()
        }

    def refresh_model_data(self) -> Dict:
        """Manually refresh model data from external sources."""
        return self.model_matcher.model_db.refresh_external_sources()

    def get_database_status(self) -> Dict:
        """Get current database status and statistics."""
        return self.model_matcher.model_db.get_cache_stats()

    def print_results(self, result: Dict):
        """Print enhanced results with live data information."""
        print("\\n" + "=" * 80)
        print("🌐 ENHANCED MODEL RECOMMENDATIONS (Live Data)")
        print("=" * 80)

        # Database info
        db_stats = result.get('database_stats', {})
        print(f"\\n📊 Database: {db_stats.get('total_models', 0)} models from {len(db_stats.get('source_breakdown', {}))} sources")
        if db_stats.get('cache_age_hours'):
            print(f"📅 Cache age: {db_stats['cache_age_hours']:.1f} hours")

        print(f"\\n📊 Your Score: {result['final_score']:.1f}/100")
        base_rec = result['base_recommendation']
        print(f"📋 General Category: {base_rec['params']}")

        if result['model_recommendations']:
            print(f"\\n🎯 SPECIFIC RECOMMENDATIONS ({result['total_models_found']} found)")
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
            print("\\n⚠️  No specific models found")

        self._print_deployment_guidance(result)

        # Source breakdown
        source_breakdown = db_stats.get('source_breakdown', {})
        if source_breakdown:
            print(f"\\n📊 SOURCES USED")
            print("-" * 20)
            for source, count in source_breakdown.items():
                emoji = {"huggingface": "🤗", "ollama": "🦙", "openai": "🤖",
                        "anthropic": "🔹", "google": "🌐", "meta": "📘"}.get(source, "📦")
                print(f"{emoji} {source.title()}: {count} models")

    def _print_model(self, rec, label: str):
        """Print a model recommendation (same as standalone version)."""
        model = rec.model
        source_emoji = {"huggingface": "🤗", "ollama": "🦙", "openai": "🤖",
                       "anthropic": "🔹", "google": "🌐", "meta": "📘"}.get(model.source.value, "📦")

        params = f"{model.parameters:,}" if model.parameters else "Unknown"
        memory = f"{model.memory_gb_int4 or 'N/A'}GB INT4" if model.memory_gb_int4 else "Memory: Unknown"

        print(f"\\n{label}:")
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
        """Print deployment guidance (same as standalone version)."""
        scores = result['dimension_scores']
        deployment = scores.get('deployment', 5)
        latency = scores.get('latency', 5)

        print(f"\\n🚀 DEPLOYMENT GUIDANCE")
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
    """Demo of live enhanced calculator."""
    print("🌐 Enhanced Model Calculator (Live Data)")
    print("Real model recommendations from multiple sources!")
    print("=" * 65)

    calc = LiveEnhancedCalculator(cache_duration_hours=1)

    # Show database status
    print("\\n📊 Database Status:")
    status = calc.get_database_status()
    print(f"Total models: {status['total_models']}")
    print(f"Sources: {list(status['source_breakdown'].keys())}")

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
            "name": "📱 Mobile Edge Application",
            "scores": {
                'task_domain': 2, 'customization': 2, 'latency': 9, 'deployment': 9,
                'model_format': 3, 'accuracy': 3, 'context_length': 3, 'quantization': 2
            }
        }
    ]

    for scenario in scenarios:
        print(f"\\n{'='*20} {scenario['name']} {'='*20}")
        result = calc.calculate_with_models(scenario['scores'])
        calc.print_results(result)

    # Demo use case recommendations
    print(f"\\n{'='*30} USE CASE DEMOS {'='*30}")

    use_cases = ['edge', 'code', 'chat']
    for use_case in use_cases:
        print(f"\\n🎯 {use_case.title()} Use Case:")
        use_case_result = calc.get_use_case_recommendations(use_case, limit=3)
        for i, rec in enumerate(use_case_result['recommendations'], 1):
            params = f"{rec.model.parameters:,}" if rec.model.parameters else "Unknown"
            print(f"  {i}. {rec.model.name} ({params} params) - {rec.compatibility_score:.1%} match")


if __name__ == "__main__":
    main()