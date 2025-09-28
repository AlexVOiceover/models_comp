-- Initial schema for AI Model Calculator
-- Creates tables for models, calculations, and recommendations

-- Enable required extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Core model registry table
CREATE TABLE IF NOT EXISTS models (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    name TEXT NOT NULL,
    source TEXT NOT NULL, -- 'huggingface', 'ollama', 'openai', 'anthropic', 'google', 'meta'
    model_id TEXT NOT NULL, -- source-specific identifier
    parameters BIGINT,
    memory_gb_fp16 DECIMAL,
    memory_gb_int8 DECIMAL,
    memory_gb_int4 DECIMAL,
    task_types TEXT[], -- array of task types
    license TEXT,
    access_type TEXT, -- 'free', 'api', 'commercial'
    deployment_options JSONB, -- {'local': true, 'cloud': true, 'edge': false}
    metadata JSONB, -- additional model information
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- User calculation sessions table
CREATE TABLE IF NOT EXISTS calculations (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    dimension_scores JSONB NOT NULL, -- user input scores for each dimension
    weighted_score DECIMAL,
    final_score DECIMAL,
    recommended_models UUID[], -- array of model IDs
    metadata JSONB, -- additional calculation information
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Model compatibility and recommendations table
CREATE TABLE IF NOT EXISTS model_recommendations (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    calculation_id UUID REFERENCES calculations(id) ON DELETE CASCADE,
    model_id UUID REFERENCES models(id) ON DELETE CASCADE,
    compatibility_score DECIMAL CHECK (compatibility_score >= 0 AND compatibility_score <= 1), -- 0-1 score
    rank INTEGER, -- 1st choice, 2nd choice, etc.
    reasoning TEXT, -- why this model was recommended
    warnings TEXT[], -- any warnings about the recommendation
    deployment_instructions TEXT,
    estimated_performance TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Create indexes for performance
CREATE INDEX IF NOT EXISTS idx_models_source ON models(source);
CREATE INDEX IF NOT EXISTS idx_models_parameters ON models(parameters);
CREATE INDEX IF NOT EXISTS idx_models_task_types ON models USING GIN(task_types);
CREATE INDEX IF NOT EXISTS idx_models_updated_at ON models(updated_at);
CREATE INDEX IF NOT EXISTS idx_calculations_final_score ON calculations(final_score);
CREATE INDEX IF NOT EXISTS idx_calculations_created_at ON calculations(created_at);
CREATE INDEX IF NOT EXISTS idx_model_recommendations_calculation ON model_recommendations(calculation_id);
CREATE INDEX IF NOT EXISTS idx_model_recommendations_model ON model_recommendations(model_id);
CREATE INDEX IF NOT EXISTS idx_model_recommendations_score ON model_recommendations(compatibility_score);

-- Create unique constraint to prevent duplicate models from same source
CREATE UNIQUE INDEX IF NOT EXISTS idx_models_source_model_id ON models(source, model_id);

-- Function to update the updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Create trigger to automatically update updated_at
CREATE TRIGGER update_models_updated_at BEFORE UPDATE ON models
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- Enable Row Level Security (RLS)
ALTER TABLE models ENABLE ROW LEVEL SECURITY;
ALTER TABLE calculations ENABLE ROW LEVEL SECURITY;
ALTER TABLE model_recommendations ENABLE ROW LEVEL SECURITY;

-- RLS Policies for models table
-- Allow everyone to read models
CREATE POLICY "Models are viewable by everyone" ON models
    FOR SELECT USING (true);

-- Allow service role to manage models (for data ingestion)
CREATE POLICY "Service role can manage models" ON models
    FOR ALL USING (auth.role() = 'service_role');

-- Allow authenticated users to insert/update models (for API integrations)
CREATE POLICY "Authenticated users can manage models" ON models
    FOR ALL USING (auth.role() = 'authenticated');

-- RLS Policies for calculations table
-- Allow anonymous users to create calculations
CREATE POLICY "Anyone can create calculations" ON calculations
    FOR INSERT WITH CHECK (true);

-- Allow users to read their own calculations (if we add user tracking later)
CREATE POLICY "Users can read calculations" ON calculations
    FOR SELECT USING (true);

-- Service role can manage all calculations
CREATE POLICY "Service role can manage calculations" ON calculations
    FOR ALL USING (auth.role() = 'service_role');

-- RLS Policies for model_recommendations table
-- Allow anonymous users to create recommendations
CREATE POLICY "Anyone can create recommendations" ON model_recommendations
    FOR INSERT WITH CHECK (true);

-- Allow users to read recommendations
CREATE POLICY "Users can read recommendations" ON model_recommendations
    FOR SELECT USING (true);

-- Service role can manage all recommendations
CREATE POLICY "Service role can manage recommendations" ON model_recommendations
    FOR ALL USING (auth.role() = 'service_role');

-- Create a view for popular models (most frequently recommended)
CREATE OR REPLACE VIEW popular_models AS
SELECT
    m.id,
    m.name,
    m.source,
    m.parameters,
    m.task_types,
    COUNT(mr.model_id) as recommendation_count,
    AVG(mr.compatibility_score) as avg_compatibility_score
FROM models m
LEFT JOIN model_recommendations mr ON m.id = mr.model_id
GROUP BY m.id, m.name, m.source, m.parameters, m.task_types
ORDER BY recommendation_count DESC, avg_compatibility_score DESC;

-- Create a view for calculation analytics
CREATE OR REPLACE VIEW calculation_analytics AS
SELECT
    DATE_TRUNC('day', created_at) as date,
    COUNT(*) as total_calculations,
    AVG(final_score) as avg_final_score,
    MIN(final_score) as min_final_score,
    MAX(final_score) as max_final_score
FROM calculations
GROUP BY DATE_TRUNC('day', created_at)
ORDER BY date DESC;

-- Create a function to get model statistics
CREATE OR REPLACE FUNCTION get_model_statistics()
RETURNS JSON AS $$
DECLARE
    result JSON;
BEGIN
    SELECT json_build_object(
        'total_models', (SELECT COUNT(*) FROM models),
        'models_by_source', (
            SELECT json_object_agg(source, count)
            FROM (
                SELECT source, COUNT(*) as count
                FROM models
                GROUP BY source
            ) source_counts
        ),
        'total_calculations', (SELECT COUNT(*) FROM calculations),
        'total_recommendations', (SELECT COUNT(*) FROM model_recommendations),
        'avg_recommendations_per_calculation', (
            SELECT ROUND(AVG(array_length(recommended_models, 1)), 2)
            FROM calculations
            WHERE recommended_models IS NOT NULL
        )
    ) INTO result;

    RETURN result;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;