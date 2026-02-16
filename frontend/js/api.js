/**
 * API Service - Backend Integration Layer
 * Handles all HTTP requests to FastAPI backend
 */
window.API = {
    
    // Configuration
    baseURL: 'http://localhost:8000',
    sessionId: null,
    
    // Initialize API service
    init() {
        this.sessionId = localStorage.getItem('session_id') || this.generateSessionId();
        localStorage.setItem('session_id', this.sessionId);
    },
    
    generateSessionId() {
        return 'session_' + Date.now() + '_' + Math.random().toString(36).slice(2, 11);
    },
    
    // Generic request handler with loading state
    async request(endpoint, method = 'GET', data = null, options = {}) {
        const url = `${this.baseURL}${endpoint}`;
        
        const fetchOptions = {
            method,
            headers: {
                'Content-Type': 'application/json',
                'X-Session-ID': this.sessionId
            },
            signal: options.signal // Support abort controller
        };
        
        if (data && (method === 'POST' || method === 'PUT')) {
            fetchOptions.body = JSON.stringify(data);
        }
        
        try {
        const response = await fetch(url, fetchOptions);

        // Check content-type before parsing JSON
        const contentType = response.headers.get('content-type');
        let responseData;
        
        if (contentType && contentType.includes('application/json')) {
            responseData = await response.json();
        } else {
            // If not JSON, try to read as text
            const text = await response.text();
            responseData = { detail: text || 'No response body' };
        }

        if (!response.ok) {
            // Format error with backend details
            const errorDetails = responseData?.detail || responseData || 'Unknown error';
            const errorMessage = typeof errorDetails === 'object' 
                ? JSON.stringify(errorDetails, null, 2)
                : errorDetails;
            
            const apiError = new Error(`API Error: ${errorMessage}`);
            apiError.status = response.status;
            apiError.endpoint = endpoint;
            apiError.data = responseData;
            
            throw apiError;
        }

        return responseData;

    } catch (error) {
        // Handle abort errors
        if (error.name === 'AbortError') {
            console.log(`Request cancelled [${endpoint}]`);
            throw new Error('Request cancelled');
        }
        
        // Network errors (TypeError for fetch failures)
        if (error instanceof TypeError) {
            console.error(`Network Error [${endpoint}]:`, error.message);
            throw new Error(`Network error: Unable to reach server. Please check your connection.`);
        }
        
        // If it's already an Error object, rethrow it
        if (error instanceof Error) {
            console.error(`API Error [${endpoint}]:`, error.message);
            throw error;
        }
        
        // Unknown error
        console.error(`Unknown Error [${endpoint}]:`, error);
        throw new Error(`Unexpected error: ${String(error)}`);
    }
    },
    
    // ========================================
    // Income Endpoints
    // ========================================
    
    /**
     * Submit income data
     * POST /api/income/submit
     */
    async submitIncome(incomeData) {
        return await this.request('/api/income/submit', 'POST', incomeData);
    },
    
    /**
     * Get income data for session
     * GET /api/income/{session_id}
     */
    async getIncome() {
        return await this.request(`/api/income/${this.sessionId}`, 'GET');
    },
    
    /**
     * Calculate gross total income
     * POST /api/income/calculate-gti
     */
    async calculateGTI(incomeData) {
        return await this.request('/api/income/calculate-gti', 'POST', incomeData);
    },
    
    // ========================================
    // Deductions Endpoints (Rule Engine)
    // ========================================
    
    /**
     * Submit deductions data
     * POST /api/deductions/submit
     */
    async submitDeductions(deductionsData) {
        return await this.request('/api/deductions/submit', 'POST', deductionsData);
    },
    
    /**
     * Get deductions data
     * GET /api/deductions/{session_id}
     */
    async getDeductions() {
        return await this.request(`/api/deductions/${this.sessionId}`, 'GET');
    },
    
    /**
     * Validate deduction rules
     * POST /api/deductions/validate
     */
    async validateDeductions(deductionsData) {
        return await this.request('/api/deductions/validate', 'POST', deductionsData);
    },
    
    // ========================================
    // NEW REGIME Deductions Endpoints
    // ========================================
    
    /**
     * Submit NEW REGIME deductions data
     * POST /api/deductions/new/submit
     */
    async submitNewRegimeDeductions(deductionsData) {
        return await this.request('/api/deductions/new/submit', 'POST', deductionsData);
    },
    
    /**
     * Calculate NEW REGIME taxable income (without saving)
     * POST /api/deductions/new/calculate-taxable-income
     */
    async calculateNewRegimeTaxableIncome(deductionsData) {
        return await this.request('/api/deductions/new/calculate-taxable-income', 'POST', deductionsData);
    },
    
    // ========================================
    // Strategy Questions Endpoints
    // ========================================
    
    /**
     * Get base questions (14 ML questions)
     * GET /api/questions/base
     */
    async getBaseQuestions() {
        return await this.request('/api/questions/base', 'GET');
    },
    
    /**
     * Submit base questions answers
     * POST /api/questions/base/submit
     */
    async submitBaseQuestions(payload) {
        return await this.request('/api/questions/base/submit', 'POST', payload);
    },
    
    /**
     * Get strategy-specific questions based on ML predictions
     * POST /api/questions/adaptive
     */
    async getAdaptiveQuestions(baseAnswers, incomeData, deductionsData) {
        return await this.request('/api/questions/adaptive', 'POST', {
            session_id: this.sessionId,
            base_answers: baseAnswers,
            income_data: incomeData,
            deductions_data: deductionsData
        });
    },
    
    /**
     * Submit adaptive questions answers
     * POST /api/questions/adaptive/submit
     */
    async submitAdaptiveQuestions(answers, questions) {
        // Get user_id
        const userId = localStorage.getItem('user_id') || 'user_' + Date.now();
        
        // Group answers by strategy_id
        // answers = {question_id: value}
        // questions = [{id, strategyId, ...}]
        const strategyAnswers = {};
        
        for (const [questionId, answer] of Object.entries(answers)) {
            // Find which strategy this question belongs to
            const question = questions.find(q => q.id === questionId);
            if (question && question.strategyId) {
                if (!strategyAnswers[question.strategyId]) {
                    strategyAnswers[question.strategyId] = {};
                }
                strategyAnswers[question.strategyId][questionId] = answer;
            }
        }
        
        // Construct payload - adaptive answers only
        const payload = {
            user_id: userId,
            strategy_answers: strategyAnswers
        };
        
        console.log('📤 Submitting adaptive answers (no base features):', payload);
        
        return await this.request('/api/strategies/score', 'POST', payload);
    },
    
    // ========================================
    // Tax Calculation Endpoints
    // ========================================
    
    /**
     * Calculate tax for old regime
     * POST /api/tax/calculate/old
     */
    async calculateOldRegimeTax(incomeData, deductionsData) {
        return await this.request('/api/tax/calculate/old', 'POST', {
            income: incomeData,
            deductions: deductionsData
        });
    },
    
    /**
     * Calculate tax for new regime
     * POST /api/tax/calculate/new
     */
    async calculateNewRegimeTax(incomeData) {
        return await this.request('/api/tax/calculate/new', 'POST', {
            income: incomeData
        });
    },
    
    /**
     * Compare both regimes
     * POST /api/tax/compare
     */
    async compareTaxRegimes(incomeData, deductionsData) {
        return await this.request('/api/tax/compare', 'POST', {
            income: incomeData,
            deductions: deductionsData
        });
    },
    
    // ========================================
    // Strategy Recommendations Endpoints
    // ========================================
    
    /**
     * Get ML predictions for all strategies
     * POST /api/strategies/predict
     */
    async predictStrategies(baseAnswers, adaptiveAnswers, incomeData, deductionsData) {
        return await this.request('/api/strategies/predict', 'POST', {
            session_id: this.sessionId,
            base_answers: baseAnswers,
            adaptive_answers: adaptiveAnswers,
            income_data: incomeData,
            deductions_data: deductionsData
        });
    },
    
    /**
     * Get ranked strategy recommendations
     * POST /api/recommendations/generate
     */
    async generateRecommendations(strategyIds, userContext) {
        // Clear cache to force fresh recommendations
        const cacheKey = 'recommendations_' + this.sessionId;
        apiCache.clear(cacheKey);
        
        const userId = localStorage.getItem('user_id') || 'user_' + Date.now();
        
        console.log('📤 Sending to /api/recommendations/generate:', { userId, strategyIds });
        
        const result = await this.request('/api/recommendations/generate', 'POST', {
            user_id: userId,
            strategy_ids: strategyIds,
            user_context: userContext
        });
        
        console.log('✅ Received recommendations:', result);
        
        return result;
    },
    
    /**
     * Get detailed recommendation for a specific strategy
     * GET /api/recommendations/{strategy_id}
     */
    async getStrategyDetails(strategyId) {
        return await this.request(`/api/recommendations/${strategyId}`, 'GET');
    },
    
    /**
     * Refine recommendations based on user feedback
     * POST /api/recommendations/refine
     */
    async refineRecommendations(feedback) {
        return await this.request('/api/recommendations/refine', 'POST', {
            session_id: this.sessionId,
            feedback
        });
    },
    
    // ========================================
    // Session Management
    // ========================================
    
    /**
     * Get complete session data
     * GET /api/session/{session_id}
     */
    async getSessionData() {
        return await this.request(`/api/session/${this.sessionId}`, 'GET');
    },
    
    /**
     * Clear session data
     * DELETE /api/session/{session_id}
     */
    async clearSession() {
        try {
            await this.request(`/api/session/${this.sessionId}`, 'DELETE');
        } catch (error) {
            console.warn('Session clear failed:', error);
        }
        localStorage.clear();
        this.sessionId = this.generateSessionId();
        localStorage.setItem('session_id', this.sessionId);
    },
    
    // ========================================
    // Health Check
    // ========================================
    
    /**
     * Check if backend is available
     * GET /health
     */
    async healthCheck() {
        try {
            const response = await fetch(`${this.baseURL}/health`);
            return response.ok;
        } catch (error) {
            return false;
        }
    }
};

