/**
 * Adaptive Questions Page - Strategy-Specific Questions
 * Dynamic questions based on ML-identified strategies
 */
window.Pages['adaptive-questions'] = {
    
    identifiedStrategies: [],
    questions: [],
    answers: {},
    
    async init() {
        this.loadIdentifiedStrategies();
        this.loadSavedAnswers();
        await this.generateQuestions();
        this.render();
        this.attachListeners();
    },
    
    loadIdentifiedStrategies() {
        const saved = localStorage.getItem('identified_strategies');
        if (saved) {
            this.identifiedStrategies = JSON.parse(saved);
        } else {
            // No strategies found - redirect back to base questions
            alert('⚠️ No strategies identified. Please complete base questions first.');
            Router.navigate('base-questions');
        }
    },
    
    loadSavedAnswers() {
        const saved = localStorage.getItem('adaptive_questions_data');
        if (saved) {
            this.answers = JSON.parse(saved);
        }
    },
    
    async generateQuestions() {
        // Fetch questions from backend based on identified strategies
        const strategyIds = this.identifiedStrategies.map(s => s.id);
        const userId = localStorage.getItem('user_id') || 'user_' + Date.now();
        
        try {
            console.log('📡 Fetching adaptive questions for strategies:', strategyIds);
            
            const response = await fetch('http://127.0.0.1:8000/api/strategies/adaptive-questions', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    user_id: userId,
                    strategy_ids: strategyIds
                })
            });
            
            if (!response.ok) {
                throw new Error(`Backend returned ${response.status}`);
            }
            
            const result = await response.json();
            console.log('✅ Received adaptive questions:', result);
            
            // Transform backend questions to frontend format
            if (result.data && result.data.strategy_questions) {
                this.questions = [];
                this.identifiedStrategies.forEach(strategy => {
                    const strategyQuestions = result.data.strategy_questions[strategy.id] || [];
                    strategyQuestions.forEach(q => {
                        // Convert backend types to frontend types
                        let questionType = q.question_type;
                        if (questionType === 'yes_no') questionType = 'boolean';
                        if (questionType === 'numeric') questionType = 'number';
                        
                        this.questions.push({
                            id: q.question_id,
                            text: q.question_text,
                            type: questionType,
                            options: q.options,
                            validation: q.validation,
                            strategyId: strategy.id,
                            strategyName: strategy.name,
                            strategyScore: strategy.score,
                            questionIndex: this.questions.length + 1
                        });
                    });
                });
                
                console.log(`✅ Loaded ${this.questions.length} adaptive questions for ${this.identifiedStrategies.length} strategies`);
            } else {
                throw new Error('Invalid response format from backend');
            }
            
        } catch (error) {
            console.error('❌ Failed to fetch adaptive questions from backend:', error);
            alert('Failed to load questions from backend. Using fallback questions.');
            this.generateQuestionsFallback();
        }
    },
    
    generateQuestionsFallback() {
        // Fallback: Hardcoded questions in case backend API fails
        const questionBank = {
            'ltcg_optimization': [
                { id: 'ltcg_amount', text: 'What is your approximate LTCG from equity this year?', type: 'range', 
                  options: ['Less than ₹50k', '₹50k - ₹1L', '₹1L - ₹2L', 'More than ₹2L'] },
                { id: 'ltcg_near_threshold', text: 'Are you close to the ₹1L LTCG exemption threshold (within ±20k)?', type: 'boolean' },
                { id: 'unrealized_gains', text: 'Do you have unrealized gains in equity holdings?', type: 'boolean' },
                { id: 'willing_to_sell_rebuy', text: 'Are you willing to sell and rebuy stocks for tax harvesting?', type: 'boolean' },
                { id: 'portfolio_diversified', text: 'Is your equity portfolio well-diversified (5+ stocks/funds)?', type: 'boolean' }
            ],
            'parent_investment_routing': [
                { id: 'parents_financial_literacy', text: 'Are your parents comfortable managing investments?', type: 'boolean' },
                { id: 'parents_willing', text: 'Are your parents willing to help with tax-saving strategies?', type: 'boolean' },
                { id: 'gift_amount_capacity', text: 'How much can you afford to gift to parents annually?', type: 'range',
                  options: ['Less than ₹50k', '₹50k - ₹1L', '₹1L - ₹2L', 'More than ₹2L'] },
                { id: 'understand_gift_tax', text: 'Do you understand gift tax rules and documentation?', type: 'boolean' },
                { id: 'parents_have_pan', text: 'Do your parents have PAN cards?', type: 'boolean' }
            ],
            '80g_donations': [
                { id: 'donation_amount', text: 'How much do you donate annually?', type: 'range',
                  options: ['Less than ₹10k', '₹10k - ₹25k', '₹25k - ₹50k', 'More than ₹50k'] },
                { id: 'has_80g_receipts', text: 'Do you have 80G-eligible donation receipts?', type: 'boolean' },
                { id: 'willing_to_increase_donations', text: 'Are you willing to increase charitable donations for tax benefits?', type: 'boolean' },
                { id: 'prefers_specific_causes', text: 'Do you prefer donating to specific causes/organizations?', type: 'boolean' }
            ],
            'huf_creation': [
                { id: 'hindu_religion', text: 'Are you Hindu, Jain, Sikh, or Buddhist? (HUF eligibility requirement)', type: 'boolean' },
                { id: 'has_ancestral_property', text: 'Do you have ancestral property or joint family assets?', type: 'boolean' },
                { id: 'willing_complexity', text: 'Are you comfortable with additional tax filings and compliance?', type: 'boolean' },
                { id: 'family_agreement', text: 'Would your family members agree to HUF formation?', type: 'boolean' },
                { id: 'has_ca_support', text: 'Do you have access to a CA for HUF setup and filing?', type: 'boolean' }
            ],
            'senior_parent_insurance': [
                { id: 'parents_senior_citizen', text: 'Are your parents senior citizens (60+)?', type: 'boolean' },
                { id: 'parents_health_status', text: 'What is your parents\' health status?', type: 'range',
                  options: ['Good health, no pre-existing conditions', 'Minor health issues', 'Chronic conditions but stable', 'Serious health conditions'] },
                { id: 'currently_paying_insurance', text: 'Are you already paying health insurance for parents?', type: 'boolean' },
                { id: 'insurance_premium_amount', text: 'If yes, what is the annual premium?', type: 'range',
                  options: ['Not paying', 'Less than ₹25k', '₹25k - ₹50k', 'More than ₹50k'] },
                { id: 'can_afford_premium', text: 'Can you afford ₹25k-50k annual premium for parent insurance?', type: 'boolean' }
            ],
            'nps_80ccd1b': [
                { id: 'has_nps_account', text: 'Do you have an NPS Tier-I account?', type: 'boolean' },
                { id: 'willing_to_contribute_extra_nps', text: 'Can you contribute an extra ₹50,000 to NPS this financial year?', type: 'boolean' },
                { id: 'total_80c_utilized_so_far', text: 'How much of the ₹1.5L 80C limit have you already used?', type: 'range',
                  options: ['Less than ₹50k', '₹50k - ₹1L', '₹1L - ₹1.5L', 'Full ₹1.5L exhausted'] },
                { id: 'employer_nps_contribution_percent', text: 'Does your employer contribute to NPS? If yes, what percentage of salary?', type: 'range',
                  options: ['No employer contribution', 'Less than 5%', '5-10%', 'More than 10%'] },
                { id: 'can_lock_funds_years', text: 'Are you comfortable locking extra contribution in NPS for long term (until retirement)?', type: 'boolean' }
            ],
            'gift_to_children': [
                { id: 'children_are_adults', text: 'Are the intended recipients adults (18 years or older)?', type: 'boolean' },
                { id: 'amount_to_gift', text: 'Approximately how much do you plan to gift?', type: 'range',
                  options: ['Less than ₹1L', '₹1L - ₹5L', '₹5L - ₹10L', 'More than ₹10L'] },
                { id: 'children_income_bracket', text: 'Are the children in lower tax brackets than you?', type: 'range',
                  options: ['Nil/no income', 'Low bracket (< 5L)', 'Mid bracket (5-10L)', 'High bracket (> 10L)'] },
                { id: 'gift_mode', text: 'How will the gift be transferred?', type: 'range',
                  options: ['Bank transfer/UPI', 'Cheque', 'Cash (limited to ₹50k)'] },
                { id: 'willing_to_document', text: 'Can you maintain gift deed and bank transfer proofs?', type: 'boolean' }
            ],
            'interest_free_loan_parents': [
                { id: 'loan_from_parents', text: 'Did you take or plan to take a loan from parents for house purchase?', type: 'boolean' },
                { id: 'interest_paid_to_parents', text: 'What is the annual interest paid/planned to parents?', type: 'range',
                  options: ['Less than ₹50k', '₹50k - ₹1L', '₹1L - ₹2L', 'More than ₹2L'] },
                { id: 'loan_documentation_exists', text: 'Is there a formal loan agreement and bank transfer proof?', type: 'boolean' },
                { id: 'home_purchase_linked_to_loan', text: 'Was the loan used specifically for house purchase or construction?', type: 'boolean' },
                { id: 'parents_willing_to_report', text: 'Will parents report this interest income on their tax return?', type: 'boolean' }
            ],
            'joint_ownership': [
                { id: 'is_joint_owner_with_spouse_or_relative', text: 'Is the property co-owned with spouse or relative?', type: 'boolean' },
                { id: 'co_owner_share_percent', text: 'What is your ownership share percentage?', type: 'range',
                  options: ['Equal (50-50)', '60-40 or 70-30', '80-20 or higher', 'Other ratio'] },
                { id: 'is_co_borrower_on_loan', text: 'Are co-owners also co-borrowers on the home loan?', type: 'boolean' },
                { id: 'each_coowner_claims_deductions', text: 'Will each co-owner claim their share of principal and interest deductions?', type: 'boolean' },
                { id: 'property_usage', text: 'How is the property being used?', type: 'range',
                  options: ['Self-occupied', 'Let-out', 'Partly let-out', 'Vacant'] },
                { id: 'registration_documents_PANs', text: 'Are all co-owners\' PANs and registration documents in order?', type: 'boolean' }
            ],
            'leave_encashment': [
                { id: 'employment_type', text: 'What type of organization do you work for?', type: 'range',
                  options: ['Central/State Government', 'PSU', 'Private sector'] },
                { id: 'expected_leave_encashment_amount', text: 'What is the expected leave encashment payout amount?', type: 'range',
                  options: ['Less than ₹1L', '₹1L - ₹3L', '₹3L - ₹5L', 'More than ₹5L'] },
                { id: 'planned_resignation_or_retirement', text: 'Are you planning to resign or retire this financial year?', type: 'boolean' },
                { id: 'has_unused_leave_balance_days', text: 'How many unused leave days do you have?', type: 'range',
                  options: ['Less than 30 days', '30-90 days', '90-180 days', 'More than 180 days'] },
                { id: 'willing_to_time_encashment', text: 'Can you change the timing of resignation/encashment if needed for tax planning?', type: 'boolean' }
            ],
            'lta_planning': [
                { id: 'received_lta_in_salary', text: 'Do you receive LTA as part of your salary structure?', type: 'boolean' },
                { id: 'traveled_on_allowable_route', text: 'Did you travel on domestic journeys this financial year?', type: 'boolean' },
                { id: 'travel_expenses_documented', text: 'Do you have travel tickets, boarding passes, and hotel invoices?', type: 'boolean' },
                { id: 'block_year_applicable', text: 'Is this travel within the permitted block year for LTA claim (2022-2025 current block)?', type: 'boolean' },
                { id: 'family_travel_included', text: 'Did the travel include family members as per your employer\'s policy?', type: 'boolean' },
                { id: 'mode_of_travel', text: 'What mode of travel did you use?', type: 'range',
                  options: ['Air (Economy/Business)', 'Rail (AC/First Class)', 'Road/Bus'] }
            ],
            'political_donations_80ggc': [
                { id: 'donated_to_political_party', text: 'Did you donate to a registered political party or electoral trust?', type: 'boolean' },
                { id: 'donation_amount', text: 'What is the donation amount this financial year?', type: 'range',
                  options: ['Less than ₹10k', '₹10k - ₹25k', '₹25k - ₹50k', 'More than ₹50k'] },
                { id: 'donation_mode', text: 'What was the mode of donation?', type: 'range',
                  options: ['Cheque', 'Online/UPI/NEFT', 'Cash (NOT eligible for 80GGC)'] },
                { id: 'donor_is_individual', text: 'Are you donating as an individual (not as a company)?', type: 'boolean' },
                { id: 'receipt_available', text: 'Do you have an official donation receipt from the party/trust?', type: 'boolean' }
            ],
            'reinvest_ppf_80c': [
                { id: 'has_ppf_account', text: 'Do you have an active PPF account?', type: 'boolean' },
                { id: 'ppf_account_age', text: 'How old is your PPF account?', type: 'range',
                  options: ['Less than 5 years', '5-7 years', '7-15 years', 'More than 15 years (matured)'] },
                { id: 'ppf_withdrawable_amount', text: 'Approximately how much is available for partial withdrawal or loan?', type: 'range',
                  options: ['Not eligible yet', 'Less than ₹50k', '₹50k - ₹1.5L', 'More than ₹1.5L'] },
                { id: 'total_80c_utilized', text: 'How much 80C limit have you used this year?', type: 'range',
                  options: ['Less than ₹50k', '₹50k - ₹1L', '₹1L - ₹1.5L', 'Full ₹1.5L exhausted'] },
                { id: 'willing_to_redeploy_funds', text: 'Are you willing to withdraw and reinvest funds into 80C instruments?', type: 'boolean' }
            ],
            'rent_to_parents': [
                { id: 'living_in_parents_house', text: 'Do you live in a house owned by your parents?', type: 'boolean' },
                { id: 'paying_rent_to_parents', text: 'Do you pay documented rent to your parents?', type: 'boolean' },
                { id: 'monthly_rent_amount', text: 'What is the monthly rent amount?', type: 'range',
                  options: ['Less than ₹10k/month', '₹10k - ₹20k/month', '₹20k - ₹30k/month', 'More than ₹30k/month'] },
                { id: 'parents_will_report_rent', text: 'Will your parents declare this rental income on their tax return?', type: 'boolean' },
                { id: 'landlord_pan_available', text: 'Do you have your parents\' PAN and can provide rent receipts?', type: 'boolean' },
                { id: 'rental_agreement_exists', text: 'Is there a formal rental agreement in place?', type: 'boolean' }
            ],
            'salary_flexi_restructure': [
                { id: 'employer_offers_flexi', text: 'Does your employer offer flexible benefits or cafeteria plan?', type: 'boolean' },
                { id: 'desired_components', text: 'Which tax-exempt components are you interested in?', type: 'range',
                  options: ['Meal coupons', 'Fuel/transport allowance', 'LTA component', 'Multiple components'] },
                { id: 'expected_taxable_salary_reduction', text: 'Expected reduction in taxable salary if restructured?', type: 'range',
                  options: ['Less than ₹50k', '₹50k - ₹1L', '₹1L - ₹2L', 'More than ₹2L'] },
                { id: 'employer_supports_conversion', text: 'Has your employer confirmed they can implement the restructuring?', type: 'boolean' },
                { id: 'willing_to_accept_tradeoffs', text: 'Are you willing to accept potential trade-offs (like lower take-home or PF contributions)?', type: 'boolean' }
            ],
            'setoff_capital_losses': [
                { id: 'has_capital_losses', text: 'Do you have realized capital losses this financial year?', type: 'boolean' },
                { id: 'loss_type', text: 'What type of capital loss do you have?', type: 'range',
                  options: ['Short-term capital loss (STCL)', 'Long-term capital loss (LTCL)', 'Both STCL and LTCL'] },
                { id: 'loss_amount_total', text: 'What is the total realized capital loss amount?', type: 'range',
                  options: ['Less than ₹50k', '₹50k - ₹1L', '₹1L - ₹2L', 'More than ₹2L'] },
                { id: 'capital_gains_expected', text: 'Do you expect any capital gains this financial year?', type: 'range',
                  options: ['No gains expected', 'Less than ₹1L', '₹1L - ₹5L', 'More than ₹5L'] },
                { id: 'history_of_carry_forward', text: 'Do you have any capital losses carried forward from previous years?', type: 'range',
                  options: ['No carry forward', 'Less than ₹1L', '₹1L - ₹3L', 'More than ₹3L'] },
                { id: 'willing_to_sell_assets', text: 'Are you willing to book losses or harvest profits strategically to manage gains?', type: 'boolean' }
            ]
        };
        
        // Generate questions for identified strategies
        this.questions = [];
        this.identifiedStrategies.forEach((strategy, idx) => {
            const strategyQuestions = questionBank[strategy.id] || [];
            strategyQuestions.forEach(q => {
                this.questions.push({
                    ...q,
                    strategyName: this.getStrategyName(strategy.id),
                    strategyScore: strategy.score,
                    questionIndex: this.questions.length + 1
                });
            });
        });
    },
    
    getStrategyName(id) {
        const names = {
            'ltcg_optimization': 'Capital Gains Optimization',
            'nps_80ccd1b': 'NPS Additional ₹50K Deduction',
            'parent_investment_routing': 'Parent Investment Routing',
            'gift_to_children': 'Gift to Adult Children',
            'huf_formation': 'HUF Formation',
            'rent_to_parents': 'Rent to Parents',
            'joint_ownership': 'Joint Property Ownership',
            'leave_encashment': 'Leave Encashment Planning',
            'salary_flexi_restructure': 'Salary Restructuring',
            'interest_free_loan_parents': 'Interest-Free Loan to Parents',
            'lta_planning': 'LTA Planning',
            '80g_donations': 'Charitable Donations 80G',
            'political_donations_80ggc': 'Political Donations 80GGC',
            'setoff_capital_losses': 'Capital Loss Set-off'
        };
        return names[id] || id;
    },
    
    render() {
        const container = document.getElementById('adaptive-questions-page');
        if (!container) return;
        
        const mainContent = this.buildForm();
        const statsPanel = this.buildStatsPanel();
        
        container.innerHTML = `
            <div class="max-w-7xl mx-auto">
                <!-- Page Header -->
                <div class="mb-8">
                    <h1 class="text-headline mb-2">Strategy Refinement</h1>
                    <p class="text-text-muted">Answer 5-6 questions per strategy (Top 7 strategies identified - Final top 4 will be recommended)</p>
                    ${showProgress(Math.round((Object.keys(this.answers).length / this.questions.length) * 100))}
                </div>
                
                ${createTwoColumnLayout(mainContent, statsPanel)}
            </div>
        `;
    },
    
    buildForm() {
        if (this.questions.length === 0) {
            return `
                <div class="card-light text-center py-12">
                    <div class="text-6xl mb-4">🎯</div>
                    <h3 class="text-title mb-2">No Additional Questions</h3>
                    <p class="text-text-muted mb-6">We have enough information to generate recommendations</p>
                    <button onclick="Router.navigate('tax-calculation')" class="btn btn-primary">
                        Calculate Tax
                        <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 7l5 5m0 0l-5 5m5-5H6"/>
                        </svg>
                    </button>
                </div>
            `;
        }
        
        let html = '<form id="adaptive-form" class="space-y-6">';
        
        let currentStrategy = '';
        this.questions.forEach((q, idx) => {
            // Strategy header if changed
            if (q.strategyName !== currentStrategy) {
                currentStrategy = q.strategyName;
                html += `
                    <div class="border-l-4 border-accent-mint pl-4 py-2 bg-accent-mint bg-opacity-5 rounded">
                        <h2 class="text-lg font-semibold text-text-primary">${currentStrategy}</h2>
                        <p class="text-sm text-text-muted">Confidence: ${Math.round(q.strategyScore * 100)}%</p>
                    </div>
                `;
            }
            
            // Question card
            html += `
                <div class="card-light">
                    <div class="flex items-start gap-4">
                        <div class="flex-shrink-0 w-10 h-10 rounded-full bg-accent-blue text-white flex items-center justify-center font-bold text-sm">
                            ${q.questionIndex}
                        </div>
                        <div class="flex-1">
                            <h3 class="text-title mb-3">${q.text}</h3>
                            ${this.renderQuestionInput(q)}
                        </div>
                    </div>
                </div>
            `;
        });
        
        html += `
            <!-- Submit Button -->
            <div class="flex gap-4">
                <button type="submit" class="btn btn-primary btn-lg flex-1">
                    Calculate Tax & View Recommendations
                    <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 7l5 5m0 0l-5 5m5-5H6"/>
                    </svg>
                </button>
            </div>
        </form>`;
        
        return html;
    },
    
    renderQuestionInput(q) {
        if (q.type === 'boolean' || q.type === 'yes_no') {
            return `
                <div class="flex gap-4">
                    <label class="flex items-center gap-2 cursor-pointer">
                        <input type="radio" name="${q.id}" value="yes" class="w-4 h-4">
                        <span>Yes</span>
                    </label>
                    <label class="flex items-center gap-2 cursor-pointer">
                        <input type="radio" name="${q.id}" value="no" class="w-4 h-4">
                        <span>No</span>
                    </label>
                </div>
            `;
        } else if (q.type === 'number') {
            return `
                <div class="mt-2">
                    <input type="number" 
                           name="${q.id}" 
                           placeholder="Enter amount" 
                           class="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-accent-blue focus:border-transparent"
                           min="0"
                           step="1">
                </div>
            `;
        } else if (q.type === 'text') {
            return `
                <div class="mt-2">
                    <input type="text" 
                           name="${q.id}" 
                           placeholder="Enter your answer" 
                           class="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-accent-blue focus:border-transparent">
                </div>
            `;
        } else if (q.type === 'range' || q.type === 'choice') {
            let html = '<div class="space-y-2">';
            q.options.forEach((opt, idx) => {
                html += `
                    <label class="flex items-center gap-2 cursor-pointer">
                        <input type="radio" name="${q.id}" value="${idx}" class="w-4 h-4">
                        <span>${opt}</span>
                    </label>
                `;
            });
            html += '</div>';
            return html;
        } else if (q.type === 'multi') {
            let html = '<div class="space-y-2">';
            q.options.forEach((opt, idx) => {
                html += `
                    <label class="flex items-center gap-2 cursor-pointer">
                        <input type="checkbox" name="${q.id}" value="${idx}" class="w-4 h-4">
                        <span>${opt}</span>
                    </label>
                `;
            });
            html += '</div>';
            return html;
        }
        return '';
    },
    
    buildStatsPanel() {
        return createStatsPanel([
            {
                label: 'Identified Strategies',
                value: this.identifiedStrategies.length,
                subtitle: 'High-confidence matches',
                icon: '🎯'
            },
            {
                label: 'Questions Answered',
                value: '<span id="adaptive-progress">' + Object.keys(this.answers).length + ' / ' + this.questions.length + '</span>'
            },
            {
                label: 'Progress',
                value: '<span id="adaptive-percentage">' + (this.questions.length > 0 ? Math.round((Object.keys(this.answers).length / this.questions.length) * 100) : 100) + '%</span>'
            },
            {
                label: 'Next Step',
                value: '<span class="text-sm">Tax calculation</span>'
            }
        ]);
    },
    
    attachListeners() {
        const form = document.getElementById('adaptive-form');
        if (!form) return;
        
        // Track answers - Radio buttons
        form.querySelectorAll('input[type="radio"]').forEach(radio => {
            radio.addEventListener('change', (e) => {
                Router.setUnsavedChanges(true);
                this.answers[e.target.name] = e.target.value;
                this.updateStats();
                this.saveAnswers();
            });
        });
        
        // Track answers - Checkboxes
        form.querySelectorAll('input[type="checkbox"]').forEach(checkbox => {
            checkbox.addEventListener('change', (e) => {
                Router.setUnsavedChanges(true);
                if (!this.answers[e.target.name]) {
                    this.answers[e.target.name] = [];
                }
                if (e.target.checked) {
                    this.answers[e.target.name].push(e.target.value);
                } else {
                    this.answers[e.target.name] = this.answers[e.target.name].filter(v => v !== e.target.value);
                }
                this.updateStats();
                this.saveAnswers();
            });
        });
        
        // Track answers - Number inputs (use 'blur' to avoid mid-typing issues)
        form.querySelectorAll('input[type="number"]').forEach(input => {
            input.addEventListener('blur', (e) => {
                const value = e.target.value.trim();
                
                if (value === '' || value === null || value === undefined) {
                    // Empty field - remove from answers (not answered)
                    delete this.answers[e.target.name];
                } else {
                    const numValue = parseFloat(value);
                    if (!isNaN(numValue)) {
                        Router.setUnsavedChanges(true);
                        this.answers[e.target.name] = numValue;
                    } else {
                        // Invalid number - remove from answers
                        delete this.answers[e.target.name];
                    }
                }
                
                this.updateStats();
                this.saveAnswers();
            });
        });
        
        // Track answers - Text inputs (use 'blur' to capture final value)
        form.querySelectorAll('input[type="text"]').forEach(input => {
            input.addEventListener('blur', (e) => {
                const value = e.target.value.trim();
                
                if (value === '') {
                    // Empty field - remove from answers (not answered)
                    delete this.answers[e.target.name];
                } else {
                    Router.setUnsavedChanges(true);
                    this.answers[e.target.name] = value;
                }
                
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
            const value = this.answers[name];
            if (Array.isArray(value)) {
                // Multi-select checkboxes
                value.forEach(v => {
                    const checkbox = form.querySelector(`input[name="${name}"][value="${v}"]`);
                    if (checkbox) checkbox.checked = true;
                });
            } else {
                // Try radio first
                const radio = form.querySelector(`input[name="${name}"][value="${value}"]`);
                if (radio) {
                    radio.checked = true;
                } else {
                    // Try number/text input
                    const input = form.querySelector(`input[name="${name}"]`);
                    if (input && (input.type === 'number' || input.type === 'text')) {
                        input.value = value;
                    }
                }
            }
        });
    },
    
    updateStats() {
        const answered = Object.keys(this.answers).length;
        const total = this.questions.length;
        
        const progressEl = document.getElementById('adaptive-progress');
        const percentageEl = document.getElementById('adaptive-percentage');
        
        if (progressEl) progressEl.textContent = `${answered} / ${total}`;
        if (percentageEl) percentageEl.textContent = `${total > 0 ? Math.round((answered / total) * 100) : 100}%`;
    },
    
    saveAnswers() {
        localStorage.setItem('adaptive_questions_data', JSON.stringify(this.answers));
    },
    
    async handleSubmit() {
        const answered = Object.keys(this.answers).length;
        const total = this.questions.length;
        
        if (total > 0 && answered < total) {
            alert(`Please answer all questions. ${answered}/${total} completed.`);
            return;
        }
        
        console.log('Adaptive questions submitted:', this.answers);
        
        // Submit to API for ML scoring
        try {
            const result = await withLoading(
                () => API.submitAdaptiveQuestions(this.answers, this.questions),
                '🤖 Scoring strategies with ML models...'
            );
            
            // Save scoring result for recommendations page
            if (result && result.data) {
                localStorage.setItem('scoring_result', JSON.stringify(result.data));
                console.log('✅ ML Scoring complete. Top 4 strategies:', result.data.top_4_strategies);
            }
            
            // Navigate to tax calculation
            Router.navigate('tax-calculation');
        } catch (error) {
            console.error('Failed to submit adaptive questions:', error);
            alert('❌ ML scoring failed. Please try again or contact support.');
        }
    }
};
