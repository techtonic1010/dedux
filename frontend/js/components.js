/**
 * Sidebar Component - Minimal navigation (matches crypto reference)
 */
function renderSidebar() {
    const sidebar = document.getElementById('sidebar');
    if (!sidebar) return;
    
    sidebar.innerHTML = `
        <div class="h-full flex flex-col py-6">
            <!-- Logo -->
            <div class="px-6 mb-10">
                <div class="flex items-center gap-2">
                    <div class="w-8 h-8 rounded-full bg-gradient-to-br from-accent-blue to-accent-mint flex items-center justify-center text-white text-sm font-bold">
                        D
                    </div>
                    <span class="text-base font-semibold text-text-primary">DEDUX</span>
                </div>
            </div>
            
            <!-- Navigation -->
            <nav class="flex-1 px-3 space-y-1">
                <a href="#income-input" class="sidebar-item flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm text-text-muted hover:text-text-primary transition-smooth">
                    <span class="text-base">📊</span>
                    <span>Income</span>
                </a>
                <a href="#deductions" class="sidebar-item flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm text-text-muted hover:text-text-primary transition-smooth">
                    <span class="text-base">💰</span>
                    <span>Deductions</span>
                </a>
                <a href="#base-questions" class="sidebar-item flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm text-text-muted hover:text-text-primary transition-smooth">
                    <span class="text-base">💡</span>
                    <span>Strategy Q&A</span>
                </a>
                <a href="#tax-calculation" class="sidebar-item flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm text-text-muted hover:text-text-primary transition-smooth">
                    <span class="text-base">🧮</span>
                    <span>Tax Calc</span>
                </a>
                <a href="#recommendations" class="sidebar-item flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm text-text-muted hover:text-text-primary transition-smooth">
                    <span class="text-base">✨</span>
                    <span>Strategies</span>
                </a>
            </nav>
            
            <!-- Data Management -->
            <div class="px-4 mt-6 pt-6 border-t border-border-main">
                <div class="text-xs text-text-muted uppercase tracking-wide mb-3">Data Management</div>
                <div class="space-y-2">
                    <button onclick="ExportManager.exportAllData()" class="w-full flex items-center gap-2 px-3 py-2 rounded-lg text-xs text-text-muted hover:text-text-primary hover:bg-bg-main transition-smooth">
                        <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-4l-4 4m0 0l-4-4m4 4V4"/>
                        </svg>
                        Export All Data
                    </button>
                    <button onclick="document.getElementById('import-data-input').click()" class="w-full flex items-center gap-2 px-3 py-2 rounded-lg text-xs text-text-muted hover:text-text-primary hover:bg-bg-main transition-smooth">
                        <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-8l-4-4m0 0L8 8m4-4v12"/>
                        </svg>
                        Import Data
                    </button>
                    <input type="file" id="import-data-input" accept=".json" style="display: none;" onchange="ExportManager.importData(this.files[0])">
                    <button onclick="ExportManager.clearAllData()" class="w-full flex items-center gap-2 px-3 py-2 rounded-lg text-xs text-red-400 hover:text-red-300 hover:bg-bg-main transition-smooth">
                        <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16"/>
                        </svg>
                        Clear All Data
                    </button>
                </div>
            </div>
            
            <!-- Footer -->
            <div class="px-6 mt-auto pt-4">
                <div class="flex gap-3 text-text-muted">
                    <span class="text-xs cursor-pointer hover:text-text-primary">📄</span>
                    <span class="text-xs cursor-pointer hover:text-text-primary">💬</span>
                    <span class="text-xs cursor-pointer hover:text-text-primary">⚙️</span>
                </div>
                <p class="text-xs text-text-muted mt-3">©2026 DEDUX</p>
            </div>
        </div>
    `;
}

/**
 * Topbar Component - Clean header (matches crypto reference)
 */
function renderTopbar() {
    const topbar = document.getElementById('topbar');
    if (!topbar) return;
    
    topbar.innerHTML = `
        <div class="h-full px-8 flex items-center justify-between">
            <!-- Left: FY Selector -->
            <div class="flex items-center gap-3">
                <span class="text-xs text-text-muted font-medium">⏰ FY 2024-25</span>
            </div>
            
            <!-- Right: Actions -->
            <div class="flex items-center gap-4">
                <button onclick="Router.navigate('income-input')" class="btn btn-primary btn-pill px-6 py-2.5 text-sm shadow-custom">
                    Start Analysis
                </button>
                <button class="w-9 h-9 rounded-full bg-bg-main flex items-center justify-center text-text-muted hover:text-text-primary transition-smooth">
                    🌙
                </button>
            </div>
        </div>
    `;
}

/**
 * Show/Hide Layout based on page
 */
function updateLayout(pageName) {
    const sidebar = document.getElementById('sidebar');
    const topbar = document.getElementById('topbar');
    
    if (pageName === 'home' || pageName === 'landing') {
        sidebar?.classList.add('hidden');
        topbar?.classList.add('hidden');
    } else {
        sidebar?.classList.remove('hidden');
        topbar?.classList.remove('hidden');
    }
}

/**
 * Dark Stats Panel - Right side panel for key metrics (like crypto "APY" card)
 */
function createStatsPanel(stats) {
    return `
        <div class="card-dark space-y-6">
            ${stats.map(stat => `
                <div class="stat-row">
                    <div class="flex items-center justify-between mb-2">
                        <span class="text-xs text-gray-400 uppercase tracking-wide">${stat.label}</span>
                        ${stat.icon ? `<span class="text-accent-mint">${stat.icon}</span>` : ''}
                    </div>
                    <div class="text-2xl font-bold text-white">${stat.value}</div>
                    ${stat.subtitle ? `<div class="text-xs text-gray-400 mt-1">${stat.subtitle}</div>` : ''}
                </div>
                ${stat !== stats[stats.length - 1] ? '<div class="border-t border-gray-800"></div>' : ''}
            `).join('')}
        </div>
    `;
}

/**
 * Two-Column Layout - Main content (left) + Stats panel (right)
 */
function createTwoColumnLayout(mainContent, statsContent) {
    return `
        <div class="grid grid-cols-1 lg:grid-cols-3 gap-8">
            <!-- Main Content (66%) -->
            <div class="lg:col-span-2">
                ${mainContent}
            </div>
            
            <!-- Stats Panel (34%) - Sticky -->
            <div class="lg:col-span-1">
                <div class="sticky top-20">
                    ${statsContent}
                </div>
            </div>
        </div>
    `;
}

/**
 *  const topbar = document.getElementById('topbar');
    const mainWrapper = document.getElementById('main-wrapper');
    
    // Hide layout for landing and login pages
    if (pageName === 'landing' || pageName === 'login') {
        sidebar.classList.add('hidden');
        topbar.classList.add('hidden');
        mainWrapper.classList.remove('lg:ml-220');
    } else {
        sidebar.classList.remove('hidden');
        topbar.classList.remove('hidden');
        mainWrapper.classList.add('lg:ml-220');
    }
}

/**
 * Initialize Components
 */
function initComponents() {
    renderSidebar();
    renderTopbar();
}

// Show loading spinner
function showLoading() {
    return '<div class="spinner mx-auto"></div>';
}

// Show progress bar
function showProgress(percentage) {
    return `
        <div class="progress-bar mb-2">
            <div class="progress-fill" style="width: ${percentage}%"></div>
        </div>
        <p class="text-xs text-text-muted text-center">${percentage}% Complete</p>
    `;
}
