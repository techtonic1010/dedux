/**
 * Form Validation Utility
 * Client-side validation with error messages
 */
window.Validator = {
    
    /**
     * Validate a single field
     */
    validateField(input, rules = {}) {
        const errors = [];
        const value = input.value.trim();
        const type = input.type;
        const name = input.name || input.id;
        
        // Required check
        if (rules.required && !value) {
            errors.push(`${this.humanize(name)} is required`);
            return errors;
        }
        
        // Skip other checks if empty and not required
        if (!value && !rules.required) {
            return errors;
        }
        
        // Number validations
        if (type === 'number' || rules.type === 'number') {
            const num = parseFloat(value);
            
            if (isNaN(num)) {
                errors.push(`${this.humanize(name)} must be a valid number`);
                return errors;
            }
            
            if (rules.min !== undefined && num < rules.min) {
                errors.push(`${this.humanize(name)} must be at least ${rules.min}`);
            }
            
            if (rules.max !== undefined && num > rules.max) {
                errors.push(`${this.humanize(name)} cannot exceed ${rules.max}`);
            }
            
            if (rules.positive && num < 0) {
                errors.push(`${this.humanize(name)} must be positive`);
            }
        }
        
        // Email validation
        if (type === 'email' || rules.type === 'email') {
            const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
            if (!emailRegex.test(value)) {
                errors.push('Please enter a valid email address');
            }
        }
        
        // PAN validation
        if (rules.type === 'pan') {
            const panRegex = /^[A-Z]{5}[0-9]{4}[A-Z]{1}$/;
            if (!panRegex.test(value.toUpperCase())) {
                errors.push('PAN must be in format: ABCDE1234F');
            }
        }
        
        // Phone validation
        if (rules.type === 'phone') {
            const phoneRegex = /^[6-9]\d{9}$/;
            if (!phoneRegex.test(value)) {
                errors.push('Please enter a valid 10-digit mobile number');
            }
        }
        
        // Custom validation function
        if (rules.custom && typeof rules.custom === 'function') {
            const customError = rules.custom(value, input);
            if (customError) {
                errors.push(customError);
            }
        }
        
        return errors;
    },
    
    /**
     * Validate entire form
     */
    validateForm(form, fieldRules = {}) {
        const allErrors = {};
        let isValid = true;
        
        // Clear previous errors
        this.clearFormErrors(form);
        
        // Validate each field with rules
        Object.keys(fieldRules).forEach(fieldName => {
            const input = form.querySelector(`[name="${fieldName}"]`);
            if (!input) return;
            
            const errors = this.validateField(input, fieldRules[fieldName]);
            if (errors.length > 0) {
                allErrors[fieldName] = errors;
                isValid = false;
                this.showFieldError(input, errors[0]);
            }
        });
        
        // Check required radio groups
        form.querySelectorAll('[data-required-group]').forEach(group => {
            const groupName = group.dataset.requiredGroup;
            const checked = form.querySelector(`input[name="${groupName}"]:checked`);
            if (!checked) {
                allErrors[groupName] = ['Please select an option'];
                isValid = false;
                this.showGroupError(group, 'Please select an option');
            }
        });
        
        return { isValid, errors: allErrors };
    },
    
    /**
     * Show error message for a field
     */
    showFieldError(input, message) {
        // Add error class to input
        input.classList.add('border-red-500', 'border-2');
        input.classList.remove('border-gray-300');
        
        // Create or update error message
        let errorEl = input.parentElement.querySelector('.field-error');
        if (!errorEl) {
            errorEl = document.createElement('div');
            errorEl.className = 'field-error text-red-600 text-sm mt-1';
            input.parentElement.appendChild(errorEl);
        }
        errorEl.textContent = message;
        
        // Scroll to first error
        if (!document.querySelector('.border-red-500')) {
            input.scrollIntoView({ behavior: 'smooth', block: 'center' });
        }
    },
    
    /**
     * Show error for radio/checkbox group
     */
    showGroupError(container, message) {
        let errorEl = container.querySelector('.group-error');
        if (!errorEl) {
            errorEl = document.createElement('div');
            errorEl.className = 'group-error text-red-600 text-sm mt-2 font-semibold';
            container.appendChild(errorEl);
        }
        errorEl.textContent = '⚠️ ' + message;
    },
    
    /**
     * Clear error for a field
     */
    clearFieldError(input) {
        input.classList.remove('border-red-500', 'border-2');
        input.classList.add('border-gray-300');
        
        const errorEl = input.parentElement.querySelector('.field-error');
        if (errorEl) {
            errorEl.remove();
        }
    },
    
    /**
     * Clear all form errors
     */
    clearFormErrors(form) {
        // Remove error classes
        form.querySelectorAll('.border-red-500').forEach(input => {
            input.classList.remove('border-red-500', 'border-2');
            input.classList.add('border-gray-300');
        });
        
        // Remove error messages
        form.querySelectorAll('.field-error, .group-error').forEach(el => el.remove());
    },
    
    /**
     * Add real-time validation to field
     */
    addLiveValidation(input, rules) {
        input.addEventListener('blur', () => {
            const errors = this.validateField(input, rules);
            if (errors.length > 0) {
                this.showFieldError(input, errors[0]);
            } else {
                this.clearFieldError(input);
            }
        });
        
        input.addEventListener('input', () => {
            // Clear error on input if field had error
            if (input.classList.contains('border-red-500')) {
                const errors = this.validateField(input, rules);
                if (errors.length === 0) {
                    this.clearFieldError(input);
                }
            }
        });
    },
    
    /**
     * Show summary error message
     */
    showSummaryError(container, errors) {
        const errorCount = Object.keys(errors).length;
        const summary = document.createElement('div');
        summary.className = 'bg-red-50 border-2 border-red-500 rounded-lg p-4 mb-6 animate-shake';
        summary.innerHTML = `
            <div class="flex items-start gap-3">
                <div class="text-2xl">❌</div>
                <div class="flex-1">
                    <h3 class="font-bold text-red-900 mb-2">Please fix ${errorCount} error${errorCount > 1 ? 's' : ''}</h3>
                    <ul class="list-disc list-inside text-sm text-red-800 space-y-1">
                        ${Object.keys(errors).slice(0, 5).map(field => 
                            `<li>${this.humanize(field)}: ${errors[field][0]}</li>`
                        ).join('')}
                        ${Object.keys(errors).length > 5 ? '<li>...and more</li>' : ''}
                    </ul>
                </div>
            </div>
        `;
        
        // Insert at top of form
        container.insertBefore(summary, container.firstChild);
        
        // Remove after animation
        setTimeout(() => summary.remove(), 10000);
        
        // Scroll to top
        summary.scrollIntoView({ behavior: 'smooth', block: 'start' });
    },
    
    /**
     * Show success message
     */
    showSuccess(container, message) {
        const success = document.createElement('div');
        success.className = 'bg-green-50 border-2 border-green-500 rounded-lg p-4 mb-6';
        success.innerHTML = `
            <div class="flex items-center gap-3">
                <div class="text-2xl">✅</div>
                <div class="font-semibold text-green-900">${message}</div>
            </div>
        `;
        
        container.insertBefore(success, container.firstChild);
        setTimeout(() => success.remove(), 3000);
    },
    
    /**
     * Humanize field name
     */
    humanize(str) {
        return str
            .replace(/_/g, ' ')
            .replace(/\b\w/g, l => l.toUpperCase())
            .replace(/80c|80d|80e|80g/gi, match => match.toUpperCase());
    }
};

