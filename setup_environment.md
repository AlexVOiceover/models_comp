# Environment Setup Guide

## Option 1: venv (Recommended)

### Create and activate virtual environment
```bash
# Create virtual environment
python3 -m venv model_calc_env

# Activate it (Linux/Mac)
source model_calc_env/bin/activate

# Activate it (Windows)
# model_calc_env\Scripts\activate

# Verify activation (should show your env path)
which python
```

### Install dependencies
```bash
# Install all Stage 2 dependencies
pip install -r requirements.txt

# Install Jupyter kernel for this environment
python -m ipykernel install --user --name=model_calc_env --display-name="AI Model Calculator"
```

### Run the tools
```bash
# Test everything works
python3 test_stage2.py

# Start Jupyter notebook
jupyter notebook

# In Jupyter: Select kernel "AI Model Calculator" when opening the notebook
# Open: model_comparison_tool.ipynb
```

### Deactivate when done
```bash
deactivate
```

---

## Option 2: conda (If you prefer)

### Create conda environment
```bash
# Create environment with Python 3.10
conda create -n model_calc python=3.10

# Activate environment
conda activate model_calc

# Install dependencies
pip install -r requirements.txt

# Install Jupyter kernel
python -m ipykernel install --user --name=model_calc --display-name="AI Model Calculator"
```

### Run the tools
```bash
# Test functionality
python test_stage2.py

# Start Jupyter
jupyter notebook

# Select "AI Model Calculator" kernel in the notebook
```

### Deactivate
```bash
conda deactivate
```

---

## Quick Start (venv)

```bash
# One-time setup
python3 -m venv model_calc_env
source model_calc_env/bin/activate
pip install -r requirements.txt
python -m ipykernel install --user --name=model_calc_env

# Every time you want to use it
source model_calc_env/bin/activate
jupyter notebook
# Open model_comparison_tool.ipynb
# Make sure kernel is set to "AI Model Calculator"

# When done
deactivate
```

## Troubleshooting

### If Jupyter doesn't show your kernel:
```bash
# List available kernels
jupyter kernelspec list

# If your kernel is missing, reinstall it
python -m ipykernel install --user --name=model_calc_env --display-name="AI Model Calculator"
```

### If packages are missing:
```bash
# Make sure environment is activated
source model_calc_env/bin/activate

# Reinstall requirements
pip install -r requirements.txt
```

### Test everything works:
```bash
python3 test_stage2.py
```