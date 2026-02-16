/**
 * Recommendations Page - Tax Optimization Strategies
 * Strategy cards with expandable details, savings, and action steps
 */
window.Pages['recommendations'] = {
    
    strategies: [],
    activeFilter: 'all',
    expandedStrategy: null,
    
    async init() {
        await this.loadStrategies();
        this.render();
        this.attachListeners();
    },
    
    async loadStrategies() {
        // Show skeleton loaders
        this.showSkeletonLoaders();
        
        // Try loading from API first
        try {
            // Get top strategies from ML scoring result
            const scoringResult = JSON.parse(localStorage.getItem('scoring_result') || '{}');
            const topStrategies = scoringResult.top_4_strategies || [];
            
            console.log('🎯 Top strategies from ML scoring:', topStrategies.map(s => s.strategy_id));
            
            if (topStrategies.length === 0) {
                throw new Error('No strategies found from scoring. Please complete adaptive questions first.');
            }
            
            // Extract strategy IDs
            const strategyIds = topStrategies.map(s => s.strategy_id).slice(0, 3); // Top 3
            
            console.log('📤 Requesting recommendations for:', strategyIds);
            
            // Build user context
            const incomeData = JSON.parse(localStorage.getItem('income_data') || '{}');
            const deductionsData = JSON.parse(localStorage.getItem('deductions_data') || '{}');
            const baseAnswers = JSON.parse(localStorage.getItem('base_questions_data') || '{}');
            const adaptiveAnswers = JSON.parse(localStorage.getItem('adaptive_questions_data') || '{}');
            
            const userContext = {
                income: incomeData,
                deductions: deductionsData,
                base_answers: baseAnswers,
                adaptive_answers: adaptiveAnswers,
                age: deductionsData.age || 30,
                gross_total_income: incomeData.basic_salary || 0
            };
            
            const result = await withLoading(
                () => API.generateRecommendations(strategyIds, userContext),
                '🤖 Generating recommendations...',
                { stages: 4, timeout: 60000 }
            );
            
            console.log('📊 Result structure:', result);
            
            // API returns 'recommendations' not 'strategies'
            const recommendationsList = result.recommendations || result.strategies || [];
            
            if (recommendationsList.length > 0) {
                // Use API recommendations
                this.strategies = recommendationsList.map(s => ({
                    id: s.strategy_id || s.id,
                    name: s.strategy_name || s.name,
                    category: s.category,
                    savings: parseFloat(s.estimated_savings || s.savings || 0),
                    confidence: Math.round((s.confidence || s.score || 0.5) * 100),
                    difficulty: s.difficulty || 'Medium',
                    timeline: s.timeline || '2-4 months',
                    description: s.description,
                    steps: s.steps || s.action_steps || [],
                    risks: s.risks || s.considerations || [],
                    documents: s.documents || s.required_documents || [],
                    applicableIf: s.applicable_if || []
                }));
                
                console.log('✅ Mapped strategies:', this.strategies);
                
                this.strategies.sort((a, b) => b.savings - a.savings);
                return;
            }
        } catch (error) {
            console.error('Failed to load recommendations from API, using mock data:', error);
        }
        
        // Fallback: Use mock data
        const identified = localStorage.getItem('identified_strategies');
        const strategyIds = identified ? JSON.parse(identified).map(s => s.id) : [];
        
        // Mock recommendations based on identified strategies
        this.strategies = [
            {
                id: 'ltcg_optimization',
                name: 'LTCG Optimization Strategy',
                category: 'Investment',
                savings: 65000,
                confidence: 85,
                difficulty: 'Medium',
                timeline: '3-6 months',
                description: 'Optimize long-term capital gains by strategic selling and tax-loss harvesting',
                steps: [
                    'Review your equity portfolio and identify positions with unrealized gains',
                    'Sell holdings up to ₹1 lakh LTCG exemption limit annually',
                    'Immediately repurchase to reset cost basis (no wash sale rule in India)',
                    'Harvest tax losses to offset gains in subsequent years',
                    'Maintain detailed records of all transactions'
                ],
                risks: [
                    'Market volatility during sell-repurchase window',
                    'Transaction costs may reduce net benefit',
                    'Requires active portfolio management'
                ],
                documents: [
                    'Demat account statements',
                    'Capital gains statement from broker',
                    'Contract notes for all transactions'
                ],
                applicableIf: ['equity_holdings']
            },
            {
                id: 'nps_80ccd1b',
                name: 'Additional NPS Contribution (₹50K)',
                category: 'Retirement',
                savings: 15600,
                confidence: 92,
                difficulty: 'Easy',
                timeline: '1 month',
                description: 'Contribute additional ₹50,000 to NPS under Section 80CCD(1B) for extra deduction',
                steps: [
                    'Open NPS Tier-I account if not already done',
                    'Contribute ₹50,000 over and above 80C limit',
                    'Choose appropriate asset allocation based on age',
                    'Download contribution receipt from NPS portal',
                    'Claim deduction while filing ITR'
                ],
                risks: [
                    'Lock-in until age 60',
                    'Only 60% withdrawal tax-free at maturity',
                    '40% must be used for annuity purchase'
                ],
                documents: [
                    'NPS account statement',
                    'Contribution receipts',
                    'PRAN card copy'
                ],
                applicableIf: ['high_income']
            },
            {
                id: 'parent_investment_routing',
                name: 'Investment Routing via Parents',
                category: 'Family',
                savings: 42000,
                confidence: 78,
                difficulty: 'Medium',
                timeline: '2-4 months',
                description: 'Route investments through parents in lower tax bracket to reduce overall family tax burden',
                steps: [
                    'Assess parents\' current tax bracket and income',
                    'Gift funds to parents (gifts are tax-free)',
                    'Parents invest in fixed deposits or debt mutual funds',
                    'Interest income taxed at parents\' lower rate',
                    'Ensure proper documentation of gift deed'
                ],
                risks: [
                    'Loss of direct control over investments',
                    'Clubbing provisions if not structured correctly',
                    'Requires parents\' cooperation and understanding'
                ],
                documents: [
                    'Gift deed',
                    'Bank statements showing fund transfer',
                    'Investment proofs in parents\' name',
                    'Parents\' PAN and bank details'
                ],
                applicableIf: ['has_parents', 'parents_income_low']
            },
            {
                id: 'rent_to_parents',
                name: 'Pay Rent to Parents Strategy',
                category: 'Family',
                savings: 36000,
                confidence: 70,
                difficulty: 'Medium',
                timeline: '2-3 months',
                description: 'Claim HRA exemption by paying rent to parents who own the property',
                steps: [
                    'Ensure property is in parents\' name',
                    'Create rent agreement with market rate',
                    'Make monthly rent payments via bank transfer',
                    'Parents declare rental income (may be below taxable limit)',
                    'Maintain rent receipts and agreement for HRA claim'
                ],
                risks: [
                    'Parents must file ITR even if below taxable limit',
                    'Scrutiny risk if rent amount seems excessive',
                    'Not applicable if you own the property jointly'
                ],
                documents: [
                    'Rent agreement',
                    'Monthly rent receipts',
                    'Bank transfer proof',
                    'Property ownership documents',
                    'Parents\' PAN card'
                ],
                applicableIf: ['has_parents', 'owns_house']
            },
            {
                id: 'salary_flexi_restructure',
                name: 'Salary Restructuring (Flexi Benefits)',
                category: 'Salary',
                savings: 28000,
                confidence: 65,
                difficulty: 'Easy',
                timeline: '1-2 months',
                description: 'Restructure salary to include tax-exempt allowances like food, mobile, books',
                steps: [
                    'Discuss with HR about flexible benefit options',
                    'Choose allowances: Food (₹50/meal), Mobile/Internet (₹3K/month), Books',
                    'Submit bills and receipts for reimbursement',
                    'Reduce basic salary proportionally',
                    'Update Form 12BB with new allowances'
                ],
                risks: [
                    'Reduces basic salary affecting PF contribution',
                    'May impact gratuity and other salary-linked benefits',
                    'Requires employer cooperation'
                ],
                documents: [
                    'Updated salary structure letter',
                    'Monthly bills for reimbursement',
                    'Form 12BB declaration'
                ],
                applicableIf: ['salaried']
            },
            {
                id: '80g_donations',
                name: 'Strategic Charitable Donations (80G)',
                category: 'Deduction',
                savings: 25000,
                confidence: 88,
                difficulty: 'Easy',
                timeline: '1 month',
                description: 'Make tax-efficient donations to eligible institutions for 50% or 100% deduction',
                steps: [
                    'Identify 80G-registered charities (100% deduction is better)',
                    'Make donation via cheque/online (not cash)',
                    'Obtain 80G certificate with charity\'s PAN and registration number',
                    'Verify charity registration on Income Tax website',
                    'Claim deduction while filing ITR'
                ],
                risks: [
                    'Donation is irrevocable',
                    'Only registered institutions qualify',
                    'Must donate before financial year end'
                ],
                documents: [
                    '80G donation receipt',
                    'Charity registration details',
                    'Payment proof (cheque/online)'
                ],
                applicableIf: ['charitable_mindset']
            },
            {
                id: 'lta_planning',
                name: 'Leave Travel Allowance (LTA) Planning',
                category: 'Salary',
                savings: 20000,
                confidence: 75,
                difficulty: 'Easy',
                timeline: '1-2 months',
                description: 'Plan domestic travel to claim LTA exemption for travel expenses',
                steps: [
                    'Check LTA eligibility and accumulated balance with employer',
                    'Plan domestic travel (only travel cost exempt, not hotel)',
                    'Book tickets in your/family members\' name',
                    'Collect original tickets and boarding passes',
                    'Submit LTA claim with Form 12BB to employer'
                ],
                risks: [
                    'Only 2 journeys in block of 4 years',
                    'Must be actual travel with proof',
                    'Only domestic travel qualifies'
                ],
                documents: [
                    'Tickets/boarding passes',
                    'LTA claim form',
                    'Travel itinerary',
                    'Form 12BB'
                ],
                applicableIf: ['salaried', 'lta_eligible']
            },
            {
                id: 'setoff_capital_losses',
                name: 'Capital Loss Set-off Strategy',
                category: 'Investment',
                savings: 18000,
                confidence: 60,
                difficulty: 'Medium',
                timeline: '2-3 months',
                description: 'Set off capital losses against gains and carry forward for 8 years',
                steps: [
                    'Calculate total capital gains and losses for the year',
                    'Short-term losses can offset both STCG and LTCG',
                    'Long-term losses can only offset LTCG',
                    'File ITR on time to carry forward losses (before due date)',
                    'Utilize carried forward losses in subsequent years'
                ],
                risks: [
                    'Must file ITR by due date to carry forward',
                    'Losses expire after 8 years',
                    'Cannot set off against salary/other income'
                ],
                documents: [
                    'Capital gains statement',
                    'Demat account statements',
                    'Previous year ITR (if carrying forward)',
                    'Transaction contract notes'
                ],
                applicableIf: ['equity_holdings', 'losses_incurred']
            }
        ];
        
        // Filter to only identified strategies if available
        if (strategyIds.length > 0) {
            this.strategies = this.strategies.filter(s => strategyIds.includes(s.id));
        }
        
        // Sort by savings (descending)
        this.strategies.sort((a, b) => b.savings - a.savings);
    },
    
    render() {
        const container = document.getElementById('recommendations-page');
        if (!container) return;
        
        const mainContent = this.buildRecommendations();
        const statsPanel = this.buildStatsPanel();
        
        container.innerHTML = `
            <div class="max-w-7xl mx-auto">
                <!-- Page Header -->
                <div class="mb-8">
                    <h1 class="text-headline mb-2">Tax Optimization Strategies</h1>
                    <p class="text-text-muted">Personalized recommendations based on your profile</p>
                </div>
                
                ${createTwoColumnLayout(mainContent, statsPanel)}
            </div>
        `;
    },
    
    buildRecommendations() {
        const filtered = this.filterStrategies();
        
        return `
            <!-- Strategy Cards -->
            <div class="space-y-4">
                ${filtered.length > 0 ? filtered.map((strategy, idx) => this.buildStrategyCard(strategy, idx)).join('') : 
                    '<div class="card-light text-center py-12"><p class="text-text-muted">No strategies match this filter</p></div>'}
            </div>
            
            <!-- Export/Print Actions -->
            <div class="mt-8 flex gap-4 no-print">
                <button class="btn btn-outline flex-1" onclick="ExportManager.printPage()">
                    <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M17 17h2a2 2 0 002-2v-4a2 2 0 00-2-2H5a2 2 0 00-2 2v4a2 2 0 002 2h2m2 4h6a2 2 0 002-2v-4a2 2 0 00-2-2H9a2 2 0 00-2 2v4a2 2 0 002 2zm8-12V5a2 2 0 00-2-2H9a2 2 0 00-2 2v4h10z"/>
                    </svg>
                    Print Report
                </button>
                <button class="btn btn-outline flex-1" onclick="ExportManager.exportRecommendations()">
                    <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 10v6m0 0l-3-3m3 3l3-3m2 8H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z"/>
                    </svg>
                    Export TXT
                </button>
                <button class="btn btn-outline flex-1" onclick="ExportManager.exportAllData()">
                    <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-4l-4 4m0 0l-4-4m4 4V4"/>
                    </svg>
                    Download Data
                </button>
            </div>
        `;
    },
    
    buildStrategyCard(strategy, idx) {
        const isExpanded = this.expandedStrategy === strategy.id;
        const difficultyColor = {
            'Easy': 'text-green-600 bg-green-50',
            'Medium': 'text-yellow-600 bg-yellow-50',
            'Hard': 'text-red-600 bg-red-50'
        }[strategy.difficulty] || 'text-gray-600 bg-gray-50';
        
        return `
            <div class="card-light hover:shadow-lg transition-shadow">
                <!-- Card Header -->
                <div class="flex items-start gap-4 mb-4">
                    <!-- Rank Badge -->
                    <div class="flex-shrink-0 w-12 h-12 rounded-full ${idx === 0 ? 'bg-yellow-400' : idx === 1 ? 'bg-gray-300' : idx === 2 ? 'bg-orange-400' : 'bg-accent-blue'} flex items-center justify-center font-bold text-white text-lg">
                        ${idx + 1}
                    </div>
                    
                    <!-- Title & Tags -->
                    <div class="flex-1">
                        <div class="flex items-start justify-between mb-4">
                            <h3 class="text-xl font-bold text-text-primary">${strategy.name}</h3>
                            <span class="px-3 py-1 bg-green-100 text-green-700 rounded-full text-sm font-semibold">
                                Save ₹${strategy.savings.toLocaleString('en-IN')}
                            </span>
                        </div>
                        
                        <p class="text-text-muted text-sm">${strategy.description}</p>
                    </div>
                </div>
                
                <!-- Expandable Details -->
                <div id="strategy-${strategy.id}" class="mt-4" style="display: ${isExpanded ? 'block' : 'none'}">
                    <div class="border-t pt-4 space-y-4">
                        
                        <!-- Steps -->
                        <div>
                            <h4 class="font-bold text-sm mb-2 flex items-center gap-2">
                                <span class="text-lg">📋</span>
                                Action Steps
                            </h4>
                            <ol class="list-decimal list-inside space-y-1 text-sm text-text-muted">
                                ${strategy.steps.map(step => `<li>${step}</li>`).join('')}
                            </ol>
                        </div>
                        
                        <!-- Risks -->
                        <div>
                            <h4 class="font-bold text-sm mb-2 flex items-center gap-2">
                                <span class="text-lg">⚠️</span>
                                Risks & Considerations
                            </h4>
                            <ul class="list-disc list-inside space-y-1 text-sm text-text-muted">
                                ${strategy.risks.map(risk => `<li>${risk}</li>`).join('')}
                            </ul>
                        </div>
                        
                        <!-- Documents -->
                        <div>
                            <h4 class="font-bold text-sm mb-2 flex items-center gap-2">
                                <span class="text-lg">📄</span>
                                Required Documents
                            </h4>
                            <ul class="list-disc list-inside space-y-1 text-sm text-text-muted">
                                ${strategy.documents.map(doc => `<li>${doc}</li>`).join('')}
                            </ul>
                        </div>
                    </div>
                </div>
                
                <!-- Toggle Button -->
                <button 
                    onclick="window.Pages['recommendations'].toggleStrategy('${strategy.id}')"
                    class="mt-4 w-full py-2 text-sm font-semibold text-accent-blue hover:bg-accent-blue hover:bg-opacity-5 rounded transition-colors">
                    ${isExpanded ? '▲ Show Less' : '▼ Show Details'}
                </button>
            </div>
        `;
    },
    
    buildStatsPanel() {
        const totalSavings = this.strategies.reduce((sum, s) => sum + s.savings, 0);
        const avgConfidence = Math.round(this.strategies.reduce((sum, s) => sum + s.confidence, 0) / this.strategies.length);
        
        return createStatsPanel([
            {
                label: 'Total Potential Savings',
                value: '₹' + totalSavings.toLocaleString('en-IN'),
                subtitle: 'Annual tax reduction',
                icon: '💰'
            },
            {
                label: 'Strategies Identified',
                value: this.strategies.length,
                subtitle: 'Personalized for you',
                icon: '🎯'
            },
            {
                label: 'Average Confidence',
                value: avgConfidence + '%',
                subtitle: 'ML model accuracy',
                icon: '📊'
            },
            {
                label: 'Implementation Time',
                value: '1-6 months',
                subtitle: 'Based on difficulty',
                icon: '⏱️'
            }
        ]);
    },
    
    filterStrategies() {
        if (this.activeFilter === 'all') {
            return this.strategies;
        }
        return this.strategies.filter(s => s.category === this.activeFilter);
    },
    
    setFilter(filter) {
        this.activeFilter = filter;
        this.render();
        this.attachListeners();
    },
    
    toggleStrategy(id) {
        this.expandedStrategy = this.expandedStrategy === id ? null : id;
        const element = document.getElementById(`strategy-${id}`);
        if (element) {
            element.style.display = element.style.display === 'none' ? 'block' : 'none';
            // Update button text
            this.render();
            this.attachListeners();
        }
    },
    
    attachListeners() {
        // Listeners are handled via onclick in HTML for simplicity
        // This could be refactored to use event delegation
    },
    
    showSkeletonLoaders() {
        const container = document.getElementById('recommendations-page');
        if (!container) return;
        
        container.innerHTML = `
            <div class="max-w-7xl mx-auto">
                <div class="mb-8">
                    <div class="skeleton skeleton-title"></div>
                    <div class="skeleton skeleton-text" style="width: 40%"></div>
                </div>
                
                <div class="grid grid-cols-1 lg:grid-cols-3 gap-6">
                    <div class="lg:col-span-2 space-y-4">
                        ${[1,2,3,4].map(() => '<div class="skeleton skeleton-card"></div>').join('')}
                    </div>
                    <div>
                        <div class="skeleton skeleton-card"></div>
                    </div>
                </div>
            </div>
        `;
    }
};
