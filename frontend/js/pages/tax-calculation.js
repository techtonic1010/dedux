/**
 * Tax Calculation Page - Old vs New Regime Comparison
 * Side-by-side comparison with visual charts
 */
window.Pages['tax-calculation'] = {
    
    incomeData: null,
    deductionsData: null,
    deductionsNewData: null,  // New regime deductions
    oldRegime: null,
    newRegime: null,
    
    async init() {
        this.loadData();
        await this.calculateTax();
        this.render();
    },
    
    loadData() {
        const income = localStorage.getItem('income_data');
        const deductions = localStorage.getItem('deductions_data');
        const deductionsNew = localStorage.getItem('deductions_new_data');
        
        if (income) this.incomeData = JSON.parse(income);
        if (deductions) this.deductionsData = JSON.parse(deductions);
        if (deductionsNew) this.deductionsNewData = JSON.parse(deductionsNew);
    },
    
    async calculateTax() {
        // Calculate GTI from income data
        const gti = this.calculateGTI();
        
        // Calculate actual allowed deductions (with all caps applied) - USE THIS EVERYWHERE
        const actualAllowedDeductions = this.calculateActualAllowedDeductions();
        
        // Call backend API for tax calculation
        try {
            // Prepare data for backend API
            const taxInput = {
                user_id: localStorage.getItem('session_id') || 'demo_user',
                financial_year: '2025',
                gross_total_income: gti,
                salary_income: parseFloat(this.incomeData?.basic_salary || 0),
                house_property_income: parseFloat(this.incomeData?.rental_income || 0),
                capital_gains_stcg: parseFloat(this.incomeData?.stcg || 0),
                capital_gains_ltcg: parseFloat(this.incomeData?.ltcg || 0),
                other_income: parseFloat(this.incomeData?.other_income || 0),
                total_deductions: actualAllowedDeductions,
                section_80c: this.calculateSection80C(),
                section_80d: this.calculateSection80D(),
                section_80ccd1b: Math.min(parseFloat(this.deductionsData?.nps_80ccd1b || 0), 50000),
                other_deductions: actualAllowedDeductions - this.calculateSection80C() - this.calculateSection80D() - Math.min(parseFloat(this.deductionsData?.nps_80ccd1b || 0), 50000),
                age: parseInt(this.deductionsData?.age || 30)
            };
            
            // Call backend API
            const response = await API.request('/api/tax/compare', 'POST', taxInput);
            
            if (response && response.old_regime && response.new_regime) {
                // USE BACKEND CALCULATED DEDUCTIONS
                this.oldRegime = {
                    gti: gti,
                    deductions: response.old_regime.total_deductions,  // FROM BACKEND
                    taxableIncome: response.old_regime.taxable_income || 0,
                    tax: response.old_regime.total_tax / 1.04 || 0,
                    cess: response.old_regime.health_cess || 0,
                    totalTax: response.old_regime.total_tax || 0
                };
                
                this.newRegime = {
                    gti: gti,
                    deductions: response.new_regime.total_deductions || 75000,
                    taxableIncome: response.new_regime.taxable_income || 0,
                    tax: response.new_regime.total_tax / 1.04 || 0,
                    cess: response.new_regime.health_cess || 0,
                    totalTax: response.new_regime.total_tax || 0
                };
            } else {
                throw new Error('Invalid response from backend');
            }
        } catch (error) {
            console.error('Backend API call failed, falling back to frontend calculation:', error);
            
            // Fallback to frontend calculation if backend fails
            const oldTaxableIncome = Math.max(0, gti - actualAllowedDeductions);
            const oldTax = this.calculateOldRegimeTax(oldTaxableIncome);
            
            const newRegimeDeductions = this.calculateNewRegimeDeductions();
            const newTaxableIncome = Math.max(0, gti - newRegimeDeductions);
            const newTax = this.calculateNewRegimeTax(newTaxableIncome);
            
            this.oldRegime = {
                gti,
                deductions: actualAllowedDeductions,
                taxableIncome: oldTaxableIncome,
                tax: oldTax,
                cess: oldTax * 0.04,
                totalTax: oldTax * 1.04
            };
            
            this.newRegime = {
                gti,
                deductions: newRegimeDeductions,
                taxableIncome: newTaxableIncome,
                tax: newTax,
                cess: newTax * 0.04,
                totalTax: newTax * 1.04
            };
        }
    },
    
    calculateGTI() {
        if (!this.incomeData) return 0;
        
        let total = 0;
        
        // Salary income
        const salary = parseFloat(this.incomeData.basic_salary || 0);
        const hra = parseFloat(this.incomeData.hra_received || 0);
        const lta = parseFloat(this.incomeData.lta_received || 0);
        const special = parseFloat(this.incomeData.special_allowance || 0);
        const bonus = parseFloat(this.incomeData.bonus || 0);
        const other = parseFloat(this.incomeData.other_allowances || 0);
        const perquisites = parseFloat(this.incomeData.perquisites || 0);
        const profits = parseFloat(this.incomeData.profits_in_lieu || 0);
        
        const hraExempt = parseFloat(this.incomeData.hra_exempt || 0);
        const ltaExempt = parseFloat(this.incomeData.lta_exempt || 0);
        
        total += salary + hra + lta + special + bonus + other + perquisites + profits - hraExempt - ltaExempt;
        
        // House property
        total += parseFloat(this.incomeData.rental_income || 0);
        total -= parseFloat(this.incomeData.municipal_tax || 0);
        total -= parseFloat(this.incomeData.standard_deduction_30 || 0);
        total -= parseFloat(this.incomeData.home_loan_interest || 0);
        
        // Capital gains
        total += parseFloat(this.incomeData.stcg || 0);
        total += parseFloat(this.incomeData.ltcg || 0);
        
        // Other sources
        total += parseFloat(this.incomeData.interest_income || 0);
        total += parseFloat(this.incomeData.dividend_income || 0);
        total += parseFloat(this.incomeData.other_income || 0);
        
        return Math.max(0, total);
    },
    
    calculateSection80C() {
        if (!this.deductionsData) return 0;
        const data = this.deductionsData;
        const section80c = parseFloat(data.epf_employee || 0) +
                          parseFloat(data.ppf || 0) +
                          parseFloat(data.lic_premium || 0) +
                          parseFloat(data.elss_investment || 0) +
                          parseFloat(data.tuition_fees || 0) +
                          parseFloat(data.home_loan_principal || 0) +
                          parseFloat(data.nps_employee || 0) +
                          parseFloat(data.sukanya_samriddhi || 0) +
                          parseFloat(data.fd_5year || 0) +
                          parseFloat(data.ulip || 0) +
                          parseFloat(data.nsc || 0) +
                          parseFloat(data.pension_scheme || 0);
        return Math.min(section80c, 150000);
    },
    
    calculateSection80D() {
        if (!this.deductionsData) return 0;
        const data = this.deductionsData;
        const age = parseInt(data.age || 0);
        const parents_senior = data.parents_senior === true || data.parents_senior === 'true' || data.parents_senior_citizen === true;
        
        const health_self = parseFloat(data.health_insurance_self || 0);
        const health_parents = parseFloat(data.health_insurance_parents || 0);
        const preventive = parseFloat(data.preventive_checkup || 0);
        
        const self_limit = age >= 60 ? 50000 : 25000;
        const self_deduction = Math.min(health_self + preventive, self_limit);
        
        const parents_limit = parents_senior ? 50000 : 25000;
        const parents_deduction = Math.min(health_parents, parents_limit);
        
        return self_deduction + parents_deduction;
    },
    
    calculateActualAllowedDeductions() {
        // Calculate actual allowed deductions with all caps applied
        if (!this.deductionsData) return 0;
        
        let total = 0;
        const data = this.deductionsData;
        const age = parseInt(data.age || 0);
        const parents_senior = data.parents_senior === true || data.parents_senior === 'true' || data.parents_senior_citizen === true;
        
        // 1. Section 80C (capped at ₹1.5L)
        total += this.calculateSection80C();
        
        // 2. Section 80CCD(1B) - Extra NPS (capped at ₹50k)
        total += Math.min(parseFloat(data.nps_80ccd1b || 0), 50000);
        
        // 3. Section 80CCD(2) - Employer NPS (no cap)
        total += parseFloat(data.employer_nps_80ccd2 || 0);
        
        // 4. Section 80D - Health Insurance (with age-based caps)
        total += this.calculateSection80D();
        
        // 5. Section 80E - Education Loan (no cap)
        total += parseFloat(data.education_loan_interest || 0);
        
        // 6. Section 80G - Donations
        total += parseFloat(data.donation_80g || 0);
        total += parseFloat(data.donation_80g_50_percent || 0) * 0.5;
        
        // 7. Section 24(b) - Home Loan Interest (₹2L cap for self-occupied)
        total += Math.min(parseFloat(data.home_loan_interest_self || 0), 200000);
        total += parseFloat(data.home_loan_interest_letout || 0); // No cap for let-out
        
        // 8. Section 80TTA/80TTB - Savings Interest
        const savings_interest = parseFloat(data.savings_interest_80tta || 0) + parseFloat(data.interest_savings_bank || 0);
        total += Math.min(savings_interest, age >= 60 ? 50000 : 10000);
        
        // 9. Section 80DDB - Medical Treatment
        const medical_limit = age >= 60 ? 100000 : 40000;
        total += Math.min(parseFloat(data.medical_80ddb || 0), medical_limit);
        
        // 10. Section 80DD/80U - Disability
        if (parseFloat(data.disability_80dd || 0) > 0) total += 75000;
        if (parseFloat(data.disability_deduction_80u || 0) > 0) total += 75000;
        
        // 11. Section 80EEA - First Home Loan (capped at ₹1.5L)
        total += Math.min(parseFloat(data.first_home_loan_interest || 0), 150000);
        
        // 12. Section 80EEB - EV Loan (capped at ₹1.5L)
        total += Math.min(parseFloat(data.ev_loan_80eeb || 0), 150000);
        
        // 13. Section 80GG - Rent (capped at ₹60k)
        total += Math.min(parseFloat(data.rent_80gg || 0), 60000);
        
        // 14. Section 80GGC - Political Donations (no cap)
        total += parseFloat(data.political_donation_80ggc || 0);
        
        // 15. Standard Deduction (₹50k)
        total += 50000;
        
        return total;
    },
    
    calculateTotalDeductions() {
        if (!this.deductionsData) return 0;
        
        let total = 0;
        const data = this.deductionsData;
        
        // 1. SECTION 80C (Combined cap: ₹1.5L for 80C+80CCC+80CCD1)
        const section80c = parseFloat(data.epf_employee || 0) +
                          parseFloat(data.ppf || 0) +
                          parseFloat(data.lic_premium || 0) +
                          parseFloat(data.elss_investment || 0) +
                          parseFloat(data.tuition_fees || 0) +
                          parseFloat(data.home_loan_principal || 0) +
                          parseFloat(data.nps_employee || 0) +
                          parseFloat(data.sukanya_samriddhi || 0) +
                          parseFloat(data.fd_5year || 0) +
                          parseFloat(data.ulip || 0) +
                          parseFloat(data.nsc || 0) +
                          parseFloat(data.pension_scheme || 0);
        total += Math.min(section80c, 150000); // Cap at ₹1.5L
        
        // 2. SECTION 80CCD(1B) - Extra NPS (over and above 80C)
        const nps_extra = parseFloat(data.nps_80ccd1b || 0);
        total += Math.min(nps_extra, 50000); // Cap at ₹50k
        
        // 3. SECTION 80CCD(2) - Employer NPS (No cap)
        total += parseFloat(data.employer_nps_80ccd2 || 0);
        
        // 4. SECTION 80D - Health Insurance (Age-based caps)
        const age = parseInt(data.age || 0);
        const parents_senior = data.parents_senior === true || data.parents_senior === 'true' || data.parents_senior_citizen === true;
        
        const health_self = parseFloat(data.health_insurance_self || 0);
        const health_parents = parseFloat(data.health_insurance_parents || 0);
        const preventive = parseFloat(data.preventive_checkup || 0);
        
        // Self insurance: ₹25k (or ₹50k if senior)
        const self_limit = age >= 60 ? 50000 : 25000;
        const self_deduction = Math.min(health_self + preventive, self_limit);
        
        // Parents insurance: ₹25k (or ₹50k if parents are senior)
        const parents_limit = parents_senior ? 50000 : 25000;
        const parents_deduction = Math.min(health_parents, parents_limit);
        
        total += self_deduction + parents_deduction;
        
        // 5. SECTION 80E - Education Loan Interest (NO CAP)
        total += parseFloat(data.education_loan_interest || 0);
        
        // 6. SECTION 80G - Donations (50% or 100%)
        const donations_100 = parseFloat(data.donation_80g || 0);
        const donations_50 = parseFloat(data.donation_80g_50_percent || 0);
        total += donations_100 + (donations_50 * 0.5);
        
        // 7. SECTION 24(b) - Home Loan Interest (₹2L cap for self-occupied)
        const home_loan_interest = parseFloat(data.home_loan_interest_self || 0);
        total += Math.min(home_loan_interest, 200000);
        
        // Let-out property interest (no cap)
        total += parseFloat(data.home_loan_interest_letout || 0);
        
        // 8. SECTION 80TTA/80TTB - Savings Interest
        const savings_interest = parseFloat(data.savings_interest_80tta || 0) + 
                                parseFloat(data.interest_savings_bank || 0);
        if (age >= 60) {
            total += Math.min(savings_interest, 50000); // 80TTB for seniors
        } else {
            total += Math.min(savings_interest, 10000); // 80TTA for non-seniors
        }
        
        // 9. SECTION 80DDB - Medical Treatment
        const medical_treatment = parseFloat(data.medical_80ddb || 0);
        const medical_limit = age >= 60 ? 100000 : 40000;
        total += Math.min(medical_treatment, medical_limit);
        
        // 10. SECTION 80DD - Disability (Dependent)
        const disability_dependent = parseFloat(data.disability_80dd || 0);
        if (disability_dependent > 0) {
            total += 75000; // Fixed ₹75k (or ₹1.25L for severe - not distinguishing here)
        }
        
        // 11. SECTION 80U - Disability (Self)
        const disability_self = parseFloat(data.disability_deduction_80u || 0);
        if (disability_self > 0) {
            total += 75000; // Fixed ₹75k
        }
        
        // 12. SECTION 80EEA - First Home Loan Interest (Extra)
        const first_home_interest = parseFloat(data.first_home_loan_interest || 0);
        total += Math.min(first_home_interest, 150000);
        
        // 13. SECTION 80EEB - EV Loan Interest
        const ev_loan_interest = parseFloat(data.ev_loan_80eeb || 0);
        total += Math.min(ev_loan_interest, 150000);
        
        // 14. SECTION 80GG - Rent without HRA
        const rent_paid = parseFloat(data.rent_80gg || 0);
        total += Math.min(rent_paid, 60000);
        
        // 15. SECTION 80GGC - Political Donations
        const political_donations = parseFloat(data.political_donation_80ggc || 0);
        total += political_donations; // No cap
        
        // 16. Standard Deduction
        total += 50000; // Fixed ₹50k for old regime
        
        return total;
    },
    
    calculateNewRegimeDeductions() {
        // Check if user filled New Regime deductions form
        if (this.deductionsNewData) {
            let total = 0;
            
            // Standard deduction (₹75,000 for FY 2025)
            total += 75000;
            
            // Employer NPS (80CCD2)
            total += parseFloat(this.deductionsNewData.employer_nps || 0);
            
            // Home loan interest (let-out only)
            if (!this.deductionsNewData.is_self_occupied) {
                total += parseFloat(this.deductionsNewData.home_loan_interest || 0);
            }
            
            // Agniveer contribution (80CCH)
            total += parseFloat(this.deductionsNewData.agniveer_contribution || 0);
            
            // Business deduction (80JJAA) - 30% of additional employee cost
            const additionalCost = parseFloat(this.deductionsNewData.additional_employee_cost || 0);
            total += additionalCost * 0.30;
            
            return total;
        }
        
        // Fallback: If no new regime data, estimate from old regime data
        if (!this.deductionsData) return 75000;  // Only standard deduction
        
        let total = 0;
        
        // Standard deduction (₹75,000 for FY 2025 in new regime)
        total += 75000;
        
        // Employer NPS contribution (allowed in both regimes)
        total += parseFloat(this.deductionsData.employer_nps_80ccd2 || 0);
        
        return total;
    },
    
    calculateOldRegimeTax(taxableIncome) {
        // Old regime slabs (FY 2024-25)
        if (taxableIncome <= 250000) return 0;
        
        let tax = 0;
        
        if (taxableIncome <= 500000) {
            tax = (taxableIncome - 250000) * 0.05;
        } else if (taxableIncome <= 1000000) {
            tax = 12500 + (taxableIncome - 500000) * 0.20;
        } else {
            tax = 12500 + 100000 + (taxableIncome - 1000000) * 0.30;
        }
        
        // 87A rebate (up to ₹12,500 if income <= ₹5L)
        if (taxableIncome <= 500000) {
            tax = Math.max(0, tax - 12500);
        }
        
        return tax;
    },
    
    calculateNewRegimeTax(taxableIncome) {
        // New regime slabs (FY 2024-25)
        if (taxableIncome <= 300000) return 0;
        
        let tax = 0;
        
        if (taxableIncome <= 600000) {
            tax = (taxableIncome - 300000) * 0.05;
        } else if (taxableIncome <= 900000) {
            tax = 15000 + (taxableIncome - 600000) * 0.10;
        } else if (taxableIncome <= 1200000) {
            tax = 15000 + 30000 + (taxableIncome - 900000) * 0.15;
        } else if (taxableIncome <= 1500000) {
            tax = 15000 + 30000 + 45000 + (taxableIncome - 1200000) * 0.20;
        } else {
            tax = 15000 + 30000 + 45000 + 60000 + (taxableIncome - 1500000) * 0.30;
        }
        
        // 87A rebate (up to ₹25,000 if income <= ₹7L)
        if (taxableIncome <= 700000) {
            tax = Math.max(0, tax - 25000);
        }
        
        return tax;
    },
    
    render() {
        const container = document.getElementById('tax-calculation-page');
        if (!container) return;
        
        const mainContent = this.buildComparison();
        
        container.innerHTML = `
            <div class="max-w-7xl mx-auto">
                <!-- Page Header -->
                <div class="mb-8">
                    <h1 class="text-headline mb-2">Tax Calculation</h1>
                    <p class="text-text-muted">Compare Old vs New regime to find your best option</p>
                </div>
                
                ${mainContent}
            </div>
        `;
    },
    
    buildComparison() {
        const savings = this.oldRegime.totalTax - this.newRegime.totalTax;
        const recommended = savings > 0 ? 'new' : 'old';
        
        return `
            <!-- Recommendation Banner -->
            <div class="mb-6 p-6 rounded-xl ${recommended === 'new' ? 'bg-green-50 border-2 border-green-500' : 'bg-blue-50 border-2 border-blue-500'}">
                <div class="flex items-center gap-3 mb-2">
                    <div class="text-3xl">${recommended === 'new' ? '🎯' : '📊'}</div>
                    <div>
                        <h3 class="text-lg font-bold text-gray-900">
                            ${recommended === 'new' ? 'New Regime Recommended' : 'Old Regime Recommended'}
                        </h3>
                        <p class="text-sm text-gray-700">
                            Save <strong>${this.formatCurrency(Math.abs(savings))}</strong> by choosing this regime
                        </p>
                    </div>
                </div>
            </div>
            
            <!-- Simple Comparison Boxes -->
            <div class="grid grid-cols-1 md:grid-cols-2 gap-6 mb-6">
                
                <!-- Old Regime Box -->
                <div class="card-light ${recommended === 'old' ? 'ring-2 ring-accent-blue' : ''}">
                    <div class="flex items-center justify-between mb-4">
                        <h2 class="text-xl font-bold text-text-primary">Old Regime</h2>
                        ${recommended === 'old' ? '<span class="px-3 py-1 bg-accent-blue text-white text-xs font-bold rounded-full">RECOMMENDED</span>' : ''}
                    </div>
                    
                    <div class="space-y-3">
                        <div class="flex justify-between items-center py-2 border-b">
                            <span class="text-sm font-medium text-text-muted">Gross Total Income</span>
                            <span class="text-lg font-bold">${this.formatCurrency(this.oldRegime.gti)}</span>
                        </div>
                        
                        <div class="flex justify-between items-center py-2 border-b">
                            <span class="text-sm font-medium text-text-muted">Total Deductions</span>
                            <span class="text-lg font-bold text-green-600">-${this.formatCurrency(this.oldRegime.deductions)}</span>
                        </div>
                        
                        <div class="flex justify-between items-center py-3 bg-blue-50 rounded-lg px-4">
                            <span class="text-sm font-semibold text-text-primary">Taxable Income</span>
                            <span class="text-xl font-bold text-accent-blue">${this.formatCurrency(this.oldRegime.taxableIncome)}</span>
                        </div>
                    </div>
                </div>
                
                <!-- New Regime Box -->
                <div class="card-light ${recommended === 'new' ? 'ring-2 ring-green-500' : ''}">
                    <div class="flex items-center justify-between mb-4">
                        <h2 class="text-xl font-bold text-text-primary">New Regime</h2>
                        ${recommended === 'new' ? '<span class="px-3 py-1 bg-green-500 text-white text-xs font-bold rounded-full">RECOMMENDED</span>' : ''}
                    </div>
                    
                    <div class="space-y-3">
                        <div class="flex justify-between items-center py-2 border-b">
                            <span class="text-sm font-medium text-text-muted">Gross Total Income</span>
                            <span class="text-lg font-bold">${this.formatCurrency(this.newRegime.gti)}</span>
                        </div>
                        
                        <div class="flex justify-between items-center py-2 border-b">
                            <span class="text-sm font-medium text-text-muted">Total Deductions</span>
                            <span class="text-lg font-bold text-green-600">-${this.formatCurrency(this.newRegime.deductions)}</span>
                        </div>
                        
                        <div class="flex justify-between items-center py-3 bg-green-50 rounded-lg px-4">
                            <span class="text-sm font-semibold text-text-primary">Taxable Income</span>
                            <span class="text-xl font-bold text-accent-green">${this.formatCurrency(this.newRegime.taxableIncome)}</span>
                        </div>
                    </div>
                </div>
            </div>
            
            <!-- Income Breakdown -->
            <div class="card-light mb-6">
                <h3 class="text-lg font-bold mb-4">Income Breakdown</h3>
                <div class="space-y-3">
                    ${this.buildIncomeBreakdown()}
                </div>
            </div>
            
            <!-- Deductions Breakdown (Old Regime) -->
            <div class="card-light mb-6">
                <h3 class="text-lg font-bold mb-4">Deductions Applied (Old Regime)</h3>
                <div class="space-y-3">
                    ${this.buildDeductionsBreakdown()}
                </div>
            </div>
            
            <!-- Deductions Breakdown (New Regime) -->
            <div class="card-light mb-6">
                <h3 class="text-lg font-bold mb-4">Deductions Applied (New Regime)</h3>
                <div class="space-y-3">
                    ${this.buildNewRegimeDeductionsBreakdown()}
                </div>
            </div>
            
            <!-- Action Buttons -->
            <div class="flex gap-4 no-print">
                <button onclick="ExportManager.exportTaxSummary()" class="btn btn-outline flex-1">
                    <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 10v6m0 0l-3-3m3 3l3-3m2 8H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z"/>
                    </svg>
                    Export Summary
                </button>
                <button onclick="Router.navigate('recommendations')" class="btn btn-primary btn-lg flex-1">
                    View Tax Optimization Recommendations
                    <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 7l5 5m0 0l-5 5m5-5H6"/>
                    </svg>
                </button>
            </div>
        `;
    },
    
    buildIncomeBreakdown() {
        if (!this.incomeData) return '<p class="text-text-muted text-sm">No income data available</p>';
        
        const items = [];
        
        // Salary components
        const basicSalary = parseFloat(this.incomeData.basic_salary || 0);
        if (basicSalary > 0) items.push({ label: 'Basic Salary', value: basicSalary });
        
        const hra = parseFloat(this.incomeData.hra_received || 0);
        if (hra > 0) items.push({ label: 'HRA Received', value: hra });
        
        const specialAllowance = parseFloat(this.incomeData.special_allowance || 0);
        if (specialAllowance > 0) items.push({ label: 'Special Allowance', value: specialAllowance });
        
        const bonus = parseFloat(this.incomeData.bonus || 0);
        if (bonus > 0) items.push({ label: 'Bonus', value: bonus });
        
        const otherAllowances = parseFloat(this.incomeData.other_allowances || 0);
        if (otherAllowances > 0) items.push({ label: 'Other Allowances', value: otherAllowances });
        
        // House Property
        const rentalIncome = parseFloat(this.incomeData.rental_income || 0);
        if (rentalIncome > 0) items.push({ label: 'Rental Income', value: rentalIncome });
        
        // Capital Gains
        const stcg = parseFloat(this.incomeData.stcg || 0);
        if (stcg > 0) items.push({ label: 'Short Term Capital Gains', value: stcg });
        
        const ltcg = parseFloat(this.incomeData.ltcg || 0);
        if (ltcg > 0) items.push({ label: 'Long Term Capital Gains', value: ltcg });
        
        // Other Sources
        const interestIncome = parseFloat(this.incomeData.interest_income || 0);
        if (interestIncome > 0) items.push({ label: 'Interest Income', value: interestIncome });
        
        const dividendIncome = parseFloat(this.incomeData.dividend_income || 0);
        if (dividendIncome > 0) items.push({ label: 'Dividend Income', value: dividendIncome });
        
        const otherIncome = parseFloat(this.incomeData.other_income || 0);
        if (otherIncome > 0) items.push({ label: 'Other Income', value: otherIncome });
        
        if (items.length === 0) return '<p class="text-text-muted text-sm">No income sources found</p>';
        
        return items.map(item => `
            <div class="flex justify-between items-center">
                <span class="text-sm text-text-muted">${item.label}</span>
                <span class="font-semibold">${this.formatCurrency(item.value)}</span>
            </div>
        `).join('');
    },
    
    buildDeductionsBreakdown() {
        if (!this.deductionsData) return '<p class="text-text-muted text-sm">No deductions available</p>';
        
        const data = this.deductionsData;
        const age = parseInt(data.age || 0);
        const parents_senior = data.parents_senior_citizen === true || data.parents_senior_citizen === 'true';
        let html = '';
        
        // 1. SECTION 80C (Combined cap: ₹1.5L)
        const section80cItems = [
            { key: 'epf_employee', label: 'EPF Employee' },
            { key: 'ppf', label: 'PPF' },
            { key: 'lic_premium', label: 'LIC Premium' },
            { key: 'elss_investment', label: 'ELSS Investment' },
            { key: 'tuition_fees', label: 'Tuition Fees' },
            { key: 'home_loan_principal', label: 'Home Loan Principal' },
            { key: 'nps_employee', label: 'NPS (Employee)' },
            { key: 'sukanya_samriddhi', label: 'Sukanya Samriddhi' },
            { key: 'fd_5year', label: '5-Year FD' },
            { key: 'ulip', label: 'ULIP' },
            { key: 'nsc', label: 'NSC' },
            { key: 'pension_scheme', label: 'Pension Scheme' }
        ];
        
        let section80cTotal = 0;
        const section80cList = section80cItems
            .map(item => {
                const val = parseFloat(data[item.key] || 0);
                section80cTotal += val;
                return { label: item.label, value: val };
            })
            .filter(item => item.value > 0);
        
        if (section80cList.length > 0) {
            const capped80c = Math.min(section80cTotal, 150000);
            const isCapped = section80cTotal > 150000;
            
            html += `
                <div class="pb-3 mb-3 border-b">
                    <div class="font-semibold text-sm mb-2 flex justify-between items-center">
                        <span>Section 80C Deductions</span>
                        <span class="text-xs text-gray-500">(Max ₹1.5L)</span>
                    </div>
                    ${section80cList.map(item => `
                        <div class="flex justify-between text-sm pl-4 mb-1">
                            <span class="text-text-muted">${item.label}</span>
                            <span>${this.formatCurrency(item.value)}</span>
                        </div>
                    `).join('')}
                    <div class="flex justify-between text-sm font-semibold pl-4 mt-2 pt-2 border-t">
                        <span>Subtotal ${isCapped ? '<span class="text-xs text-red-600">(Capped)</span>' : ''}</span>
                        <span>${this.formatCurrency(section80cTotal)}</span>
                    </div>
                    ${isCapped ? `
                        <div class="flex justify-between text-sm font-bold pl-4 mt-1 text-green-600">
                            <span>Allowed Amount</span>
                            <span>${this.formatCurrency(capped80c)}</span>
                        </div>
                    ` : ''}
                </div>
            `;
        }
        
        // 2. SECTION 80CCD(1B) - Extra NPS
        const nps_extra = parseFloat(data.nps_80ccd1b || 0);
        if (nps_extra > 0) {
            const capped = Math.min(nps_extra, 50000);
            html += `
                <div class="pb-3 mb-3 border-b">
                    <div class="font-semibold text-sm mb-2 flex justify-between items-center">
                        <span>Section 80CCD(1B) - Extra NPS</span>
                        <span class="text-xs text-gray-500">(Max ₹50k)</span>
                    </div>
                    <div class="flex justify-between text-sm pl-4">
                        <span class="text-text-muted">NPS Additional</span>
                        <span class="font-semibold ${nps_extra > 50000 ? 'text-red-600' : ''}">${this.formatCurrency(nps_extra)}</span>
                    </div>
                    ${nps_extra > 50000 ? `
                        <div class="flex justify-between text-sm font-bold pl-4 mt-1 text-green-600">
                            <span>Allowed Amount</span>
                            <span>${this.formatCurrency(capped)}</span>
                        </div>
                    ` : ''}
                </div>
            `;
        }
        
        // 3. SECTION 80CCD(2) - Employer NPS (No cap)
        const employer_nps = parseFloat(data.employer_nps_80ccd2 || 0);
        if (employer_nps > 0) {
            html += `
                <div class="pb-3 mb-3 border-b">
                    <div class="font-semibold text-sm mb-2 flex justify-between items-center">
                        <span>Section 80CCD(2) - Employer NPS</span>
                        <span class="text-xs text-gray-500">(No Cap)</span>
                    </div>
                    <div class="flex justify-between text-sm pl-4">
                        <span class="text-text-muted">Employer NPS</span>
                        <span class="font-semibold">${this.formatCurrency(employer_nps)}</span>
                    </div>
                </div>
            `;
        }
        
        // 4. SECTION 80D - Health Insurance
        const health_self = parseFloat(data.health_insurance_self || 0);
        const health_parents = parseFloat(data.health_insurance_parents || 0);
        const preventive = parseFloat(data.preventive_checkup || 0);
        
        if (health_self > 0 || health_parents > 0 || preventive > 0) {
            const self_limit = age >= 60 ? 50000 : 25000;
            const parents_limit = parents_senior ? 50000 : 25000;
            const self_total = health_self + preventive;
            const self_allowed = Math.min(self_total, self_limit);
            const parents_allowed = Math.min(health_parents, parents_limit);
            
            html += `
                <div class="pb-3 mb-3 border-b">
                    <div class="font-semibold text-sm mb-2">Section 80D - Health Insurance</div>
                    ${health_self > 0 ? `
                        <div class="flex justify-between text-sm pl-4 mb-1">
                            <span class="text-text-muted">Self Insurance</span>
                            <span>${this.formatCurrency(health_self)}</span>
                        </div>
                    ` : ''}
                    ${preventive > 0 ? `
                        <div class="flex justify-between text-sm pl-4 mb-1">
                            <span class="text-text-muted">Preventive Checkup</span>
                            <span>${this.formatCurrency(preventive)}</span>
                        </div>
                    ` : ''}
                    ${self_total > 0 ? `
                        <div class="flex justify-between text-sm font-semibold pl-4 mt-1 text-green-600">
                            <span>Self Allowed (Max ${this.formatCurrency(self_limit)})</span>
                            <span>${this.formatCurrency(self_allowed)}</span>
                        </div>
                    ` : ''}
                    ${health_parents > 0 ? `
                        <div class="flex justify-between text-sm pl-4 mb-1 mt-2">
                            <span class="text-text-muted">Parents Insurance</span>
                            <span>${this.formatCurrency(health_parents)}</span>
                        </div>
                        <div class="flex justify-between text-sm font-semibold pl-4 mt-1 text-green-600">
                            <span>Parents Allowed (Max ${this.formatCurrency(parents_limit)})</span>
                            <span>${this.formatCurrency(parents_allowed)}</span>
                        </div>
                    ` : ''}
                </div>
            `;
        }
        
        // 5. SECTION 80E - Education Loan Interest (NO CAP)
        const edu_loan = parseFloat(data.education_loan_interest || 0);
        if (edu_loan > 0) {
            html += `
                <div class="pb-3 mb-3 border-b">
                    <div class="font-semibold text-sm mb-2 flex justify-between items-center">
                        <span>Section 80E - Education Loan</span>
                        <span class="text-xs text-green-600">(No Cap)</span>
                    </div>
                    <div class="flex justify-between text-sm pl-4">
                        <span class="text-text-muted">Loan Interest</span>
                        <span class="font-semibold">${this.formatCurrency(edu_loan)}</span>
                    </div>
                </div>
            `;
        }
        
        // 6. SECTION 24(b) - Home Loan Interest
        const home_loan_self = parseFloat(data.home_loan_interest_self || 0);
        const home_loan_letout = parseFloat(data.home_loan_interest_letout || 0);
        
        if (home_loan_self > 0 || home_loan_letout > 0) {
            html += `
                <div class="pb-3 mb-3 border-b">
                    <div class="font-semibold text-sm mb-2">Section 24(b) - Home Loan Interest</div>
                    ${home_loan_self > 0 ? `
                        <div class="flex justify-between text-sm pl-4 mb-1">
                            <span class="text-text-muted">Self-Occupied</span>
                            <span>${this.formatCurrency(home_loan_self)}</span>
                        </div>
                        <div class="flex justify-between text-sm font-semibold pl-4 mt-1 text-green-600">
                            <span>Allowed (Max ₹2L)</span>
                            <span>${this.formatCurrency(Math.min(home_loan_self, 200000))}</span>
                        </div>
                    ` : ''}
                    ${home_loan_letout > 0 ? `
                        <div class="flex justify-between text-sm pl-4 mb-1 mt-2">
                            <span class="text-text-muted">Let-Out Property</span>
                            <span>${this.formatCurrency(home_loan_letout)}</span>
                        </div>
                        <div class="text-xs text-green-600 pl-4">(No cap for let-out)</div>
                    ` : ''}
                </div>
            `;
        }
        
        // 7. Other Deductions (80G, 80TTA, etc.)
        const other_deductions = [];
        
        if (parseFloat(data.donation_80g || 0) > 0) {
            other_deductions.push({ label: 'Donations (80G)', value: parseFloat(data.donation_80g || 0) });
        }
        if (parseFloat(data.savings_interest_80tta || 0) > 0 || parseFloat(data.interest_savings_bank || 0) > 0) {
            const savings_int = parseFloat(data.savings_interest_80tta || 0) + parseFloat(data.interest_savings_bank || 0);
            const cap = age >= 60 ? 50000 : 10000;
            other_deductions.push({ 
                label: age >= 60 ? 'Savings Interest (80TTB)' : 'Savings Interest (80TTA)', 
                value: savings_int,
                capped: Math.min(savings_int, cap),
                note: `Max ${this.formatCurrency(cap)}`
            });
        }
        if (parseFloat(data.rent_80gg || 0) > 0) {
            const rent = parseFloat(data.rent_80gg || 0);
            other_deductions.push({ 
                label: 'Rent Paid (80GG)', 
                value: rent,
                capped: Math.min(rent, 60000),
                note: 'Max ₹60k'
            });
        }
        if (parseFloat(data.disability_80dd || 0) > 0 || parseFloat(data.disability_deduction_80u || 0) > 0) {
            other_deductions.push({ label: 'Disability (80U/80DD)', value: 75000 });
        }
        if (parseFloat(data.political_donation_80ggc || 0) > 0) {
            other_deductions.push({ label: 'Political Donations (80GGC)', value: parseFloat(data.political_donation_80ggc || 0) });
        }
        
        if (other_deductions.length > 0) {
            html += `
                <div class="pb-3 mb-3 border-b">
                    <div class="font-semibold text-sm mb-2">Other Deductions</div>
                    ${other_deductions.map(item => `
                        <div class="flex justify-between text-sm pl-4 mb-1">
                            <span class="text-text-muted">${item.label}</span>
                            <span>${this.formatCurrency(item.capped || item.value)}</span>
                        </div>
                        ${item.note ? `<div class="text-xs text-gray-500 pl-4">${item.note}</div>` : ''}
                    `).join('')}
                </div>
            `;
        }
        
        // 8. Standard Deduction
        html += `
            <div class="pb-3 mb-3 border-b">
                <div class="font-semibold text-sm mb-2">Standard Deduction</div>
                <div class="flex justify-between text-sm pl-4">
                    <span class="text-text-muted">Salary Standard Deduction</span>
                    <span class="font-semibold">₹50,000</span>
                </div>
            </div>
        `;
        
        // 9. HRA Exemption
        const hra_exempt = parseFloat(data.hra_exemption || 0);
        if (hra_exempt > 0) {
            html += `
                <div class="pb-3 mb-3 border-b">
                    <div class="font-semibold text-sm mb-2">HRA Exemption</div>
                    <div class="flex justify-between text-sm pl-4">
                        <span class="text-text-muted">HRA Exemption</span>
                        <span class="font-semibold">${this.formatCurrency(hra_exempt)}</span>
                    </div>
                </div>
            `;
        }
        
        return html || '<p class="text-text-muted text-sm">No deductions claimed</p>';
    },
    
    buildStatsPanel() {
        const savings = this.oldRegime.totalTax - this.newRegime.totalTax;
        const savingsPercent = this.oldRegime.totalTax > 0 ? 
            Math.round((Math.abs(savings) / this.oldRegime.totalTax) * 100) : 0;
        
        return createStatsPanel([
            {
                label: 'Gross Total Income',
                value: this.formatCurrency(this.oldRegime.gti),
                icon: '💰'
            },
            {
                label: 'Old Regime Deductions',
                value: this.formatCurrency(this.oldRegime.deductions),
                subtitle: '43 deductions',
                icon: '📊'
            },
            {
                label: 'Old Taxable Income',
                value: this.formatCurrency(this.oldRegime.taxableIncome),
                subtitle: 'After deductions',
                icon: '📉'
            },
            {
                label: 'New Regime Deductions',
                value: this.formatCurrency(this.newRegime.deductions),
                subtitle: 'Limited deductions',
                icon: '📋'
            },
            {
                label: 'New Taxable Income',
                value: this.formatCurrency(this.newRegime.taxableIncome),
                subtitle: 'After deductions',
                icon: '💵'
            },
            {
                label: 'Tax Savings',
                value: this.formatCurrency(Math.abs(savings)),
                subtitle: `${savingsPercent}% ${savings > 0 ? 'saved' : 'extra'}`,
                icon: savings > 0 ? '🎯' : '⚠️'
            },
            {
                label: 'Recommended Regime',
                value: savings > 0 ? 'New Regime' : 'Old Regime',
                subtitle: 'Best for your situation'
            }
        ]);
    },
    
    buildNewRegimeDeductionsBreakdown() {
        const items = [];
        
        // Standard Deduction (always ₹75,000)
        items.push({ label: 'Standard Deduction', value: 75000, note: 'Auto-applied' });
        
        if (this.deductionsNewData) {
            // Employer NPS (80CCD2)
            const employerNps = parseFloat(this.deductionsNewData.employer_nps || 0);
            if (employerNps > 0) {
                items.push({ label: 'Employer NPS (80CCD2)', value: employerNps, note: '10% of salary' });
            }
            
            // Home Loan Interest (let-out only)
            if (!this.deductionsNewData.is_self_occupied) {
                const homeLoan = parseFloat(this.deductionsNewData.home_loan_interest || 0);
                if (homeLoan > 0) {
                    items.push({ label: 'Home Loan Interest (24b)', value: homeLoan, note: 'Let-out property only' });
                }
            }
            
            // Agniveer Contribution
            const agniveer = parseFloat(this.deductionsNewData.agniveer_contribution || 0);
            if (agniveer > 0) {
                items.push({ label: 'Agniveer Corpus (80CCH)', value: agniveer, note: 'Full amount' });
            }
            
            // Business Deduction
            const additionalCost = parseFloat(this.deductionsNewData.additional_employee_cost || 0);
            if (additionalCost > 0) {
                const businessDeduction = additionalCost * 0.30;
                items.push({ label: 'Business Deduction (80JJAA)', value: businessDeduction, note: '30% of employee cost' });
            }
        } else if (this.deductionsData) {
            // Fallback: try to read employer NPS from old regime data
            const employerNps = parseFloat(this.deductionsData.employer_nps_80ccd2 || 0);
            if (employerNps > 0) {
                items.push({ label: 'Employer NPS (80CCD2)', value: employerNps, note: 'From old regime data' });
            }
        }
        
        if (items.length === 0) {
            return '<p class="text-text-muted text-sm">No deductions available for New Regime</p>';
        }
        
        const total = items.reduce((sum, item) => sum + item.value, 0);
        
        return `
            ${items.map(item => `
                <div class="flex justify-between items-start">
                    <div>
                        <div class="text-sm font-medium">${item.label}</div>
                        <div class="text-xs text-text-muted">${item.note}</div>
                    </div>
                    <span class="font-semibold">${this.formatCurrency(item.value)}</span>
                </div>
            `).join('')}
            <div class="pt-3 mt-3 border-t">
                <div class="flex justify-between items-center">
                    <span class="font-bold">Total Deductions</span>
                    <span class="font-bold text-lg text-green-600">${this.formatCurrency(total)}</span>
                </div>
            </div>
        `;
    },
    
    formatCurrency(value) {
        return '₹' + Math.round(value).toLocaleString('en-IN');
    },
    
    humanizeKey(key) {
        return key.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase());
    }
};
