/**
 * Base Questions Page - 14 ML Strategy Questions
 * CA-style thinking to identify tax-saving opportunities
 */
window.Pages['base-questions'] = {
    
    currentQuestion: 0,
    totalQuestions: 14,
    answers: {},
    
    init() {
        this.loadSavedAnswers();
        this.render();
        this.attachListeners();
        // Load previous data after DOM is ready
        setTimeout(() => this.loadPreviousData(), 100);
    },
    
    loadSavedAnswers() {
        const saved = localStorage.getItem('base_questions_data');
        if (saved) {
            this.answers = JSON.parse(saved);
        }
    },
    
    loadPreviousData() {
        // Load income data
        const incomeData = localStorage.getItem('income_data');
        if (incomeData) {
            const income = JSON.parse(incomeData);
            const gti = this.calculateGTI(income);
            const gtiDisplay = document.getElementById('display-gti');
            if (gtiDisplay) {
                gtiDisplay.textContent = this.formatCurrency(gti);
            }
        }
        
        // Load deductions data
        const deductionsData = localStorage.getItem('deductions_data');
        if (deductionsData) {
            const deductions = JSON.parse(deductionsData);
            const total = this.calculateTotalDeductions(deductions);
            const deductionsDisplay = document.getElementById('display-deductions');
            if (deductionsDisplay) {
                deductionsDisplay.textContent = this.formatCurrency(total);
            }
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
    
    calculateTotalDeductions(deductions) {
        let total = 0;
        // 80C items
        total += parseFloat(deductions.epf_employee || 0);
        total += parseFloat(deductions.ppf || 0);
        total += parseFloat(deductions.lic_premium || 0);
        total += parseFloat(deductions.elss_investment || 0);
        // 80D
        total += parseFloat(deductions.health_insurance_self || 0);
        total += parseFloat(deductions.health_insurance_parents || 0);
        // NPS 80CCD1B
        total += parseFloat(deductions.nps_80ccd1b || 0);
        // Home loan
        total += parseFloat(deductions.home_loan_interest_self || 0);
        return Math.min(total, 1000000); // Cap at reasonable limit
    },
    
    formatCurrency(amount) {
        return '₹' + Math.round(amount).toLocaleString('en-IN');
    },
    
    render() {
        const container = document.getElementById('base-questions-page');
        if (!container) return;
        
        const mainContent = this.buildForm();
        
        container.innerHTML = `
            <div class="max-w-7xl mx-auto">
                <!-- Page Header -->
                <div class="mb-8">
                    <h1 class="text-headline mb-2">Strategy Analysis Questions</h1>
                    <p class="text-text-muted">Help us identify the best tax-saving strategies for you</p>
                    ${showProgress(Math.round((Object.keys(this.answers).length / this.totalQuestions) * 100))}
                </div>
                
                ${mainContent}
            </div>
        `;
    },
    
    buildForm() {
        return `
            <form id="questions-form" class="space-y-6">
                
                <!-- Question 1: Equity Holdings -->
                <div class="card-light">
                    <div class="flex items-start gap-4">
                        <div class="flex-shrink-0 w-10 h-10 rounded-full bg-accent-blue text-white flex items-center justify-center font-bold text-sm">
                            1
                        </div>
                        <div class="flex-1">
                            <h3 class="text-title mb-3">Do you have equity investments (stocks/mutual funds)?</h3>
                            <div class="flex gap-4">
                                <label class="flex items-center gap-2 cursor-pointer">
                                    <input type="radio" name="equity_holdings" value="yes" class="w-4 h-4">
                                    <span>Yes</span>
                                </label>
                                <label class="flex items-center gap-2 cursor-pointer">
                                    <input type="radio" name="equity_holdings" value="no" class="w-4 h-4">
                                    <span>No</span>
                                </label>
                            </div>
                        </div>
                    </div>
                </div>
                
                <!-- Question 2: Donations -->
                <div class="card-light">
                    <div class="flex items-start gap-4">
                        <div class="flex-shrink-0 w-10 h-10 rounded-full bg-accent-blue text-white flex items-center justify-center font-bold text-sm">
                            2
                        </div>
                        <div class="flex-1">
                            <h3 class="text-title mb-3">Did you make any charitable donations this year?</h3>
                            <div class="flex gap-4">
                                <label class="flex items-center gap-2 cursor-pointer">
                                    <input type="radio" name="donations" value="yes" class="w-4 h-4">
                                    <span>Yes</span>
                                </label>
                                <label class="flex items-center gap-2 cursor-pointer">
                                    <input type="radio" name="donations" value="no" class="w-4 h-4">
                                    <span>No</span>
                                </label>
                            </div>
                        </div>
                    </div>
                </div>
                
                <!-- Question 3: Adult Children -->
                <div class="card-light">
                    <div class="flex items-start gap-4">
                        <div class="flex-shrink-0 w-10 h-10 rounded-full bg-accent-blue text-white flex items-center justify-center font-bold text-sm">
                            3
                        </div>
                        <div class="flex-1">
                            <h3 class="text-title mb-3">Do you have adult children (age 18+)?</h3>
                            <div class="flex gap-4">
                                <label class="flex items-center gap-2 cursor-pointer">
                                    <input type="radio" name="adult_children" value="yes" class="w-4 h-4">
                                    <span>Yes</span>
                                </label>
                                <label class="flex items-center gap-2 cursor-pointer">
                                    <input type="radio" name="adult_children" value="no" class="w-4 h-4">
                                    <span>No</span>
                                </label>
                            </div>
                        </div>
                    </div>
                </div>
                
                <!-- Question 4: Parents -->
                <div class="card-light">
                    <div class="flex items-start gap-4">
                        <div class="flex-shrink-0 w-10 h-10 rounded-full bg-accent-blue text-white flex items-center justify-center font-bold text-sm">
                            4
                        </div>
                        <div class="flex-1">
                            <h3 class="text-title mb-3">Are your parents alive?</h3>
                            <div class="flex gap-4">
                                <label class="flex items-center gap-2 cursor-pointer">
                                    <input type="radio" name="has_parents" value="yes" class="w-4 h-4">
                                    <span>Yes</span>
                                </label>
                                <label class="flex items-center gap-2 cursor-pointer">
                                    <input type="radio" name="has_parents" value="no" class="w-4 h-4">
                                    <span>No</span>
                                </label>
                            </div>
                        </div>
                    </div>
                </div>
                
                <!-- Question 5: Parents Income -->
                <div class="card-light">
                    <div class="flex items-start gap-4">
                        <div class="flex-shrink-0 w-10 h-10 rounded-full bg-accent-blue text-white flex items-center justify-center font-bold text-sm">
                            5
                        </div>
                        <div class="flex-1">
                            <h3 class="text-title mb-3">What is your parents' approximate annual income?</h3>
                            <div class="space-y-2">
                                <label class="flex items-center gap-2 cursor-pointer">
                                    <input type="radio" name="parents_income" value="0" class="w-4 h-4">
                                    <span>No income / Less than ₹2.5L</span>
                                </label>
                                <label class="flex items-center gap-2 cursor-pointer">
                                    <input type="radio" name="parents_income" value="1" class="w-4 h-4">
                                    <span>₹2.5L - ₹5L</span>
                                </label>
                                <label class="flex items-center gap-2 cursor-pointer">
                                    <input type="radio" name="parents_income" value="2" class="w-4 h-4">
                                    <span>₹5L - ₹10L</span>
                                </label>
                                <label class="flex items-center gap-2 cursor-pointer">
                                    <input type="radio" name="parents_income" value="3" class="w-4 h-4">
                                    <span>Above ₹10L</span>
                                </label>
                            </div>
                        </div>
                    </div>
                </div>
                
                <!-- Question 6: Married -->
                <div class="card-light">
                    <div class="flex items-start gap-4">
                        <div class="flex-shrink-0 w-10 h-10 rounded-full bg-accent-blue text-white flex items-center justify-center font-bold text-sm">
                            6
                        </div>
                        <div class="flex-1">
                            <h3 class="text-title mb-3">Are you married?</h3>
                            <div class="flex gap-4">
                                <label class="flex items-center gap-2 cursor-pointer">
                                    <input type="radio" name="married" value="yes" class="w-4 h-4">
                                    <span>Yes</span>
                                </label>
                                <label class="flex items-center gap-2 cursor-pointer">
                                    <input type="radio" name="married" value="no" class="w-4 h-4">
                                    <span>No</span>
                                </label>
                            </div>
                        </div>
                    </div>
                </div>
                
                <!-- Question 7: Spouse Income -->
                <div class="card-light">
                    <div class="flex items-start gap-4">
                        <div class="flex-shrink-0 w-10 h-10 rounded-full bg-accent-blue text-white flex items-center justify-center font-bold text-sm">
                            7
                        </div>
                        <div class="flex-1">
                            <h3 class="text-title mb-3">Does your spouse have taxable income?</h3>
                            <div class="flex gap-4">
                                <label class="flex items-center gap-2 cursor-pointer">
                                    <input type="radio" name="spouse_income" value="yes" class="w-4 h-4">
                                    <span>Yes</span>
                                </label>
                                <label class="flex items-center gap-2 cursor-pointer">
                                    <input type="radio" name="spouse_income" value="no" class="w-4 h-4">
                                    <span>No</span>
                                </label>
                            </div>
                        </div>
                    </div>
                </div>
                
                <!-- Question 8: House Ownership -->
                <div class="card-light">
                    <div class="flex items-start gap-4">
                        <div class="flex-shrink-0 w-10 h-10 rounded-full bg-accent-blue text-white flex items-center justify-center font-bold text-sm">
                            8
                        </div>
                        <div class="flex-1">
                            <h3 class="text-title mb-3">Do you own a house?</h3>
                            <div class="flex gap-4">
                                <label class="flex items-center gap-2 cursor-pointer">
                                    <input type="radio" name="owns_house" value="yes" class="w-4 h-4">
                                    <span>Yes</span>
                                </label>
                                <label class="flex items-center gap-2 cursor-pointer">
                                    <input type="radio" name="owns_house" value="no" class="w-4 h-4">
                                    <span>No</span>
                                </label>
                            </div>
                        </div>
                    </div>
                </div>
                
                <!-- Question 9: Home Loan -->
                <div class="card-light">
                    <div class="flex items-start gap-4">
                        <div class="flex-shrink-0 w-10 h-10 rounded-full bg-accent-blue text-white flex items-center justify-center font-bold text-sm">
                            9
                        </div>
                        <div class="flex-1">
                            <h3 class="text-title mb-3">Do you have a home loan?</h3>
                            <div class="flex gap-4">
                                <label class="flex items-center gap-2 cursor-pointer">
                                    <input type="radio" name="has_home_loan" value="yes" class="w-4 h-4">
                                    <span>Yes</span>
                                </label>
                                <label class="flex items-center gap-2 cursor-pointer">
                                    <input type="radio" name="has_home_loan" value="no" class="w-4 h-4">
                                    <span>No</span>
                                </label>
                            </div>
                        </div>
                    </div>
                </div>
                
                <!-- Question 10: Senior Citizen -->
                <div class="card-light">
                    <div class="flex items-start gap-4">
                        <div class="flex-shrink-0 w-10 h-10 rounded-full bg-accent-blue text-white flex items-center justify-center font-bold text-sm">
                            10
                        </div>
                        <div class="flex-1">
                            <h3 class="text-title mb-3">Are you 60 years or older?</h3>
                            <div class="flex gap-4">
                                <label class="flex items-center gap-2 cursor-pointer">
                                    <input type="radio" name="senior_citizen" value="yes" class="w-4 h-4">
                                    <span>Yes</span>
                                </label>
                                <label class="flex items-center gap-2 cursor-pointer">
                                    <input type="radio" name="senior_citizen" value="no" class="w-4 h-4">
                                    <span>No</span>
                                </label>
                            </div>
                        </div>
                    </div>
                </div>
                
                <!-- Question 11: Health Issues -->
                <div class="card-light">
                    <div class="flex items-start gap-4">
                        <div class="flex-shrink-0 w-10 h-10 rounded-full bg-accent-blue text-white flex items-center justify-center font-bold text-sm">
                            11
                        </div>
                        <div class="flex-1">
                            <h3 class="text-title mb-3">Do you or your dependents have any disabilities/serious health conditions?</h3>
                            <div class="flex gap-4">
                                <label class="flex items-center gap-2 cursor-pointer">
                                    <input type="radio" name="health_issues" value="yes" class="w-4 h-4">
                                    <span>Yes</span>
                                </label>
                                <label class="flex items-center gap-2 cursor-pointer">
                                    <input type="radio" name="health_issues" value="no" class="w-4 h-4">
                                    <span>No</span>
                                </label>
                            </div>
                        </div>
                    </div>
                </div>
                
                <!-- Question 12: Business Income -->
                <div class="card-light">
                    <div class="flex items-start gap-4">
                        <div class="flex-shrink-0 w-10 h-10 rounded-full bg-accent-blue text-white flex items-center justify-center font-bold text-sm">
                            12
                        </div>
                        <div class="flex-1">
                            <h3 class="text-title mb-3">Do you have business or freelance income?</h3>
                            <div class="flex gap-4">
                                <label class="flex items-center gap-2 cursor-pointer">
                                    <input type="radio" name="business_income" value="yes" class="w-4 h-4">
                                    <span>Yes</span>
                                </label>
                                <label class="flex items-center gap-2 cursor-pointer">
                                    <input type="radio" name="business_income" value="no" class="w-4 h-4">
                                    <span>No</span>
                                </label>
                            </div>
                        </div>
                    </div>
                </div>
                
                <!-- Question 13: Rental Income -->
                <div class="card-light">
                    <div class="flex items-start gap-4">
                        <div class="flex-shrink-0 w-10 h-10 rounded-full bg-accent-blue text-white flex items-center justify-center font-bold text-sm">
                            13
                        </div>
                        <div class="flex-1">
                            <h3 class="text-title mb-3">Do you have rental income from property?</h3>
                            <div class="flex gap-4">
                                <label class="flex items-center gap-2 cursor-pointer">
                                    <input type="radio" name="rental_income" value="yes" class="w-4 h-4">
                                    <span>Yes</span>
                                </label>
                                <label class="flex items-center gap-2 cursor-pointer">
                                    <input type="radio" name="rental_income" value="no" class="w-4 h-4">
                                    <span>No</span>
                                </label>
                            </div>
                        </div>
                    </div>
                </div>
                
                <!-- Question 14: Education Loan -->
                <div class="card-light">
                    <div class="flex items-start gap-4">
                        <div class="flex-shrink-0 w-10 h-10 rounded-full bg-accent-blue text-white flex items-center justify-center font-bold text-sm">
                            14
                        </div>
                        <div class="flex-1">
                            <h3 class="text-title mb-3">Do you have an education loan?</h3>
                            <div class="flex gap-4">
                                <label class="flex items-center gap-2 cursor-pointer">
                                    <input type="radio" name="education_loan" value="yes" class="w-4 h-4">
                                    <span>Yes</span>
                                </label>
                                <label class="flex items-center gap-2 cursor-pointer">
                                    <input type="radio" name="education_loan" value="no" class="w-4 h-4">
                                    <span>No</span>
                                </label>
                            </div>
                        </div>
                    </div>
                </div>
                
                <!-- Submit Button -->
                <div class="flex gap-4">
                    <button type="submit" class="btn btn-primary btn-lg flex-1">
                        Analyze Strategies
                        <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 7l5 5m0 0l-5 5m5-5H6"/>
                        </svg>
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
                value: '<span id="display-deductions" class="text-accent-green">₹0</span>',
                subtitle: 'From deductions form',
                icon: '💰'
            },
            {
                label: 'Questions Answered',
                value: '<span id="q-progress">' + Object.keys(this.answers).length + ' / 14</span>',
                subtitle: 'Complete all for best results',
                icon: '📋'
            },
            {
                label: 'Progress',
                value: '<span id="q-percentage">' + Math.round((Object.keys(this.answers).length / 14) * 100) + '%</span>'
            }
        ]);
    },
    
    attachListeners() {
        const form = document.getElementById('questions-form');
        if (!form) return;
        
        // Track answers
        form.querySelectorAll('input[type="radio"]').forEach(radio => {
            radio.addEventListener('change', (e) => {
                Router.setUnsavedChanges(true);
                this.answers[e.target.name] = e.target.value;
                this.updateStats();
                this.saveAnswers();
            });
        });
        
        // Form submission
        form.addEventListener('submit', (e) => {
            e.preventDefault();
            Router.setUnsavedChanges(false);
            this.handleSubmit();
        });
        
        // Restore saved answers
        this.restoreSavedAnswers(form);
    },
    
    restoreSavedAnswers(form) {
        Object.keys(this.answers).forEach(name => {
            const radio = form.querySelector(`input[name="${name}"][value="${this.answers[name]}"]`);
            if (radio) {
                radio.checked = true;
                // Trigger change to show conditional questions
                radio.dispatchEvent(new Event('change'));
            }
        });
    },
    
    updateStats() {
         const answered = Object.keys(this.answers).length;

    const progressEl = document.getElementById('q-progress');
    const percentageEl = document.getElementById('q-percentage');

    if (progressEl) {
        progressEl.textContent = `${answered} / 14`;
    }

    if (percentageEl) {
        percentageEl.textContent = `${Math.round((answered / 14) * 100)}%`;
    }
    },
    
    saveAnswers() {
        localStorage.setItem('base_questions_data', JSON.stringify(this.answers));
    },
    
    async handleSubmit() {
        const answered = Object.keys(this.answers).length;
        
        if (answered < 14) {
            const form = document.getElementById('questions-form');
            const errors = {};
            
            // Find unanswered questions
            const questionNames = ['equity_holdings', 'donations', 'adult_children', 'has_parents', 
                'married', 'owns_house', 'senior_citizen', 'health_issues', 'business_income', 
                'rental_income', 'education_loan'];
            
            questionNames.forEach(name => {
                if (!this.answers[name]) {
                    errors[name] = ['Please answer this question'];
                }
            });
            
            Validator.showSummaryError(form, errors);
            alert(`❌ Please answer all questions.\n\n${answered}/14 completed.`);
            return;
        }
        
        console.log('Base questions submitted:', this.answers);
        
        try {
            // Get income and deductions data from previous steps
            const incomeData = JSON.parse(localStorage.getItem('income_data') || '{}');
            const deductionsData = JSON.parse(localStorage.getItem('deductions_data') || '{}');
            
            // Transform frontend answers to match backend BaseQuestionsInput field names
            const sessionId = localStorage.getItem('session_id') || API.sessionId;
            
            // Map frontend field names to backend expected IDs (from base_questions.json)
            const baseQuestionsPayload = {
                // Core identification
                user_id: sessionId,
                financial_year: "2025",
                
                // Question 1: Equity holdings
                equity_holdings: this.answers.equity_holdings === 'yes',
                
                // Question 2: Donations
                donations: this.answers.donations === 'yes',
                
                // Question 3: Adult children
                adult_children: this.answers.adult_children === 'yes',
                
                // Question 4: Parents exist (frontend uses has_parents)
                parents_exist: this.answers.has_parents === 'yes',
                
                // Question 5: Parents income (only if parents exist)
                parents_income: this.answers.has_parents === 'yes' ? parseInt(this.answers.parents_income || 0) : 0,
                
                // Question 6: Married
                married: this.answers.married === 'yes',
                
                // Question 7: Spouse income (only if married)
                spouse_income: this.answers.married === 'yes' && this.answers.spouse_income === 'yes',
                
                // Question 8: Home ownership (frontend uses owns_house)
                home_ownership: this.answers.owns_house === 'yes',
                
                // Question 9: Home loan (frontend uses has_home_loan)
                home_loan: this.answers.owns_house === 'yes' && this.answers.has_home_loan === 'yes',
                
                // Question 10: Senior citizen
                senior_citizen: this.answers.senior_citizen === 'yes',
                
                // Question 11: Health issues
                health_issues: this.answers.health_issues === 'yes',
                
                // Question 12: Business income
                business_income: this.answers.business_income === 'yes',
                
                // Question 13: Rental income
                rental_income: this.answers.rental_income === 'yes',
                
                // Question 14: Education loan
                education_loan: this.answers.education_loan === 'yes',
                
                // Question 15: Salaried employee (infer from income data)
                salaried_employee: parseFloat(incomeData.salary || 0) > 0,
                
                // Question 16: Family relationships (extended family)
                family_relationships: false  // Not asked in current UI, default to false
            };
            
            console.log('Transformed payload:', baseQuestionsPayload);
            
            // STEP 2: Submit base questions and get deterministically filtered strategies
            LoadingManager.start('🤖 Analyzing your profile...', 3);
            LoadingManager.updateProgress(1, 'Matching strategies to your situation...');
            
            // Send payload to /api/questions/base/submit (which forwards to /api/strategies/filter)
            const filterResponse = await API.submitBaseQuestions({
                session_id: sessionId,
                answers: baseQuestionsPayload
            });
            
            console.log('ML Scoring Response:', filterResponse);
            
            // Stage 2: Extract enabled strategies from deterministic matching
            LoadingManager.updateProgress(2, 'Processing enabled strategies...');
            await new Promise(resolve => setTimeout(resolve, 800));
            
            // Extract filtered strategies from backend response (all deterministically enabled strategies)
            let topStrategies = [];
            if (filterResponse && filterResponse.data && filterResponse.data.top_strategies) {
                topStrategies = filterResponse.data.top_strategies.map(s => ({
                    id: s.strategy_id,
                    score: s.score,
                    name: s.strategy_name,
                    rank: s.rank
                }));
            }
            
            // Stage 3: Prepare for adaptive questions (N strategies × 5-7 questions each)
            LoadingManager.updateProgress(3, `Identified ${topStrategies.length} strategies for detailed analysis`);
            await new Promise(resolve => setTimeout(resolve, 500));
            
            if (topStrategies.length > 0) {
                // Store identified strategies for adaptive questions page
                localStorage.setItem('identified_strategies', JSON.stringify(topStrategies));
                localStorage.setItem('base_questions_payload', JSON.stringify(baseQuestionsPayload));
                
                console.log(`✅ Step 2 Complete: ${topStrategies.length} strategies identified`, topStrategies);
            } else {
                LoadingManager.stop();
                alert('⚠️ No strategies identified. Please check your inputs or contact support.');
                return;
            }
            
            LoadingManager.stop();
            
            // Navigate to adaptive questions
            Router.navigate('adaptive-questions');
        } catch (error) {
            console.error('Failed to submit base questions:', error);
            LoadingManager.stop();
            alert('❌ Failed to analyze strategies. Please try again or contact support.\n\nError: ' + (error.message || 'Unknown error'));
        }
    }
};
