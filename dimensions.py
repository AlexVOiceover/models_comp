"""
AI Model Size Estimation - Dimension Definitions and Scoring Rules

This module contains the 8-dimension scoring system for determining
optimal AI model size based on user requirements.
"""

# Dimension weights (must sum to 100%)
DIMENSION_WEIGHTS = {
    'task_domain': 0.25,      # 25% - Primary driver of model size requirements
    'customization': 0.15,    # 15% - Determines training infrastructure and approach
    'latency': 0.17,          # 17% - Critical for deployment and user experience
    'deployment': 0.12,       # 12% - Hard constraint on maximum possible size
    'model_format': 0.12,     # 12% - Can reduce requirements by 10× or more
    'accuracy': 0.07,         # 7% - Fine-tunes size within task requirements
    'context_length': 0.07,   # 7% - Directly impacts memory scaling
    'quantization': 0.05      # 5% - Final optimization for size reduction
}

# Dimension 1: Task Domain Complexity (25%)
TASK_DOMAIN = {
    'name': 'Task Domain Complexity',
    'weight': DIMENSION_WEIGHTS['task_domain'],
    'description': 'Primary driver of model size requirements',
    'scores': {
        1: {'type': 'Simple Classification', 'examples': 'Binary classification, sentiment analysis, spam detection', 'typical_params': '10M-100M'},
        2: {'type': 'Simple Classification', 'examples': 'Binary classification, sentiment analysis, spam detection', 'typical_params': '10M-100M'},
        3: {'type': 'Advanced Classification', 'examples': 'Multi-class, NER, object detection, intent recognition', 'typical_params': '100M-500M'},
        4: {'type': 'Advanced Classification', 'examples': 'Multi-class, NER, object detection, intent recognition', 'typical_params': '100M-500M'},
        5: {'type': 'Generation/Translation', 'examples': 'Machine translation, summarization, TTS, basic text generation', 'typical_params': '500M-3B'},
        6: {'type': 'Generation/Translation', 'examples': 'Machine translation, summarization, TTS, basic text generation', 'typical_params': '500M-3B'},
        7: {'type': 'Complex Generation', 'examples': 'Conversational AI, code generation, image generation, creative writing', 'typical_params': '3B-13B'},
        8: {'type': 'Complex Generation', 'examples': 'Conversational AI, code generation, image generation, creative writing', 'typical_params': '3B-13B'},
        9: {'type': 'Cutting-edge AI', 'examples': 'AGI-like tasks, any-to-any multimodal, video generation, complex reasoning', 'typical_params': '13B-175B+'},
        10: {'type': 'Cutting-edge AI', 'examples': 'AGI-like tasks, any-to-any multimodal, video generation, complex reasoning', 'typical_params': '13B-175B+'}
    }
}

# Dimension 2: Customization Needs (15%)
CUSTOMIZATION = {
    'name': 'Customization Needs',
    'weight': DIMENSION_WEIGHTS['customization'],
    'description': 'Determines training infrastructure and approach',
    'scores': {
        1: {'level': 'Use as-is', 'data': 'None', 'approach': 'Pre-trained models only', 'size_impact': 'Can use largest models'},
        2: {'level': 'Use as-is', 'data': 'None', 'approach': 'Pre-trained models only', 'size_impact': 'Can use largest models'},
        3: {'level': 'Prompt engineering', 'data': '<100 examples', 'approach': 'Few-shot, in-context learning', 'size_impact': 'Can use largest models'},
        4: {'level': 'Prompt engineering', 'data': '<100 examples', 'approach': 'Few-shot, in-context learning', 'size_impact': 'Can use largest models'},
        5: {'level': 'Light fine-tuning', 'data': '100-10K examples', 'approach': 'LoRA/PEFT/Adapters', 'size_impact': 'Prefer medium-large models'},
        6: {'level': 'Light fine-tuning', 'data': '100-10K examples', 'approach': 'LoRA/PEFT/Adapters', 'size_impact': 'Prefer medium-large models'},
        7: {'level': 'Heavy fine-tuning', 'data': '10K-1M examples', 'approach': 'Full fine-tuning', 'size_impact': 'Limited to smaller models'},
        8: {'level': 'Heavy fine-tuning', 'data': '10K-1M examples', 'approach': 'Full fine-tuning', 'size_impact': 'Limited to smaller models'},
        9: {'level': 'Training from scratch', 'data': '>1M examples', 'approach': 'Custom model training', 'size_impact': 'Size limited by data volume'},
        10: {'level': 'Training from scratch', 'data': '>1M examples', 'approach': 'Custom model training', 'size_impact': 'Size limited by data volume'}
    }
}

