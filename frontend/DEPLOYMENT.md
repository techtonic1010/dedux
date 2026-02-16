# Deployment Guide - DEDUX Frontend

## 🚀 Deployment Steps

### Prerequisites
- Node.js 16+ (for build tools, optional)
- Web server (Apache, Nginx, or static hosting)
- SSL certificate (recommended for production)

---

## 📦 Production Build

### 1. Minify JavaScript Files

```bash
# Install terser for JS minification
npm install -g terser

# Minify all JS files
cd frontend/js
for file in *.js; do
    terser "$file" --compress --mangle -o "${file%.js}.min.js"
done

cd pages
for file in *.js; do
    terser "$file" --compress --mangle -o "${file%.js}.min.js"
done
```

### 2. Minify CSS

```bash
# Install csso for CSS minification
npm install -g csso-cli

cd frontend/css
csso styles.css -o styles.min.css
```

### 3. Update index.html to use minified files

```html
<!-- Replace .js with .min.js -->
<script src="js/error-handler.min.js"></script>
<script src="js/performance.min.js"></script>
<!-- ... etc -->

<!-- Replace .css with .min.css -->
<link rel="stylesheet" href="css/styles.min.css">
```

---

## 🌐 Hosting Options

### Option 1: Static Hosting (Vercel, Netlify)

**Vercel:**
```bash
# Install Vercel CLI
npm install -g vercel

# Deploy
cd frontend
vercel --prod
```

**Netlify:**
```bash
# Install Netlify CLI
npm install -g netlify-cli

# Deploy
cd frontend
netlify deploy --prod --dir .
```

### Option 2: AWS S3 + CloudFront

```bash
# Install AWS CLI
# Configure: aws configure

# Sync to S3
aws s3 sync frontend/ s3://dedux-frontend --delete

# Invalidate CloudFront cache
aws cloudfront create-invalidation --distribution-id YOUR_ID --paths "/*"
```

### Option 3: Traditional Web Server (Nginx)

**Nginx Configuration:**
```nginx
server {
    listen 80;
    server_name dedux.example.com;
    
    # Redirect to HTTPS
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name dedux.example.com;
    
    # SSL Configuration
    ssl_certificate /path/to/cert.pem;
    ssl_certificate_key /path/to/key.pem;
    
    # Root directory
    root /var/www/dedux/frontend;
    index index.html;
    
    # SPA routing - all routes serve index.html
    location / {
        try_files $uri $uri/ /index.html;
    }
    
    # Cache static assets
    location ~* \.(js|css|png|jpg|jpeg|gif|ico|svg)$ {
        expires 1y;
        add_header Cache-Control "public, immutable";
    }
    
    # Gzip compression
    gzip on;
    gzip_types text/plain text/css application/json application/javascript text/xml application/xml;
    gzip_min_length 1000;
    
    # Security headers
    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-XSS-Protection "1; mode=block" always;
    add_header Referrer-Policy "no-referrer-when-downgrade" always;
}
```

### Option 4: Apache

**.htaccess:**
```apache
# Enable rewrite engine
RewriteEngine On

# SPA routing - redirect all to index.html
RewriteCond %{REQUEST_FILENAME} !-f
RewriteCond %{REQUEST_FILENAME} !-d
RewriteRule ^ index.html [L]

# Enable compression
<IfModule mod_deflate.c>
    AddOutputFilterByType DEFLATE text/html text/plain text/xml text/css application/javascript
</IfModule>

# Cache static files
<IfModule mod_expires.c>
    ExpiresActive On
    ExpiresByType image/jpg "access plus 1 year"
    ExpiresByType image/jpeg "access plus 1 year"
    ExpiresByType image/gif "access plus 1 year"
    ExpiresByType image/png "access plus 1 year"
    ExpiresByType text/css "access plus 1 month"
    ExpiresByType application/javascript "access plus 1 month"
</IfModule>

# Security headers
Header set X-Frame-Options "SAMEORIGIN"
Header set X-Content-Type-Options "nosniff"
Header set X-XSS-Protection "1; mode=block"
```

---

## 🔧 Environment Configuration

### API Endpoint Configuration

Update `frontend/js/api.js`:

```javascript
// Development
const API_BASE_URL = 'http://localhost:8000';

// Production
const API_BASE_URL = 'https://api.dedux.com';
```

**Better approach - use environment detection:**

```javascript
const API_BASE_URL = window.location.hostname === 'localhost' 
    ? 'http://localhost:8000'
    : 'https://api.dedux.com';
```

---

## ⚙️ Production Checklist

### Before Deployment
- [ ] Update API base URL to production endpoint
- [ ] Remove all `console.log` statements (or use build tool to strip)
- [ ] Minify all JavaScript files
- [ ] Minify all CSS files
- [ ] Compress images (use tools like imagemin)
- [ ] Test on all target browsers
- [ ] Enable HTTPS/SSL
- [ ] Configure CORS on backend
- [ ] Set up error tracking (Sentry, Rollbar)
- [ ] Set up analytics (Google Analytics, Mixpanel)
- [ ] Create backup of localStorage data export
- [ ] Test export/import functionality
- [ ] Verify print layouts

### After Deployment
- [ ] Smoke test all pages
- [ ] Test API connectivity
- [ ] Verify SSL certificate
- [ ] Test form submissions
- [ ] Check browser console for errors
- [ ] Test on mobile devices
- [ ] Verify responsive design
- [ ] Test export/print features
- [ ] Monitor error logs
- [ ] Set up uptime monitoring

---

## 📊 Monitoring & Analytics

### Error Tracking (Sentry)

