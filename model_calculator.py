#!/usr/bin/env python3
"""
AI Model Size Calculator

A command-line tool that calculates optimal AI model size based on
user requirements across 8 dimensions.
"""

import sys
from typing import Dict, Tuple
from dimensions import DIMENSIONS, DIMENSION_WEIGHTS, get_recommendation_for_score


class ModelCalculator:
    """Core calculation engine for AI model size estimation."""

    def __init__(self):
        self.dimension_scores = {}
        self.weighted_score = 0.0
        self.adjusted_score = 0.0
        self.final_score = 0.0

    def get_user_input(self) -> Dict[str, int]:
        """Get dimension scores from user input."""
        print("AI Model Size Calculator")
        print("=" * 50)
        print("Rate each dimension from 1-10 based on your requirements:\n")

        scores = {}

        for dim_key, dimension in DIMENSIONS.items():
            print(f"\n{dimension['name']} (Weight: {dimension['weight']:.0%})")
            print(f"Description: {dimension['description']}")
            print("\nScoring Guide:")

            # Show a few example scores for context
            example_scores = [1, 5, 10]
            for score in example_scores:
                info = dimension['scores'][score]
                if dim_key == 'task_domain':
                    print(f"  {score}: {info['type']} - {info['examples']}")
                elif dim_key == 'customization':
                    print(f"  {score}: {info['level']} - {info['data']}")
                elif dim_key == 'latency':
                    print(f"  {score}: {info['need']} - {info['response_time']}")
                elif dim_key == 'deployment':
                    print(f"  {score}: {info['environment']} - {info['max_params']}")
                elif dim_key == 'model_format':
                    print(f"  {score}: {info['format']} - {info['memory_reduction']}")
                elif dim_key == 'accuracy':
                    print(f"  {score}: {info['need']} - {info['performance']}")
                elif dim_key == 'context_length':
                    print(f"  {score}: {info['length']} - {info['tokens']}")
                elif dim_key == 'quantization':
                    print(f"  {score}: {info['type']} - {info['size_reduction']}")

            while True:
                try:
                    score = int(input(f"\nEnter score for {dimension['name']} (1-10): "))
                    if 1 <= score <= 10:
                        scores[dim_key] = score
                        break
                    else:
                        print("Please enter a number between 1 and 10.")
                except ValueError:
                    print("Please enter a valid number.")

        return scores

    def calculate_weighted_score(self, scores: Dict[str, int], enabled_dimensions: Dict[str, bool] = None) -> Tuple[float, Dict[str, float]]:
        """Calculate weighted score from dimension scores with optional disabled dimensions.

        Returns:
            Tuple of (weighted_score, adjusted_weights)
        """
        if enabled_dimensions is None:
            enabled_dimensions = {dim: True for dim in scores.keys()}

        # Calculate total weight of enabled dimensions
        total_enabled_weight = sum(
            DIMENSION_WEIGHTS[dim_key]
            for dim_key in scores.keys()
            if enabled_dimensions.get(dim_key, True)
        )

        # If no dimensions are enabled, return 0
        if total_enabled_weight == 0:
            return 0.0, {}

        # Redistribute weights proportionally among enabled dimensions
        adjusted_weights = {}
        for dim_key in scores.keys():
            if enabled_dimensions.get(dim_key, True):
                # Scale up the weight proportionally
                adjusted_weights[dim_key] = DIMENSION_WEIGHTS[dim_key] / total_enabled_weight
            else:
                adjusted_weights[dim_key] = 0.0

        # Calculate weighted sum using adjusted weights
        weighted_sum = 0.0
        for dim_key, score in scores.items():
            if enabled_dimensions.get(dim_key, True):
                weighted_sum += score * adjusted_weights[dim_key]

        return weighted_sum, adjusted_weights

    def apply_penalties(self, weighted_score: float, scores: Dict[str, int]) -> float:
        """Apply latency and deployment penalties as per DIMENSIONS.md."""
        adjusted_score = weighted_score

        # Latency penalty: IF (Latency Score ≥ 7) THEN Score ÷ (Latency Score/5)
        latency_score = scores['latency']
        if latency_score >= 7:
            penalty_factor = latency_score / 5
            adjusted_score = adjusted_score / penalty_factor
            print(f"Applied latency penalty: {penalty_factor:.2f}× reduction")

        # Deployment penalty: IF (Deployment Score ≥ 7) THEN Score ÷ (Deployment Score/5)
        deployment_score = scores['deployment']
        if deployment_score >= 7:
            penalty_factor = deployment_score / 5
            adjusted_score = adjusted_score / penalty_factor
            print(f"Applied deployment penalty: {penalty_factor:.2f}× reduction")

        return adjusted_score

    def calculate_final_score(self, adjusted_score: float) -> float:
        """Normalize adjusted score to 0-100 scale."""
        return adjusted_score * 10

    def calculate(self, scores: Dict[str, int], enabled_dimensions: Dict[str, bool] = None) -> Tuple[float, float, float, Dict[str, float]]:
        """Main calculation method with optional dimension enabling/disabling.

        Returns:
            Tuple of (weighted_score, adjusted_score, final_score, adjusted_weights)
        """
        self.dimension_scores = scores
        self.enabled_dimensions = enabled_dimensions

        # Step 1: Calculate weighted score with weight redistribution
        self.weighted_score, self.adjusted_weights = self.calculate_weighted_score(scores, enabled_dimensions)

        # Step 2: Apply penalties
        self.adjusted_score = self.apply_penalties(self.weighted_score, scores)

        # Step 3: Normalize to 0-100 scale
        self.final_score = self.calculate_final_score(self.adjusted_score)

        return self.weighted_score, self.adjusted_score, self.final_score, self.adjusted_weights

    def print_detailed_breakdown(self):
        """Print detailed calculation breakdown."""
        print("\n" + "=" * 60)
        print("CALCULATION BREAKDOWN")
        print("=" * 60)

        print("\nDimension Scores:")
        total_weighted = 0.0
        disabled_dimensions = []

        for dim_key, score in self.dimension_scores.items():
            dimension_name = DIMENSIONS[dim_key]['name']

            # Check if dimension is enabled
            if hasattr(self, 'enabled_dimensions') and self.enabled_dimensions and not self.enabled_dimensions.get(dim_key, True):
                disabled_dimensions.append(dimension_name)
                print(f"  {dimension_name:<25} ({score}) × DISABLED")
                continue

            # Use adjusted weight if available, otherwise original weight
            if hasattr(self, 'adjusted_weights') and self.adjusted_weights:
                weight = self.adjusted_weights[dim_key]
                original_weight = DIMENSION_WEIGHTS[dim_key]

                if weight != original_weight:
                    print(f"  {dimension_name:<25} ({score}) × {weight:.3f} (adj. from {original_weight:.2f}) = {score * weight:.3f}")
                else:
                    print(f"  {dimension_name:<25} ({score}) × {weight:.3f} = {score * weight:.3f}")
            else:
                weight = DIMENSION_WEIGHTS[dim_key]
                print(f"  {dimension_name:<25} ({score}) × {weight:.2f} = {score * weight:.3f}")

            weighted_value = score * weight
            total_weighted += weighted_value

        if disabled_dimensions:
            print(f"\nDisabled Dimensions: {', '.join(disabled_dimensions)}")
            print("(Weights redistributed proportionally among enabled dimensions)")

        print(f"\nWeighted Score: {self.weighted_score:.3f}")
        print(f"After Penalties: {self.adjusted_score:.3f}")
        print(f"Final Score (0-100): {self.final_score:.1f}")

    def print_recommendation(self):
        """Print model recommendation based on final score."""
        recommendation = get_recommendation_for_score(self.final_score)

        print("\n" + "=" * 60)
        print("MODEL RECOMMENDATION")
        print("=" * 60)

        print(f"\nRecommended Model Size: {recommendation['params']}")
        print(f"Example Models: {recommendation['examples']}")

        print(f"\nMemory Requirements:")
        print(f"  GPU VRAM (Native): {recommendation['gpu_vram']}")
        print(f"  System RAM (GGUF Q4): {recommendation['system_ram_q4']}")

        # Additional insights based on scores
        print(f"\nInsights:")

        # Task domain insight
        task_score = self.dimension_scores['task_domain']
        if task_score <= 4:
            print("  • Consider classification-focused models")
        elif task_score <= 6:
            print("  • Generation models recommended")
        else:
            print("  • Large generative models needed for complex tasks")

        # Latency insight
        latency_score = self.dimension_scores['latency']
        if latency_score >= 7:
            print("  • Low-latency deployment critical - consider edge optimization")

        # Deployment insight
        deployment_score = self.dimension_scores['deployment']
        if deployment_score >= 7:
            print("  • Limited hardware - consider quantized models")

        # Format insight
        format_score = self.dimension_scores['model_format']
        if format_score <= 4:
            print("  • GGUF quantized format recommended for efficiency")
        elif format_score >= 9:
            print("  • Native GPU format needed for maximum quality")


