// AI Model Calculator - Frontend JavaScript

class ModelCalculator {
    constructor() {
        this.currentResults = null;
        this.liveDataAvailable = false;

        // Dimension descriptive data
        this.dimensionData = {
            'task_domain': {
                1: 'Simple Classification',
                2: 'Simple Classification',
                3: 'Advanced Classification',
                4: 'Advanced Classification',
                5: 'Generation/Translation',
                6: 'Generation/Translation',
                7: 'Complex Generation',
                8: 'Complex Generation',
                9: 'Cutting-edge AI',
                10: 'Cutting-edge AI'
            },
            'customization': {
                1: 'Use as-is',
                2: 'Use as-is',
                3: 'Prompt engineering',
                4: 'Prompt engineering',
                5: 'Light fine-tuning',
                6: 'Light fine-tuning',
                7: 'Heavy fine-tuning',
                8: 'Heavy fine-tuning',
                9: 'Training from scratch',
                10: 'Training from scratch'
            },
            'latency': {
                1: 'Batch/Offline (>10s)',
                2: 'Batch/Offline (>10s)',
                3: 'Slow Interactive (1-10s)',
                4: 'Slow Interactive (1-10s)',
                5: 'Interactive (200ms-1s)',
                6: 'Interactive (200ms-1s)',
                7: 'Near Real-time (50-200ms)',
                8: 'Near Real-time (50-200ms)',
                9: 'Real-time (<50ms)',
                10: 'Real-time (<50ms)'
            },
            'deployment': {
                1: 'Multi-node cluster',
                2: 'Multi-node cluster',
                3: 'Multi-GPU server',
                4: 'Multi-GPU server',
                5: 'Single GPU server',
                6: 'Single GPU server',
                7: 'Workstation/Desktop',
                8: 'Workstation/Desktop',
                9: 'Mobile/Edge/Embedded',
                10: 'Mobile/Edge/Embedded'
            },
            'model_format': {
                1: 'GGUF Q2-Q3 (~95% quality)',
                2: 'GGUF Q2-Q3 (~95% quality)',
                3: 'GGUF Q4-Q5 (~99% quality)',
                4: 'GGUF Q4-Q5 (~99% quality)',
                5: 'GGUF Q6-Q8 (~99.5% quality)',
                6: 'GGUF Q6-Q8 (~99.5% quality)',
                7: 'MLX Quantized (~99% quality)',
                8: 'MLX Quantized (~99% quality)',
                9: 'Native GPU (100% quality)',
                10: 'Native GPU (100% quality)'
            },
            'accuracy': {
                1: 'Prototype/Demo (70-80%)',
                2: 'Prototype/Demo (70-80%)',
                3: 'MVP (80-85%)',
                4: 'MVP (80-85%)',
                5: 'Production (85-90%)',
                6: 'Production (85-90%)',
                7: 'Competitive (90-95%)',
                8: 'Competitive (90-95%)',
                9: 'SOTA/Research (>95%)',
                10: 'SOTA/Research (>95%)'
            },
            'context_length': {
                1: 'Tiny (<512 tokens)',
                2: 'Tiny (<512 tokens)',
                3: 'Small (512-2K tokens)',
                4: 'Small (512-2K tokens)',
                5: 'Medium (2K-8K tokens)',
                6: 'Medium (2K-8K tokens)',
                7: 'Large (8K-32K tokens)',
                8: 'Large (8K-32K tokens)',
                9: 'Extreme (32K-128K tokens)',
                10: 'Extreme (32K-128K tokens)'
            },
            'quantization': {
                1: 'INT4 acceptable',
                2: 'INT4 acceptable',
                3: 'INT8 acceptable',
                4: 'INT8 acceptable',
                5: 'FP16 minimum',
                6: 'FP16 minimum',
                7: 'FP32 required',
                8: 'FP32 required',
                9: 'FP32 + extras',
                10: 'FP32 + extras'
            }
        };

        // Dimension explanations
        this.dimensionExplanations = {
            'task_domain': {
                'title': 'Task Domain Complexity',
                'explanation': 'This dimension determines the complexity of AI tasks you need to perform, which is the primary driver of model size requirements.',
                'examples': [
                    '<strong>Simple Classification (1-2):</strong> Binary classification, sentiment analysis, spam detection',
                    '<strong>Advanced Classification (3-4):</strong> Multi-class classification, named entity recognition, object detection',
                    '<strong>Generation/Translation (5-6):</strong> Machine translation, text summarization, basic text generation',
                    '<strong>Complex Generation (7-8):</strong> Conversational AI, code generation, creative writing',
                    '<strong>Cutting-edge AI (9-10):</strong> AGI-like tasks, multimodal AI, complex reasoning'
                ]
            },
            'customization': {
                'title': 'Customization Needs',
                'explanation': 'This determines how much you need to adapt the model to your specific use case, which affects training infrastructure requirements.',
                'examples': [
                    '<strong>Use as-is (1-2):</strong> Use pre-trained models without any changes',
                    '<strong>Prompt Engineering (3-4):</strong> Few-shot learning with examples in prompts',
                    '<strong>Light Fine-tuning (5-6):</strong> LoRA/PEFT training with 100-10K examples',
                    '<strong>Heavy Fine-tuning (7-8):</strong> Full fine-tuning with 10K-1M examples',
                    '<strong>Training from Scratch (9-10):</strong> Custom model training with >1M examples'
                ]
            },
            'latency': {
                'title': 'Latency Requirements',
                'explanation': 'How fast you need the model to respond, which is critical for deployment and user experience.',
                'examples': [
                    '<strong>Batch/Offline (1-2):</strong> Processing can take >10 seconds',
                    '<strong>Slow Interactive (3-4):</strong> Response time 1-10 seconds acceptable',
                    '<strong>Interactive (5-6):</strong> Response time 200ms-1s for good UX',
                    '<strong>Near Real-time (7-8):</strong> Response time 50-200ms required',
                    '<strong>Real-time (9-10):</strong> Response time <50ms critical'
                ]
            },
            'deployment': {
                'title': 'Deployment Environment',
                'explanation': 'Where you plan to run the model, which creates hard constraints on maximum possible model size.',
                'examples': [
                    '<strong>Multi-node Cluster (1-2):</strong> Unlimited resources, any model size',
                    '<strong>Multi-GPU Server (3-4):</strong> High-end data center, up to 175B parameters',
                    '<strong>Single GPU Server (5-6):</strong> Standard data center, up to 70B parameters',
                    '<strong>Workstation/Desktop (7-8):</strong> Consumer hardware, up to 13B parameters',
                    '<strong>Mobile/Edge/Embedded (9-10):</strong> Severely limited, up to 500M parameters'
                ]
            },
            'model_format': {
                'title': 'Model Format/Runtime',
                'explanation': 'The format and precision you\'re willing to use, which can reduce memory requirements by 10× or more.',
                'examples': [
                    '<strong>GGUF Q2-Q3 (1-2):</strong> Highest compression, ~95% quality, 8-12% original size',
                    '<strong>GGUF Q4-Q5 (3-4):</strong> Good compression, ~99% quality, 16-20% original size',
                    '<strong>GGUF Q6-Q8 (5-6):</strong> Light compression, ~99.5% quality, 24-32% original size',
                    '<strong>MLX Quantized (7-8):</strong> Apple Silicon optimized, 16-32% original size',
                    '<strong>Native GPU (9-10):</strong> Full precision, 100% quality, no compression'
                ]
            },
            'accuracy': {
                'title': 'Accuracy Requirements',
                'explanation': 'How accurate the model needs to be for your use case, which fine-tunes size within task requirements.',
                'examples': [
                    '<strong>Prototype/Demo (1-2):</strong> 70-80% accuracy, smallest viable model',
                    '<strong>MVP (3-4):</strong> 80-85% accuracy, balanced size approach',
                    '<strong>Production (5-6):</strong> 85-90% accuracy, standard size models',
                    '<strong>Competitive (7-8):</strong> 90-95% accuracy, larger models preferred',
                    '<strong>SOTA/Research (9-10):</strong> >95% accuracy, largest available models'
                ]
            },
            'context_length': {
                'title': 'Context/Sequence Length',
                'explanation': 'How much text the model needs to process at once, which directly impacts memory scaling.',
                'examples': [
                    '<strong>Tiny (1-2):</strong> <512 tokens, minimal memory impact',
                    '<strong>Small (3-4):</strong> 512-2K tokens, slight memory increase',
                    '<strong>Medium (5-6):</strong> 2K-8K tokens, moderate memory impact',
                    '<strong>Large (7-8):</strong> 8K-32K tokens, significant memory increase',
                    '<strong>Extreme (9-10):</strong> 32K-128K tokens, doubles memory requirements'
                ]
            },
            'quantization': {
                'title': 'Quantization Flexibility',
                'explanation': 'How much precision reduction you\'re willing to accept as the final optimization for size reduction.',
                'examples': [
                    '<strong>INT4 Acceptable (1-2):</strong> 4-bit precision, 12.5% original size',
                    '<strong>INT8 Acceptable (3-4):</strong> 8-bit precision, 25% original size',
                    '<strong>FP16 Minimum (5-6):</strong> Half precision, 50% original size',
                    '<strong>FP32 Required (7-8):</strong> Full precision, no size reduction',
                    '<strong>FP32 + Extras (9-10):</strong> Extended precision, 120% original size'
                ]
            }
        };

        this.initializeEventListeners();
        this.updateSliderValues();
        this.initializeSourceManagement();
        this.loadDatabaseStatus();
    }

