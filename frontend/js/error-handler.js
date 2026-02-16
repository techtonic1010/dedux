/**
 * Error Handler - Global error boundaries and fallback mechanisms
 */

class ErrorHandler {
    constructor() {
        this.errors = [];
        this.maxErrors = 50;
        this.setupGlobalHandlers();
    }
    
    /**
     * Setup global error handlers
     */
    setupGlobalHandlers() {
        // Catch unhandled errors
        window.addEventListener('error', (event) => {
            this.logError({
                type: 'runtime_error',
                message: event.message,
                filename: event.filename,
                line: event.lineno,
                column: event.colno,
                stack: event.error?.stack
            });
        });
        
        // Catch unhandled promise rejections
        window.addEventListener('unhandledrejection', (event) => {
            this.logError({
                type: 'promise_rejection',
                message: event.reason?.message || event.reason,
                stack: event.reason?.stack
            });
        });
    }
    
    /**
     * Log error to console and store
     */
    logError(error) {
        const errorObj = {
            ...error,
            timestamp: new Date().toISOString(),
            url: window.location.href,
            userAgent: navigator.userAgent
        };
        
        this.errors.push(errorObj);
        
        // Keep only last N errors
        if (this.errors.length > this.maxErrors) {
            this.errors.shift();
        }
        
        console.error('🔥 Error captured:', errorObj);
        
        // Send to analytics/monitoring service in production
        // this.sendToMonitoring(errorObj);
    }
    
    /**
     * Get all logged errors
     */
    getErrors() {
        return this.errors;
    }
    
    /**
     * Clear error log
     */
    clearErrors() {
        this.errors = [];
    }
    
    /**
     * Show user-friendly error message
     */
    showError(message, type = 'error') {
        const toast = document.createElement('div');
        toast.className = `fixed top-20 right-6 max-w-md p-4 rounded-xl shadow-lg z-50 animate-slide-in ${
            type === 'error' ? 'bg-red-500' : 
            type === 'warning' ? 'bg-yellow-500' : 
            'bg-blue-500'
        } text-white`;
        
        toast.innerHTML = `
            <div class="flex items-start gap-3">
                <span class="text-xl">
                    ${type === 'error' ? '❌' : type === 'warning' ? '⚠️' : 'ℹ️'}
                </span>
                <div class="flex-1">
                    <p class="font-medium">${message}</p>
                </div>
                <button onclick="this.parentElement.parentElement.remove()" class="text-white hover:text-gray-200">
                    ✕
                </button>
            </div>
        `;
        
        document.body.appendChild(toast);
        
        // Auto-remove after 5 seconds
        setTimeout(() => {
            if (toast.parentElement) {
                toast.style.animation = 'slide-out 0.3s ease-out';
                setTimeout(() => toast.remove(), 300);
            }
        }, 5000);
    }
}

// Global error handler instance
const errorHandler = new ErrorHandler();

/**
 * Safe JSON parse with fallback
 */
function safeJSONParse(str, fallback = null) {
    try {
        return JSON.parse(str);
    } catch (err) {
        console.warn('JSON parse failed:', err);
        return fallback;
    }
}

/**
 * Safe localStorage operations with error handling
 */
const SafeStorage = {
    get(key, fallback = null) {
        try {
            const value = localStorage.getItem(key);
            return value ? safeJSONParse(value, fallback) : fallback;
        } catch (err) {
            console.error('localStorage get error:', err);
            errorHandler.logError({
                type: 'storage_error',
                operation: 'get',
                key,
                message: err.message
            });
            return fallback;
        }
    },
    
    set(key, value) {
        try {
            localStorage.setItem(key, JSON.stringify(value));
            return true;
        } catch (err) {
            console.error('localStorage set error:', err);
            errorHandler.logError({
                type: 'storage_error',
                operation: 'set',
                key,
                message: err.message
            });
            
            // Check if quota exceeded
            if (err.name === 'QuotaExceededError') {
                errorHandler.showError('Storage full. Please export your data and clear old sessions.', 'warning');
            }
            return false;
        }
    },
    
    remove(key) {
        try {
            localStorage.removeItem(key);
            return true;
        } catch (err) {
            console.error('localStorage remove error:', err);
            return false;
        }
    },
    
    clear() {
        try {
            localStorage.clear();
            return true;
        } catch (err) {
            console.error('localStorage clear error:', err);
            return false;
        }
    }
};