def run_example_scenarios():
    """Run the example scenarios from DIMENSIONS.md."""
    print("\n" + "=" * 60)
    print("RUNNING EXAMPLE SCENARIOS")
    print("=" * 60)

    # Example 1: Customer Service Chatbot
    print("\n1. Customer Service Chatbot Example:")
    chatbot_scores = {
        'task_domain': 7,      # Conversational AI
        'customization': 3,    # Prompt engineering
        'latency': 6,          # Interactive
        'deployment': 6,       # Single GPU
        'model_format': 9,     # Native GPU
        'accuracy': 6,         # Production
        'context_length': 5,   # 4K tokens
        'quantization': 5      # FP16 OK
    }

    calc = ModelCalculator()
    calc.calculate(chatbot_scores)
    calc.print_detailed_breakdown()
    calc.print_recommendation()

    # Example 2: Mobile App Text Classification
    print("\n\n2. Mobile App Text Classification Example:")
    mobile_scores = {
        'task_domain': 2,      # Simple classification
        'customization': 2,    # Use as-is
        'latency': 9,          # Real-time
        'deployment': 9,       # Mobile
        'model_format': 3,     # GGUF Q4
        'accuracy': 3,         # MVP
        'context_length': 3,   # Small
        'quantization': 2      # INT4 OK
    }

    calc2 = ModelCalculator()
    calc2.calculate(mobile_scores)
    calc2.print_detailed_breakdown()
    calc2.print_recommendation()


def main():
    """Main application entry point."""
    if len(sys.argv) > 1 and sys.argv[1] == '--examples':
        run_example_scenarios()
        return

    calculator = ModelCalculator()

    try:
        # Get user input
        scores = calculator.get_user_input()

        # Calculate recommendation
        calculator.calculate(scores)

        # Display results
        calculator.print_detailed_breakdown()
        calculator.print_recommendation()

    except KeyboardInterrupt:
        print("\n\nCalculation cancelled by user.")
        sys.exit(0)
    except Exception as e:
        print(f"\nError: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()