    initializeEventListeners() {
        // Slider value updates
        document.querySelectorAll('.dimension-slider').forEach(slider => {
            slider.addEventListener('input', (e) => {
                this.updateSliderValue(e.target);
                this.updateSliderBackground(e.target);
            });
        });

        // Dimension enable/disable checkboxes
        document.querySelectorAll('.dimension-toggle').forEach(checkbox => {
            checkbox.addEventListener('change', (e) => {
                this.toggleDimension(e.target);
            });
        });

        // Dimension info buttons
        document.querySelectorAll('.dimension-info-btn').forEach(btn => {
            btn.addEventListener('click', (e) => {
                const dimensionKey = e.currentTarget.getAttribute('data-dimension');
                this.showDimensionInfo(dimensionKey);
            });
        });

        // Form submission
        const form = document.getElementById('calculatorForm');
        if (form) {
            form.addEventListener('submit', (e) => {
                e.preventDefault();
                this.calculateResults();
            });
        }

        // Preset buttons
        document.querySelectorAll('.preset-btn').forEach(btn => {
            btn.addEventListener('click', (e) => {
                e.preventDefault();
                const presetName = e.target.getAttribute('data-preset');
                this.loadPreset(presetName);
            });
        });

        // Export button
        const exportBtn = document.getElementById('exportBtn');
        if (exportBtn) {
            exportBtn.addEventListener('click', () => {
                this.exportResults();
            });
        }

        // Use case buttons
        document.querySelectorAll('.use-case-btn').forEach(btn => {
            btn.addEventListener('click', (e) => {
                e.preventDefault();
                const useCase = e.target.getAttribute('data-use-case');
                this.loadUseCaseRecommendations(useCase);
            });
        });
    }

