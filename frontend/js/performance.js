/**
 * Performance Utilities
 * Debouncing, throttling, memoization, caching, lazy loading
 */

/**
 * withLoading - Execute async function with loading indicator
 * @param {Function} asyncFn - Async function to execute
 * @param {String} message - Loading message to display
 * @returns {Promise} - Result of asyncFn
 */
async function withLoading(asyncFn, message = 'Loading...') {
    // Create simple loading overlay
    const loadingDiv = document.createElement('div');
    loadingDiv.id = 'loading-overlay';
    loadingDiv.className = 'fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50';
    loadingDiv.innerHTML = `
        <div class="bg-white rounded-lg p-6 shadow-xl">
            <div class="animate-spin rounded-full h-8 w-8 border-b-2 border-accent-blue mx-auto mb-4"></div>
            <p class="text-text-primary">${message}</p>
        </div>
    `;
    document.body.appendChild(loadingDiv);
    
    try {
        const result = await asyncFn();
        return result;
    } finally {
        // Remove loading overlay
        loadingDiv.remove();
    }
}

/**
 * Debounce - Delay function execution until after wait time has elapsed since last call
 * Perfect for: search inputs, validation, auto-save
 */
function debounce(func, wait = 300) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

/**
 * Throttle - Ensure function is called at most once per wait period
 * Perfect for: scroll handlers, resize handlers, mouse move
 */
function throttle(func, wait = 100) {
    let inThrottle;
    return function(...args) {
        if (!inThrottle) {
            func.apply(this, args);
            inThrottle = true;
            setTimeout(() => inThrottle = false, wait);
        }
    };
}

/**
 * Memoize - Cache function results based on arguments
 * Perfect for: expensive calculations, pure functions
 */
function memoize(func, resolver = null) {
    const cache = new Map();
    
    return function(...args) {
        const key = resolver ? resolver(...args) : JSON.stringify(args);
        
        if (cache.has(key)) {
            return cache.get(key);
        }
        
        const result = func.apply(this, args);
        cache.set(key, result);
        return result;
    };
}

/**
 * CacheManager - Manage API response caching with TTL
 */
class CacheManager {
    constructor() {
        this.cache = new Map();
        this.defaultTTL = 5 * 60 * 1000; // 5 minutes
    }
    
    /**
     * Set cache entry with optional TTL
     */
    set(key, value, ttl = this.defaultTTL) {
        const expiresAt = Date.now() + ttl;
        this.cache.set(key, { value, expiresAt });
    }
    
    /**
     * Get cache entry if not expired
     */
    get(key) {
        const entry = this.cache.get(key);
        
        if (!entry) {
            return null;
        }
        
        if (Date.now() > entry.expiresAt) {
            this.cache.delete(key);
            return null;
        }
        
        return entry.value;
    }
    
    /**
     * Check if key exists and is valid
     */
    has(key) {
        return this.get(key) !== null;
    }
    
    /**
     * Clear specific key or all cache
     */
    clear(key = null) {
        if (key) {
            this.cache.delete(key);
        } else {
            this.cache.clear();
        }
    }
    
    /**
     * Clear expired entries
     */
    clearExpired() {
        const now = Date.now();
        for (const [key, entry] of this.cache.entries()) {
            if (now > entry.expiresAt) {
                this.cache.delete(key);
            }
        }
    }
}

// Global cache instance
const apiCache = new CacheManager();

/**
 * LazyLoader - Load images and content on demand
 */
class LazyLoader {
    constructor(options = {}) {
        this.options = {
            rootMargin: '50px',
            threshold: 0.01,
            ...options
        };
        
        this.observer = null;
        this.init();
    }
    
    init() {
        if ('IntersectionObserver' in window) {
            this.observer = new IntersectionObserver(
                this.handleIntersection.bind(this),
                this.options
            );
        }
    }
    