/**
 * Loading State Manager
 * Shows/hides loading indicators during API calls with progress tracking
 */
window.LoadingManager = {
    
    activeRequests: 0,
    currentStage: 0,
    totalStages: 1,
    abortController: null,
    
    start(message = 'Loading...', stages = 1) {
        this.activeRequests++;
        this.totalStages = stages;
        this.currentStage = 0;
        this.abortController = new AbortController();
        this.showLoader(message);
    },
    
    updateProgress(stage, message) {
        this.currentStage = stage;
        const loader = document.getElementById('global-loader');
        if (loader) {
            document.getElementById('loader-message').textContent = message;
            const progressBar = document.getElementById('loader-progress-bar');
            const progressText = document.getElementById('loader-progress-text');
            if (progressBar && this.totalStages > 1) {
                const percent = Math.round((stage / this.totalStages) * 100);
                progressBar.style.width = percent + '%';
                progressText.textContent = `Stage ${stage}/${this.totalStages}`;
            }
        }
    },
    
    stop() {
        this.activeRequests = Math.max(0, this.activeRequests - 1);
        if (this.activeRequests === 0) {
            this.hideLoader();
            this.abortController = null;
        }
    },
    
    cancel() {
        if (this.abortController) {
            this.abortController.abort();
            this.activeRequests = 0;
            this.hideLoader();
        }
    },
    
    showLoader(message) {
        let loader = document.getElementById('global-loader');
        if (!loader) {
            loader = document.createElement('div');
            loader.id = 'global-loader';
            loader.className = 'fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50';
            loader.innerHTML = `
                <div class="bg-white rounded-xl p-6 shadow-2xl max-w-sm mx-4">
                    <div class="flex items-center gap-4 mb-4">
                        <div class="spinner"></div>
                        <div class="flex-1">
                            <div class="font-semibold text-text-primary" id="loader-message">${message}</div>
                            <div class="text-sm text-text-muted" id="loader-progress-text">Please wait...</div>
                        </div>
                    </div>
                    ${this.totalStages > 1 ? `
                        <div class="w-full bg-gray-200 rounded-full h-2 mb-3">
                            <div id="loader-progress-bar" class="bg-accent-blue h-2 rounded-full transition-all duration-300" style="width: 0%"></div>
                        </div>
                    ` : ''}
                    <button onclick="LoadingManager.cancel()" class="text-xs text-text-muted hover:text-red-600 underline">
                        Cancel
                    </button>
                </div>
            `;
            document.body.appendChild(loader);
        } else {
            loader.style.display = 'flex';
            const messageEl = document.getElementById('loader-message');
            if (messageEl) messageEl.textContent = message;
            const progressTextEl = document.getElementById('loader-progress-text');
            if (progressTextEl) progressTextEl.textContent = 'Please wait...';
            const progressBar = document.getElementById('loader-progress-bar');
            if (progressBar) {
                progressBar.style.width = '0%';
            }
        }
    },
    
    hideLoader() {
        const loader = document.getElementById('global-loader');
        if (loader) {
            loader.style.display = 'none';
        }
    },
    
    showRetry(error, retryCallback) {
        const loader = document.getElementById('global-loader');
        if (loader) {
            loader.innerHTML = `
                <div class="bg-white rounded-xl p-6 shadow-2xl max-w-sm mx-4">
                    <div class="text-center">
                        <div class="text-4xl mb-3">⚠️</div>
                        <h3 class="font-bold text-text-primary mb-2">Request Failed</h3>
                        <p class="text-sm text-text-muted mb-4">${error.message || 'Something went wrong'}</p>
                        <div class="flex gap-3">
                            <button onclick="LoadingManager.hideLoader()" class="btn btn-outline flex-1">
                                Cancel
                            </button>
                            <button id="retry-btn" class="btn btn-primary flex-1">
                                Retry
                            </button>
                        </div>
                    </div>
                </div>
            `;
            
            document.getElementById('retry-btn').addEventListener('click', () => {
                this.hideLoader();
                retryCallback();
            });
        }
    }
};

