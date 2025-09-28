# Supabase Setup for AI Model Calculator

This guide explains how to set up the Supabase database for the AI Model Calculator using the Supabase CLI.

## Prerequisites

1. **Supabase CLI installed**: Follow [installation instructions](https://supabase.com/docs/guides/cli)
2. **Supabase project created**: You should have a project at https://qzacyweqsecwdftgvwip.supabase.co
3. **Environment variables set**: Your `.env` file should contain:
   ```env
   SUPABASE_URL=https://qzacyweqsecwdftgvwip.supabase.co
   SUPABASE_ANON_KEY=your_anon_key_here
   ```

## Setup Steps

### 1. Link to your Supabase project

```bash
supabase link --project-ref qzacyweqsecwdftgvwip
```

### 2. Run the migration

```bash
supabase db push
```

This will create all the necessary tables:
- `models` - Stores AI model information
- `calculations` - Stores user calculation sessions
- `model_recommendations` - Stores recommendation results

### 3. (Optional) Seed with sample data

```bash
supabase db reset --with-seed
```

This will populate the database with sample models and calculations for testing.

## Database Schema

### Models Table
Stores information about AI models from various sources:
- **Core info**: name, source, model_id, parameters
- **Memory requirements**: memory_gb_fp16, memory_gb_int8, memory_gb_int4
- **Capabilities**: task_types (array), deployment_options (JSON)
- **Metadata**: license, access_type, description, etc.

### Calculations Table
Stores user calculation sessions:
- **Input**: dimension_scores (JSON with user slider values)
- **Output**: weighted_score, final_score
- **Results**: recommended_models (array of model IDs)
- **Metadata**: enabled_dimensions, calculation context

### Model Recommendations Table
Detailed recommendation results linking calculations to models:
- **Scores**: compatibility_score, rank
- **Explanations**: reasoning, warnings, deployment_instructions
- **Performance**: estimated_performance

## Features

### 1. **Automatic Model Caching**
- Models fetched from APIs are automatically stored in Supabase
- Faster subsequent requests (no API calls needed)
- Data persistence across application restarts

### 2. **Calculation Analytics**
- All user calculations are stored for analytics
- Track popular models and usage patterns
- Historical data for improvements

### 3. **Performance Optimization**
- Indexes on key fields for fast queries
- Views for common analytics queries
- Efficient pagination and filtering

### 4. **Security**
- Row Level Security (RLS) enabled
- Public read access to models
- Anonymous calculation storage
- Service role access for data management

## API Endpoints

With Supabase enabled, additional endpoints are available:

- `GET /api/analytics/models` - Model usage statistics
- `GET /api/analytics/calculations` - Calculation history
- `GET /api/analytics/popular` - Most recommended models
- `GET /api/health` - Enhanced health check with Supabase status

## Local Development

For local development, you can run Supabase locally:

```bash
# Start local Supabase
supabase start

# Run migrations on local instance
supabase db reset

# Your app will automatically use local Supabase when running locally
```

## Troubleshooting

### Migration Issues
```bash
# Check migration status
supabase migration list

# Repair migration state (if needed)
supabase migration repair 20241201000001 --status applied
```

### Connection Issues
```bash
# Test database connection
supabase db inspect

# Check project status
supabase projects list
```

### Data Issues
```bash
# Reset database to clean state
supabase db reset

# Push only schema (no seed data)
supabase db push
```

## Production Considerations

1. **Backup Strategy**: Set up regular backups in Supabase dashboard
2. **Monitoring**: Enable logging and monitoring
3. **Scaling**: Configure connection pooling if needed
4. **Security**: Review RLS policies for production use
5. **Performance**: Monitor query performance and add indexes as needed

## Next Steps

After setting up the database:

1. **Test the integration**: Run `python3 -c "from model_database_supabase import SupabaseModelDatabase; print('✅ Supabase working!')"`
2. **Start the application**: The app will automatically detect and use Supabase
3. **Monitor usage**: Check Supabase dashboard for usage metrics
4. **Customize**: Modify RLS policies or add custom functions as needed