    updateSliderValue(slider) {
        const dimensionKey = slider.getAttribute('data-dimension');
        const value = parseInt(slider.value);
        const descriptionElement = document.getElementById(slider.id + '-description');

        if (descriptionElement && this.dimensionData[dimensionKey]) {
            const description = this.dimensionData[dimensionKey][value];
            descriptionElement.textContent = description;
            descriptionElement.classList.add('value-update');
            setTimeout(() => {
                descriptionElement.classList.remove('value-update');
            }, 300);
        }
    }

    updateSliderBackground(slider) {
        const value = (slider.value - slider.min) / (slider.max - slider.min);
        const percentage = value * 100;
        slider.style.background = `linear-gradient(to right, #0d6efd 0%, #0d6efd ${percentage}%, #e9ecef ${percentage}%, #e9ecef 100%)`;
    }

    updateSliderValues() {
        document.querySelectorAll('.dimension-slider').forEach(slider => {
            this.updateSliderValue(slider);
            this.updateSliderBackground(slider);
        });
        this.updateWeightDisplay();
    }

    toggleDimension(checkbox) {
        const dimensionKey = checkbox.getAttribute('data-dimension');
        const dimensionContainer = checkbox.closest('.dimension-container');
        const dimensionControls = dimensionContainer.querySelector('.dimension-controls');
        const slider = dimensionContainer.querySelector('.dimension-slider');

        if (checkbox.checked) {
            // Enable dimension
            dimensionContainer.classList.remove('disabled');
            dimensionControls.style.pointerEvents = '';
            slider.disabled = false;
        } else {
            // Disable dimension
            dimensionContainer.classList.add('disabled');
            dimensionControls.style.pointerEvents = 'none';
            slider.disabled = true;
        }

        // Update weight display with redistribution
        this.updateWeightDisplay();
    }

    updateWeightDisplay() {
        // Get original weights (you'll need to define these or fetch from server)
        const originalWeights = {
            'task_domain': 0.25,
            'customization': 0.15,
            'latency': 0.15,
            'deployment': 0.15,
            'model_format': 0.10,
            'accuracy': 0.10,
            'context_length': 0.05,
            'quantization': 0.05
        };

        // Get enabled dimensions
        const enabledDimensions = {};
        let totalEnabledWeight = 0;

        document.querySelectorAll('.dimension-toggle').forEach(checkbox => {
            const dimensionKey = checkbox.getAttribute('data-dimension');
            const isEnabled = checkbox.checked;
            enabledDimensions[dimensionKey] = isEnabled;

            if (isEnabled) {
                totalEnabledWeight += originalWeights[dimensionKey] || 0;
            }
        });

        // Calculate adjusted weights and update display
        document.querySelectorAll('.dimension-weight').forEach(weightElement => {
            const dimensionKey = weightElement.getAttribute('data-dimension');
            const isEnabled = enabledDimensions[dimensionKey];
            const originalWeight = originalWeights[dimensionKey] || 0;

            if (totalEnabledWeight > 0 && isEnabled) {
                const adjustedWeight = originalWeight / totalEnabledWeight;
                weightElement.textContent = `${(adjustedWeight * 100).toFixed(1)}%`;

                // Add animation if weight changed significantly
                if (Math.abs(adjustedWeight - originalWeight) > 0.01) {
                    weightElement.classList.add('weight-updated');
                    setTimeout(() => {
                        weightElement.classList.remove('weight-updated');
                    }, 500);
                }
            } else if (!isEnabled) {
                weightElement.textContent = '0.0%';
            } else {
                weightElement.textContent = `${(originalWeight * 100).toFixed(1)}%`;
            }
        });
    }

    showDimensionInfo(dimensionKey) {
        const info = this.dimensionExplanations[dimensionKey];
        if (!info) return;

        // Update modal title
        document.getElementById('dimensionInfoTitle').textContent = info.title;

        // Update modal content
        const content = document.getElementById('dimensionInfoContent');
        let html = `
            <p class="lead">${info.explanation}</p>
            <h6 class="mt-4 mb-3">Scoring Guide:</h6>
            <ul class="list-unstyled">
        `;

        info.examples.forEach(example => {
            html += `<li class="mb-2">${example}</li>`;
        });

        html += `
            </ul>
            <div class="alert alert-info mt-3">
                <small><strong>Tip:</strong> Higher scores generally require larger, more capable models, while lower scores allow for smaller, more efficient models.</small>
            </div>
        `;

        content.innerHTML = html;
    }

    initializeSourceManagement() {
        const sourceInfo = {
            'huggingface': { emoji: '🤗', name: 'Hugging Face', description: 'Open-source models from the community' },
            'ollama': { emoji: '🦙', name: 'Ollama', description: 'Local deployment optimized models' },
            'openai': { emoji: '🤖', name: 'OpenAI', description: 'GPT models and API services' },
            'anthropic': { emoji: '🔹', name: 'Anthropic', description: 'Claude models and services' },
            'google': { emoji: '🌐', name: 'Google', description: 'Gemini and PaLM models' },
            'meta': { emoji: '📘', name: 'Meta', description: 'LLaMA and other Meta models' },
            'standalone': { emoji: '📦', name: 'Local Database', description: 'Curated local model database' }
        };

        const container = document.getElementById('sourceManagement');
        this.updateSourceManagement(sourceInfo);

        // Add event listeners to source filter checkboxes
        document.addEventListener('change', (e) => {
            if (e.target.classList.contains('source-filter')) {
                this.updateSourceFilters();
            }
        });
    }