/**
 * API Integration Helper with retry logic
 * Wraps API calls with loading states and error handling
 */
window.withLoading = async function(apiCall, loadingMessage = 'Processing...', options = {}) {
    const { 
        stages = 1, 
        retries = 2, 
        timeout = 30000,
        showRetry = true 
    } = options;
    
    let attempt = 0;
    
    const executeWithRetry = async () => {
        attempt++;
        LoadingManager.start(loadingMessage, stages);
        
        try {
            // Set timeout
            const timeoutPromise = new Promise((_, reject) => {
                setTimeout(() => reject(new Error('Request timeout')), timeout);
            });
            
            const result = await Promise.race([apiCall(), timeoutPromise]);
            
            LoadingManager.stop();
            return result;
            
        } catch (error) {
            LoadingManager.stop();
            
            // If aborted, don't retry
            if (error.name === 'AbortError') {
                throw new Error('Request cancelled');
            }
            
            // If timeout or network error, retry
            if (attempt < retries && (error.message === 'Request timeout' || error.message.includes('fetch'))) {
                console.log(`Retry attempt ${attempt}/${retries}`);
                await new Promise(resolve => setTimeout(resolve, 1000 * attempt)); // Exponential backoff
                return executeWithRetry();
            }
            
            // Show retry UI
            if (showRetry && attempt >= retries) {
                return new Promise((resolve, reject) => {
                    LoadingManager.showRetry(error, async () => {
                        try {
                            const result = await executeWithRetry();
                            resolve(result);
                        } catch (e) {
                            reject(e);
                        }
                    });
                });
            }
            
            // Show error notification
            alert('❌ Error: ' + error.message + '\n\nPlease try again or contact support.');
            throw error;
        }
    };
    
    return executeWithRetry();
};

// Initialize API on load
API.init();