```html
<!-- Add to index.html <head> -->
<script
  src="https://js.sentry-cdn.com/YOUR_PROJECT_ID.min.js"
  crossorigin="anonymous"
></script>

<script>
Sentry.init({
  dsn: 'YOUR_SENTRY_DSN',
  environment: 'production',
  integrations: [new Sentry.BrowserTracing()],
  tracesSampleRate: 0.1,
});
</script>
```

### Google Analytics

```html
<!-- Add to index.html <head> -->
<script async src="https://www.googletagmanager.com/gtag/js?id=GA_TRACKING_ID"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){dataLayer.push(arguments);}
  gtag('js', new Date());
  gtag('config', 'GA_TRACKING_ID');
</script>
```

---

## 🔒 Security Best Practices

### Content Security Policy

Add to `<head>` in index.html:

```html
<meta http-equiv="Content-Security-Policy" content="
    default-src 'self';
    script-src 'self' 'unsafe-inline' https://cdn.tailwindcss.com;
    style-src 'self' 'unsafe-inline' https://cdn.tailwindcss.com;
    img-src 'self' data: https:;
    font-src 'self' data:;
    connect-src 'self' https://api.dedux.com;
">
```

### HTTPS Enforcement

```javascript
// Add to top of main script
if (window.location.protocol !== 'https:' && window.location.hostname !== 'localhost') {
    window.location.href = 'https:' + window.location.href.substring(window.location.protocol.length);
}
```

---

## 🐛 Debugging Production Issues

### Enable Debug Mode

```javascript
// Add to URL: ?debug=true
const DEBUG = new URLSearchParams(window.location.search).get('debug') === 'true';

if (DEBUG) {
    // Show detailed logs
    window.DEBUG_MODE = true;
    console.log('🐛 Debug mode enabled');
}
```

### View Logged Errors

```javascript
// In browser console
errorHandler.getErrors()

// Clear error log
errorHandler.clearErrors()
```

### Check Storage Usage

```javascript
// In browser console
StorageManager.getUsage()
// Returns: { used: 12345, usedKB: "12.06", usedMB: "0.01" }
```

---

## 📱 PWA Setup (Optional)

### 1. Create manifest.json

```json
{
  "name": "DEDUX Tax Advisor",
  "short_name": "DEDUX",
  "description": "AI-powered tax optimization platform",
  "start_url": "/",
  "display": "standalone",
  "background_color": "#F6F6F7",
  "theme_color": "#2EE6B6",
  "icons": [
    {
      "src": "/icons/icon-192.png",
      "sizes": "192x192",
      "type": "image/png"
    },
    {
      "src": "/icons/icon-512.png",
      "sizes": "512x512",
      "type": "image/png"
    }
  ]
}
```

### 2. Add to index.html

```html
<link rel="manifest" href="/manifest.json">
```

### 3. Create service-worker.js

```javascript
const CACHE_NAME = 'dedux-v1';
const urlsToCache = [
  '/',
  '/index.html',
  '/css/styles.css',
  '/js/app.js',
  // Add all critical assets
];

self.addEventListener('install', event => {
  event.waitUntil(
    caches.open(CACHE_NAME)
      .then(cache => cache.addAll(urlsToCache))
  );
});

self.addEventListener('fetch', event => {
  event.respondWith(
    caches.match(event.request)
      .then(response => response || fetch(event.request))
  );
});
```

### 4. Register service worker

```html
<script>
if ('serviceWorker' in navigator) {
  navigator.serviceWorker.register('/service-worker.js')
    .then(reg => console.log('Service Worker registered'))
    .catch(err => console.error('Service Worker registration failed'));
}
</script>
```

---

## 🔄 CI/CD Pipeline (GitHub Actions)

### .github/workflows/deploy.yml

```yaml
name: Deploy Frontend

on:
  push:
    branches: [ main ]

jobs:
  deploy:
    runs-on: ubuntu-latest
    
    steps:
    - uses: actions/checkout@v3
    
    - name: Install dependencies
      run: |
        npm install -g terser csso-cli
    
    - name: Minify files
      run: |
        cd frontend
        # Minify JS
        find js -name "*.js" ! -name "*.min.js" -exec sh -c 'terser "$1" -o "${1%.js}.min.js"' _ {} \;
        # Minify CSS
        csso css/styles.css -o css/styles.min.css
    
    - name: Deploy to Vercel
      uses: amondnet/vercel-action@v20
      with:
        vercel-token: ${{ secrets.VERCEL_TOKEN }}
        vercel-org-id: ${{ secrets.ORG_ID }}
        vercel-project-id: ${{ secrets.PROJECT_ID }}
        working-directory: ./frontend
```

---

## 📞 Support & Maintenance

### Backup Strategy
- Daily localStorage export via cron job
- Weekly full site backup
- Database backups (if using backend database)

### Update Process
1. Test changes in staging environment
2. Create backup before deployment
3. Deploy during low-traffic hours
4. Monitor error logs for 24 hours
5. Rollback if issues detected

### Performance Monitoring
- Monitor page load times (< 2s)
- Track API response times (< 3s)
- Monitor error rates (< 1%)
- Check cache hit rates (> 80%)

---

## ✅ Deployment Verification

After deployment, verify:

```bash
# Test homepage
curl -I https://dedux.example.com

# Test API connectivity
curl https://dedux.example.com/api/health

# Check SSL certificate
openssl s_client -connect dedux.example.com:443

# Test gzip compression
curl -H "Accept-Encoding: gzip" -I https://dedux.example.com

# Verify cache headers
curl -I https://dedux.example.com/js/app.js
```

---

**Deployment Complete!** 🎉

Access your application at: https://your-domain.com
