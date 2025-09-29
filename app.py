"""
AI Model Calculator - Web Application

Flask web application for the AI Model Calculator providing a clean,
responsive interface for model recommendations.
"""

from flask import Flask, render_template, request, jsonify, send_file
import json
import csv
import io
from datetime import datetime
from typing import Dict, Any

# Import our calculator modules
from enhanced_calculator_standalone import StandaloneEnhancedCalculator
from dimensions import DIMENSIONS

# Try to use Supabase calculator first, then live, then standalone
CALCULATOR_TYPE = "standalone"
try:
    from enhanced_calculator_supabase import SupabaseEnhancedCalculator
    calculator = SupabaseEnhancedCalculator(cache_duration_hours=6)
    LIVE_DATA_AVAILABLE = True
    CALCULATOR_TYPE = "supabase"
    print("🗄️  Using Supabase Enhanced Calculator with database storage")
except ImportError as e:
    try:
        from enhanced_calculator_live import LiveEnhancedCalculator
        calculator = LiveEnhancedCalculator(cache_duration_hours=6)
        LIVE_DATA_AVAILABLE = True
        CALCULATOR_TYPE = "live"
        print("✅ Using Live Enhanced Calculator with multi-source data")
    except ImportError as e2:
        from enhanced_calculator_standalone import StandaloneEnhancedCalculator
        calculator = StandaloneEnhancedCalculator()
        LIVE_DATA_AVAILABLE = False
        CALCULATOR_TYPE = "standalone"
        print("⚠️  Falling back to Standalone Calculator")
        print(f"   Error: {e2}")

app = Flask(__name__)
app.secret_key = 'ai-model-calculator-secret-key'  # Change in production

def is_meta_model(model):
    """Check if a model should be categorized as 'Meta' based on naming patterns."""
    name_lower = model.name.lower()
    model_id_lower = model.model_id.lower()

    # Check for Meta/Llama patterns
    meta_patterns = [
        'llama', 'meta-llama', 'llama-2', 'llama-3', 'llama-4', 'meta llama',
        'code llama', 'codellama', 'llama2', 'llama3', 'llama4'
    ]

    return any(pattern in name_lower or pattern in model_id_lower for pattern in meta_patterns)

def get_virtual_source_breakdown(all_models):
    """Get source breakdown with virtual Meta category."""
    # Count actual sources
    source_counts = {}
    virtual_meta_count = 0

    for model in all_models:
        source = model.source.value

        # Count for virtual Meta category
        if is_meta_model(model):
            virtual_meta_count += 1

        # Count for actual source (excluding meta since we'll show virtual)
        if source != 'meta':  # Don't count actual meta source
            source_counts[source] = source_counts.get(source, 0) + 1

    # Add virtual Meta count
    if virtual_meta_count > 0:
        source_counts['meta'] = virtual_meta_count

    return source_counts

# Preset scenarios for quick selection
PRESET_SCENARIOS = {
    'customer_service': {
        'name': '🤖 Customer Service Chatbot',
        'description': 'Interactive chatbot for customer support',
        'scores': {
            'task_domain': 7, 'customization': 3, 'latency': 6, 'deployment': 6,
            'model_format': 9, 'accuracy': 6, 'context_length': 5, 'quantization': 5
        }
    },
    'mobile_classification': {
        'name': '📱 Mobile Text Classification',
        'description': 'Real-time text classification on mobile devices',
        'scores': {
            'task_domain': 2, 'customization': 2, 'latency': 9, 'deployment': 9,
            'model_format': 3, 'accuracy': 3, 'context_length': 3, 'quantization': 2
        }
    },
    'research_model': {
        'name': '🔬 Research SOTA Model',
        'description': 'Cutting-edge research with maximum performance',
        'scores': {
            'task_domain': 9, 'customization': 2, 'latency': 2, 'deployment': 2,
            'model_format': 9, 'accuracy': 10, 'context_length': 8, 'quantization': 8
        }
    },
    'web_api': {
        'name': '🌐 Production Web API',
        'description': 'Production API serving text generation',
        'scores': {
            'task_domain': 6, 'customization': 5, 'latency': 6, 'deployment': 5,
            'model_format': 6, 'accuracy': 7, 'context_length': 6, 'quantization': 5
        }
    },
    'code_assistant': {
        'name': '💻 Code Assistant',
        'description': 'AI coding assistant for developers',
        'scores': {
            'task_domain': 8, 'customization': 4, 'latency': 5, 'deployment': 6,
            'model_format': 7, 'accuracy': 8, 'context_length': 7, 'quantization': 6
        }
    }
}


