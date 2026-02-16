/**
 * Deductions Page - 43 Rule Engine Questions
 * Organized by sections with real-time deduction calculation
 */
window.Pages['deductions'] = {
    
    currentSection: 0,
    sections: [
        { id: 'sec80c', name: '80C Deductions', icon: '💰', questions: 6 },
        { id: 'sec80d', name: '80D Health Insurance', icon: '🏥', questions: 4 },
        { id: 'sec80other', name: 'Other 80 Deductions', icon: '📋', questions: 9 },
        { id: 'house', name: 'House Property', icon: '🏠', questions: 5 },
        { id: 'capital', name: 'Capital Gains', icon: '📈', questions: 7 },
        { id: 'salary', name: 'Salary Components', icon: '💼', questions: 5 },
        { id: 'other', name: 'Other Deductions', icon: '📄', questions: 7 }
    ],
    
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
            // Calculate and display GTI in stats panel
            const gti = this.calculateGTI(income);
            const gtiDisplay = document.getElementById('display-gti');
            if (gtiDisplay) {
                gtiDisplay.textContent = this.formatCurrency(gti);
            }
        }
        
        // Load previously saved deductions data (for back navigation)
        const savedDeductions = localStorage.getItem('deductions_data');
        if (!savedDeductions) return;
        
        try {
            const data = JSON.parse(savedDeductions);
            const form = document.getElementById('deductions-form');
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
            console.error('Error loading saved deductions:', e);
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
    
    loadSampleData() {
        const sampleData = {
            // Section 80C (Max 1.5L)
            epf_employee: 72000,
            ppf: 50000,
            lic_premium: 25000,
            elss_investment: 30000,
            tuition_fees: 0,
            home_loan_principal: 50000,
            
            // Section 80D (Health Insurance)
            health_insurance_self: 20000,
            health_insurance_parents: 25000,
            parents_senior: true,
            preventive_checkup: 5000,
            
            // Other 80 Deductions
            nps_80ccd1b: 50000,
            education_loan_interest: 25000,
            donation_80g: 10000,
            disability_80dd: 0,
            medical_80ddb: 0,
            rent_80gg: 0,
            savings_interest_80tta: 8000,
            ev_loan_80eeb: 0,
            political_donation_80ggc: 0,
            
            // House Property
            home_loan_interest_self: 200000,
            home_loan_interest_letout: 0,
            property_tax: 15000,
            coownership_share: 100,
            brought_forward_loss: 0,
            
            // Capital Gains
            stcg_loss: 0,
            ltcg_exemption_54: 0,
            ltcg_exemption_54ec: 0,
            ltcg_exemption_54f: 0,
            capital_loss_previous_years: 0,
            indexation_benefit: 0,
            equity_stcg_15: 0,
            
            // Salary Components
            standard_deduction: 50000,
            professional_tax: 2500,
            entertainment_allowance: 0,
            leave_encashment: 0,
            gratuity_exemption: 0,
            
            // Other
            interest_savings_bank: 3000,
            family_pension_deduction: 0,
            disability_deduction_80u: 0,
            hra_exemption: 96000,
            lta_exemption: 50000,
            meal_vouchers: 26400,
            transport_allowance: 19200
        };
        
        const form = document.getElementById('deductions-form');
        if (!form) return;
        
        // Fill form with sample data
        Object.keys(sampleData).forEach(key => {
            const input = form.elements[key];
            if (input) {
                if (input.type === 'checkbox') {
                    input.checked = sampleData[key] === true;
                } else {
                    input.value = sampleData[key];
                }
            }
        });
        
        // Update stats and save
        this.updateStats();
        localStorage.setItem('deductions_data', JSON.stringify(sampleData));
        
        // Show notification
        alert('✅ Sample deductions loaded! Total: ~₹7.5L\n\n80C: ₹1.5L | 80D: ₹50K | NPS: ₹50K | Home Loan: ₹2L');
    },
    
    render() {
        const container = document.getElementById('deductions-page');
        if (!container) return;
        
        const mainContent = this.buildForm();
        
        container.innerHTML = `
            <div class="max-w-7xl mx-auto">
                <!-- Page Header -->
                <div class="mb-8">
                    <div class="flex items-center justify-between">
                        <div>
                            <h1 class="text-headline mb-2">Deductions & Investments</h1>
                            <p class="text-text-muted">Answer 43 questions to calculate your deductions</p>
                        </div>
                        <button onclick="window.Pages['deductions'].loadSampleData()" class="btn btn-secondary px-4 py-2 text-sm">
                            📋 Load Sample Data
                        </button>
                    </div>
                    ${showProgress(Math.round((this.currentSection / this.sections.length) * 100))}
                </div>
                
                <!-- Single column layout without stats panel -->
                <div class="w-full">
                    ${mainContent}
                </div>
            </div>
        `;
    },
    
    buildForm() {
        return `
            <form id="deductions-form" class="space-y-6">
                
                <!-- Section 1: 80C Deductions -->
                <div class="card-light">
                    <h3 class="text-title mb-4 flex items-center gap-2">
                        <span>💰</span> Section 80C Deductions (Max ₹1.5L)
                    </h3>
                    <div class="space-y-4">
                        <div class="form-group">
                            <label class="form-label">Employee EPF Contribution</label>
                            <input type="number" name="epf_employee" class="input-field" placeholder="72000" data-section="80c" data-max="150000">
                        </div>
                        <div class="form-group">
                            <label class="form-label">PPF Contribution</label>
                            <input type="number" name="ppf" class="input-field" placeholder="50000" data-section="80c" data-max="150000">
                        </div>
                        <div class="form-group">
                            <label class="form-label">Life Insurance Premium (LIC)</label>
                            <input type="number" name="lic_premium" class="input-field" placeholder="25000" data-section="80c" data-max="150000">
                        </div>
                        <div class="form-group">
                            <label class="form-label">ELSS Mutual Funds</label>
                            <input type="number" name="elss_investment" class="input-field" placeholder="0" data-section="80c" data-max="150000">
                        </div>
                        <div class="form-group">
                            <label class="form-label">Tuition Fees (Children)</label>
                            <input type="number" name="tuition_fees" class="input-field" placeholder="0" data-section="80c" data-max="150000">
                        </div>
                        <div class="form-group">
                            <label class="form-label">Home Loan Principal Repayment</label>
                            <input type="number" name="home_loan_principal" class="input-field" placeholder="0" data-section="80c" data-max="150000">
                        </div>
                        <div class="text-xs text-text-muted bg-bg-main p-3 rounded">
                            Combined limit: ₹1,50,000 | Current total: <span id="sec80c-total" class="font-medium">₹0</span>
                        </div>
                    </div>
                </div>
                
                <!-- Section 2: 80D Health Insurance -->
                <div class="card-light">
                    <h3 class="text-title mb-4 flex items-center gap-2">
                        <span>🏥</span> Section 80D - Health Insurance
                    </h3>
                    <div class="space-y-4">
                        <div class="form-group">
                            <label class="form-label">Health Insurance Premium (Self/Family)</label>
                            <input type="number" name="health_insurance_self" class="input-field" placeholder="15000" data-section="80d" data-max="25000">
                            <div class="form-hint">Max ₹25,000 (₹50,000 if senior citizen)</div>
                        </div>
                        <div class="form-group">
                            <label class="form-label">Health Insurance Premium (Parents)</label>
                            <input type="number" name="health_insurance_parents" class="input-field" placeholder="0" data-section="80d" data-max="50000">
                            <div class="form-hint">Max ₹25,000 (₹50,000 if parents are senior citizens)</div>
                        </div>
                        <div class="form-group">
                            <label class="form-label">
                                <input type="checkbox" name="parents_senior" class="mr-2">
                                Parents are senior citizens (60+)
                            </label>
                        </div>
                        <div class="form-group">
                            <label class="form-label">Preventive Health Checkup</label>
                            <input type="number" name="preventive_checkup" class="input-field" placeholder="0" data-section="80d" data-max="5000">
                            <div class="form-hint">Max ₹5,000 (included in 80D limits)</div>
                        </div>
                        <div class="text-xs text-text-muted bg-bg-main p-3 rounded">
                            Total 80D: <span id="sec80d-total" class="font-medium">₹0</span>
                        </div>
                    </div>
                </div>
                
                <!-- Section 3: Other 80 Deductions -->
                <div class="card-light">
                    <h3 class="text-title mb-4 flex items-center gap-2">
                        <span>📋</span> Other Section 80 Deductions
                    </h3>
                    <div class="space-y-4">
                        <div class="form-group">
                            <label class="form-label">80CCD(1B) - NPS Contribution</label>
                            <input type="number" name="nps_80ccd1b" class="input-field" placeholder="50000" data-section="other80" data-max="50000">
                            <div class="form-hint">Max ₹50,000 (additional to 80C)</div>
                        </div>
                        <div class="form-group">
                            <label class="form-label">80E - Education Loan Interest</label>
                            <input type="number" name="education_loan_interest" class="input-field" placeholder="0" data-section="other80">
                            <div class="form-hint">No upper limit</div>
                        </div>
                        <div class="form-group">
                            <label class="form-label">80G - Donations to Charity</label>
                            <input type="number" name="donation_80g" class="input-field" placeholder="10000" data-section="other80">
                            <div class="form-hint">50% or 100% deductible based on institution</div>
                        </div>
                        <div class="form-group">
                            <label class="form-label">80DD - Disability Dependent Care</label>
                            <input type="number" name="disability_80dd" class="input-field" placeholder="0" data-section="other80" data-max="125000">
                            <div class="form-hint">₹75,000 or ₹1,25,000 (severe disability)</div>
                        </div>
                        <div class="form-group">
                            <label class="form-label">80DDB - Medical Treatment (Specified Diseases)</label>
                            <input type="number" name="medical_80ddb" class="input-field" placeholder="0" data-section="other80" data-max="100000">
                            <div class="form-hint">₹40,000 or ₹1,00,000 (senior citizen)</div>
                        </div>
                        <div class="form-group">
                            <label class="form-label">80GG - Rent Paid (No HRA)</label>
                            <input type="number" name="rent_80gg" class="input-field" placeholder="0" data-section="other80">
                            <div class="form-hint">Only if you don't receive HRA</div>
                        </div>
                        <div class="form-group">
                            <label class="form-label">80TTA - Savings Account Interest</label>
                            <input type="number" name="savings_interest_80tta" class="input-field" placeholder="0" data-section="other80" data-max="10000">
                            <div class="form-hint">Max ₹10,000</div>
                        </div>
                        <div class="form-group">
                            <label class="form-label">80EEB - Electric Vehicle Loan Interest</label>
                            <input type="number" name="ev_loan_80eeb" class="input-field" placeholder="0" data-section="other80" data-max="150000">
                            <div class="form-hint">Max ₹1,50,000</div>
                        </div>
                        <div class="form-group">
                            <label class="form-label">80GGC - Political Party Donations</label>
                            <input type="number" name="political_donation_80ggc" class="input-field" placeholder="0" data-section="other80">
                            <div class="form-hint">No upper limit</div>
                        </div>
                        <div class="text-xs text-text-muted bg-bg-main p-3 rounded">
                            Other 80 Total: <span id="other80-total" class="font-medium">₹0</span>
                        </div>
                    </div>
                </div>
                
                <!-- Section 4: House Property Deductions -->
                <div class="card-light">
                    <h3 class="text-title mb-4 flex items-center gap-2">
                        <span>🏠</span> House Property Deductions
                    </h3>
                    <div class="space-y-4">
                        <div class="form-group">
                            <label class="form-label">Home Loan Interest (Self-Occupied)</label>
                            <input type="number" name="home_loan_interest_self" class="input-field" placeholder="200000" data-section="house" data-max="200000">
                            <div class="form-hint">Max ₹2,00,000</div>
                        </div>
                        <div class="form-group">
                            <label class="form-label">Home Loan Interest (Let-Out)</label>
                            <input type="number" name="home_loan_interest_letout" class="input-field" placeholder="0" data-section="house">
                            <div class="form-hint">No upper limit for rental property</div>
                        </div>
                        <div class="form-group">
                            <label class="form-label">Property Tax Paid</label>
                            <input type="number" name="property_tax" class="input-field" placeholder="0" data-section="house">
                        </div>
                        <div class="form-group">
                            <label class="form-label">Co-ownership Share (%)</label>
                            <input type="number" name="coownership_share" class="input-field" placeholder="100" max="100" data-section="house">
                            <div class="form-hint">Enter 100 if you are the sole owner</div>
                        </div>
                        <div class="form-group">
                            <label class="form-label">Brought Forward Loss (Previous Years)</label>
                            <input type="number" name="house_loss_bf" class="input-field" placeholder="0" data-section="house">
                        </div>
                    </div>
                </div>
                
                <!-- Section 5: Capital Gains Deductions -->
                <div class="card-light">
                    <h3 class="text-title mb-4 flex items-center gap-2">
                        <span>📈</span> Capital Gains Deductions
                    </h3>
                    <div class="space-y-4">
                        <div class="form-group">
                            <label class="form-label">54 - Reinvestment in Residential Property</label>
                            <input type="number" name="sec54_reinvestment" class="input-field" placeholder="0" data-section="capital">
                            <div class="form-hint">LTCG from property sale reinvested</div>
                        </div>
                        <div class="form-group">
                            <label class="form-label">54EC - Investment in Bonds (REC/NHAI)</label>
                            <input type="number" name="sec54ec_bonds" class="input-field" placeholder="0" data-section="capital" data-max="5000000">
                            <div class="form-hint">Max ₹50,00,000</div>
                        </div>
                        <div class="form-group">
                            <label class="form-label">54F - Entire Sale Proceeds Reinvested</label>
                            <input type="number" name="sec54f_reinvestment" class="input-field" placeholder="0" data-section="capital">
                        </div>
                        <div class="form-group">
                            <label class="form-label">Capital Losses to Set Off (Current Year)</label>
                            <input type="number" name="capital_losses_current" class="input-field" placeholder="0" data-section="capital">
                        </div>
                        <div class="form-group">
                            <label class="form-label">Capital Losses to Set Off (Previous Years)</label>
                            <input type="number" name="capital_losses_bf" class="input-field" placeholder="0" data-section="capital">
                            <div class="form-hint">Can be carried forward for 8 years</div>
                        </div>
                        <div class="form-group">
                            <label class="form-label">LTCG Equity (Exempt up to ₹1.25L)</label>
                            <input type="number" name="ltcg_equity_exempt" class="input-field" placeholder="0" data-section="capital" data-max="125000">
                            <div class="form-hint">₹1,25,000 exemption on equity LTCG</div>
                        </div>
                        <div class="form-group">
                            <label class="form-label">Indexation Benefit</label>
                            <input type="number" name="indexation_benefit" class="input-field" placeholder="0" data-section="capital">
                        </div>
                    </div>
                </div>
                
                <!-- Section 6: Salary Components -->
                <div class="card-light">
                    <h3 class="text-title mb-4 flex items-center gap-2">
                        <span>💼</span> Salary Deductions & Exemptions
                    </h3>
                    <div class="space-y-4">
                        <div class="form-group">
                            <label class="form-label">Standard Deduction</label>
                            <input type="number" name="standard_deduction" class="input-field" value="50000" readonly data-section="salary">
                            <div class="form-hint">Automatic ₹50,000 deduction</div>
                        </div>
                        <div class="form-group">
                            <label class="form-label">Professional Tax Paid</label>
                            <input type="number" name="professional_tax" class="input-field" placeholder="2400" data-section="salary">
                        </div>
                        <div class="form-group">
                            <label class="form-label">Leave Encashment (Exempt Portion)</label>
                            <input type="number" name="leave_encashment_exempt" class="input-field" placeholder="0" data-section="salary">
                        </div>
                        <div class="form-group">
                            <label class="form-label">Gratuity (Exempt Portion)</label>
                            <input type="number" name="gratuity_exempt" class="input-field" placeholder="0" data-section="salary">
                        </div>
                        <div class="form-group">
                            <label class="form-label">Entertainment Allowance (Govt Employees)</label>
                            <input type="number" name="entertainment_allowance" class="input-field" placeholder="0" data-section="salary" data-max="5000">
                            <div class="form-hint">Max ₹5,000</div>
                        </div>
                    </div>
                </div>
                
                <!-- Section 7: Other Deductions -->
                <div class="card-light">
                    <h3 class="text-title mb-4 flex items-center gap-2">
                        <span>📄</span> Other Deductions & Payments
                    </h3>
                    <div class="space-y-4">
                        <div class="form-group">
                            <label class="form-label">Agricultural Income (Exempt)</label>
                            <input type="number" name="agricultural_income" class="input-field" placeholder="0" data-section="other">
                        </div>
                        <div class="form-group">
                            <label class="form-label">Interest on Borrowed Capital</label>
                            <input type="number" name="interest_borrowed_capital" class="input-field" placeholder="0" data-section="other">
                        </div>
                        <div class="form-group">
                            <label class="form-label">Family Pension Received</label>
                            <input type="number" name="family_pension" class="input-field" placeholder="0" data-section="other">
                        </div>
                        <div class="form-group">
                            <label class="form-label">Deduction on Family Pension (1/3 or ₹15,000)</label>
                            <input type="number" name="family_pension_deduction" class="input-field" placeholder="0" data-section="other" data-max="15000">
                        </div>
                        <div class="form-group">
                            <label class="form-label">Royalty Income</label>
                            <input type="number" name="royalty_income" class="input-field" placeholder="0" data-section="other">
                        </div>
                        <div class="form-group">
                            <label class="form-label">Advance Tax Paid</label>
                            <input type="number" name="advance_tax" class="input-field" placeholder="0" data-section="other">
                        </div>
                        <div class="form-group">
                            <label class="form-label">TDS Deducted</label>
                            <input type="number" name="tds_deducted" class="input-field" placeholder="0" data-section="other">
                        </div>
                    </div>
                </div>
                
                <!-- Submit Button -->
                <div class="flex gap-4">
                    <button type="submit" class="btn btn-primary btn-lg flex-1">
                        Continue to Strategy Questions
                        <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 7l5 5m0 0l-5 5m5-5H6"/>
                        </svg>
                    </button>
                    <button type="button" onclick="this.form.reset(); window.Pages['deductions'].updateStats()" class="btn btn-secondary">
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
                value: '<span id="display-gti" class="text-accent-blue">₹0</span>',
                subtitle: 'From income disclosure',
                icon: '📊'
            },
            {
                label: 'Total Deductions',
                value: '<span id="total-deductions" class="text-accent-green">₹0</span>',
                subtitle: 'Reduces taxable income',
                icon: '💰'
            },
            {
                label: 'Section 80C',
                value: '<span id="display-80c">₹0</span>',
                subtitle: 'Max ₹1.5L'
            },
            {
                label: 'Section 80D',
                value: '<span id="display-80d">₹0</span>',
                subtitle: 'Health insurance'
            },
            {
                label: 'NPS (80CCD1B)',
                value: '<span id="display-nps">₹0</span>',
                subtitle: 'Max ₹50K additional'
            },
            {
                label: 'Other Deductions',
                value: '<span id="display-others">₹0</span>',
                subtitle: '80E, 80G, etc.'
            },
            {
                label: 'Questions Answered',
                value: '<span id="questions-answered">0 / 43</span>'
            }
        ]);
    },
    
    attachListeners() {
        const form = document.getElementById('deductions-form');
        if (!form) return;
        
        // Track unsaved changes
        form.querySelectorAll('input').forEach(input => {
            input.addEventListener('input', () => {
                Router.setUnsavedChanges(true);
                this.updateStats();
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
        const form = document.getElementById('deductions-form');
        if (!form) return;
        
        // Calculate by section
        const sec80c = Math.min(this.sumSection(form, '80c'), 150000);
        const sec80d = this.sumSection(form, '80d');
        const nps = Math.min(parseFloat(form.nps_80ccd1b?.value) || 0, 50000);
        const other80 = this.sumSection(form, 'other80') - nps; // Subtract NPS as it's shown separately
        const house = this.sumSection(form, 'house');
        const capital = this.sumSection(form, 'capital');
        const salary = this.sumSection(form, 'salary');
        const other = this.sumSection(form, 'other');
        
        const totalDeductions = sec80c + sec80d + nps + other80 + house + capital + salary + other;
        
        // Count answered questions
        const answered = Array.from(form.querySelectorAll('input[type="number"]'))
            .filter(input => input.value && parseFloat(input.value) > 0).length;
        
        // Update display
        document.getElementById('total-deductions').textContent = this.formatCurrency(totalDeductions);
        document.getElementById('display-80c').textContent = this.formatCurrency(sec80c);
        document.getElementById('display-80d').textContent = this.formatCurrency(sec80d);
        document.getElementById('display-nps').textContent = this.formatCurrency(nps);
        document.getElementById('display-others').textContent = this.formatCurrency(other80 + house + capital + salary + other);
        document.getElementById('questions-answered').textContent = `${answered} / 43`;
        
        // Update section totals
        document.getElementById('sec80c-total').textContent = this.formatCurrency(sec80c);
        document.getElementById('sec80d-total').textContent = this.formatCurrency(sec80d);
        document.getElementById('other80-total').textContent = this.formatCurrency(other80 + nps);
    },
    
    sumSection(form, sectionName) {
        let total = 0;
        const inputs = form.querySelectorAll(`[data-section="${sectionName}"]`);
        inputs.forEach(input => {
            if (input.type === 'number') {
                total += parseFloat(input.value) || 0;
            }
        });
        return total;
    },
    
    formatCurrency(amount) {
        return '₹' + Math.round(amount).toLocaleString('en-IN');
    },
    
    async handleSubmit(formData) {
        const form = document.getElementById('deductions-form');
        const deductionsData = Object.fromEntries(formData);
        
        // Global cleaner: Convert empty strings to 0 for numeric fields
        Object.keys(deductionsData).forEach(key => {
            if (deductionsData[key] === "") {
                deductionsData[key] = 0;
            }
        });
        
        // Add required fields for API
        deductionsData.user_id = localStorage.getItem('session_id') || 'demo_user';
        deductionsData.age = parseInt(deductionsData.age) || 30;
        deductionsData.financial_year = '2025';
        
        // Validate deduction limits
        const validation = Validator.validateForm(form, ValidationRules.deductions);
        
        if (!validation.isValid) {
            Validator.showSummaryError(form, validation.errors);
            console.log('Validation errors:', validation.errors);
            return;
        }
        
        // Validate section limits
        const section80C = this.sumSection(form, ['ppf_80c', 'elss_80c', 'life_insurance_80c', 'home_loan_principal_80c', 'tuition_fees_80c', 'nps_employee_80ccd1']);
        if (section80C > 150000) {
            alert('❌ Section 80C total cannot exceed ₹1.5 lakh.\nCurrent total: ₹' + section80C.toLocaleString('en-IN'));
            return;
        }
        
        console.log('Deductions data submitted:', deductionsData);
        
        // Save to localStorage (fallback)
        localStorage.setItem('deductions_data', JSON.stringify(deductionsData));
        
        // Submit to API
        try {
            await withLoading(
                () => API.submitDeductions(deductionsData),
                'Saving deductions data...'
            );
            
            // Navigate to base questions
            Router.navigate('base-questions');
        } catch (error) {
            console.error('Failed to submit deductions:', error);
            // Continue to base questions even if API fails
            Router.navigate('base-questions');
        }
    }
};
