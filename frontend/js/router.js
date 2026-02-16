/**
 * Simple Router - Changes pages based on URL hash
 * Example: #login shows login page, #income-input shows income page
 */

const Router = {
    
    // Start the router
    init() {
        // Listen for URL hash changes (when user clicks a link)
        window.addEventListener('hashchange', () => this.showPage());
        
        // Show the first page on load
        this.showPage();
        
        // Initialize lazy loading for images
        if (typeof lazyLoader !== 'undefined') {
            setTimeout(() => lazyLoader.observeAll('[data-src], [data-bg]'), 100);
        }
        
        // Clear expired cache periodically (every 5 minutes)
        if (typeof apiCache !== 'undefined') {
            setInterval(() => apiCache.clearExpired(), 5 * 60 * 1000);
        }
    },
    
    // Show the correct page based on URL
    showPage() {
        // Get the hash from URL (e.g., "login" from "#login")
        const hash = window.location.hash.slice(1) || 'landing';
        
        // Performance monitoring
        if (typeof perfMonitor !== 'undefined') {
            perfMonitor.start('page_render');
        }
        
        // Update layout visibility (hide sidebar/topbar on landing/login)
        if (typeof updateLayout === 'function') {
            updateLayout(hash);
        }
        
        // Hide all pages
        document.querySelectorAll('.page-view').forEach(page => {
            page.classList.add('hidden');
        });
        
        // Show the requested page
        const pageElement = document.getElementById(hash + '-page');
        if (pageElement) {
            pageElement.classList.remove('hidden');
            
            // Initialize the page if it has an init function
            if (window.Pages && window.Pages[hash] && window.Pages[hash].init) {
                window.Pages[hash].init();
            }
            
            // Re-observe lazy loading elements on new page
            if (typeof lazyLoader !== 'undefined') {
                setTimeout(() => lazyLoader.observeAll('[data-src], [data-bg]'), 50);
            }
        }
        
        // Update active sidebar item (throttled)
        const updateSidebar = () => {
            document.querySelectorAll('.sidebar-item').forEach(item => {
                const href = item.getAttribute('href');
                if (href === '#' + hash) {
                    item.classList.add('bg-bg-main', 'text-text-primary');
                } else {
                    item.classList.remove('bg-bg-main', 'text-text-primary');
                }
            });
        };
        
        if (typeof throttle !== 'undefined') {
            throttle(updateSidebar, 100)();
        } else {
            updateSidebar();
        }
        
        // End performance monitoring
        if (typeof perfMonitor !== 'undefined') {
            perfMonitor.end('page_render', false);
        }
        
        // Scroll to top
        window.scrollTo(0, 0);
    },
    
    // Navigate to a different page
    navigate(pageName) {
        window.location.hash = pageName;
    },
    
    // Track unsaved changes (for warning users before leaving)
    setUnsavedChanges(hasChanges) {
        this.hasUnsavedChanges = hasChanges;
    }
};

window.Router = Router;
