# DEDUX Frontend Documentation

## 📖 Overview

DEDUX is an AI-powered tax optimization platform built with plain JavaScript, featuring a minimalist crypto dashboard design. The frontend is a Single Page Application (SPA) using hash-based routing, real-time validation, and intelligent API caching.

**Tech Stack:** Plain JavaScript, Tailwind CSS (CDN), HTML5  
**Architecture:** Component-based SPA with hash routing  
**Design:** Minimalist dark theme inspired by crypto dashboards

---

## 🚀 Quick Start

### Development Setup

1. **Clone the repository**
   ```bash
   git clone https://github.com/your-org/dedux.git
   cd dedux/frontend
   ```

2. **Start a local server**
   ```bash
   # Python 3
   python3 -m http.server 8080
   
   # Python 2
   python -m SimpleHTTPServer 8080
   
   # Node.js (http-server)
   npx http-server -p 8080
   ```

3. **Open in browser**
   ```
   http://localhost:8080
   ```

4. **Configure backend API**
   - Update `js/api.js` line 12 with your backend URL:
     ```javascript
     const API_BASE_URL = 'http://localhost:8000';
     ```

### Production Deployment

See [DEPLOYMENT.md](DEPLOYMENT.md) for detailed production deployment instructions.

---

## ⚡ Performance Optimizations

### Debouncing & Throttling
- **Debounced Input Validation** (300ms): Reduces validation calls during rapid typing
- **Debounced Stats Updates**: GTI and total calculations delayed until user stops typing
- **Throttled Sidebar Updates** (100ms): Limits active item updates during navigation

### Caching & Memoization
- **API Response Caching**: 
  - Recommendations cached for 10 minutes
  - Income/deductions submissions deduplicated
  - Automatic cache expiration every 5 minutes
- **Request Deduplication**: Prevents duplicate API calls for same operation
- **Memoized Calculations**: Pure functions cached based on input parameters

### Lazy Loading
- **Image Loading**: Uses IntersectionObserver to load images on demand
- **Automatic Re-observation**: New page content observed after navigation
- **50px Root Margin**: Images start loading slightly before entering viewport

### DOM Optimizations
- **Batch Updates**: Multiple DOM changes grouped with `requestAnimationFrame`
- **Throttled Event Handlers**: Scroll and resize events limited to prevent jank
- **Performance Monitoring**: Built-in metrics tracking for page renders

### Storage Optimization
- **Smart Compression**: Large data (>5KB) compressed with base64
- **Storage Manager**: Unified interface replacing direct localStorage calls
- **Usage Tracking**: Monitor storage consumption with `StorageManager.getUsage()`

### Utilities Available

```javascript
// Debounce - delay execution until user stops typing
const debouncedSearch = debounce((query) => search(query), 300);

// Throttle - limit execution frequency
const throttledScroll = throttle(() => handleScroll(), 100);

// Memoize - cache expensive calculations
const memoizedCalc = memoize((a, b) => expensiveOp(a, b));

// API Cache - cache responses with TTL
apiCache.set('key', data, 5 * 60 * 1000); // 5 min TTL
const cached = apiCache.get('key');

// Lazy Loading
lazyLoader.observe(element); // Single element
lazyLoader.observeAll('[data-src]'); // All matching

// Batch DOM Updates
batchUpdater.add(() => element.textContent = 'New value');

// Performance Monitoring
perfMonitor.measure('operation', () => doWork());
```

---

## 📁 File Structure

```
frontend/
├── index.html                 # Main HTML shell
├── css/
│   └── styles.css            # Complete design system + print styles
├── js/
│   ├── performance.js        # ⚡ Performance utilities (debounce, cache, lazy loading)
│   ├── validation.js         # Client-side form validation
│   ├── export.js             # Export/print functionality
│   ├── api.js                # Backend integration (18 endpoints + caching)
│   ├── router.js             # Hash-based SPA routing + navigation guards
│   ├── components.js         # Reusable UI components
│   └── pages/
│       ├── landing.js        # Marketing landing page
│       ├── login.js          # Authentication
│       ├── income.js         # Income input (30 fields)
│       ├── deductions.js     # 43 deduction questions
│       ├── base-questions.js # 14 ML strategy questions
│       ├── adaptive-questions.js # Dynamic strategy questions
│       ├── tax-calculation.js # Old vs new regime comparison
│       └── recommendations.js # Strategy cards with rankings
└── README.md                 # This file
```