@app.route('/')
def index():
    """Main calculator page."""
    return render_template('index.html',
                         dimensions=DIMENSIONS,
                         presets=PRESET_SCENARIOS)


@app.route('/calculate', methods=['POST'])
def calculate():
    """Calculate model recommendations."""
    try:
        # Get form data
        scores = {}
        enabled_dimensions = {}
        for dim_key in DIMENSIONS.keys():
            scores[dim_key] = int(request.form.get(dim_key, 5))
            # Check if dimension is enabled (checkbox checked)
            enabled_key = f"{dim_key}_enabled"
            enabled_dimensions[dim_key] = request.form.get(enabled_key, 'off') == 'on'

        # Get enabled sources
        enabled_sources_str = request.form.get('enabled_sources', '')
        enabled_sources = [s.strip() for s in enabled_sources_str.split(',') if s.strip()]

        # Calculate recommendations
        result = calculator.calculate_with_models(scores, enabled_dimensions)

        # Filter models by enabled sources
        if enabled_sources:
            filtered_recommendations = []
            for rec in result['model_recommendations']:
                if rec.model.source.value in enabled_sources:
                    filtered_recommendations.append(rec)
            result['model_recommendations'] = filtered_recommendations
            result['total_models_found'] = len(filtered_recommendations)

        # Format for JSON response
        response_data = {
            'success': True,
            'final_score': result['final_score'],
            'base_recommendation': result['base_recommendation'],
            'total_models_found': result['total_models_found'],
            'models': []
        }

        # Format model recommendations
        for rec in result['model_recommendations']:
            model_data = {
                'name': rec.model.name,
                'source': rec.model.source.value,
                'parameters': rec.model.parameters,
                'parameters_formatted': f"{rec.model.parameters:,}" if rec.model.parameters else "Unknown",
                'compatibility_score': rec.compatibility_score,
                'compatibility_level': rec.compatibility_level.value,
                'memory_fp16': rec.model.memory_gb_fp16,
                'memory_int4': rec.model.memory_gb_int4,
                'reasoning': rec.reasoning,
                'warnings': rec.warnings,
                'deployment_instructions': rec.deployment_instructions,
                'estimated_performance': rec.estimated_performance,
                'description': rec.model.description,
                'download_url': rec.model.download_url
            }
            response_data['models'].append(model_data)

        return jsonify(response_data)

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 400


@app.route('/preset/<preset_name>')
def load_preset(preset_name):
    """Load a preset scenario."""
    if preset_name in PRESET_SCENARIOS:
        preset = PRESET_SCENARIOS[preset_name]
        return jsonify({
            'success': True,
            'name': preset['name'],
            'description': preset['description'],
            'scores': preset['scores']
        })
    else:
        return jsonify({
            'success': False,
            'error': 'Preset not found'
        }), 404


@app.route('/export/csv', methods=['POST'])
def export_csv():
    """Export results as CSV."""
    try:
        data = request.get_json()

        # Create CSV content
        output = io.StringIO()
        writer = csv.writer(output)

        # Headers
        writer.writerow(['Model Name', 'Source', 'Parameters', 'Compatibility %',
                        'Level', 'Memory FP16 (GB)', 'Memory INT4 (GB)',
                        'Performance', 'Deploy Instructions'])

        # Data rows
        for model in data.get('models', []):
            writer.writerow([
                model.get('name', ''),
                model.get('source', ''),
                model.get('parameters_formatted', ''),
                f"{model.get('compatibility_score', 0) * 100:.1f}%",
                model.get('compatibility_level', ''),
                model.get('memory_fp16', 'N/A'),
                model.get('memory_int4', 'N/A'),
                model.get('estimated_performance', ''),
                model.get('deployment_instructions', '')
            ])

        # Create file response
        output.seek(0)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f'ai_model_recommendations_{timestamp}.csv'

        return send_file(
            io.BytesIO(output.getvalue().encode()),
            mimetype='text/csv',
            as_attachment=True,
            download_name=filename
        )

    except Exception as e:
        return jsonify({'error': str(e)}), 400