    updateSourceManagement(sourceInfo, stats = null) {
        const container = document.getElementById('sourceManagement');
        let html = '';

        Object.entries(sourceInfo).forEach(([sourceKey, info]) => {
            const count = stats?.source_breakdown?.[sourceKey] || 0;
            const isLive = stats?.live_data_available !== false;

            // Status badge
            let badgeClass = 'bg-secondary';
            let statusText = 'Unknown';

            if (count > 0) {
                badgeClass = 'bg-success';
                statusText = `${count} models`;
            } else if (isLive) {
                badgeClass = 'bg-warning text-dark';
                statusText = 'No data';
            }

            html += `
                <div class="row align-items-center mb-2 p-2 border rounded">
                    <div class="col-1">
                        <input class="form-check-input source-filter"
                               type="checkbox"
                               id="source-${sourceKey}"
                               data-source="${sourceKey}"
                               checked>
                    </div>
                    <div class="col-5">
                        <div class="d-flex align-items-center">
                            <span class="me-2" style="font-size: 1.2em">${info.emoji}</span>
                            <div>
                                <strong>${info.name}</strong>
                                <br>
                                <small class="text-muted">${info.description}</small>
                            </div>
                        </div>
                    </div>
                    <div class="col-2">
                        <span class="badge ${badgeClass}" data-source-badge="${sourceKey}">
                            ${statusText}
                        </span>
                    </div>
                    <div class="col-4">
                        <div class="btn-group btn-group-sm" role="group">
                            <button type="button"
                                    class="btn btn-outline-info"
                                    onclick="viewSourceModels('${sourceKey}')"
                                    title="View models from ${info.name}"
                                    ${count === 0 ? 'disabled' : ''}>
                                <i class="bi bi-list"></i> View
                            </button>
                            <button type="button"
                                    class="btn btn-outline-secondary"
                                    onclick="refreshSingleSource('${sourceKey}')"
                                    title="Refresh ${info.name}">
                                <i class="bi bi-arrow-clockwise"></i>
                            </button>
                        </div>
                    </div>
                </div>
            `;
        });

        container.innerHTML = html;
    }

    updateSourceFilters() {
        // Optional: Add visual feedback or update counts
        // This method can be expanded to show real-time filtering effects
    }

    getEnabledSources() {
        const enabledSources = [];
        document.querySelectorAll('.source-filter:checked').forEach(checkbox => {
            enabledSources.push(checkbox.getAttribute('data-source'));
        });
        return enabledSources;
    }

    async loadPreset(presetName) {
        try {
            const response = await fetch(`/preset/${presetName}`);
            const data = await response.json();

            if (data.success) {
                // First, enable all dimensions by default for presets
                document.querySelectorAll('.dimension-toggle').forEach(checkbox => {
                    checkbox.checked = true;
                    this.toggleDimension(checkbox);
                });

                // Update sliders
                Object.entries(data.scores).forEach(([dimension, value]) => {
                    const slider = document.getElementById(dimension);
                    if (slider) {
                        slider.value = value;
                        this.updateSliderValue(slider);
                        this.updateSliderBackground(slider);
                    }
                });

                // Update weight display
                this.updateWeightDisplay();

                // Show success message
                this.showToast(`Loaded preset: ${data.name}`, 'success');
            } else {
                this.showToast('Failed to load preset', 'error');
            }
        } catch (error) {
            console.error('Error loading preset:', error);
            this.showToast('Error loading preset', 'error');
        }
    }

    async calculateResults() {
        // Show loading modal
        const modal = new bootstrap.Modal(document.getElementById('resultsModal'));
        modal.show();

        try {
            // Collect form data
            const formData = new FormData();

            // Add slider values
            document.querySelectorAll('.dimension-slider').forEach(slider => {
                formData.append(slider.name, slider.value);
            });

            // Add checkbox states for enabled/disabled dimensions
            document.querySelectorAll('.dimension-toggle').forEach(checkbox => {
                const dimensionKey = checkbox.getAttribute('data-dimension');
                const enabledKey = `${dimensionKey}_enabled`;
                formData.append(enabledKey, checkbox.checked ? 'on' : 'off');
            });

            // Add enabled sources
            const enabledSources = this.getEnabledSources();
            formData.append('enabled_sources', enabledSources.join(','));

            // Send calculation request
            const response = await fetch('/calculate', {
                method: 'POST',
                body: formData
            });

            const data = await response.json();

            if (data.success) {
                this.currentResults = data;
                this.displayResults(data);
            } else {
                this.displayError(data.error);
            }
        } catch (error) {
            console.error('Calculation error:', error);
            this.displayError('Failed to calculate results. Please try again.');
        }
    }