# Dimension 3: Latency Requirements (17%)
LATENCY = {
    'name': 'Latency Requirements',
    'weight': DIMENSION_WEIGHTS['latency'],
    'description': 'Critical for deployment and user experience',
    'scores': {
        1: {'need': 'Batch/Offline', 'response_time': '>10s acceptable', 'size_constraint': 'No limit'},
        2: {'need': 'Batch/Offline', 'response_time': '>10s acceptable', 'size_constraint': 'No limit'},
        3: {'need': 'Slow Interactive', 'response_time': '1-10s', 'size_constraint': '<70B'},
        4: {'need': 'Slow Interactive', 'response_time': '1-10s', 'size_constraint': '<70B'},
        5: {'need': 'Interactive', 'response_time': '200ms-1s', 'size_constraint': '<13B'},
        6: {'need': 'Interactive', 'response_time': '200ms-1s', 'size_constraint': '<13B'},
        7: {'need': 'Near Real-time', 'response_time': '50-200ms', 'size_constraint': '<3B'},
        8: {'need': 'Near Real-time', 'response_time': '50-200ms', 'size_constraint': '<3B'},
        9: {'need': 'Real-time', 'response_time': '<50ms', 'size_constraint': '<500M'},
        10: {'need': 'Real-time', 'response_time': '<50ms', 'size_constraint': '<500M'}
    }
}

# Dimension 4: Deployment Environment (12%)
DEPLOYMENT = {
    'name': 'Deployment Environment',
    'weight': DIMENSION_WEIGHTS['deployment'],
    'description': 'Hard constraint on maximum possible size',
    'scores': {
        1: {'environment': 'Multi-node cluster', 'infrastructure': 'Unlimited resources', 'max_params': 'Any size'},
        2: {'environment': 'Multi-node cluster', 'infrastructure': 'Unlimited resources', 'max_params': 'Any size'},
        3: {'environment': 'Multi-GPU server', 'infrastructure': 'High-end data center', 'max_params': '<175B'},
        4: {'environment': 'Multi-GPU server', 'infrastructure': 'High-end data center', 'max_params': '<175B'},
        5: {'environment': 'Single GPU server', 'infrastructure': 'Standard data center', 'max_params': '<70B'},
        6: {'environment': 'Single GPU server', 'infrastructure': 'Standard data center', 'max_params': '<70B'},
        7: {'environment': 'Workstation/Desktop', 'infrastructure': 'Consumer hardware', 'max_params': '<13B'},
        8: {'environment': 'Workstation/Desktop', 'infrastructure': 'Consumer hardware', 'max_params': '<13B'},
        9: {'environment': 'Mobile/Edge/Embedded', 'infrastructure': 'Severely limited', 'max_params': '<500M'},
        10: {'environment': 'Mobile/Edge/Embedded', 'infrastructure': 'Severely limited', 'max_params': '<500M'}
    }
}

