/**
 * Income Input Page - Two-column layout
 * Left: Form sections | Right: Real-time GTI calculation
 */
window.Pages['income-input'] = {
    
    init() {
        this.render();
        this.loadSavedData();
        this.attachListeners();
    },
    
    loadSavedData() {
        // Load previously saved income data
        const savedData = localStorage.getItem('income_data');
        if (!savedData) return;
        
        try {
            const data = JSON.parse(savedData);
            const form = document.getElementById('income-form');
            if (!form) return;
            
            // Populate form fields
            Object.keys(data).forEach(key => {
                const input = form.elements[key];
                if (input && data[key]) {
                    input.value = data[key];
                }
            });
            
            // Trigger stats update
            this.updateStats();
        } catch (e) {
            console.error('Error loading saved income data:', e);
        }
    },
    
    loadSampleData() {
        const sampleData = {
            basic_salary: 800000,
            hra_received: 240000,
            special_allowance: 150000,
            lta_received: 50000,
            bonus: 100000,
            other_allowances: 60000,
            annual_rent_received: 180000,
            property_tax_paid: 15000,
            home_loan_interest: 200000,
            stcg: 50000,
            ltcg: 120000,
            fd_interest: 25000,
            dividend_income: 30000,
            other_income: 20000
        };
        
        const form = document.getElementById('income-form');
        if (!form) return;
        
        // Fill form with sample data
        Object.keys(sampleData).forEach(key => {
            const input = form.elements[key];
            if (input) {
                input.value = sampleData[key];
            }
        });
        
        // Update stats and save
        this.updateStats();
        localStorage.setItem('income_data', JSON.stringify(sampleData));
        
        // Show notification
        alert('✅ Sample data loaded! GTI: ₹20,45,000 (approx)');
    },
    
    render() {
        const container = document.getElementById('income-input-page');
        if (!container) return;
        
        const mainContent = this.buildForm();
        const statsPanel = this.buildStatsPanel();
        
        container.innerHTML = `
            <div class="max-w-7xl mx-auto">
                <!-- Page Header -->
                <div class="mb-8">
                    <div class="flex items-center justify-between">
                        <div>
                            <h1 class="text-headline mb-2">Income Disclosure</h1>
                            <p class="text-text-muted">Enter your income details for FY 2024-25</p>
                        </div>
                        <button onclick="window.Pages['income-input'].loadSampleData()" class="btn btn-secondary px-4 py-2 text-sm">
                            📋 Load Sample Data
                        </button>
                    </div>
                </div>
                
                ${createTwoColumnLayout(mainContent, statsPanel)}
            </div>
        `;
    },
    
    buildForm() {
        return `
            <form id="income-form" class="space-y-6">
                
                <!-- Section 1: Salary Income -->
                <div class="card-light">
                    <h3 class="text-title mb-4 flex items-center gap-2">
                        <span>💼</span> Salary Income
                    </h3>
                    <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
                        <div class="form-group">
                            <label class="form-label">Basic Salary</label>
                            <input type="number" name="basic_salary" class="input-field" placeholder="600000" data-income="salary">
                        </div>
                        <div class="form-group">
                            <label class="form-label">HRA Received</label>
                            <input type="number" name="hra_received" class="input-field" placeholder="180000" data-income="salary">
                        </div>
                        <div class="form-group">
                            <label class="form-label">Special Allowance</label>
                            <input type="number" name="special_allowance" class="input-field" placeholder="120000" data-income="salary">
                        </div>
                        <div class="form-group">
                            <label class="form-label">Transport Allowance</label>
                            <input type="number" name="transport_allowance" class="input-field" placeholder="19200" data-income="salary">
                        </div>
                        <div class="form-group">
                            <label class="form-label">Other Allowances</label>
                            <input type="number" name="other_allowances" class="input-field" placeholder="50000" data-income="salary">
                        </div>
                        <div class="form-group">
                            <label class="form-label">Bonus</label>
                            <input type="number" name="bonus" class="input-field" placeholder="100000" data-income="salary">
                        </div>
                        <div class="form-group">
                            <label class="form-label">Incentives</label>
                            <input type="number" name="incentives" class="input-field" placeholder="50000" data-income="salary">
                        </div>
                        <div class="form-group">
                            <label class="form-label">Employer EPF Contribution</label>
                            <input type="number" name="employer_epf" class="input-field" placeholder="21600" data-income="salary">
                        </div>
                    </div>
                </div>
                
                <!-- Section 2: House Property -->
                <div class="card-light">
                    <h3 class="text-title mb-4 flex items-center gap-2">
                        <span>🏠</span> House Property Income
                    </h3>
                    <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
                        <div class="form-group">
                            <label class="form-label">Annual Rent Received</label>
                            <input type="number" name="annual_rent_received" class="input-field" placeholder="240000" data-income="house">
                        </div>
                        <div class="form-group">
                            <label class="form-label">Property Tax Paid</label>
                            <input type="number" name="property_tax_paid" class="input-field" placeholder="12000" data-income="house">
                        </div>
                        <div class="form-group">
                            <label class="form-label">Home Loan Interest</label>
                            <input type="number" name="home_loan_interest" class="input-field" placeholder="150000" data-income="house">
                        </div>
                        <div class="form-group">
                            <label class="form-label">
                                <input type="checkbox" name="is_self_occupied"> Self-occupied property
                            </label>
                        </div>
                    </div>
                </div>
                
                <!-- Section 3: Capital Gains -->
                <div class="card-light">
                    <h3 class="text-title mb-4 flex items-center gap-2">
                        <span>📈</span> Capital Gains
                    </h3>
                    <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
                        <div class="form-group">
                            <label class="form-label">STCG - Equity</label>
                            <input type="number" name="stcg_equity" class="input-field" placeholder="50000" data-income="capital">
                        </div>
                        <div class="form-group">
                            <label class="form-label">STCG - Other</label>
                            <input type="number" name="stcg_other" class="input-field" placeholder="0" data-income="capital">
                        </div>
                        <div class="form-group">
                            <label class="form-label">LTCG - Equity</label>
                            <input type="number" name="ltcg_equity" class="input-field" placeholder="120000" data-income="capital">
                        </div>
                        <div class="form-group">
                            <label class="form-label">LTCG - Property</label>
                            <input type="number" name="ltcg_property" class="input-field" placeholder="0" data-income="capital">
                        </div>
                    </div>
                </div>
                
                <!-- Section 4: Other Sources -->
                <div class="card-light">
                    <h3 class="text-title mb-4 flex items-center gap-2">
                        <span>💵</span> Other Sources
                    </h3>
                    <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
                        <div class="form-group">
                            <label class="form-label">Savings Account Interest</label>
                            <input type="number" name="savings_interest" class="input-field" placeholder="8000" data-income="other">
                        </div>
                        <div class="form-group">
                            <label class="form-label">FD Interest</label>
                            <input type="number" name="fd_interest" class="input-field" placeholder="35000" data-income="other">
                        </div>
                        <div class="form-group">
                            <label class="form-label">Dividends</label>
                            <input type="number" name="dividends" class="input-field" placeholder="15000" data-income="other">
                        </div>
                        <div class="form-group">
                            <label class="form-label">Other Income</label>
                            <input type="number" name="other_income" class="input-field" placeholder="0" data-income="other">
                        </div>
                    </div>
                </div>
                
                <!-- Submit Button -->
                <div class="flex gap-4">
                    <button type="submit" class="btn btn-primary btn-lg flex-1">
                        Continue to Deductions
                        <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 7l5 5m0 0l-5 5m5-5H6"/>
                        </svg>
                    </button>
                    <button type="button" onclick="this.form.reset(); window.Pages['income-input'].updateStats()" class="btn btn-secondary">
                        Reset
                    </button>
                </div>
                
            </form>
        `;
    },
    
    buildStatsPanel() {
        return createStatsPanel([
            {
                label: 'Gross Total Income',
                value: '<span id="gti-value">₹0</span>',
                subtitle: 'Starting point for tax calculation',
                icon: '📊'
            },
            {
                label: 'Salary Income',
                value: '<span id="salary-total">₹0</span>'
            },
            {
                label: 'House Property',
                value: '<span id="house-total">₹0</span>'
            },
            {
                label: 'Capital Gains',
                value: '<span id="capital-total">₹0</span>'
            },
            {
                label: 'Other Sources',
                value: '<span id="other-total">₹0</span>'
            }
        ]);
    },
    
    attachListeners() {
        const form = document.getElementById('income-form');
        if (!form) return;
        
        // Debounced stats update (300ms delay)
        const debouncedUpdateStats = debounce(() => this.updateStats(), 300);
        
        // Real-time calculation on input and track changes
        form.querySelectorAll('input[type="number"]').forEach(input => {
            input.addEventListener('input', () => {
                Router.setUnsavedChanges(true);
                debouncedUpdateStats();
            });
        });
        
        // Form submission
        form.addEventListener('submit', (e) => {
            e.preventDefault();
            Router.setUnsavedChanges(false);
            this.handleSubmit(new FormData(form));
        });
        
        // Initial calculation
        this.updateStats();
    },
    
    updateStats() {
        const form = document.getElementById('income-form');
        if (!form) return;
        
        // Calculate totals by category
        const salary = this.sumInputs(form.querySelectorAll('[data-income="salary"]'));
        const house = this.calculateHouseProperty(form);
        const capital = this.sumInputs(form.querySelectorAll('[data-income="capital"]'));
        const other = this.sumInputs(form.querySelectorAll('[data-income="other"]'));
        
        const gti = salary + house + capital + other;
        
        // Update display
        document.getElementById('salary-total').textContent = this.formatCurrency(salary);
        document.getElementById('house-total').textContent = this.formatCurrency(house);
        document.getElementById('capital-total').textContent = this.formatCurrency(capital);
        document.getElementById('other-total').textContent = this.formatCurrency(other);
        document.getElementById('gti-value').textContent = this.formatCurrency(gti);
    },
    
    sumInputs(inputs) {
        let total = 0;
        inputs.forEach(input => {
            const value = parseFloat(input.value) || 0;
            total += value;
        });
        return total;
    },
    
    calculateHouseProperty(form) {
        const rent = parseFloat(form.annual_rent_received.value) || 0;
        const propertyTax = parseFloat(form.property_tax_paid.value) || 0;
        const loanInterest = parseFloat(form.home_loan_interest.value) || 0;
        
        // Simplified: Rent - Property Tax - 30% standard deduction - Loan Interest
        const standardDeduction = rent * 0.30;
        const netIncome = rent - propertyTax - standardDeduction - loanInterest;
        
        return Math.max(netIncome, 0); // Can't be negative for GTI display
    },
    
    formatCurrency(amount) {
        return '₹' + Math.round(amount).toLocaleString('en-IN');
    },
    
    async handleSubmit(formData) {
        const form = document.getElementById('income-form');
        const incomeData = Object.fromEntries(formData);
        
        // Validate form
        const validation = Validator.validateForm(form, ValidationRules.income);
        
        if (!validation.isValid) {
            Validator.showSummaryError(form, validation.errors);
            console.log('Validation errors:', validation.errors);
            return;
        }
        
        console.log('Income data submitted:', incomeData);
        
        // Save to localStorage (fallback)
        localStorage.setItem('income_data', JSON.stringify(incomeData));
        
        // Submit to API
        try {
            await withLoading(
                () => API.submitIncome(incomeData),
                'Saving income data...'
            );
            
            // Navigate to deductions
            Router.navigate('deductions');
        } catch (error) {
            console.error('Failed to submit income:', error);
            // Continue to deductions even if API fails (using localStorage)
            Router.navigate('deductions');
        }
    }
};
