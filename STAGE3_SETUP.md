# Stage 3 Setup Guide - Multi-Source Model Recommendations

## Quick Start (No Dependencies)

The easiest way to try Stage 3 is with the standalone version:

```bash
# Works immediately - no installation needed!
python3 enhanced_calculator_standalone.py
```

This gives you **real model recommendations** from multiple sources without requiring any external libraries.

## Full Setup (All Features)

For the complete Stage 3 experience with HuggingFace integration and Supabase:

### 1. Install Dependencies

```bash
# Activate your virtual environment first
source model_calc_env/bin/activate

# Install Stage 3 dependencies
pip install supabase huggingface_hub python-dotenv
```

### 2. Test Functionality

```bash
# Test without Supabase (uses local database)
python3 test_stage3_offline.py

# Test enhanced calculator with real recommendations
python3 enhanced_calculator_standalone.py

# Test individual model sources
python3 model_database_standalone.py
```

### 3. Optional: Full Database Setup

If you want to use Supabase for storing calculations and user sessions:

```bash
# Create Supabase project at https://app.supabase.com
# Copy your project URL and anon key

# Set up environment
cp .env.template .env
# Edit .env with your Supabase credentials

# Initialize database
python3 database/supabase_setup.py

# Test full enhanced calculator
python3 enhanced_calculator.py
```

## What's New in Stage 3

### Real Model Recommendations

**Before (Stage 2)**: "Recommended: 7B parameter model"

**After (Stage 3)**:
```
⭐ TOP CHOICE:
   🦙 Mistral 7B
   Parameters: 7,000,000,000 | 2.0GB INT4
   Match: 95% (excellent)
   Deploy: ollama pull mistral | ollama run mistral
```

### Multi-Source Database

- **🦙 Ollama**: 17+ models optimized for local deployment
- **🤗 HuggingFace**: Popular models with auto parameter detection
- **🤖 API Models**: OpenAI GPT, Anthropic Claude, Google Gemini
- **📘 Meta Models**: LLaMA variants with memory specifications

### Intelligent Matching

- **Compatibility scoring** based on 4 factors
- **Deployment instructions** for each recommendation
- **Memory requirements** in multiple formats (FP16, INT8, INT4)
- **Performance estimates** and warnings

### Database Options

- **Standalone**: Works offline with curated model database
- **HuggingFace**: Fetches latest popular models from HF Hub
- **Supabase**: Full database with user sessions and analytics

## File Structure

```
Stage 3 Files:
├── enhanced_calculator_standalone.py    # Main enhanced calculator (no deps)
├── model_database_standalone.py         # Standalone model database
├── enhanced_calculator.py               # Full enhanced calculator
├── model_database.py                    # Full model database
├── model_matcher.py                     # Intelligent matching engine
├── database/
│   └── supabase_setup.py               # Database setup
└── model_sources/
    ├── huggingface_integration.py      # HF Hub integration
    └── ollama_integration.py           # Ollama registry
```

## Testing

```bash
# Test all functionality
python3 enhanced_calculator_standalone.py

# Test specific components
python3 model_database_standalone.py

# Test with different scenarios
python3 enhanced_calculator_standalone.py
```

## Troubleshooting

### "No module named 'supabase'"
Use the standalone version: `python3 enhanced_calculator_standalone.py`

### "No module named 'huggingface_hub'"
Install with: `pip install huggingface_hub` or use standalone version

### Models not loading
The standalone version includes 11 curated models and works offline

## Next Steps

- **Stage 4**: Web application interface
- **Stage 5**: LLM chatbot integration
- **Stage 6**: Production features + hardware recommendations

---

🎉 **Stage 3 Complete!** You now have intelligent model recommendations with real, actionable suggestions!