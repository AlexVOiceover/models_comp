-- Seed data for AI Model Calculator
-- This file contains sample data for testing the application

-- Insert some sample models for testing
INSERT INTO models (name, source, model_id, parameters, memory_gb_fp16, memory_gb_int8, memory_gb_int4, task_types, license, access_type, deployment_options, metadata) VALUES
(
    'GPT-4 Turbo',
    'openai',
    'gpt-4-turbo',
    1760000000000,
    NULL,
    NULL,
    NULL,
    ARRAY['text_generation', 'conversational', 'code_generation'],
    'Commercial',
    'api',
    '{"local": false, "cloud": true, "edge": false}',
    '{"description": "Most capable GPT-4 model, optimized for chat and complex tasks", "context_length": 128000, "pricing_input": 0.01, "pricing_output": 0.03}'
),
(
    'Claude 3.5 Sonnet',
    'anthropic',
    'claude-3-5-sonnet-20241022',
    NULL,
    NULL,
    NULL,
    NULL,
    ARRAY['text_generation', 'conversational', 'analysis'],
    'Commercial',
    'api',
    '{"local": false, "cloud": true, "edge": false}',
    '{"description": "Most intelligent model from Anthropic", "context_length": 200000, "max_output": 8192}'
),
(
    'Llama 3.1 70B',
    'meta',
    'llama-3.1-70b',
    70000000000,
    140.0,
    70.0,
    35.0,
    ARRAY['text_generation', 'conversational', 'code_generation'],
    'Custom Commercial',
    'free',
    '{"local": true, "cloud": true, "edge": false}',
    '{"description": "Large language model from Meta", "context_length": 128000}'
),
(
    'Mistral 7B',
    'huggingface',
    'mistralai/Mistral-7B-v0.1',
    7000000000,
    14.0,
    7.0,
    3.5,
    ARRAY['text_generation', 'conversational'],
    'Apache 2.0',
    'free',
    '{"local": true, "cloud": true, "edge": true}',
    '{"description": "Efficient 7B parameter model from Mistral AI", "context_length": 32768}'
),
(
    'Gemini Pro',
    'google',
    'gemini-1.5-pro',
    NULL,
    NULL,
    NULL,
    NULL,
    ARRAY['text_generation', 'conversational', 'multimodal'],
    'Commercial',
    'api',
    '{"local": false, "cloud": true, "edge": false}',
    '{"description": "Google\'s most capable multimodal model", "context_length": 2000000, "multimodal": true}'
);

-- Insert some sample calculations for testing
INSERT INTO calculations (dimension_scores, weighted_score, final_score, recommended_models, metadata) VALUES
(
    '{"task_domain": 8, "customization": 3, "latency": 7, "deployment": 6, "model_format": 5, "accuracy": 8, "context_length": 6, "quantization": 4}',
    7.2,
    0.72,
    ARRAY[
        (SELECT id FROM models WHERE model_id = 'gpt-4-turbo'),
        (SELECT id FROM models WHERE model_id = 'claude-3-5-sonnet-20241022'),
        (SELECT id FROM models WHERE model_id = 'llama-3.1-70b')
    ],
    '{"enabled_dimensions": {"task_domain": true, "customization": true, "latency": true, "deployment": true, "model_format": true, "accuracy": true, "context_length": true, "quantization": true}, "total_recommendations": 3, "top_model": "GPT-4 Turbo"}'
),
(
    '{"task_domain": 5, "customization": 8, "latency": 9, "deployment": 9, "model_format": 3, "accuracy": 6, "context_length": 4, "quantization": 8}',
    6.8,
    0.68,
    ARRAY[
        (SELECT id FROM models WHERE model_id = 'mistralai/Mistral-7B-v0.1'),
        (SELECT id FROM models WHERE model_id = 'llama-3.1-70b')
    ],
    '{"enabled_dimensions": {"task_domain": true, "customization": true, "latency": true, "deployment": true, "model_format": true, "accuracy": true, "context_length": true, "quantization": true}, "total_recommendations": 2, "top_model": "Mistral 7B"}'
);

-- Insert corresponding model recommendations
WITH calc1 AS (
    SELECT id FROM calculations
    WHERE dimension_scores->>'task_domain' = '8'
    AND dimension_scores->>'accuracy' = '8'
    LIMIT 1
),
calc2 AS (
    SELECT id FROM calculations
    WHERE dimension_scores->>'latency' = '9'
    AND dimension_scores->>'deployment' = '9'
    LIMIT 1
)
INSERT INTO model_recommendations (calculation_id, model_id, compatibility_score, rank, reasoning, warnings, deployment_instructions, estimated_performance) VALUES
-- Recommendations for first calculation
(
    (SELECT id FROM calc1),
    (SELECT id FROM models WHERE model_id = 'gpt-4-turbo'),
    0.92,
    1,
    'Excellent for complex tasks requiring high accuracy and reasoning capabilities',
    ARRAY['API-only access', 'Usage costs apply'],
    'Use OpenAI API with proper authentication and rate limiting',
    'Excellent performance for complex reasoning tasks'
),
(
    (SELECT id FROM calc1),
    (SELECT id FROM models WHERE model_id = 'claude-3-5-sonnet-20241022'),
    0.89,
    2,
    'Strong analytical capabilities with large context window',
    ARRAY['API-only access', 'Rate limits apply'],
    'Use Anthropic API with proper authentication',
    'Very good performance for analysis and reasoning'
),
(
    (SELECT id FROM calc1),
    (SELECT id FROM models WHERE model_id = 'llama-3.1-70b'),
    0.81,
    3,
    'Good performance with option for local deployment',
    ARRAY['Requires significant GPU memory', 'Large model size'],
    'Deploy locally with 140GB+ GPU memory or use cloud services',
    'Good performance with flexibility in deployment'
),
-- Recommendations for second calculation
(
    (SELECT id FROM calc2),
    (SELECT id FROM models WHERE model_id = 'mistralai/Mistral-7B-v0.1'),
    0.95,
    1,
    'Excellent for edge deployment with good performance-to-size ratio',
    ARRAY['May require fine-tuning for specific tasks'],
    'Can be deployed locally or on edge devices with 8GB+ memory',
    'Very good performance for a 7B model'
),
(
    (SELECT id FROM calc2),
    (SELECT id FROM models WHERE model_id = 'llama-3.1-70b'),
    0.78,
    2,
    'High quality but larger size impacts deployment flexibility',
    ARRAY['Large memory requirements', 'Slower inference'],
    'Requires powerful hardware or cloud deployment',
    'Excellent quality but resource intensive'
);