/**
 * Retry failed operations with exponential backoff
 */
async function retryOperation(operation, maxRetries = 3, baseDelay = 1000) {
    let lastError;
    
    for (let attempt = 0; attempt < maxRetries; attempt++) {
        try {
            return await operation();
        } catch (err) {
            lastError = err;
            console.warn(`Attempt ${attempt + 1} failed:`, err.message);
            
            if (attempt < maxRetries - 1) {
                const delay = baseDelay * Math.pow(2, attempt);
                await new Promise(resolve => setTimeout(resolve, delay));
            }
        }
    }
    
    throw lastError;
}

/**
 * Check browser compatibility
 */
function checkBrowserCompatibility() {
    const required = {
        localStorage: typeof localStorage !== 'undefined',
        fetch: typeof fetch !== 'undefined',
        promise: typeof Promise !== 'undefined',
        arrow: (() => true)() === true,
        spread: (() => { try { return [...[1,2]].length === 2; } catch(e) { return false; } })(),
        async: typeof (async () => {})() !== 'undefined',
        intersectionObserver: typeof IntersectionObserver !== 'undefined'
    };
    
    const missing = Object.keys(required).filter(key => !required[key]);
    
    if (missing.length > 0) {
        console.error('❌ Unsupported browser features:', missing);
        errorHandler.showError(
            `Your browser is not fully supported. Missing features: ${missing.join(', ')}. Please upgrade to a modern browser.`,
            'error'
        );
        return false;
    }
    
    console.log('✅ Browser compatibility check passed');
    return true;
}

/**
 * Validate data integrity
 */
function validateDataIntegrity() {
    const sessionId = localStorage.getItem('session_id');
    const incomeData = SafeStorage.get('income_data');
    
    // Check for corrupted data
    if (incomeData && typeof incomeData !== 'object') {
        console.warn('Corrupted income data detected, clearing...');
        SafeStorage.remove('income_data');
    }
    
    // Validate session ID format
    if (sessionId && !/^[a-z0-9\-]{20,}$/.test(sessionId)) {
        console.warn('Invalid session ID format, regenerating...');
        SafeStorage.remove('session_id');
    }
}

/**
 * Empty state helper
 */
function renderEmptyState(message, icon = '📭', actionText = null, actionFn = null) {
    return `
        <div class="flex flex-col items-center justify-center py-16 text-center">
            <div class="text-6xl mb-4">${icon}</div>
            <p class="text-lg text-text-muted mb-2">${message}</p>
            ${actionText && actionFn ? `
                <button onclick="${actionFn}" class="btn btn-primary mt-4">
                    ${actionText}
                </button>
            ` : ''}
        </div>
    `;
}

/**
 * Network status detector
 */
class NetworkDetector {
    constructor() {
        this.isOnline = navigator.onLine;
        this.setupListeners();
    }
    
    setupListeners() {
        window.addEventListener('online', () => {
            this.isOnline = true;
            errorHandler.showError('Connection restored', 'info');
            console.log('📡 Back online');
        });
        
        window.addEventListener('offline', () => {
            this.isOnline = false;
            errorHandler.showError('No internet connection. Some features may not work.', 'warning');
            console.log('📡 Offline mode');
        });
    }
    
    check() {
        return this.isOnline;
    }
}

const networkDetector = new NetworkDetector();

/**
 * Initialize error handling on page load
 */
document.addEventListener('DOMContentLoaded', () => {
    // Check browser compatibility
    checkBrowserCompatibility();
    
    // Validate data integrity
    validateDataIntegrity();
    
    // Add CSS for animations
    const style = document.createElement('style');
    style.textContent = `
        @keyframes slide-in {
            from {
                transform: translateX(100%);
                opacity: 0;
            }
            to {
                transform: translateX(0);
                opacity: 1;
            }
        }
        
        @keyframes slide-out {
            from {
                transform: translateX(0);
                opacity: 1;
            }
            to {
                transform: translateX(100%);
                opacity: 0;
            }
        }
        
        .animate-slide-in {
            animation: slide-in 0.3s ease-out;
        }
    `;
    document.head.appendChild(style);
});
