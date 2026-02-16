/**
 * Login Page
 */
window.Pages = window.Pages || {};

window.Pages.login = {
    init() {
        this.render();
        this.attachEventListeners();
    },
    
    render() {
        const container = document.getElementById('login-page');
        if (!container) return;
        
        container.innerHTML = `
            <div class="max-w-md mx-auto py-16">
                <div class="card-light">
                    <h2 class="text-headline mb-2">Welcome Back</h2>
                    <p class="text-text-muted mb-8">Sign in to continue to DEDUX</p>
                    
                    <form id="login-form">
                        <div class="form-group">
                            <label class="form-label">Email</label>
                            <input type="email" name="email" class="input-field" placeholder="your@email.com" required>
                        </div>
                        
                        <div class="form-group">
                            <label class="form-label">Password</label>
                            <input type="password" name="password" class="input-field" placeholder="••••••••" required>
                        </div>
                        
                        <button type="submit" class="btn btn-primary w-full mb-4">
                            Sign In
                        </button>
                        
                        <div class="text-center text-text-muted text-caption">
                            Don't have an account? 
                            <a href="#signup" class="text-accent-blue hover:underline">Sign Up</a>
                        </div>
                    </form>
                    
                    <div class="divider"></div>
                    
                    <button onclick="window.Pages.login.handleDemoLogin()" class="btn btn-secondary w-full">
                        Continue as Demo User
                    </button>
                </div>
            </div>
        `;
    },
    
    attachEventListeners() {
        const form = document.getElementById('login-form');
        if (form) {
            form.addEventListener('submit', (e) => {
                e.preventDefault();
                this.handleLogin(new FormData(form));
            });
        }
    },
    
    handleLogin(formData) {
        const email = formData.get('email');
        const password = formData.get('password');
        
        // TODO: Replace with actual API call
        console.log('Login attempt:', { email, password });
        
        // Set logged in flag
        localStorage.setItem('user_logged_in', 'true');
        
        // Navigate to income input page
        setTimeout(() => {
            Router.navigate('income-input');
        }, 500);
    },
    
    handleDemoLogin() {
        console.log('Demo login');
        
        // Set logged in flag
        localStorage.setItem('user_logged_in', 'true');
        
        // Navigate to income input page
        Router.navigate('income-input');
    }
};