/**
 * Common validation rules
 */
window.ValidationRules = {
    
    // Income page rules
    income: {
        basic_salary: { required: true, type: 'number', min: 0, max: 100000000 },
        hra_received: { type: 'number', min: 0, max: 10000000 },
        hra_exempt: { type: 'number', min: 0, max: 10000000 },
        lta_received: { type: 'number', min: 0, max: 1000000 },
        lta_exempt: { type: 'number', min: 0, max: 1000000 },
        special_allowance: { type: 'number', min: 0, max: 10000000 },
        bonus: { type: 'number', min: 0, max: 10000000 },
        other_allowances: { type: 'number', min: 0, max: 10000000 },
        perquisites: { type: 'number', min: 0, max: 10000000 },
        profits_in_lieu: { type: 'number', min: 0, max: 10000000 },
        rental_income: { type: 'number', min: 0, max: 100000000 },
        municipal_tax: { type: 'number', min: 0, max: 1000000 },
        home_loan_interest: { type: 'number', min: 0, max: 5000000 },
        stcg: { type: 'number', min: 0, max: 100000000 },
        ltcg: { type: 'number', min: 0, max: 100000000 },
        interest_income: { type: 'number', min: 0, max: 10000000 },
        dividend_income: { type: 'number', min: 0, max: 10000000 },
        other_income: { type: 'number', min: 0, max: 10000000 }
    },
    
    // Deduction limits
    deductions: {
        ppf_80c: { type: 'number', min: 0, max: 150000 },
        elss_80c: { type: 'number', min: 0, max: 150000 },
        life_insurance_80c: { type: 'number', min: 0, max: 150000 },
        home_loan_principal_80c: { type: 'number', min: 0, max: 150000 },
        tuition_fees_80c: { type: 'number', min: 0, max: 150000 },
        nps_employee_80ccd1: { type: 'number', min: 0, max: 150000 },
        health_insurance_self_80d: { type: 'number', min: 0, max: 25000 },
        health_insurance_parents_80d: { type: 'number', min: 0, max: 50000 },
        preventive_checkup_80d: { type: 'number', min: 0, max: 5000 },
        medical_senior_80d: { type: 'number', min: 0, max: 50000 },
        nps_additional_80ccd1b: { type: 'number', min: 0, max: 50000 },
        employer_nps_80ccd2: { type: 'number', min: 0, max: 1000000 },
        interest_education_loan_80e: { type: 'number', min: 0, max: 10000000 },
        donations_80g: { type: 'number', min: 0, max: 10000000 },
        interest_savings_80tta: { type: 'number', min: 0, max: 10000 }
    }
};