@app.route('/about')
def about():
    """About page with information about the calculator."""
    return render_template('about.html')


@app.route('/api/health')
def health_check():
    """Health check endpoint."""
    if LIVE_DATA_AVAILABLE:
        db_stats = calculator.get_database_status()
        models_count = db_stats.get('total_models', 0)
    else:
        models_count = len(calculator.model_matcher.model_db.local_cache)

    health_data = {
        'status': 'healthy',
        'models_loaded': models_count,
        'live_data_available': LIVE_DATA_AVAILABLE,
        'calculator_type': CALCULATOR_TYPE,
        'version': '4.1.0'
    }

    # Add Supabase-specific info if available
    if CALCULATOR_TYPE == "supabase":
        supabase_enabled = db_stats.get('supabase_enabled', False)
        health_data.update({
            'supabase_enabled': supabase_enabled,
            'storage_type': db_stats.get('storage_type', 'unknown')
        })

    return jsonify(health_data)


@app.route('/health')
def simple_health_check():
    """Simple health check endpoint for deployment platforms."""
    return jsonify({'status': 'healthy'}), 200


@app.route('/api/database/status')
def database_status():
    """Get current database status and statistics."""
    if LIVE_DATA_AVAILABLE:
        stats = calculator.get_database_status()

        # Override source breakdown with virtual Meta categorization
        if hasattr(calculator, 'model_matcher') and hasattr(calculator.model_matcher, 'model_db'):
            db = calculator.model_matcher.model_db
        elif hasattr(calculator, 'database'):
            db = calculator.database
        elif hasattr(calculator, 'db'):
            db = calculator.db
        else:
            db = None

        if db:
            try:
                all_models = db.get_all_models()
                virtual_breakdown = get_virtual_source_breakdown(all_models)
                stats['source_breakdown'] = virtual_breakdown
            except:
                pass  # Keep original breakdown if virtual fails

        return jsonify({
            'success': True,
            'stats': stats
        })
    else:
        return jsonify({
            'success': True,
            'stats': {
                'total_models': len(calculator.model_matcher.model_db.local_cache),
                'source_breakdown': {'standalone': len(calculator.model_matcher.model_db.local_cache)},
                'live_data_available': False
            }
        })


