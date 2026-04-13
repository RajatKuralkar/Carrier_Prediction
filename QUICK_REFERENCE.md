# ⚡ QUICK REFERENCE - Common Commands

## 🚀 Startup Commands

### Windows PowerShell
```powershell
# Navigate to project
cd "d:\New folder\Carrier_Prediction"

# Activate virtualenv
.venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt

# Start application
python app.py

# Access in browser
Start-Process http://127.0.0.1:5000
```

### Windows Command Prompt
```cmd
cd "d:\New folder\Carrier_Prediction"
.venv\Scripts\activate.bat
pip install -r requirements.txt
python app.py
# Then open: http://127.0.0.1:5000
```

### macOS/Linux
```bash
cd "/path/to/Carrier_Prediction"
source .venv/bin/activate
pip install -r requirements.txt
python app.py
# Then open: http://127.0.0.1:5000
```

---

## 🔐 Default Credentials

| Role | Username | Password |
|------|----------|----------|
| Admin | admin | admin123 |
| Student | (register) | (your_password) |

⚠️ **Change admin password after first login!**

---

## 🌐 Important URLs

```
Home:                  http://127.0.0.1:5000/
Login:                 http://127.0.0.1:5000/login
Register:              http://127.0.0.1:5000/register
Student Dashboard:     http://127.0.0.1:5000/student-dashboard
Admin Dashboard:       http://127.0.0.1:5000/admin-dashboard
Enter Details:         http://127.0.0.1:5000/enter-details
Prediction Results:    http://127.0.0.1:5000/predict (POST)
Logout:                http://127.0.0.1:5000/logout
```

---

## 🔌 API Endpoints

```bash
# Make prediction
curl -X POST http://127.0.0.1:5000/api/predict \
  -H "Content-Type: application/json" \
  -d '{"gpa": 8.5, "math_score": 85, ...}'

# Get available careers
curl http://127.0.0.1:5000/api/careers

# Get system status
curl http://127.0.0.1:5000/api/stats

# Get feature importance (requires model loaded)
curl http://127.0.0.1:5000/api/feature-importance

# Get model statistics (admin only)
curl http://127.0.0.1:5000/api/model-stats

# Export prediction as PDF
curl http://127.0.0.1:5000/export-pdf/1
```

---

## 🛠️ Development Commands

```bash
# Retrain model
python model_training.py

# Generate new training data
python generate_dataset.py

# Check Python version
python --version

# List installed packages
pip list

# Update all packages
pip install --upgrade -r requirements.txt

# Run with different port
python -c "from app import app; app.run(port=5001)"
```

---

## 💾 Backup & Maintenance

```bash
# Backup database
cp users.db users.db.backup

# Backup all data
cp users.db users.db.backup
cp student_data.csv student_data.csv.backup

# Remove database (starts fresh)
rm users.db
# Note: Run app.py to recreate

# Check database contents
sqlite3 users.db "SELECT COUNT(*) FROM predictions;"
```

---

## 🐛 Troubleshooting Commands

```bash
# Check if port 5000 is in use
netstat -ano | findstr :5000  # Windows
lsof -i :5000                 # macOS/Linux

# Kill process on port 5000 (Windows)
taskkill /PID <PID> /F

# Check Python packages
pip check

# Reinstall requirements
pip install --force-reinstall -r requirements.txt

# Check sqlite database
sqlite3 users.db ".tables"
sqlite3 users.db ".schema"
```

---

## 📊 Testing Form Data (Copy-Paste)

**Sample Student Profile for Testing:**

GPA: 8.5
Math Score: 85
Science Score: 82
English Score: 78
Social Studies: 75
Logical Reasoning: 80
Verbal Ability: 82
Quantitative Aptitude: 85
Openness: 70
Conscientiousness: 80
Extraversion: 75
Agreeableness: 78
Neuroticism: 40
Tech Interest: 85
Business Interest: 60
Creative Interest: 50
Science Interest: 75
Programming Skill: 80
Communication Skill: 75
Analytical Skill: 85
Leadership Skill: 70
Extracurricular Hours: 5
Stream: Science
Personality Type: Analytical
Internship: Yes

---

