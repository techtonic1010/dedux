/**
 * Export and Print Utilities
 * Handle report generation, PDF export, and data downloads
 */
window.ExportManager = {
    
    /**
     * Print current page
     */
    printPage() {
        window.print();
    },
    
    /**
     * Generate and download PDF report (uses browser's print to PDF)
     */
    downloadPDF(filename = 'DEDUX_Tax_Report.pdf') {
        // Trigger print dialog
        // User can select "Save as PDF" option
        window.print();
        
        // Note: Actual PDF generation would require a library like jsPDF or html2pdf
        // For now, we rely on browser's built-in print-to-PDF
    },
    
    /**
     * Export recommendations as formatted text
     */
    exportRecommendations() {
        const strategies = this.getRecommendationsData();
        
        if (!strategies || strategies.length === 0) {
            alert('No recommendations available to export');
            return;
        }
        
        let text = '═══════════════════════════════════════════════════\n';
        text += '           DEDUX TAX OPTIMIZATION REPORT           \n';
        text += '═══════════════════════════════════════════════════\n\n';
        text += `Generated: ${new Date().toLocaleString('en-IN')}\n\n`;
        
        const totalSavings = strategies.reduce((sum, s) => sum + (s.savings || 0), 0);
        text += `TOTAL POTENTIAL SAVINGS: ₹${totalSavings.toLocaleString('en-IN')}\n`;
        text += `NUMBER OF STRATEGIES: ${strategies.length}\n\n`;
        
        text += '═══════════════════════════════════════════════════\n\n';
        
        strategies.forEach((strategy, idx) => {
            text += `${idx + 1}. ${strategy.name || 'Unnamed Strategy'}\n`;
            text += '─'.repeat(50) + '\n';
            text += `Category: ${strategy.category || 'N/A'}\n`;
            text += `Estimated Savings: ₹${(strategy.savings || 0).toLocaleString('en-IN')}\n`;
            text += `Confidence: ${strategy.confidence || 0}%\n`;
            text += `Difficulty: ${strategy.difficulty || 'Medium'}\n`;
            text += `Timeline: ${strategy.timeline || 'N/A'}\n\n`;
            
            text += `Description:\n${strategy.description || 'No description available'}\n\n`;
            
            if (strategy.steps && strategy.steps.length > 0) {
                text += 'Action Steps:\n';
                strategy.steps.forEach((step, i) => {
                    text += `  ${i + 1}. ${step}\n`;
                });
                text += '\n';
            }
            
            if (strategy.risks && strategy.risks.length > 0) {
                text += 'Risks & Considerations:\n';
                strategy.risks.forEach(risk => {
                    text += `  • ${risk}\n`;
                });
                text += '\n';
            }
            
            if (strategy.documents && strategy.documents.length > 0) {
                text += 'Required Documents:\n';
                strategy.documents.forEach(doc => {
                    text += `  • ${doc}\n`;
                });
                text += '\n';
            }
            
            text += '\n';
        });
        
        text += '═══════════════════════════════════════════════════\n';
        text += 'End of Report\n';
        text += '═══════════════════════════════════════════════════\n';
        
        this.downloadTextFile(text, 'DEDUX_Recommendations.txt');
    },
    
    /**
     * Export tax calculation summary
     */
    exportTaxSummary() {
        const incomeData = JSON.parse(localStorage.getItem('income_data') || '{}');
        const deductionsData = JSON.parse(localStorage.getItem('deductions_data') || '{}');
        
        let text = '═══════════════════════════════════════════════════\n';
        text += '           DEDUX TAX CALCULATION SUMMARY           \n';
        text += '═══════════════════════════════════════════════════\n\n';
        text += `Generated: ${new Date().toLocaleString('en-IN')}\n\n`;
        
        // Income summary
        text += 'INCOME SUMMARY:\n';
        text += '─'.repeat(50) + '\n';
        Object.keys(incomeData).forEach(key => {
            if (incomeData[key] && parseFloat(incomeData[key]) > 0) {
                text += `${this.humanize(key)}: ₹${parseFloat(incomeData[key]).toLocaleString('en-IN')}\n`;
            }
        });
        text += '\n';
        
        // Deductions summary
        text += 'DEDUCTIONS SUMMARY:\n';
        text += '─'.repeat(50) + '\n';
        Object.keys(deductionsData).forEach(key => {
            if (deductionsData[key] && parseFloat(deductionsData[key]) > 0) {
                text += `${this.humanize(key)}: ₹${parseFloat(deductionsData[key]).toLocaleString('en-IN')}\n`;
            }
        });
        text += '\n';
        
        text += '═══════════════════════════════════════════════════\n';
        text += 'End of Summary\n';
        text += '═══════════════════════════════════════════════════\n';
        
        this.downloadTextFile(text, 'DEDUX_Tax_Summary.txt');
    },
    
    /**
     * Export all data as JSON
     */
    exportAllData() {
        const data = {
            exportDate: new Date().toISOString(),
            sessionId: API.sessionId,
            income: JSON.parse(localStorage.getItem('income_data') || '{}'),
            deductions: JSON.parse(localStorage.getItem('deductions_data') || '{}'),
            baseQuestions: JSON.parse(localStorage.getItem('base_questions_data') || '{}'),
            adaptiveQuestions: JSON.parse(localStorage.getItem('adaptive_questions_data') || '{}'),
            identifiedStrategies: JSON.parse(localStorage.getItem('identified_strategies') || '[]')
        };
        
        const json = JSON.stringify(data, null, 2);
        this.downloadTextFile(json, 'DEDUX_Complete_Data.json');
    },
    
    /**
     * Import data from JSON file
     */
    importData(file) {
        const reader = new FileReader();
        
        reader.onload = (e) => {
            try {
                const data = JSON.parse(e.target.result);
                
                // Validate data structure
                if (!data.income || !data.deductions) {
                    throw new Error('Invalid data format');
                }
                
                // Confirm before overwriting
                const confirmed = confirm(
                    '⚠️ This will replace your current data.\n\n' +
                    'Are you sure you want to import this file?'
                );
                
                if (!confirmed) return;
                
                // Import data
                if (data.income) localStorage.setItem('income_data', JSON.stringify(data.income));
                if (data.deductions) localStorage.setItem('deductions_data', JSON.stringify(data.deductions));
                if (data.baseQuestions) localStorage.setItem('base_questions_data', JSON.stringify(data.baseQuestions));
                if (data.adaptiveQuestions) localStorage.setItem('adaptive_questions_data', JSON.stringify(data.adaptiveQuestions));
                if (data.identifiedStrategies) localStorage.setItem('identified_strategies', JSON.stringify(data.identifiedStrategies));
                
                alert('✅ Data imported successfully!\n\nReloading page...');
                window.location.reload();
                
            } catch (error) {
                alert('❌ Error importing data:\n\n' + error.message);
            }
        };
        
        reader.readAsText(file);
    },
    
    /**
     * Helper: Download text file
     */
    downloadTextFile(content, filename) {
        const blob = new Blob([content], { type: 'text/plain' });
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = filename;
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        URL.revokeObjectURL(url);
    },
    
    /**
     * Helper: Get recommendations data
     */
    getRecommendationsData() {
        // Try to get from current page if available
        if (window.Pages && window.Pages['recommendations'] && window.Pages['recommendations'].strategies) {
            return window.Pages['recommendations'].strategies;
        }
        return [];
    },
    
    /**
     * Helper: Humanize field names
     */
    humanize(str) {
        return str
            .replace(/_/g, ' ')
            .replace(/\b\w/g, l => l.toUpperCase())
            .replace(/80c|80d|80e|80g|80tta|80ccd1|80ccd1b|80ccd2|80gg|80ggc/gi, match => match.toUpperCase());
    },
    
    /**
     * Create print-friendly view
     */
    preparePrintView() {
        // Expand all collapsed sections
        document.querySelectorAll('[id^="strategy-"]').forEach(el => {
            el.style.display = 'block';
        });
        
        // Add print header
        const printHeader = document.createElement('div');
        printHeader.className = 'print-only';
        printHeader.innerHTML = `
            <div style="text-align: center; margin-bottom: 30px; border-bottom: 2px solid #000; padding-bottom: 10px;">
                <h1 style="margin: 0;">DEDUX Tax Optimization Report</h1>
                <p style="margin: 5px 0;">Generated: ${new Date().toLocaleString('en-IN')}</p>
            </div>
        `;
        
        const mainContent = document.querySelector('.page-view[style*="display: block"]');
        if (mainContent && !mainContent.querySelector('.print-only')) {
            mainContent.insertBefore(printHeader, mainContent.firstChild);
        }
    },
    
    /**
     * Clear all data and logout
     */
    clearAllData() {
        if (!confirm('⚠️ This will delete all your data including income, deductions, questions, and recommendations.\n\nAre you sure you want to continue?')) {
            return;
        }
        
        if (!confirm('⚠️ FINAL WARNING: This action cannot be undone!\n\nClick OK to permanently delete all data.')) {
            return;
        }
        
        // Clear all localStorage
        localStorage.clear();
        
        // Redirect to landing page
        alert('All data cleared successfully');
        window.location.href = '/';
    }
};

// Prepare print view when print is triggered
window.addEventListener('beforeprint', () => {
    ExportManager.preparePrintView();
});