    handleIntersection(entries) {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                const element = entry.target;
                
                // Load image
                if (element.dataset.src) {
                    element.src = element.dataset.src;
                    element.removeAttribute('data-src');
                }
                
                // Load background image
                if (element.dataset.bg) {
                    element.style.backgroundImage = `url(${element.dataset.bg})`;
                    element.removeAttribute('data-bg');
                }
                
                // Execute callback
                if (element.dataset.callback) {
                    const callback = window[element.dataset.callback];
                    if (typeof callback === 'function') {
                        callback(element);
                    }
                }
                
                // Stop observing
                this.observer.unobserve(element);
                element.classList.add('loaded');
            }
        });
    }
    
    observe(element) {
        if (this.observer) {
            this.observer.observe(element);
        } else {
            // Fallback: load immediately
            if (element.dataset.src) {
                element.src = element.dataset.src;
            }
        }
    }
    
    observeAll(selector = '[data-src], [data-bg]') {
        const elements = document.querySelectorAll(selector);
        elements.forEach(el => this.observe(el));
    }
}

// Global lazy loader instance
const lazyLoader = new LazyLoader();

/**
 * BatchUpdater - Batch DOM updates to minimize reflows
 */
class BatchUpdater {
    constructor() {
        this.updates = [];
        this.scheduled = false;
    }
    
    add(updateFn) {
        this.updates.push(updateFn);
        this.schedule();
    }
    
    schedule() {
        if (!this.scheduled) {
            this.scheduled = true;
            requestAnimationFrame(() => this.flush());
        }
    }
    
    flush() {
        this.updates.forEach(fn => fn());
        this.updates = [];
        this.scheduled = false;
    }
}

const batchUpdater = new BatchUpdater();

/**
 * Performance Monitor - Track and log performance metrics
 */
class PerformanceMonitor {
    constructor() {
        this.metrics = new Map();
    }
    
    start(label) {
        this.metrics.set(label, performance.now());
    }
    
    end(label, log = false) {
        const start = this.metrics.get(label);
        if (!start) return null;
        
        const duration = performance.now() - start;
        this.metrics.delete(label);
        
        if (log) {
            console.log(`⏱️ ${label}: ${duration.toFixed(2)}ms`);
        }
        
        return duration;
    }
    
    measure(label, fn) {
        this.start(label);
        const result = fn();
        this.end(label, true);
        return result;
    }
    
    async measureAsync(label, fn) {
        this.start(label);
        const result = await fn();
        this.end(label, true);
        return result;
    }
}

const perfMonitor = new PerformanceMonitor();

/**
 * RequestQueue - Queue and deduplicate simultaneous requests
 */
class RequestQueue {
    constructor() {
        this.pending = new Map();
    }
    
    async add(key, requestFn) {
        // If request already pending, return existing promise
        if (this.pending.has(key)) {
            return this.pending.get(key);
        }
        
        // Create new request promise
        const promise = requestFn()
            .finally(() => this.pending.delete(key));
        
        this.pending.set(key, promise);
        return promise;
    }
    
    clear() {
        this.pending.clear();
    }
}

const requestQueue = new RequestQueue();

/**
 * Storage Manager - Optimized localStorage with compression
 */
class StorageManager {
    /**
     * Set item with optional compression for large data
     */
    static set(key, value, compress = false) {
        try {
            const data = JSON.stringify(value);
            
            // Only compress if data is large (>5KB)
            if (compress && data.length > 5000) {
                // Simple compression: store as base64
                const compressed = btoa(data);
                localStorage.setItem(key, '__compressed__' + compressed);
            } else {
                localStorage.setItem(key, data);
            }
            return true;
        } catch (err) {
            console.error('Storage error:', err);
            return false;
        }
    }
    
    /**
     * Get item with automatic decompression
     */
    static get(key, defaultValue = null) {
        try {
            const data = localStorage.getItem(key);
            if (!data) return defaultValue;
            
            // Check if compressed
            if (data.startsWith('__compressed__')) {
                const compressed = data.substring(14);
                const decompressed = atob(compressed);
                return JSON.parse(decompressed);
            }
            
            return JSON.parse(data);
        } catch (err) {
            console.error('Storage retrieval error:', err);
            return defaultValue;
        }
    }
    
    /**
     * Remove item
     */
    static remove(key) {
        localStorage.removeItem(key);
    }
    
    /**
     * Clear all storage
     */
    static clear() {
        localStorage.clear();
    }
    
    /**
     * Get storage usage
     */
    static getUsage() {
        let total = 0;
        for (let key in localStorage) {
            if (localStorage.hasOwnProperty(key)) {
                total += localStorage[key].length + key.length;
            }
        }
        return {
            used: total,
            usedKB: (total / 1024).toFixed(2),
            usedMB: (total / 1024 / 1024).toFixed(2)
        };
    }
}