## 📚 Documentation Files

| File | Purpose |
|------|---------|
| **README.md** | Complete documentation (read first!) |
| **QUICKSTART.md** | 5-minute quick setup |
| **DEPLOYMENT_GUIDE.md** | Production deployment |
| **IMPROVEMENTS_SUMMARY.md** | What's new in v1.1 |
| **instruction.txt** | Setup instructions |
| **This file** | Quick reference |

---

## 🔄 Common Workflows

### Workflow 1: Make a Prediction (Student)
```
1. Login at http://127.0.0.1:5000/login (or register)
2. Click "Enter Details"
3. Fill form with academic/personal info
4. Click "Submit"
5. View results with feature importance
6. Click "Download Report" to save
```

### Workflow 2: Admin Analytics
```
1. Login as admin (admin/admin123)
2. View Admin Dashboard
3. Check statistics and career distribution
4. Call /api/model-stats for detailed data
5. Monitor user activity
```

### Workflow 3: API Integration
```
1. Call POST /api/predict with student data
2. Receive JSON response with prediction
3. Parse confidence and suggestions
4. Integrate into your application
```

### Workflow 4: System Maintenance
```
1. Check system status: /api/stats
2. Monitor predictions: /api/model-stats
3. Review logs periodically
4. Backup database: cp users.db users.db.backup
5. Update dependencies: pip install --upgrade -r requirements.txt
```

---

## ⚙️ Configuration

### Change Port
```python
# Option 1: Command line
python -c "from app import app; app.run(port=5001)"

# Option 2: Edit app.py (last line)
if __name__ == '__main__':
    app.run(port=5001)  # Change 5000 to 5001
```

### Enable Debug Mode
```python
# Edit app.py (last line)
if __name__ == '__main__':
    app.run(debug=True)  # Set to True
```

### Change Secret Key (Important for Production!)
```python
# Edit app.py
app.secret_key = secrets.token_hex(32)  # Generates new key
# Note: Will invalidate existing sessions
```

---

## 📈 Performance Tips

```bash
# Monitor resource usage
python -m cProfile app.py

# Run with production server
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app

# Enable logging
# See DEPLOYMENT_GUIDE.md for detailed setup
```

---

## 🔐 Security Checklist

- [ ] Changed admin password from default
- [ ] Reviewed DEPLOYMENT_GUIDE.md security section
- [ ] Set up HTTPS for production
- [ ] Regular database backups
- [ ] Monitor for SQL injection (use parameterized queries)
- [ ] Keep dependencies updated
- [ ] Review logs for suspicious activity
- [ ] Use environment variables for secrets

---

## 📞 Quick Help

**Forgot Password?**
```bash
# Only solution: delete users.db and restart
rm users.db
python app.py
# Default admin recreated: admin/admin123
```

**Database Corrupted?**
```bash
# Delete and recreate
rm users.db
python app.py
```

**Model Not Loading?**
```bash
# Retrain
python model_training.py
```

**Slow Performance?**
```bash
# Reduce workers if running on low-end machine
# See DEPLOYMENT_GUIDE.md performance section
```

---

## 🎯 Feature Usage

### Feature Importance Chart
- **Location:** Results page after prediction
- **Shows:** Top 15 most influential factors
- **Helps:** Understand prediction drivers
- **API:** `/api/feature-importance`

### Admin Analytics
- **Location:** Admin dashboard
- **Shows:** Career statistics, confidence metrics
- **Tracks:** User activity, prediction trends
- **API:** `/api/model-stats`

### Report Export
- **Location:** Results page "Download Report"
- **Format:** HTML (PDF coming soon)
- **Contains:** Student info, prediction, confidence
- **API:** `/export-pdf/<id>`

---

## ✅ Pre-Deployment Checklist

- [ ] All dependencies installed
- [ ] Database created and working
- [ ] Admin credentials changed
- [ ] Features tested locally
- [ ] API endpoints tested
- [ ] Documentation reviewed
- [ ] Backups created
- [ ] Performance benchmarked
- [ ] Security review completed
- [ ] Ready for production

---

**Tip:** Keep this file open while working!

**Version:** 1.1.0
**Last Updated:** April 13, 2026
