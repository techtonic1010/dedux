/**
 * NEW REGIME Deductions Page - ONLY 5 Deductions Allowed
 * Simplified deduction form for New Tax Regime (FY 2025)
 * 
 * ALLOWED DEDUCTIONS:
 * 1. Standard Deduction (₹75,000) - Auto-applied
 * 2. Employer NPS 80CCD(2) - 10% of salary
 * 3. Home Loan Interest - ONLY for let-out property
 * 4. Agniveer Corpus 80CCH - Full amount
 * 5. Business 80JJAA - 30% of additional employee cost
 */
window.Pages['deductions-new'] = {
    
    init() {
        this.render();
        this.loadPreviousData();
        this.attachListeners();
    },
    
    loadPreviousData() {
        // Load income data from previous step
        const incomeData = localStorage.getItem('income_data');
        if (incomeData) {
            const income = JSON.parse(incomeData);
            const gti = this.calculateGTI(income);
            const gtiDisplay = document.getElementById('display-gti-new');
            if (gtiDisplay) {
                gtiDisplay.textContent = this.formatCurrency(gti);
            }
        }
        
        // Load previously saved new regime deductions
        const savedDeductions = localStorage.getItem('deductions_new_data');
        if (!savedDeductions) return;
        
        try {
            const data = JSON.parse(savedDeductions);
            const form = document.getElementById('deductions-new-form');
            if (!form) return;
            
            // Populate form fields
            Object.keys(data).forEach(key => {
                const input = form.elements[key];
                if (input) {
                    if (input.type === 'checkbox') {
                        input.checked = data[key] === true || data[key] === 'on';
                    } else if (data[key]) {
                        input.value = data[key];
                    }
                }
            });
            
            // Trigger stats update
            setTimeout(() => this.updateStats(), 100);
        } catch (e) {
            console.error('Error loading saved new regime deductions:', e);
        }
    },
    
    calculateGTI(income) {
        const salary = parseFloat(income.basic_salary || 0) + 
                      parseFloat(income.hra_received || 0) + 
                      parseFloat(income.special_allowance || 0);
        const house = parseFloat(income.annual_rent_received || 0);
        const capital = parseFloat(income.stcg || 0) + parseFloat(income.ltcg || 0);
        const other = parseFloat(income.fd_interest || 0) + parseFloat(income.other_income || 0);
        return salary + house + capital + other;
    },
    
    attachListeners() {
        const form = document.getElementById('deductions-new-form');
        if (!form) return;
        
        // Real-time stats update
        const inputs = form.querySelectorAll('input');
        inputs.forEach(input => {
            input.addEventListener('blur', () => this.updateStats());
        });
        
        // Submit handler
        const submitBtn = document.getElementById('submit-new-deductions');
        if (submitBtn) {
            submitBtn.addEventListener('click', () => this.handleSubmit());
        }
        
        // Property type toggle
        const propertyTypeRadios = form.querySelectorAll('input[name="property_type"]');
        propertyTypeRadios.forEach(radio => {
            radio.addEventListener('change', () => {
                const homeLoanSection = document.getElementById('home-loan-section');
                if (homeLoanSection) {
                    if (radio.value === 'let_out') {
                        homeLoanSection.classList.remove('opacity-50', 'pointer-events-none');
                    } else {
                        homeLoanSection.classList.add('opacity-50', 'pointer-events-none');
                        form.elements['home_loan_interest'].value = 0;
                        this.updateStats();
                    }
                }
            });
        });
    },
    
    updateStats() {
        const form = document.getElementById('deductions-new-form');
        if (!form) return;
        
        // Get income data
        const incomeData = localStorage.getItem('income_data');
        if (!incomeData) return;
        
        const income = JSON.parse(incomeData);
        const gti = this.calculateGTI(income);
        
        // Calculate NEW REGIME deductions
        const standardDeduction = 75000; // Fixed for FY 2025
        const employerNps = parseFloat(form.elements['employer_nps']?.value || 0);
        const homeLoanInterest = form.elements['property_type']?.value === 'let_out' 
            ? parseFloat(form.elements['home_loan_interest']?.value || 0) 
            : 0;
        const agniveer = parseFloat(form.elements['agniveer_contribution']?.value || 0);
        const business = parseFloat(form.elements['additional_employee_cost']?.value || 0) * 0.30; // 30%
        
        const totalDeductions = standardDeduction + employerNps + homeLoanInterest + agniveer + business;
        const taxableIncome = Math.max(0, gti - totalDeductions);
        
        // Update stats display
        const stats = {
            'stat-standard': this.formatCurrency(standardDeduction),
            'stat-employer-nps': this.formatCurrency(employerNps),
            'stat-home-loan': this.formatCurrency(homeLoanInterest),
            'stat-agniveer': this.formatCurrency(agniveer),
            'stat-business': this.formatCurrency(business),
            'stat-total-deductions': this.formatCurrency(totalDeductions),
            'stat-taxable-income': this.formatCurrency(taxableIncome)
        };
        
        Object.keys(stats).forEach(id => {
            const elem = document.getElementById(id);
            if (elem) elem.textContent = stats[id];
        });
    },
    
    async handleSubmit() {
        const form = document.getElementById('deductions-new-form');
        if (!form) return;
        
        // Get user_id from localStorage
        const userId = localStorage.getItem('user_id') || this.generateUserId();
        const age = parseInt(form.elements['age']?.value || 30);
        
        // Get income data
        const incomeData = localStorage.getItem('income_data');
        if (!incomeData) {
            alert('Please complete income disclosure first');
            return;
        }
        
        const income = JSON.parse(incomeData);
        const gti = this.calculateGTI(income);
        
        // Build deductions data
        const deductionsData = {
            user_id: userId,
            financial_year: '2024-25',
            age: age,
            gross_salary: parseFloat(income.basic_salary || 0) + parseFloat(income.hra_received || 0),
            income_from_house_property: parseFloat(income.annual_rent_received || 0),
            total_capital_gains: parseFloat(income.stcg || 0) + parseFloat(income.ltcg || 0),
            income_from_other_sources: parseFloat(income.fd_interest || 0) + parseFloat(income.other_income || 0),
            employer_nps: parseFloat(form.elements['employer_nps']?.value || 0),
            is_government_employee: form.elements['is_government']?.checked || false,
            home_loan_interest: parseFloat(form.elements['home_loan_interest']?.value || 0),
            is_self_occupied: form.elements['property_type']?.value !== 'let_out',
            agniveer_contribution: parseFloat(form.elements['agniveer_contribution']?.value || 0),
            additional_employee_cost: parseFloat(form.elements['additional_employee_cost']?.value || 0)
        };
        
        // Global cleaner: Convert empty strings to 0 for numeric fields
        Object.keys(deductionsData).forEach(key => {
            if (deductionsData[key] === "") {
                deductionsData[key] = 0;
            }
        });
        
        try {
            LoadingManager.show('Calculating New Regime deductions...');
            
            // Submit to backend
            const result = await API.submitNewRegimeDeductions(deductionsData);
            
            console.log('✅ New Regime deductions calculated:', result);
            
            // Save to localStorage
            localStorage.setItem('deductions_new_data', JSON.stringify(deductionsData));
            localStorage.setItem('deductions_new_result', JSON.stringify(result.data));
            
            LoadingManager.hide();
            
            // Navigate to tax calculation
            Router.navigate('tax-calculation');
            
        } catch (error) {
            LoadingManager.hide();
            console.error('❌ Error submitting new regime deductions:', error);
            alert(`Error: ${error.message}`);
        }
    },
    
    generateUserId() {
        return 'user_' + Math.random().toString(36).substr(2, 9);
    },
    
    formatCurrency(amount) {
        return '₹' + Math.round(amount).toLocaleString('en-IN');
    },
    
    render() {
        const container = document.getElementById('deductions-new-page');
        if (!container) return;
        
        const mainContent = this.buildForm();
        const statsPanel = this.buildStatsPanel();
        
        container.innerHTML = `
            <div class="max-w-7xl mx-auto">
                <!-- Page Header -->
                <div class="mb-8">
                    <h1 class="text-headline mb-2">New Tax Regime - Deductions</h1>
                    <p class="text-text-muted">Only 5 deductions allowed in New Regime (FY 2025)</p>
                    <div class="mt-4 p-4 bg-blue-50 border-l-4 border-blue-500 rounded">
                        <p class="text-sm text-blue-800">
                            <strong>New Regime Benefits:</strong> Lower tax rates, fewer deductions. 
                            Standard Deduction increased to <strong>₹75,000</strong> (up from ₹50,000).
                        </p>
                    </div>
                </div>
                
                ${createTwoColumnLayout(mainContent, statsPanel)}
            </div>
        `;
    },
    
    buildForm() {
        return `
            <form id="deductions-new-form" class="space-y-6">
                
                <!-- Age Input -->
                <div class="form-section">
                    <h3 class="text-lg font-bold mb-4">📋 Basic Information</h3>
                    <div class="form-group">
                        <label class="form-label">Age</label>
                        <input type="number" name="age" class="form-input" 
                               placeholder="30" min="18" max="100" value="30">
                        <p class="form-hint">Required for tax calculation</p>
                    </div>
                </div>
                
                <!-- 1. Standard Deduction -->
                <div class="form-section">
                    <h3 class="text-lg font-bold mb-4">1️⃣ Standard Deduction</h3>
                    <div class="p-4 bg-green-50 border border-green-200 rounded-lg">
                        <p class="text-sm text-gray-700">
                            <strong class="text-green-700">₹75,000</strong> - Automatically applied to all salaried individuals
                        </p>
                        <p class="text-xs text-gray-600 mt-1">No documentation needed</p>
                    </div>
                </div>
                
                <!-- 2. Employer NPS -->
                <div class="form-section">
                    <h3 class="text-lg font-bold mb-4">2️⃣ Employer NPS Contribution (80CCD2)</h3>
                    <div class="form-group">
                        <label class="form-label">Employer NPS Contribution</label>
                        <input type="number" name="employer_nps" class="form-input" 
                               placeholder="0" min="0" step="1000">
                        <p class="form-hint">10% of salary (Private) or 14% (Government)</p>
                    </div>
                    <div class="form-group">
                        <label class="flex items-center gap-2">
                            <input type="checkbox" name="is_government" class="form-checkbox">
                            <span class="text-sm">I am a Government employee</span>
                        </label>
                    </div>
                </div>
                
                <!-- 3. Home Loan Interest -->
                <div class="form-section">
                    <h3 class="text-lg font-bold mb-4">3️⃣ Home Loan Interest (Section 24b)</h3>
                    <div class="mb-4">
                        <label class="form-label">Property Type</label>
                        <div class="flex gap-4">
                            <label class="flex items-center gap-2">
                                <input type="radio" name="property_type" value="self_occupied" 
                                       class="form-radio" checked>
                                <span class="text-sm">Self-Occupied (Not allowed)</span>
                            </label>
                            <label class="flex items-center gap-2">
                                <input type="radio" name="property_type" value="let_out" 
                                       class="form-radio">
                                <span class="text-sm">Let-Out (Allowed)</span>
                            </label>
                        </div>
                    </div>
                    <div id="home-loan-section" class="form-group opacity-50 pointer-events-none">
                        <label class="form-label">Home Loan Interest (Let-Out Property Only)</label>
                        <input type="number" name="home_loan_interest" class="form-input" 
                               placeholder="0" min="0" step="1000">
                        <p class="form-hint">No cap for let-out property</p>
                    </div>
                    <div class="p-3 bg-yellow-50 border border-yellow-200 rounded text-xs text-yellow-800">
                        ⚠️ Self-occupied property interest <strong>NOT allowed</strong> in New Regime
                    </div>
                </div>
                
                <!-- 4. Agniveer Corpus -->
                <div class="form-section">
                    <h3 class="text-lg font-bold mb-4">4️⃣ Agniveer Corpus Fund (80CCH)</h3>
                    <div class="form-group">
                        <label class="form-label">Agniveer Contribution</label>
                        <input type="number" name="agniveer_contribution" class="form-input" 
                               placeholder="0" min="0" step="1000">
                        <p class="form-hint">Full amount allowed (for Agniveer scheme only)</p>
                    </div>
                </div>
                
                <!-- 5. Business Deduction -->
                <div class="form-section">
                    <h3 class="text-lg font-bold mb-4">5️⃣ Business Deduction (80JJAA)</h3>
                    <div class="form-group">
                        <label class="form-label">Additional Employee Cost</label>
                        <input type="number" name="additional_employee_cost" class="form-input" 
                               placeholder="0" min="0" step="10000">
                        <p class="form-hint">30% of additional employee cost allowed (business only)</p>
                    </div>
                </div>
                
                <!-- Submit Button -->
                <div class="flex justify-end gap-4 pt-6 border-t">
                    <button type="button" id="submit-new-deductions" 
                            class="btn btn-primary px-8">
                        Calculate Tax →
                    </button>
                </div>
            </form>
        `;
    },
    
    buildStatsPanel() {
        return `
            <div class="stats-panel">
                <h3 class="stats-title">New Regime Summary</h3>
                
                <div class="stat-item">
                    <span class="stat-label">Gross Total Income</span>
                    <span id="display-gti-new" class="stat-value">₹0</span>
                </div>
                
                <div class="divider"></div>
                
                <h4 class="text-sm font-bold text-gray-700 mb-2">Deductions Breakdown</h4>
                
                <div class="stat-item">
                    <span class="stat-label text-xs">Standard Deduction</span>
                    <span id="stat-standard" class="stat-value text-sm">₹75,000</span>
                </div>
                
                <div class="stat-item">
                    <span class="stat-label text-xs">Employer NPS (80CCD2)</span>
                    <span id="stat-employer-nps" class="stat-value text-sm">₹0</span>
                </div>
                
                <div class="stat-item">
                    <span class="stat-label text-xs">Home Loan (Let-Out)</span>
                    <span id="stat-home-loan" class="stat-value text-sm">₹0</span>
                </div>
                
                <div class="stat-item">
                    <span class="stat-label text-xs">Agniveer (80CCH)</span>
                    <span id="stat-agniveer" class="stat-value text-sm">₹0</span>
                </div>
                
                <div class="stat-item">
                    <span class="stat-label text-xs">Business (80JJAA)</span>
                    <span id="stat-business" class="stat-value text-sm">₹0</span>
                </div>
                
                <div class="divider"></div>
                
                <div class="stat-item">
                    <span class="stat-label font-bold">Total Deductions</span>
                    <span id="stat-total-deductions" class="stat-value text-lg font-bold text-green-600">₹0</span>
                </div>
                
                <div class="stat-item">
                    <span class="stat-label font-bold">Taxable Income</span>
                    <span id="stat-taxable-income" class="stat-value text-lg font-bold text-blue-600">₹0</span>
                </div>
                
                <div class="mt-4 p-3 bg-gray-50 rounded text-xs text-gray-600">
                    <strong>Note:</strong> New Regime has lower tax rates but fewer deductions. 
                    Compare with Old Regime to find the best option.
                </div>
            </div>
        `;
    }
};
