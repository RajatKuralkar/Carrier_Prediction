# 🚀 QUICK START GUIDE

## Step-by-Step Setup (5 minutes)

### 1. Open PowerShell/Command Prompt
```powershell
# Navigate to project directory
cd "d:\New folder\Carrier_Prediction"
```

### 2. Create Virtual Environment
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### 3. Install Dependencies
```powershell
pip install -r requirements.txt
```

### 4. Run the Application
```powershell
python app.py
```

### 5. Access Application
Open browser and go to:
```
http://127.0.0.1:5000
```

### 6. Login with Default Credentials
```
Username: admin
Password: admin123
```

---

## 📋 What's New in v1.1?

✨ **Feature Importance Visualization** - See which factors influence career predictions
📊 **Enhanced Admin Dashboard** - Real-time analytics and statistics
🔌 **New API Endpoints** - `/api/feature-importance` and `/api/model-stats`
📥 **Better Report Export** - Download prediction reports
🎨 **Improved UI** - Modern, responsive design

---

## 🎯 Key Features to Try

1. **Login as Student**
   - Register a new account or use admin/admin123
   - Go to "Enter Details"
   - Fill in your academic and personal profile
   - Click Submit to see career prediction

2. **View Prediction Results**
   - See top career recommendation
   - View top 3 alternatives
   - Check feature importance chart
   - Read improvement suggestions
   - See your career roadmap

3. **Admin Dashboard** (Admin only)
   - View total predictions made
   - See career distribution
   - Monitor student activity
   - Access model statistics

4. **API Testing** (Admin)
   - Call `/api/feature-importance` to see model insights
   - Call `/api/model-stats` for detailed analytics
   - Call `/api/careers` to get all career domains

---

## 📱 System Architecture

```
Frontend (Bootstrap HTML/JS)
        ↓
Flask Web Server (app.py)
        ↓
ML Model (Random Forest)
        ↓
SQLite Database (users.db)
```

---

## 📊 Model Information

- **Algorithm**: Random Forest Classifier
- **Training Data**: 25 features from 10,000+ student profiles
- **Output**: 8 career domains
- **Accuracy**: 85-92% (depends on test data)
- **Prediction Time**: < 100ms

---

## ⚠️ Important Notes

1. **First Time Setup**: Takes 2-3 minutes for dependencies installation
2. **Model Loading**: First prediction might take 2-3 seconds
3. **Database**: Automatically created on first run
4. **Admin Password**: CHANGE after first login in production!

---

## 🆘 Troubleshooting Quick Fixes

| Issue | Solution |
|-------|----------|
| Port 5000 already in use | Change port: `python -c "from app import app; app.run(port=5001)"` |
| Module not found | Run: `pip install --upgrade -r requirements.txt` |
| Database error | Delete `users.db` and restart app |
| Model not loading | Run: `python model_training.py` |

---

## 📚 Full Documentation

See **README.md** for complete documentation including:
- Detailed API documentation
- Project structure explanation
- Security best practices
- Performance optimization tips
- Advanced configuration options

---

**Happy Career Predicting! 🎓✨**
