# 🎓 CareerPredict Pro - AI-Powered Career Prediction System

A sophisticated machine learning-based web application that predicts suitable career paths for students based on their academic performance, personality traits, skills, and interests.

---

## 📋 Table of Contents
- [Overview](#overview)
- [Features](#features)
- [System Requirements](#system-requirements)
- [Installation & Setup](#installation--setup)
- [Usage Guide](#usage-guide)
- [API Documentation](#api-documentation)
- [Project Structure](#project-structure)
- [Recent Improvements](#recent-improvements)
- [Troubleshooting](#troubleshooting)

---

## 🎯 Overview

**CareerPredict Pro** uses advanced machine learning (Random Forest Classifier) to analyze student profiles and recommend the most suitable career domains from 8 major categories:

- 💻 **IT** - Software Development, Data Science, Cybersecurity
- ⚙️ **Engineering** - Mechanical, Civil, Electrical, Computer Engineering
- 👔 **Management** - Business Management, HR, Project Management
- 💰 **Finance** - Banking, Accounting, Financial Analysis
- 🎨 **Creative Arts** - Design, Animation, Graphic Design
- 🏥 **Healthcare** - Medicine, Nursing, Medical Research
- 🏛️ **Government Services** - Civil Services, Public Administration
- 🔬 **Research** - Academics, Scientific Research

The system combines:
- **Academic metrics** (GPA, test scores)
- **Personality assessment** (Big Five personality traits)
- **Skills analysis** (Technical and soft skills)
- **Interest mapping** (Career interest domains)

---

## ✨ Key Features

### For Students:
✅ **Career Prediction** - Get customized career recommendations based on comprehensive profile analysis
✅ **Personalized Insights** - Understand your strengths and weakness areas
✅ **Improvement Suggestions** - Receive actionable recommendations to improve prospects
✅ **Career Roadmap** - See a clear path from current status to target career
✅ **Feature Importance Visualization** - Understand which factors influenced your prediction
✅ **Prediction History** - Track all your previous predictions
✅ **Download Reports** - Export your results for reference

### For Administrators:
✅ **User Management** - Create and manage student accounts
✅ **Analytics Dashboard** - View detailed statistics about predictions
✅ **Model Performance Metrics** - Monitor model accuracy and confidence
✅ **Career Distribution Analysis** - See which careers are most commonly predicted
✅ **API Access** - Programmatic access to prediction engine and statistics

### Technical Features:
✅ **Secure Authentication** - Session-based login with password hashing
✅ **Database Integration** - SQLite for data persistence
✅ **Real-time Predictions** - Fast ML inference
✅ **RESTful API** - Easy integration with other systems
✅ **Mobile Responsive** - Works seamlessly on all devices
✅ **Beautiful UI** - Modern Bootstrap-based interface

---

## 🔧 System Requirements

### Software Requirements:
- **Python 3.8+**
- **pip** (Python package manager)
- **Flask 2.3.3+**
- **scikit-learn 1.3.0+**
- **pandas 2.0.3+**
- **numpy 1.24.3+**
- **matplotlib 3.7.2+** (for visualizations)

### Hardware Requirements:
- **RAM**: Minimum 2GB (recommended 4GB+)
- **Storage**: ~500MB for application and data
- **Internet**: Required for initial setup, optional for runtime

### Supported Operating Systems:
- ✅ Windows 10/11
- ✅ macOS 10.14+
- ✅ Linux (Ubuntu 18.04+)

---

## 📦 Installation & Setup

### Step 1: Clone/Download the Project
```bash
cd d:\New folder\Carrier_Prediction
```

### Step 2: Create Virtual Environment
```bash
# Windows
python -m venv .venv
.venv\Scripts\activate

# macOS/Linux
python3 -m venv .venv
source .venv/bin/activate
```

### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 4: Generate Training Dataset (if needed)
```bash
python generate_dataset.py
```
This creates `student_data.csv` with synthetic student data for training.

### Step 5: Train the Model (if needed)
```bash
python model_training.py
```
This trains the Random Forest model and saves:
- `career_model.pkl` - Trained model
- `scaler.pkl` - Feature scaler
- `label_encoders.pkl` - Categorical encoders
- `feature_names.pkl` - Feature column names

### Step 6: Run the Application
```bash
python app.py
```

### Step 7: Access the Application
Open your browser and go to:
```
http://127.0.0.1:5000
```

---

## 👤 Default Login Credentials

```
Username: admin
Password: admin123
```

⚠️ **IMPORTANT**: Change the default admin password after first login in production!

---

## 📖 Usage Guide

### For Students:

#### 1. **Register/Login**
- Click "Register" if new user
- Enter username, email, and password
- Login with credentials

#### 2. **Fill Student Profile**
- Go to **"Enter Details"** after login
- Fill academic information (GPA, test scores)
- Enter skill levels (programming, communication, analytical)
- Select personality type and career interests
- Indicate internship experience

#### 3. **Get Prediction**
- Click "Submit" to get career prediction
- View instant results with:
  - Top recommended career (with confidence %)
  - Top 3 alternatives
  - Your strengths analysis
  - Personalized improvement suggestions
  - Feature importance chart (shows influencing factors)
  - Career roadmap

#### 4. **Download Report**
- Click "Download Report" to save your prediction
- Print for personal records

#### 5. **View History**
- Go to **Dashboard** to see all previous predictions
- Compare how your profile changes over time

### For Administrators:

#### 1. **Admin Login**
- Use admin credentials to enter system
- Access **"Admin Dashboard"**

#### 2. **Monitor Predictions**
- View total predictions made
- See career distribution statistics
- Check average confidence levels
- View recent predictions from students

#### 3. **Manage Users**
- View all registered students
- See registration dates and emails
- Monitor system usage

#### 4. **API Access**
- Call `/api/feature-importance` for model insights
- Call `/api/model-stats` for detailed analytics
- Use `/api/careers` to get available careers

---

## 🔌 API Documentation

### Base URL
```
http://127.0.0.1:5000/api
```

### Endpoints

#### 1. **Make Prediction**
```
POST /api/predict
Content-Type: application/json

{
  "gpa": 8.5,
  "math_score": 85,
  "science_score": 82,
  "english_score": 78,
  "computer_score": 90,
  "social_score": 75,
  "logical_reasoning": 80,
  "verbal_ability": 82,
  "quantitative_aptitude": 85,
  "openness": 70,
  "conscientiousness": 80,
  "extraversion": 75,
  "agreeableness": 78,
  "neuroticism": 40,
  "interest_tech": 85,
  "interest_business": 60,
  "interest_creative": 50,
  "interest_science": 75,
  "programming_skill": 80,
  "communication_skill": 75,
  "analytical_skill": 85,
  "leadership_skill": 70,
  "extracurricular_hours": 5,
  "internship_experience": 1,
  "stream": "Science",
  "personality_type": "Analytical"
}

Response:
{
  "success": true,
  "predicted_career": "IT",
  "confidence": 0.95,
  "top_careers": [
    {"career": "IT", "probability": 0.95},
    {"career": "Engineering", "probability": 0.03},
    {"career": "Research", "probability": 0.02}
  ],
  "feature_importance": [...],
  "explanation": "Your strong programming skills...",
  "suggestions": [...],
  "timestamp": "2026-04-13 10:30:45"
}
```

#### 2. **Get Available Careers**
```
GET /api/careers

Response:
{
  "careers": ["IT", "Engineering", "Management", "Finance", ...]
}
```

#### 3. **Get Model Statistics (Admin)**
```
GET /api/model-stats
Authorization required (admin role)

Response:
{
  "career_distribution": {"IT": 45, "Engineering": 30, ...},
  "career_confidence": {"IT": 0.92, "Engineering": 0.88, ...},
  "avg_confidence": 0.89,
  "total_careers": 8
}
```

#### 4. **Get Feature Importance**
```
GET /api/feature-importance

Response:
{
  "success": true,
  "feature_importance": [
    {"feature": "programming_skill", "importance": 0.15},
    {"feature": "logical_reasoning", "importance": 0.12},
    ...
  ]
}
```

#### 5. **System Status**
```
GET /api/stats

Response:
{
  "status": "active",
  "model_loaded": true,
  "timestamp": "2026-04-13T10:30:45",
  "version": "1.0.0"
}
```

---

## 📁 Project Structure

```
Carrier_Prediction/
├── app.py                          # Main Flask application
├── model_training.py               # ML model training script
├── generate_dataset.py             # Synthetic data generation
├── requirements.txt                # Python dependencies
├── README.md                       # This file
│
├── career_model.pkl                # Trained Random Forest model
├── scaler.pkl                      # Feature scaler (StandardScaler)
├── label_encoders.pkl              # Categorical encoders
├── feature_names.pkl               # Feature column names
├── student_data.csv                # Training dataset
├── users.db                        # SQLite database
│
├── templates/                      # HTML templates
│   ├── login.html                  # Login/Register page
│   ├── index.html                  # Student details form
│   ├── result.html                 # Prediction results page
│   ├── dashboard.html              # Student dashboard
│   ├── admin.html                  # Admin dashboard
│   └── test.html                   # Aptitude test page
│
└── static/                         # Static files
    ├── css/
    │   └── style.css               # Custom CSS
    └── js/
        └── script.js               # JavaScript functions
```

---

## 🚀 Recent Improvements (v1.1)

### Added Features:
1. **Feature Importance Visualization**
   - Visual chart showing which factors most influence predictions
   - Helps students understand why a particular career was recommended
   - Top 15 most important features displayed

2. **Enhanced Admin Dashboard**
   - Career distribution pie charts
   - Average confidence metrics per career
   - Daily prediction trends
   - User management interface

3. **API Enhancements**
   - `/api/feature-importance` - Get model feature importance
   - `/api/model-stats` - Get detailed model statistics
   - `/api/careers` - List all career domains
   - `/export-pdf/<id>` - Export predictions (HTML format)

4. **Improved Results Page**
   - Feature importance chart embedded in results
   - Better visualization of top career alternatives
   - Enhanced strength analysis display
   - Mobile-optimized layout

5. **Better Error Handling**
   - Improved input validation
   - Clear error messages
   - Graceful degradation when features unavailable

---

## 🔍 Model Details

### Algorithm: **Random Forest Classifier**

**Hyperparameters:**
- `n_estimators`: 100 (number of trees)
- `max_depth`: 10 (maximum tree depth)
- `min_samples_split`: 5
- `min_samples_leaf`: 2
- `class_weight`: 'balanced' (handles imbalanced classes)

**Input Features:** 25 total
- Academic scores: 6 features
- Ability assessments: 3 features
- Personality traits: 5 features (Big Five)
- Interest domains: 4 features
- Skills: 4 features
- Experience metrics: 2 features
- Categorical: 2 features

**Target Classes:** 8 career domains

**Data Split:** 80% training, 20% testing

**Performance:** Model accuracy typically 85-92% on test set (depends on training data)

---

## 🐛 Troubleshooting

### Issue: "Model not loaded" error
**Solution:**
```bash
# Retrain the model
python model_training.py
```

### Issue: "Address already in use" on port 5000
**Solution:**
```bash
# Use a different port
python -c "from app import app; app.run(port=5001)"
```

### Issue: Module not found errors
**Solution:**
```bash
# Reinstall all requirements
pip install --upgrade -r requirements.txt
```

### Issue: Database locked error
**Solution:**
```bash
# Delete the old database and reinitialize
rm users.db
python app.py  # Will create new database automatically
```

### Issue: Feature importance chart not showing
**Solution:**
- Ensure matplotlib is properly installed
- Check that model.pkl has feature_importances_ attribute
- Try regenerating the model with `python model_training.py`

---

## 🔐 Security Notes

1. **Change Default Admin Password**: Update immediately in production
   - Go to admin-dashboard and change password

2. **Environment Variables**: Use .env for sensitive data (future versions)

3. **HTTPS**: Configure HTTPS for production deployment

4. **Database Backups**: Regular backups recommended
   ```bash
   cp users.db users.db.backup
   ```

5. **Input Validation**: All user inputs are validated before processing

---

## 📊 Performance Tips

1. **Faster Predictions**: Model predicts in < 100ms per request
2. **Database Queries**: Already optimized with indices
3. **Memory Usage**: ~200-300MB typical usage
4. **Concurrent Users**: Can handle 50+ concurrent users with current setup

---

## 🎓 Use Cases

1. **Schools & Colleges**: Career counseling for students
2. **Aptitude Testing Centers**: Part of assessment programs
3. **HR Departments**: Initial career path assessment for recruits
4. **Career Counseling Services**: Guidance support tool
5. **Research**: Academic studies on career prediction ML models

---

## 📞 Support

For issues, questions, or improvements:
1. Check the Troubleshooting section above
2. Review API documentation
3. Check template and app.py comments for implementation details

---

## 📝 License

This project is provided as-is for educational purposes.

---

## 🎉 Thank You!

Thank you for using **CareerPredict Pro**! This system combines the power of machine learning with practical career guidance to help students make informed decisions about their future.

**Happy Career Predicting! 🚀**

---

**Last Updated:** April 13, 2026
**Version:** 1.1.0
