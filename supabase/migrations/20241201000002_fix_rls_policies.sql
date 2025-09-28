-- Fix RLS policies to allow anonymous model insertion
-- This allows the application to insert models using the anon key

-- Allow anonymous users to insert models (for API data ingestion)
CREATE POLICY "Anonymous users can insert models" ON models
    FOR INSERT WITH CHECK (true);

-- Allow anonymous users to update existing models (for data refresh)
CREATE POLICY "Anonymous users can update models" ON models
    FOR UPDATE USING (true) WITH CHECK (true);

-- Allow anonymous users to delete models (for data refresh)
CREATE POLICY "Anonymous users can delete models" ON models
    FOR DELETE USING (true);