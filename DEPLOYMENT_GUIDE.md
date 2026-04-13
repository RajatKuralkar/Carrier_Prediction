# 🚀 DEPLOYMENT & ADVANCED SETUP GUIDE

## Advanced Configuration & Deployment

This guide covers advanced topics like production deployment, performance optimization, and system monitoring.

---

## Table of Contents

1. [Production Deployment](#production-deployment)
2. [Performance Optimization](#performance-optimization)
3. [Security Hardening](#security-hardening)
4. [Monitoring & Logging](#monitoring--logging)
5. [Scaling & Load Balancing](#scaling--load-balancing)
6. [Troubleshooting Production Issues](#troubleshooting-production-issues)

---

## Production Deployment

### Using Gunicorn (Recommended)

#### 1. Install Gunicorn
```bash
pip install gunicorn
```

#### 2. Update app.py Configuration
```python
# Make sure this is at the end of app.py:
if __name__ == '__main__':
    app.run(debug=False)  # IMPORTANT: debug=False for production
```

#### 3. Create Production WSGI Entry Point
```bash
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

Options:
- `-w 4`: Use 4 worker processes (adjust based on CPU cores)
- `-b 0.0.0.0:5000`: Bind to all interfaces on port 5000
- `--timeout 120`: Request timeout (seconds)
- `--access-logfile -`: Log to stdout

#### 4. Example Production Start Script
```bash
#!/bin/bash
source .venv/bin/activate
export FLASK_ENV=production
export FLASK_DEBUG=0
gunicorn -w 4 -b 0.0.0.0:5000 --timeout 120 --access-logfile - app:app
```

### Using Docker (Advanced)

Create `Dockerfile`:
```dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

EXPOSE 5000

CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:5000", "app:app"]
```

Build and run:
```bash
docker build -t careerpredict:1.1 .
docker run -p 5000:5000 careerpredict:1.1
```

### Using Nginx as Reverse Proxy

Create `/etc/nginx/sites-available/careerpredict`:
```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    location /static/ {
        alias /path/to/app/static/;
    }
}
```

Enable and restart:
```bash
sudo ln -s /etc/nginx/sites-available/careerpredict /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

---

## Performance Optimization

### 1. Model Caching

Current setup loads model on startup. For multiple workers:
```python
# Ensure model is loaded once globally in app.py
predictor = CareerPredictor()  # Loaded once
```

### 2. Database Connection Pooling

Add to app.py for production:
```python
import sqlite3
from contextlib import closing

# Use connection pooling
DATABASE = 'users.db'

def get_db():
    """Get database connection"""
    db = sqlite3.connect(DATABASE)
    db.row_factory = sqlite3.Row
    return db
```

### 3. Caching Predictions

For frequently-made predictions, add caching:
```python
from functools import lru_cache

@lru_cache(maxsize=1000)
def get_cached_prediction(profile_hash):
    """Cache prediction results"""
    pass
```

### 4. Database Optimization

Create indices for faster queries:
```sql
CREATE INDEX IF NOT EXISTS idx_user_id ON predictions(user_id);
CREATE INDEX IF NOT EXISTS idx_created_at ON predictions(created_at);
CREATE INDEX IF NOT EXISTS idx_career ON predictions(predicted_career);
```

### 5. Static File Compression

Enable gzip compression in Nginx:
```nginx
gzip on;
gzip_types text/plain text/css application/json;
gzip_min_length 1000;
```

---

## Security Hardening

### 1. Environment Variables

Create `.env` file (never commit to git):
```
FLASK_ENV=production
FLASK_DEBUG=False
SECRET_KEY=your-very-long-random-secret-key-here
DATABASE_URL=sqlite:///secure_path/users.db
ALLOWED_HOSTS=your-domain.com,www.your-domain.com
```

Update app.py:
```python
import os
from dotenv import load_dotenv

load_dotenv()
app.secret_key = os.getenv('SECRET_KEY')
```

### 2. HTTPS/SSL Configuration

```python
# Force HTTPS in production
@app.before_request
def before_request():
    if os.getenv('FLASK_ENV') == 'production':
        if request.scheme != 'https' and request.headers.get('X-Forwarded-Proto', 'http') == 'http':
            url = request.url.replace('http://', 'https://', 1)
            return redirect(url, code=301)
```

### 3. Security Headers

```python
@app.after_request
def set_security_headers(response):
    response.headers['Strict-Transport-Security'] = 'max-age=31536000; includeSubDomains'
    response.headers['X-Content-Type-Options'] = 'nosniff'
    response.headers['X-Frame-Options'] = 'SAMEORIGIN'
    response.headers['Content-Security-Policy'] = "default-src 'self'"
    return response
```

### 4. Database Backup Encryption

```bash
# Encrypted backup
openssl enc -aes-256-cbc -salt -in users.db -out users.db.enc
```

### 5. Regular Security Updates

```bash
# Update dependencies monthly
pip install --upgrade pip setuptools wheel
pip install --upgrade -r requirements.txt
```

---

## Monitoring & Logging

### 1. Application Logging

Add to app.py:
```python
import logging
from logging.handlers import RotatingFileHandler

if not app.debug:
    if not os.path.exists('logs'):
        os.mkdir('logs')
    
    file_handler = RotatingFileHandler('logs/careerpredict.log', 
                                       maxBytes=10240000, 
                                       backupCount=10)
    file_handler.setFormatter(logging.Formatter(
        '%(asctime)s %(levelname)s: %(message)s [in %(pathname)s:%(lineno)d]'
    ))
    file_handler.setLevel(logging.INFO)
    app.logger.addHandler(file_handler)
    app.logger.setLevel(logging.INFO)
    app.logger.info('CareerPredict Pro startup')
```

### 2. Performance Monitoring

```python
import time

@app.before_request
def before_request():
    request.start_time = time.time()

@app.after_request
def after_request(response):
    if hasattr(request, 'start_time'):
        elapsed = time.time() - request.start_time
        app.logger.info(f'{request.path} took {elapsed:.2f}s')
    return response
```

### 3. Health Check Endpoint

```python
@app.route('/health')
def health_check():
    """Health check for load balancers"""
    try:
        # Quick database check
        conn = sqlite3.connect('users.db')
        conn.execute('SELECT 1')
        conn.close()
        
        return jsonify({
            'status': 'healthy',
            'model_loaded': predictor.model is not None,
            'timestamp': datetime.now().isoformat()
        })
    except Exception as e:
        return jsonify({
            'status': 'unhealthy',
            'error': str(e)
        }), 500
```

### 4. Prometheus Metrics (Optional)

```bash
pip install prometheus-flask-exporter
```

```python
from prometheus_flask_exporter import PrometheusMetrics

metrics = PrometheusMetrics(app)
metrics.info('careerpredict_info', 'Career Prediction System', version='1.1.0')
```

Access metrics at `/metrics`

---

## Scaling & Load Balancing

### 1. Multiple Worker Configuration

For production with 8+ CPU cores:
```bash
gunicorn -w 8 -b 0.0.0.0:5000 --workers-class eventlet app:app
```

### 2. Load Balancer Configuration (HAProxy)

Create `/etc/haproxy/haproxy.cfg`:
```
global
    maxconn 4096

defaults
    mode http
    timeout connect 5000
    timeout client 50000
    timeout server 50000

frontend ft_careerpredict
    bind 0.0.0.0:80
    default_backend bk_careerpredict

backend bk_careerpredict
    balance roundrobin
    server server1 127.0.0.1:5001 check
    server server2 127.0.0.1:5002 check
    server server3 127.0.0.1:5003 check
```

### 3. Database Replication (Optional)

For high-availability, consider:
- SQLite → PostgreSQL migration
- Master-slave replication
- Read replicas for analytics

---

## Troubleshooting Production Issues

### Issue: High Memory Usage

**Solution:**
```bash
# Monitor memory
ps aux | grep gunicorn

# Reduce worker processes
gunicorn -w 2 -b 0.0.0.0:5000 app:app
```

### Issue: Slow Predictions

**Check:**
```python
# Add timing logs
import time
t1 = time.time()
result = predictor.predict(data)
app.logger.info(f'Prediction took {time.time() - t1:.2f}s')
```

### Issue: Database Locked

**Solution:**
```bash
# Migrate to PostgreSQL for production
pip install psycopg2-binary
# See migration guide for details
```

### Issue: Static Files Not Serving

**Check Nginx Config:**
```nginx
location /static/ {
    alias /full/path/to/static/;
    expires 30d;
    add_header Cache-Control "public, immutable";
}
```

### Issue: CORS Errors

**Add CORS Support:**
```bash
pip install flask-cors
```

```python
from flask_cors import CORS
CORS(app)
```

---

## Monitoring Checklist

Regular maintenance tasks:

- [ ] Check logs weekly (`logs/*.log`)
- [ ] Monitor disk usage
- [ ] Verify database backups
- [ ] Review security updates
- [ ] Test disaster recovery
- [ ] Monitor API rate limits
- [ ] Check model accuracy (monthly)
- [ ] Update dependencies (monthly)
- [ ] Rotate secrets (quarterly)
- [ ] Conduct security audit (annually)

---

## Performance Benchmarks

Expected performance metrics:

| Metric | Value |
|--------|-------|
| Prediction latency | < 100ms |
| Database query time | < 50ms |
| Page load time | < 2s |
| Concurrent users | 50+ |
| Daily predictions | 10,000+ |
| Avg response time | < 500ms |

---

## Resources

- [Gunicorn Documentation](https://docs.gunicorn.org/)
- [Flask Security Best Practices](https://flask.palletsprojects.com/config/)
- [Nginx Configuration](https://nginx.org/en/docs/)
- [PostgreSQL Setup](https://www.postgresql.org/docs/)

---

**Last Updated:** April 13, 2026