    displayResults(data) {
        const resultsContent = document.getElementById('resultsContent');
        const exportBtn = document.getElementById('exportBtn');

        let html = `
            <div class="row mb-4">
                <div class="col-md-6">
                    <div class="card bg-primary text-white">
                        <div class="card-body text-center">
                            <h3 class="mb-0">${data.final_score.toFixed(1)}/100</h3>
                            <p class="mb-0">Your Compatibility Score</p>
                        </div>
                    </div>
                </div>
                <div class="col-md-6">
                    <div class="card bg-info text-white">
                        <div class="card-body text-center">
                            <h3 class="mb-0">${data.total_models_found}</h3>
                            <p class="mb-0">Models Found</p>
                        </div>
                    </div>
                </div>
            </div>

            <div class="alert alert-info">
                <h6><i class="bi bi-lightbulb"></i> General Recommendation</h6>
                <p class="mb-0">${data.base_recommendation.params} - ${data.base_recommendation.description}</p>
            </div>
        `;

        if (data.models && data.models.length > 0) {
            html += '<h5 class="mb-3"><i class="bi bi-trophy"></i> Specific Model Recommendations</h5>';

            data.models.forEach((model, index) => {
                const isTopChoice = index === 0;
                const isExcellent = model.compatibility_level === 'excellent';

                let cardClass = 'model-card';
                let badgeClass = 'bg-secondary';
                let icon = '📦';

                if (isTopChoice) {
                    cardClass += ' top-choice';
                    badgeClass = 'bg-success';
                    icon = '⭐';
                } else if (isExcellent) {
                    cardClass += ' excellent';
                    badgeClass = 'bg-info';
                    icon = '🌟';
                }

                // Source icons
                const sourceIcons = {
                    'huggingface': '🤗',
                    'ollama': '🦙',
                    'openai': '🤖',
                    'anthropic': '🔹',
                    'google': '🌐',
                    'meta': '📘'
                };

                const sourceIcon = sourceIcons[model.source] || '📦';

                html += `
                    <div class="${cardClass}">
                        <div class="card-body">
                            <div class="row">
                                <div class="col-md-8">
                                    <h6 class="card-title">
                                        ${icon} ${sourceIcon} ${model.name}
                                        <span class="badge ${badgeClass} ms-2">${model.compatibility_level.toUpperCase()}</span>
                                    </h6>
                                    <p class="text-muted small mb-2">${model.description || 'AI model for various tasks'}</p>

                                    <div class="row text-small">
                                        <div class="col-sm-6">
                                            <strong>Parameters:</strong> ${model.parameters_formatted}<br>
                                            <strong>Source:</strong> ${model.source}
                                        </div>
                                        <div class="col-sm-6">
                                            <strong>Memory (FP16):</strong> ${model.memory_fp16 || 'N/A'} GB<br>
                                            <strong>Memory (INT4):</strong> ${model.memory_int4 || 'N/A'} GB
                                        </div>
                                    </div>

                                    ${model.deployment_instructions ? `
                                        <div class="deployment-instructions mt-2">
                                            <strong>Deploy:</strong> ${model.deployment_instructions}
                                        </div>
                                    ` : ''}

                                    ${model.reasoning && model.reasoning.length > 0 ? `
                                        <div class="mt-2">
                                            <small class="text-success">
                                                <i class="bi bi-check-circle"></i> ${model.reasoning[0]}
                                            </small>
                                        </div>
                                    ` : ''}

                                    ${model.warnings && model.warnings.length > 0 ? `
                                        <div class="mt-1">
                                            <small class="text-warning">
                                                <i class="bi bi-exclamation-triangle"></i> ${model.warnings[0]}
                                            </small>
                                        </div>
                                    ` : ''}
                                </div>
                                <div class="col-md-4 text-center">
                                    <div class="compatibility-score compatibility-${model.compatibility_level}">
                                        ${(model.compatibility_score * 100).toFixed(1)}%
                                    </div>
                                    <small class="text-muted">Compatibility</small>
                                    <div class="mt-2">
                                        <small class="text-muted">${model.estimated_performance}</small>
                                    </div>
                                </div>
                            </div>
                        </div>
                    </div>
                `;
            });
        } else {
            html += `
                <div class="alert alert-warning">
                    <i class="bi bi-exclamation-triangle"></i>
                    No specific models found for your requirements. Try adjusting your criteria.
                </div>
            `;
        }

        resultsContent.innerHTML = html;
        exportBtn.style.display = data.models && data.models.length > 0 ? 'inline-block' : 'none';
    }

    displayError(error) {
        const resultsContent = document.getElementById('resultsContent');
        resultsContent.innerHTML = `
            <div class="alert alert-danger">
                <i class="bi bi-exclamation-triangle"></i>
                <strong>Error:</strong> ${error}
            </div>
        `;
        document.getElementById('exportBtn').style.display = 'none';
    }

    async loadDatabaseStatus() {
        try {
            const response = await fetch('/api/database/status');
            const data = await response.json();

            if (data.success) {
                this.displayDatabaseStatus(data.stats);
                this.liveDataAvailable = data.stats.live_data_available !== false;
            } else {
                this.displayDatabaseStatus({ error: 'Failed to load status' });
            }
        } catch (error) {
            console.error('Database status error:', error);
            this.displayDatabaseStatus({ error: 'Connection error' });
        }
    }