@app.route('/api/database/refresh', methods=['POST'])
def refresh_database():
    """Manually refresh model data from external sources."""
    if not LIVE_DATA_AVAILABLE:
        return jsonify({
            'success': False,
            'error': 'Live data integration not available'
        }), 400

    try:
        refresh_results = calculator.refresh_model_data()

        # Calculate total models refreshed (excluding errors array)
        total_models = sum(count for key, count in refresh_results.items()
                          if key != 'errors' and isinstance(count, int))

        return jsonify({
            'success': True,
            'refresh_results': refresh_results,
            'message': f"Refreshed {total_models} models"
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/database/refresh/<source_key>', methods=['POST'])
def refresh_single_source(source_key):
    """Refresh model data from a specific source."""
    if not LIVE_DATA_AVAILABLE:
        return jsonify({
            'success': False,
            'error': 'Live data integration not available'
        }), 400

    try:
        # Get the database instance from the calculator
        if hasattr(calculator, 'model_matcher') and hasattr(calculator.model_matcher, 'model_db'):
            db = calculator.model_matcher.model_db
        elif hasattr(calculator, 'database'):
            db = calculator.database
        elif hasattr(calculator, 'db'):
            db = calculator.db
        else:
            return jsonify({
                'success': False,
                'error': 'Database not accessible'
            }), 500

        # Refresh specific source
        results = {'errors': []}

        if source_key == 'huggingface' and hasattr(db, 'hf_integration') and db.hf_integration:
            models = db.hf_integration.fetch_popular_models(limit=100)
            for model in models:
                db._cache_model(model, 'huggingface')
            results['huggingface'] = len(models)

        elif source_key == 'ollama' and hasattr(db, 'ollama_integration') and db.ollama_integration:
            models = db.ollama_integration.fetch_available_models(limit=0)  # 0 = no limit, get all models
            for model in models:
                db._cache_model(model, 'ollama')
            results['ollama'] = len(models)

        elif source_key == 'openai' and hasattr(db, 'openai_integration') and db.openai_integration:
            models = db.openai_integration.fetch_available_models(limit=20)
            for model in models:
                db._cache_model(model, 'openai')
            results['openai'] = len(models)

        elif source_key == 'anthropic' and hasattr(db, 'anthropic_integration') and db.anthropic_integration:
            models = db.anthropic_integration.fetch_available_models(limit=20)
            for model in models:
                db._cache_model(model, 'anthropic')
            results['anthropic'] = len(models)

        elif source_key == 'google' and hasattr(db, 'google_integration') and db.google_integration:
            models = db.google_integration.fetch_available_models(limit=20)
            for model in models:
                db._cache_model(model, 'google')
            results['google'] = len(models)

        elif source_key == 'meta':
            # Virtual Meta refresh - refresh all sources that contain Meta models
            meta_count = 0

            # Refresh HuggingFace for Meta models
            if hasattr(db, 'hf_integration') and db.hf_integration:
                hf_models = db.hf_integration.fetch_popular_models(limit=200)
                meta_models = [m for m in hf_models if is_meta_model(m)]
                for model in meta_models:
                    db._cache_model(model, 'huggingface')
                meta_count += len(meta_models)

            # Refresh Ollama for Meta models
            if hasattr(db, 'ollama_integration') and db.ollama_integration:
                ollama_models = db.ollama_integration.fetch_available_models(limit=0)
                meta_models = [m for m in ollama_models if is_meta_model(m)]
                for model in meta_models:
                    db._cache_model(model, 'ollama')
                meta_count += len(meta_models)

            results['meta'] = meta_count
        else:
            return jsonify({
                'success': False,
                'error': f'Source "{source_key}" not found or not available'
            }), 404

        # Save cache
        if hasattr(db, '_save_cache'):
            db._save_cache()

        model_count = results.get(source_key, 0)
        return jsonify({
            'success': True,
            'source': source_key,
            'models_refreshed': model_count,
            'message': f"Refreshed {model_count} models from {source_key}"
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/database/models/<source_key>')
def get_source_models(source_key):
    """Get models from a specific source."""
    try:
        # Get the database instance from the calculator
        if hasattr(calculator, 'model_matcher') and hasattr(calculator.model_matcher, 'model_db'):
            db = calculator.model_matcher.model_db
        elif hasattr(calculator, 'database'):
            db = calculator.database
        elif hasattr(calculator, 'db'):
            db = calculator.db
        else:
            return jsonify({
                'success': False,
                'error': 'Database not accessible'
            }), 500

        # Get all models and filter by source (with virtual Meta support)
        all_models = db.get_all_models()
        source_models = []

        for model in all_models:
            # Handle virtual Meta filtering
            if source_key == 'meta':
                # For Meta filter, include models from any source that match Meta patterns
                if is_meta_model(model):
                    model_dict = {
                        'id': model.id,
                        'name': model.name,
                        'parameters': model.parameters,
                        'task_types': [task.value for task in model.task_types] if model.task_types else [],
                        'description': model.description,
                        'license': model.license,
                        'access_type': model.access_type,
                        'original_source': model.source.value  # Show where it really came from
                    }
                    source_models.append(model_dict)
            else:
                # Regular source filtering (exclude actual meta source since we virtualize it)
                if hasattr(model, 'source') and model.source.value == source_key and source_key != 'meta':
                    # Skip models that should be in virtual Meta category
                    if is_meta_model(model):
                        continue

                    model_dict = {
                        'id': model.id,
                        'name': model.name,
                        'parameters': model.parameters,
                        'task_types': [task.value for task in model.task_types] if model.task_types else [],
                        'description': model.description,
                        'license': model.license,
                        'access_type': model.access_type
                    }
                    source_models.append(model_dict)

        # Sort by parameters (largest first) or name if no parameters
        source_models.sort(key=lambda x: x['parameters'] or 0, reverse=True)

        return jsonify({
            'success': True,
            'source': source_key,
            'models': source_models,
            'count': len(source_models)
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/use-case/<use_case>')
def get_use_case_recommendations(use_case):
    """Get model recommendations for specific use cases."""
    try:
        if LIVE_DATA_AVAILABLE:
            result = calculator.get_use_case_recommendations(use_case, limit=8)

            # Format for JSON response
            response_data = {
                'success': True,
                'use_case': result['use_case'],
                'total_found': result['total_found'],
                'models': []
            }

            # Format model recommendations
            for rec in result['recommendations']:
                model_data = {
                    'name': rec.model.name,
                    'source': rec.model.source.value,
                    'parameters': rec.model.parameters,
                    'parameters_formatted': f"{rec.model.parameters:,}" if rec.model.parameters else "Unknown",
                    'compatibility_score': rec.compatibility_score,
                    'compatibility_level': rec.compatibility_level.value,
                    'memory_fp16': rec.model.memory_gb_fp16,
                    'memory_int4': rec.model.memory_gb_int4,
                    'reasoning': rec.reasoning,
                    'warnings': rec.warnings,
                    'deployment_instructions': rec.deployment_instructions,
                    'estimated_performance': rec.estimated_performance,
                    'description': rec.model.description,
                    'download_url': rec.model.download_url
                }
                response_data['models'].append(model_data)

            return jsonify(response_data)
        else:
            # Fallback for standalone calculator
            return jsonify({
                'success': False,
                'error': 'Use case recommendations require live data integration'
            }), 400

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 400


@app.errorhandler(404)
def not_found(error):
    """Custom 404 page."""
    return render_template('404.html'), 404


@app.route('/api/analytics/models')
def get_model_analytics():
    """Get model usage analytics from Supabase."""
    if CALCULATOR_TYPE != "supabase":
        return jsonify({
            'success': False,
            'error': 'Analytics require Supabase integration'
        }), 400

    try:
        analytics = calculator.get_model_analytics()
        return jsonify({
            'success': True,
            'analytics': analytics
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/analytics/calculations')
def get_calculation_history():
    """Get recent calculation history from Supabase."""
    if CALCULATOR_TYPE != "supabase":
        return jsonify({
            'success': False,
            'error': 'Calculation history requires Supabase integration'
        }), 400

    try:
        limit = request.args.get('limit', 10, type=int)
        history = calculator.get_calculation_history(limit=limit)
        return jsonify({
            'success': True,
            'history': history,
            'count': len(history)
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/analytics/popular')
def get_popular_models():
    """Get popular models from Supabase analytics."""
    if CALCULATOR_TYPE != "supabase":
        return jsonify({
            'success': False,
            'error': 'Popular models require Supabase integration'
        }), 400

    try:
        limit = request.args.get('limit', 10, type=int)
        popular = calculator.get_popular_models(limit=limit)
        return jsonify({
            'success': True,
            'popular_models': popular,
            'count': len(popular)
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.errorhandler(404)
def not_found(error):
    """Custom 404 page."""
    return render_template('404.html'), 404


@app.errorhandler(500)
def internal_error(error):
    """Custom 500 page."""
    return render_template('500.html'), 500


if __name__ == '__main__':
    print("🚀 Starting AI Model Calculator Web Application")
    print("=" * 50)
    print("📊 Loading model database...")

    # Verify calculator is working
    test_scores = {'task_domain': 5, 'customization': 5, 'latency': 5, 'deployment': 5,
                  'model_format': 5, 'accuracy': 5, 'context_length': 5, 'quantization': 5}
    test_result = calculator.calculate_with_models(test_scores)
    print(f"✅ Calculator ready with {test_result['total_models_found']} models")

    print("\n🌐 Starting web server...")
    print("📱 Open http://localhost:5000 in your browser")
    print("🛑 Press Ctrl+C to stop")

    app.run(debug=True, host='0.0.0.0', port=5000)