## 🔧 Core Modules

### performance.js
**Purpose**: Performance optimization utilities  
**Exports**:
- `debounce()` - Delay function execution
- `throttle()` - Limit execution frequency  
- `memoize()` - Cache function results
- `CacheManager` - API response caching with TTL
- `LazyLoader` - Lazy load images/content
- `BatchUpdater` - Batch DOM updates
- `PerformanceMonitor` - Track operation timing
- `RequestQueue` - Deduplicate simultaneous requests
- `StorageManager` - Optimized localStorage with compression

---

## 🚀 How It Works

### 1. **App Starts** (`app.js`)
```javascript
1. Wait for page to load
2. Build sidebar and topbar (from components.js)
3. Start router (from router.js)
```

### 2. **Router Changes Pages** (`router.js`)
```javascript
When user clicks a link:
1. Get page name from URL (e.g., #login → "login")
2. Hide sidebar/topbar on landing and login pages
3. Hide all page divs
4. Show the requested page div
5. Run page's init() function if it has one
```

### 3. **Pages Build Their HTML** (`pages/`)
```javascript
Each page (landing.js, login.js, etc.):
1. Has an init() function
2. Builds HTML string
3. Puts it into the page div
4. Attaches event listeners (for forms, buttons)
```

### 4. **Components** (`components.js`)
- `renderSidebar()` - Creates navigation menu
- `renderTopbar()` - Creates header with FY selector
- `updateLayout()` - Shows/hides sidebar based on page
- `showProgress()` - Progress bar for forms

## 🎨 Design System

All styles in `styles.css`:
- Colors: `--bg-main`, `--text-primary`, `--panel-dark`, `--accent-blue`
- Components: `.btn`, `.input-field`, `.card-light`, `.card-dark`
- Layout: Tailwind classes + custom CSS

## 🔗 Navigation Flow

```
Landing Page (/)
    ↓ Click "Start" or "Login"
Login Page (#login)
    ↓ Login or Demo Mode
Income Input (#income-input)
    ↓ Fill income form
Deductions (#deductions)
    ↓ Answer 43 questions
Base Questions (#base-questions)
    ↓ 14 ML questions
Adaptive Questions (#adaptive-questions)
    ↓ 5-10 strategy questions
Tax Calculation (#tax-calculation)
    ↓ View old vs new regime
Recommendations (#recommendations)
    ↓ Final strategies
```

## 📝 Adding a New Page

1. **Add page div in `index.html`:**
```html
<div id="my-page-page" class="page-view hidden"></div>
```

2. **Create page file `js/pages/mypage.js`:**
```javascript
window.Pages['my-page'] = {
    init() {
        const container = document.getElementById('my-page-page');
        container.innerHTML = `<h1>My Page</h1>`;
    }
};
```

3. **Add link in sidebar (`components.js`):**
```html
<a href="#my-page" class="sidebar-item">My Page</a>
```

4. **Include script in `index.html`:**
```html
<script src="js/pages/mypage.js"></script>
```

---

## 📚 Additional Resources

- **[TESTING.md](TESTING.md)** - Comprehensive testing checklist with 155 test cases
- **[DEPLOYMENT.md](DEPLOYMENT.md)** - Production deployment guide with hosting options
- **[PROJECT_COMPLETE.md](PROJECT_COMPLETE.md)** - Project completion summary

---

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

---

## 📄 License

This project is licensed under the MIT License.

---

**Built with ❤️ using Plain JavaScript**