    displayDatabaseStatus(stats) {
        // Update the combined source management instead of old database status
        if (stats.error) {
            // Show error state in source management
            const sourceInfo = {
                'huggingface': { emoji: '🤗', name: 'Hugging Face', description: 'Open-source models from the community' },
                'ollama': { emoji: '🦙', name: 'Ollama', description: 'Local deployment optimized models' },
                'openai': { emoji: '🤖', name: 'OpenAI', description: 'GPT models and API services' },
                'anthropic': { emoji: '🔹', name: 'Anthropic', description: 'Claude models and services' },
                'google': { emoji: '🌐', name: 'Google', description: 'Gemini and PaLM models' },
                'meta': { emoji: '📘', name: 'Meta', description: 'LLaMA and other Meta models' },
                'standalone': { emoji: '📦', name: 'Local Database', description: 'Curated local model database' }
            };
            this.updateSourceManagement(sourceInfo, null);
            return;
        }

        // Update source management with current stats
        const sourceInfo = {
            'huggingface': { emoji: '🤗', name: 'Hugging Face', description: 'Open-source models from the community' },
            'ollama': { emoji: '🦙', name: 'Ollama', description: 'Local deployment optimized models' },
            'openai': { emoji: '🤖', name: 'OpenAI', description: 'GPT models and API services' },
            'anthropic': { emoji: '🔹', name: 'Anthropic', description: 'Claude models and services' },
            'google': { emoji: '🌐', name: 'Google', description: 'Gemini and PaLM models' },
            'meta': { emoji: '📘', name: 'Meta', description: 'LLaMA and other Meta models' },
            'standalone': { emoji: '📦', name: 'Local Database', description: 'Curated local model database' }
        };
        this.updateSourceManagement(sourceInfo, stats);
    }

    async refreshDatabase() {
        if (!this.liveDataAvailable) {
            this.showToast('Live data not available', 'info');
            return;
        }

        try {
            this.showToast('Refreshing model database...', 'info');

            // Set all badges to grey (loading state)
            this.setSourceBadgeStates('loading');

            const response = await fetch('/api/database/refresh', {
                method: 'POST'
            });

            const data = await response.json();

            if (data.success) {
                // Update badges based on refresh results
                this.updateSourceBadgesFromRefresh(data.refresh_results);
                this.showToast(data.message, 'success');

                // Reload status after a short delay to show the final state
                setTimeout(() => {
                    this.loadDatabaseStatus();
                }, 1000);
            } else {
                // Set all badges to error state
                this.setSourceBadgeStates('error');
                this.showToast('Failed to refresh database', 'error');
            }
        } catch (error) {
            console.error('Refresh error:', error);
            this.setSourceBadgeStates('error');
            this.showToast('Error refreshing database', 'error');
        }
    }

    async refreshSingleSource(sourceKey) {
        try {
            this.showToast(`Refreshing ${sourceKey}...`, 'info');

            // Set specific source badge to loading state
            const badge = document.querySelector(`[data-source-badge="${sourceKey}"]`);
            if (badge) {
                badge.className = 'badge bg-secondary';
                badge.textContent = 'Loading...';
            }

            const response = await fetch(`/api/database/refresh/${sourceKey}`, {
                method: 'POST'
            });

            const data = await response.json();

            if (data.success) {
                this.showToast(`${sourceKey} refreshed successfully`, 'success');
                // Reload status to show updated counts
                setTimeout(() => {
                    this.loadDatabaseStatus();
                }, 500);
            } else {
                if (badge) {
                    badge.className = 'badge bg-danger';
                    badge.textContent = 'Error';
                }
                this.showToast(`Failed to refresh ${sourceKey}`, 'error');
            }
        } catch (error) {
            console.error(`Refresh error for ${sourceKey}:`, error);
            const badge = document.querySelector(`[data-source-badge="${sourceKey}"]`);
            if (badge) {
                badge.className = 'badge bg-danger';
                badge.textContent = 'Error';
            }
            this.showToast(`Error refreshing ${sourceKey}`, 'error');
        }
    }

    async viewSourceModels(sourceKey) {
        try {
            // Set modal title
            const sourceInfo = {
                'huggingface': { emoji: '🤗', name: 'Hugging Face' },
                'ollama': { emoji: '🦙', name: 'Ollama' },
                'openai': { emoji: '🤖', name: 'OpenAI' },
                'anthropic': { emoji: '🔹', name: 'Anthropic' },
                'google': { emoji: '🌐', name: 'Google' },
                'meta': { emoji: '📘', name: 'Meta' },
                'standalone': { emoji: '📦', name: 'Local Database' }
            };

            const info = sourceInfo[sourceKey] || { emoji: '📦', name: sourceKey };
            document.getElementById('sourceModelsTitle').innerHTML =
                `${info.emoji} ${info.name} Models`;

            // Get modal element and ensure proper Bootstrap configuration
            const modalElement = document.getElementById('sourceModelsModal');

            // Remove aria-hidden when showing modal to fix accessibility
            modalElement.addEventListener('shown.bs.modal', function() {
                modalElement.removeAttribute('aria-hidden');
            }, { once: true });

            // Re-add aria-hidden when hiding modal
            modalElement.addEventListener('hidden.bs.modal', function() {
                modalElement.setAttribute('aria-hidden', 'true');
            }, { once: true });

            // Show modal with loading state
            const modal = new bootstrap.Modal(modalElement);
            modal.show();

            // Reset content to loading state
            document.getElementById('sourceModelsContent').innerHTML = `
                <div class="text-center">
                    <div class="spinner-border spinner-border-sm text-primary" role="status">
                        <span class="visually-hidden">Loading...</span>
                    </div>
                    <small class="text-muted d-block mt-1">Loading models...</small>
                </div>
            `;

            // Fetch models from API
            const response = await fetch(`/api/database/models/${sourceKey}`);
            const data = await response.json();

            if (data.success) {
                this.displaySourceModels(data.models, sourceKey);
            } else {
                document.getElementById('sourceModelsContent').innerHTML = `
                    <div class="alert alert-warning">
                        <i class="bi bi-exclamation-triangle"></i>
                        Failed to load models: ${data.error || 'Unknown error'}
                    </div>
                `;
            }
        } catch (error) {
            console.error(`Error loading models for ${sourceKey}:`, error);
            document.getElementById('sourceModelsContent').innerHTML = `
                <div class="alert alert-danger">
                    <i class="bi bi-exclamation-triangle"></i>
                    Error loading models: ${error.message}
                </div>
            `;
        }
    }

