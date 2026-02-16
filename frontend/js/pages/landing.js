/**
 * Landing Page
 */
window.Pages = window.Pages || {};

window.Pages.landing = {
    init() {
        this.render();
    },
    
    render() {
        const container = document.getElementById('landing-page');
        if (!container) return;
        
        container.innerHTML = `
            <!-- Hero Section -->
            <section class="text-center py-20 max-w-4xl mx-auto">
                <h1 class="text-display text-gradient mb-6">
                    AI-Powered Tax Optimization
                </h1>
                <p class="text-xl text-text-muted mb-8 max-w-2xl mx-auto">
                    Save more on taxes with CA-quality advice powered by Machine Learning. 
                    100% legal strategies personalized for your financial profile.
                </p>
                <button onclick="Router.navigate('login')" class="btn btn-primary btn-lg btn-pill shadow-custom">
                    Start Your Free Analysis
                    <svg class="w-5 h-5 ml-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 7l5 5m0 0l-5 5m5-5H6"/>
                    </svg>
                </button>
            </section>
            
            <!-- Features -->
            <section class="py-16 max-w-6xl mx-auto">
                <h2 class="text-headline text-center mb-12">Why Choose DEDUX?</h2>
                <div class="grid-auto">
                    <div class="card-light text-center">
                        <div class="text-4xl mb-4">🤖</div>
                        <h3 class="text-title mb-3">AI-Powered Analysis</h3>
                        <p class="text-text-muted">17 ML models analyze your profile to identify optimal tax-saving strategies</p>
                    </div>
                    <div class="card-light text-center">
                        <div class="text-4xl mb-4">💼</div>
                        <h3 class="text-title mb-3">CA-Quality Advice</h3>
                        <p class="text-text-muted">Get professional-grade recommendations with step-by-step implementation guides</p>
                    </div>
                    <div class="card-light text-center">
                        <div class="text-4xl mb-4">✅</div>
                        <h3 class="text-title mb-3">100% Legal</h3>
                        <p class="text-text-muted">All strategies comply with Income Tax Act. Save tax the right way</p>
                    </div>
                </div>
            </section>
            
            <!-- How It Works -->
            <section class="py-16 bg-white rounded-14 max-w-6xl mx-auto px-8 my-12">
                <h2 class="text-headline text-center mb-12">How It Works</h2>
                <div class="space-y-8 max-w-3xl mx-auto">
                    <div class="flex items-start gap-6">
                        <div class="flex-shrink-0 w-12 h-12 bg-accent-blue text-white rounded-full flex items-center justify-center font-bold">1</div>
                        <div>
                            <h3 class="text-title mb-2">Enter Your Income Details</h3>
                            <p class="text-text-muted">Quick form covering salary, property, investments, and other sources</p>
                        </div>
                    </div>
                    <div class="flex items-start gap-6">
                        <div class="flex-shrink-0 w-12 h-12 bg-accent-blue text-white rounded-full flex items-center justify-center font-bold">2</div>
                        <div>
                            <h3 class="text-title mb-2">Answer Smart Questions</h3>
                            <p class="text-text-muted">Our AI asks only relevant questions based on your profile (~20 questions)</p>
                        </div>
                    </div>
                    <div class="flex items-start gap-6">
                        <div class="flex-shrink-0 w-12 h-12 bg-accent-blue text-white rounded-full flex items-center justify-center font-bold">3</div>
                        <div>
                            <h3 class="text-title mb-2">Get Personalized Strategies</h3>
                            <p class="text-text-muted">Receive 3-5 high-confidence strategies with exact implementation steps</p>
                        </div>
                    </div>
                    <div class="flex items-start gap-6">
                        <div class="flex-shrink-0 w-12 h-12 bg-accent-green text-white rounded-full flex items-center justify-center font-bold">✓</div>
                        <div>
                            <h3 class="text-title mb-2">Save More Tax</h3>
                            <p class="text-text-muted">Implement strategies and maximize your tax savings legally</p>
                        </div>
                    </div>
                </div>
            </section>
            
            <!-- CTA -->
            <section class="text-center py-16">
                <h2 class="text-headline mb-4">Ready to Optimize Your Tax?</h2>
                <p class="text-text-muted mb-8 text-lg">Join thousands who saved lakhs with DEDUX</p>
                <button onclick="Router.navigate('login')" class="btn btn-primary btn-lg btn-pill">
                    Get Started Now
                </button>
            </section>
        `;
    }
};