# Dimension 5: Model Format/Runtime (12%)
MODEL_FORMAT = {
    'name': 'Model Format/Runtime',
    'weight': DIMENSION_WEIGHTS['model_format'],
    'description': 'Can reduce requirements by 10× or more',
    'scores': {
        1: {'format': 'GGUF Q2-Q3', 'platform': 'CPU/RAM', 'memory_reduction': '0.08-0.12×', 'quality_impact': '~95% quality'},
        2: {'format': 'GGUF Q2-Q3', 'platform': 'CPU/RAM', 'memory_reduction': '0.08-0.12×', 'quality_impact': '~95% quality'},
        3: {'format': 'GGUF Q4-Q5', 'platform': 'CPU/RAM', 'memory_reduction': '0.16-0.20×', 'quality_impact': '~99% quality'},
        4: {'format': 'GGUF Q4-Q5', 'platform': 'CPU/RAM', 'memory_reduction': '0.16-0.20×', 'quality_impact': '~99% quality'},
        5: {'format': 'GGUF Q6-Q8', 'platform': 'CPU/RAM', 'memory_reduction': '0.24-0.32×', 'quality_impact': '~99.5% quality'},
        6: {'format': 'GGUF Q6-Q8', 'platform': 'CPU/RAM', 'memory_reduction': '0.24-0.32×', 'quality_impact': '~99.5% quality'},
        7: {'format': 'MLX Quantized', 'platform': 'Apple Silicon', 'memory_reduction': '0.16-0.32×', 'quality_impact': '~99% quality'},
        8: {'format': 'MLX Quantized', 'platform': 'Apple Silicon', 'memory_reduction': '0.16-0.32×', 'quality_impact': '~99% quality'},
        9: {'format': 'Native GPU', 'platform': 'VRAM Required', 'memory_reduction': '1.0×', 'quality_impact': '100% quality'},
        10: {'format': 'Native GPU', 'platform': 'VRAM Required', 'memory_reduction': '1.0×', 'quality_impact': '100% quality'}
    }
}

# Dimension 6: Accuracy Requirements (7%)
ACCURACY = {
    'name': 'Accuracy Requirements',
    'weight': DIMENSION_WEIGHTS['accuracy'],
    'description': 'Fine-tunes size within task requirements',
    'scores': {
        1: {'need': 'Prototype/Demo', 'performance': '70-80% accuracy', 'tendency': 'Smallest viable model'},
        2: {'need': 'Prototype/Demo', 'performance': '70-80% accuracy', 'tendency': 'Smallest viable model'},
        3: {'need': 'MVP', 'performance': '80-85% accuracy', 'tendency': 'Balanced size'},
        4: {'need': 'MVP', 'performance': '80-85% accuracy', 'tendency': 'Balanced size'},
        5: {'need': 'Production', 'performance': '85-90% accuracy', 'tendency': 'Standard size'},
        6: {'need': 'Production', 'performance': '85-90% accuracy', 'tendency': 'Standard size'},
        7: {'need': 'Competitive', 'performance': '90-95% accuracy', 'tendency': 'Larger models preferred'},
        8: {'need': 'Competitive', 'performance': '90-95% accuracy', 'tendency': 'Larger models preferred'},
        9: {'need': 'SOTA/Research', 'performance': '>95% accuracy', 'tendency': 'Largest available models'},
        10: {'need': 'SOTA/Research', 'performance': '>95% accuracy', 'tendency': 'Largest available models'}
    }
}

# Dimension 7: Context/Sequence Length (7%)
CONTEXT_LENGTH = {
    'name': 'Context/Sequence Length',
    'weight': DIMENSION_WEIGHTS['context_length'],
    'description': 'Directly impacts memory scaling',
    'scores': {
        1: {'length': 'Tiny', 'tokens': '<512 tokens', 'memory_multiplier': 1.0},
        2: {'length': 'Tiny', 'tokens': '<512 tokens', 'memory_multiplier': 1.0},
        3: {'length': 'Small', 'tokens': '512-2K tokens', 'memory_multiplier': 1.1},
        4: {'length': 'Small', 'tokens': '512-2K tokens', 'memory_multiplier': 1.1},
        5: {'length': 'Medium', 'tokens': '2K-8K tokens', 'memory_multiplier': 1.3},
        6: {'length': 'Medium', 'tokens': '2K-8K tokens', 'memory_multiplier': 1.3},
        7: {'length': 'Large', 'tokens': '8K-32K tokens', 'memory_multiplier': 1.5},
        8: {'length': 'Large', 'tokens': '8K-32K tokens', 'memory_multiplier': 1.5},
        9: {'length': 'Extreme', 'tokens': '32K-128K tokens', 'memory_multiplier': 2.0},
        10: {'length': 'Extreme', 'tokens': '32K-128K tokens', 'memory_multiplier': 2.0}
    }
}