    displaySourceModels(models, sourceKey) {
        const content = document.getElementById('sourceModelsContent');

        if (!models || models.length === 0) {
            content.innerHTML = `
                <div class="alert alert-info">
                    <i class="bi bi-info-circle"></i>
                    No models found for this source.
                </div>
            `;
            return;
        }

        // Create table with brief model info
        let html = `
            <div class="table-responsive">
                <table class="table table-sm table-hover">
                    <thead class="table-light">
                        <tr>
                            <th>Model Name</th>
                            <th>Parameters</th>
                            <th>Tasks</th>
                        </tr>
                    </thead>
                    <tbody>
        `;

        models.forEach(model => {
            const params = model.parameters ?
                this.formatParameters(model.parameters) :
                'Unknown';

            const tasks = model.task_types ?
                model.task_types.slice(0, 2).map(task =>
                    task.replace(/-/g, ' ').replace(/\b\w/g, l => l.toUpperCase())
                ).join(', ') :
                'General';

            html += `
                <tr>
                    <td>
                        <strong>${model.name}</strong>
                        ${model.description ? `<br><small class="text-muted">${model.description.substring(0, 80)}${model.description.length > 80 ? '...' : ''}</small>` : ''}
                    </td>
                    <td>${params}</td>
                    <td><small>${tasks}</small></td>
                </tr>
            `;
        });

        html += `
                    </tbody>
                </table>
            </div>
            <div class="text-end">
                <small class="text-muted">Showing ${models.length} models</small>
            </div>
        `;

        content.innerHTML = html;
    }

    formatParameters(params) {
        if (params >= 1_000_000_000_000) {
            return `${(params / 1_000_000_000_000).toFixed(1)}T`;
        } else if (params >= 1_000_000_000) {
            return `${(params / 1_000_000_000).toFixed(1)}B`;
        } else if (params >= 1_000_000) {
            return `${(params / 1_000_000).toFixed(1)}M`;
        } else if (params >= 1_000) {
            return `${(params / 1_000).toFixed(1)}K`;
        } else {
            return params.toString();
        }
    }

    setSourceBadgeStates(state) {
        // Set all source badges to the specified state (loading, success, error)
        document.querySelectorAll('.list-group-item .badge').forEach(badge => {
            badge.className = 'badge rounded-pill';
            switch(state) {
                case 'loading':
                    badge.classList.add('bg-secondary');
                    break;
                case 'success':
                    badge.classList.add('bg-primary');
                    break;
                case 'error':
                    badge.classList.add('bg-danger');
                    break;
            }
        });
    }

    updateSourceBadgesFromRefresh(refreshResults) {
        if (!refreshResults) return;

        // Update each source badge based on refresh results
        Object.entries(refreshResults).forEach(([source, result]) => {
            // Skip the 'errors' key
            if (source === 'errors') return;

            const badge = document.querySelector(`[data-source-badge="${source}"]`);
            if (badge) {
                badge.className = 'badge rounded-pill';
                if (typeof result === 'number' && result >= 0) {
                    // Success - got some models
                    badge.classList.add('bg-success');
                    badge.textContent = result;
                } else {
                    // Error or failure
                    badge.classList.add('bg-danger');
                }
            }
        });

        // Handle errors - if there are errors, show some sources in red
        if (refreshResults.errors && refreshResults.errors.length > 0) {
            // Show error state for sources that had issues
            refreshResults.errors.forEach(error => {
                if (error.includes('HuggingFace')) {
                    const badge = document.querySelector(`[data-source-badge="huggingface"]`);
                    if (badge) {
                        badge.className = 'badge rounded-pill bg-danger';
                    }
                }
                if (error.includes('Ollama')) {
                    const badge = document.querySelector(`[data-source-badge="ollama"]`);
                    if (badge) {
                        badge.className = 'badge rounded-pill bg-danger';
                    }
                }
            });
        }
    }

    async loadUseCaseRecommendations(useCase) {
        if (!this.liveDataAvailable) {
            this.showToast('Use case recommendations require live data', 'info');
            return;
        }

        try {
            // Show loading modal
            const modal = new bootstrap.Modal(document.getElementById('resultsModal'));
            modal.show();

            const response = await fetch(`/api/use-case/${useCase}`);
            const data = await response.json();

            if (data.success) {
                this.currentResults = data;
                this.displayUseCaseResults(data);
            } else {
                this.displayError(data.error);
            }
        } catch (error) {
            console.error('Use case error:', error);
            this.displayError('Failed to load use case recommendations');
        }
    }

