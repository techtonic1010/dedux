/**
 * Start the app when page loads
 */
document.addEventListener('DOMContentLoaded', () => {
    console.log('DEDUX App Starting...');
    
    // Initialize layout components (sidebar, topbar)
    initComponents();
    
    // Start the router
    Router.init();
    
    console.log('DEDUX App Ready!');
});