# Dimension 8: Quantization Flexibility (5%)
QUANTIZATION = {
    'name': 'Quantization Flexibility',
    'weight': DIMENSION_WEIGHTS['quantization'],
    'description': 'Final optimization for size reduction',
    'scores': {
        1: {'type': 'INT4 acceptable', 'precision': '4-bit', 'size_reduction': 0.125},
        2: {'type': 'INT4 acceptable', 'precision': '4-bit', 'size_reduction': 0.125},
        3: {'type': 'INT8 acceptable', 'precision': '8-bit', 'size_reduction': 0.25},
        4: {'type': 'INT8 acceptable', 'precision': '8-bit', 'size_reduction': 0.25},
        5: {'type': 'FP16 minimum', 'precision': 'Half precision', 'size_reduction': 0.5},
        6: {'type': 'FP16 minimum', 'precision': 'Half precision', 'size_reduction': 0.5},
        7: {'type': 'FP32 required', 'precision': 'Full precision', 'size_reduction': 1.0},
        8: {'type': 'FP32 required', 'precision': 'Full precision', 'size_reduction': 1.0},
        9: {'type': 'FP32 + extras', 'precision': 'Extended precision', 'size_reduction': 1.2},
        10: {'type': 'FP32 + extras', 'precision': 'Extended precision', 'size_reduction': 1.2}
    }
}

# All dimensions dictionary for easy access
DIMENSIONS = {
    'task_domain': TASK_DOMAIN,
    'customization': CUSTOMIZATION,
    'latency': LATENCY,
    'deployment': DEPLOYMENT,
    'model_format': MODEL_FORMAT,
    'accuracy': ACCURACY,
    'context_length': CONTEXT_LENGTH,
    'quantization': QUANTIZATION
}

# Score to parameter count mapping
SCORE_TO_PARAMS = {
    (0, 15): {'params': '10M-50M', 'examples': 'MobileNet, DistilBERT-Tiny', 'gpu_vram': '2GB', 'system_ram_q4': '1GB'},
    (15, 25): {'params': '50M-200M', 'examples': 'BERT-Base, ResNet-50', 'gpu_vram': '4GB', 'system_ram_q4': '2GB'},
    (25, 35): {'params': '200M-500M', 'examples': 'BERT-Large, GPT-2 Small', 'gpu_vram': '6GB', 'system_ram_q4': '3GB'},
    (35, 45): {'params': '500M-1.5B', 'examples': 'GPT-2 Medium, T5-Base', 'gpu_vram': '8GB', 'system_ram_q4': '4GB'},
    (45, 55): {'params': '1.5B-3B', 'examples': 'GPT-2 XL, T5-Large', 'gpu_vram': '12GB', 'system_ram_q4': '6GB'},
    (55, 65): {'params': '3B-7B', 'examples': 'GPT-J, LLaMA-7B, Mistral-7B', 'gpu_vram': '16-24GB', 'system_ram_q4': '8GB'},
    (65, 75): {'params': '7B-13B', 'examples': 'LLaMA-13B, Vicuna-13B', 'gpu_vram': '32-40GB', 'system_ram_q4': '12GB'},
    (75, 85): {'params': '13B-30B', 'examples': 'LLaMA-30B, Mixtral-8x7B', 'gpu_vram': '48-80GB', 'system_ram_q4': '20GB'},
    (85, 95): {'params': '30B-70B', 'examples': 'LLaMA-70B, Falcon-40B', 'gpu_vram': '80-160GB', 'system_ram_q4': '40GB'},
    (95, 100): {'params': '70B-175B+', 'examples': 'GPT-3, GPT-4, Claude, PaLM', 'gpu_vram': 'Multi-GPU', 'system_ram_q4': '80GB+'}
}

def get_recommendation_for_score(final_score):
    """Get model recommendation based on final score."""
    for (min_score, max_score), recommendation in SCORE_TO_PARAMS.items():
        if min_score <= final_score < max_score:
            return recommendation
    # Fallback for edge cases
    if final_score >= 95:
        return SCORE_TO_PARAMS[(95, 100)]
    else:
        return SCORE_TO_PARAMS[(0, 15)]