    displayUseCaseResults(data) {
        const resultsContent = document.getElementById('resultsContent');
        const exportBtn = document.getElementById('exportBtn');

        let html = `
            <div class="alert alert-info">
                <h6><i class="bi bi-lightning"></i> ${data.use_case.toUpperCase()} Use Case</h6>
                <p class="mb-0">Optimized recommendations for ${data.use_case} deployment scenarios</p>
            </div>

            <div class="row mb-3">
                <div class="col-12">
                    <div class="card bg-primary text-white">
                        <div class="card-body text-center">
                            <h3 class="mb-0">${data.total_found}</h3>
                            <p class="mb-0">Specialized Models Found</p>
                        </div>
                    </div>
                </div>
            </div>
        `;

        if (data.models && data.models.length > 0) {
            html += '<h5 class="mb-3"><i class="bi bi-star"></i> Recommended Models</h5>';

            data.models.forEach((model, index) => {
                const isTopChoice = index === 0;

                let cardClass = 'model-card';
                let badgeClass = 'bg-secondary';
                let icon = '📦';

                if (isTopChoice) {
                    cardClass += ' top-choice';
                    badgeClass = 'bg-success';
                    icon = '⭐';
                } else if (model.compatibility_level === 'excellent') {
                    cardClass += ' excellent';
                    badgeClass = 'bg-info';
                    icon = '🌟';
                }

                const sourceIcons = {
                    'huggingface': '🤗',
                    'ollama': '🦙',
                    'openai': '🤖',
                    'anthropic': '🔹',
                    'google': '🌐',
                    'meta': '📘'
                };

                const sourceIcon = sourceIcons[model.source] || '📦';

                html += `
                    <div class="${cardClass}">
                        <div class="card-body">
                            <div class="row">
                                <div class="col-md-8">
                                    <h6 class="card-title">
                                        ${icon} ${sourceIcon} ${model.name}
                                        <span class="badge ${badgeClass} ms-2">${model.compatibility_level.toUpperCase()}</span>
                                    </h6>
                                    <p class="text-muted small mb-2">${model.description || 'Optimized for ' + data.use_case + ' use cases'}</p>

                                    <div class="row text-small">
                                        <div class="col-sm-6">
                                            <strong>Parameters:</strong> ${model.parameters_formatted}<br>
                                            <strong>Source:</strong> ${model.source}
                                        </div>
                                        <div class="col-sm-6">
                                            <strong>Memory (FP16):</strong> ${model.memory_fp16 || 'N/A'} GB<br>
                                            <strong>Memory (INT4):</strong> ${model.memory_int4 || 'N/A'} GB
                                        </div>
                                    </div>

                                    ${model.deployment_instructions ? `
                                        <div class="deployment-instructions mt-2">
                                            <strong>Deploy:</strong> ${model.deployment_instructions}
                                        </div>
                                    ` : ''}
                                </div>
                                <div class="col-md-4 text-center">
                                    <div class="compatibility-score compatibility-${model.compatibility_level}">
                                        ${(model.compatibility_score * 100).toFixed(1)}%
                                    </div>
                                    <small class="text-muted">Compatibility</small>
                                    <div class="mt-2">
                                        <small class="text-muted">${model.estimated_performance}</small>
                                    </div>
                                </div>
                            </div>
                        </div>
                    </div>
                `;
            });
        } else {
            html += `
                <div class="alert alert-warning">
                    <i class="bi bi-exclamation-triangle"></i>
                    No specialized models found for ${data.use_case} use case.
                </div>
            `;
        }

        resultsContent.innerHTML = html;
        exportBtn.style.display = data.models && data.models.length > 0 ? 'inline-block' : 'none';
    }

    async exportResults() {
        if (!this.currentResults) {
            this.showToast('No results to export', 'error');
            return;
        }

        try {
            const response = await fetch('/export/csv', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(this.currentResults)
            });

            if (response.ok) {
                // Create download link
                const blob = await response.blob();
                const url = window.URL.createObjectURL(blob);
                const a = document.createElement('a');
                a.href = url;
                a.download = response.headers.get('Content-Disposition')?.split('filename=')[1] || 'model_recommendations.csv';
                document.body.appendChild(a);
                a.click();
                document.body.removeChild(a);
                window.URL.revokeObjectURL(url);

                this.showToast('Results exported successfully', 'success');
            } else {
                this.showToast('Failed to export results', 'error');
            }
        } catch (error) {
            console.error('Export error:', error);
            this.showToast('Error exporting results', 'error');
        }
    }

    showToast(message, type = 'info') {
        // Create toast container if it doesn't exist
        let toastContainer = document.getElementById('toastContainer');
        if (!toastContainer) {
            toastContainer = document.createElement('div');
            toastContainer.id = 'toastContainer';
            toastContainer.className = 'toast-container position-fixed top-0 end-0 p-3';
            toastContainer.style.zIndex = '9999';
            document.body.appendChild(toastContainer);
        }

        // Create toast
        const toastId = 'toast-' + Date.now();
        const bgClass = type === 'success' ? 'bg-success' : type === 'error' ? 'bg-danger' : 'bg-info';

        const toastHtml = `
            <div id="${toastId}" class="toast ${bgClass} text-white" role="alert" aria-live="assertive" aria-atomic="true">
                <div class="toast-body">
                    ${message}
                </div>
            </div>
        `;

        toastContainer.insertAdjacentHTML('beforeend', toastHtml);

        // Show toast
        const toastElement = document.getElementById(toastId);
        const toast = new bootstrap.Toast(toastElement);
        toast.show();

        // Remove toast after it's hidden
        toastElement.addEventListener('hidden.bs.toast', () => {
            toastElement.remove();
        });
    }
}

// Global functions for source management
function refreshAllSources() {
    if (window.calculator) {
        window.calculator.refreshDatabase();
    }
}

function refreshSingleSource(sourceKey) {
    if (window.calculator) {
        window.calculator.refreshSingleSource(sourceKey);
    }
}

function viewSourceModels(sourceKey) {
    if (window.calculator) {
        window.calculator.viewSourceModels(sourceKey);
    }
}

// Initialize calculator when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    window.calculator = new ModelCalculator();
});