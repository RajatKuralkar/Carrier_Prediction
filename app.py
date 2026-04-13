import secrets
from flask import Flask, render_template, request, jsonify, session, redirect, url_for, send_file
import pandas as pd
import numpy as np
import pickle
import json
from datetime import datetime
import os
import hashlib
import sqlite3
from functools import wraps
import io
import base64
import matplotlib.pyplot as plt
import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend

# Import the form data processor
from form_data_processor import FormDataProcessor, validate_form_data

app = Flask(__name__)
app.secret_key = secrets.token_hex(16)  # This generates a random 32-character hex string

# Database setup
def init_db():
    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS users
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  username TEXT UNIQUE,
                  password TEXT,
                  email TEXT,
                  role TEXT DEFAULT 'student',
                  created_at TIMESTAMP)''')
    
    c.execute('''CREATE TABLE IF NOT EXISTS predictions
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  user_id INTEGER,
                  student_name TEXT,
                  predicted_career TEXT,
                  confidence REAL,
                  input_data TEXT,
                  created_at TIMESTAMP,
                  FOREIGN KEY (user_id) REFERENCES users (id))''')
    
    c.execute('''CREATE TABLE IF NOT EXISTS tests
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  user_id INTEGER,
                  test_type TEXT,
                  score REAL,
                  taken_at TIMESTAMP,
                  FOREIGN KEY (user_id) REFERENCES users (id))''')
    
    # Insert default admin user if not exists
    c.execute("SELECT * FROM users WHERE username='admin'")
    if not c.fetchone():
        admin_password = hashlib.sha256('admin123'.encode()).hexdigest()
        c.execute("INSERT INTO users (username, password, email, role, created_at) VALUES (?, ?, ?, ?, ?)",
                 ('admin', admin_password, 'admin@example.com', 'admin', datetime.now()))
        print("✅ Default admin user created (username: admin, password: admin123)")
    
    conn.commit()
    conn.close()

init_db()

# Login decorator
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if session.get('role') != 'admin':
            return redirect(url_for('student_dashboard'))
        return f(*args, **kwargs)
    return decorated_function

def student_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if session.get('role') != 'student':
            return redirect(url_for('admin_dashboard'))
        return f(*args, **kwargs)
    return decorated_function

# Load trained model and preprocessing objects
class CareerPredictor:
    def __init__(self):
        self.model = None
        self.scaler = None
        self.label_encoders = None
        self.feature_names = None  # Store feature names from training
        self.categorical_cols = ['stream', 'personality_type']
        self.expected_features = [
            'gpa', 'math_score', 'science_score', 'english_score', 
            'computer_score', 'social_score', 'logical_reasoning',
            'verbal_ability', 'quantitative_aptitude', 'openness',
            'conscientiousness', 'extraversion', 'agreeableness',
            'neuroticism', 'interest_tech', 'interest_business',
            'interest_creative', 'interest_science', 'programming_skill',
            'communication_skill', 'analytical_skill', 'leadership_skill',
            'extracurricular_hours', 'internship_experience',
            'stream', 'personality_type'
        ]
        self.load_model()
    
    def load_model(self):
        """Load trained model and preprocessing objects"""
        try:
            with open('career_model.pkl', 'rb') as f:
                self.model = pickle.load(f)
            
            with open('scaler.pkl', 'rb') as f:
                self.scaler = pickle.load(f)
            
            with open('label_encoders.pkl', 'rb') as f:
                self.label_encoders = pickle.load(f)
            
            # Try to load feature names if saved
            try:
                with open('feature_names.pkl', 'rb') as f:
                    self.feature_names = pickle.load(f)
                print(f"✅ Loaded feature names: {len(self.feature_names)} features")
            except:
                # If feature names not saved, get from model
                if hasattr(self.model, 'feature_names_in_'):
                    self.feature_names = list(self.model.feature_names_in_)
                    print(f"✅ Got feature names from model: {len(self.feature_names)} features")
                else:
                    print("⚠️ Feature names not available, using expected features")
                    self.feature_names = self.expected_features
            
            print(f"✅ Model loaded successfully: {type(self.model).__name__}")
            print(f"✅ Model classes: {list(self.model.classes_)}")
            
        except Exception as e:
            print(f"❌ Error loading model: {e}")
            import traceback
            traceback.print_exc()
            self.model = None
    
    def preprocess_input(self, input_data):
        """Preprocess input data for prediction with correct feature order"""
        try:
            print("\n🔧 Preprocessing input data...")
            
            # Create DataFrame with single row and all expected features
            df_input = pd.DataFrame(index=[0])
            
            # Add all expected features in order
            for feature in self.expected_features:
                if feature in input_data:
                    df_input.loc[0, feature] = input_data[feature]
                else:
                    print(f"⚠️ Missing feature: {feature}, using default 0")
                    df_input.loc[0, feature] = 0
            
            print(f"📊 Created DataFrame with {len(df_input.columns)} columns")
            print(f"📊 Columns: {list(df_input.columns)}")
            
            # Separate categorical and numerical columns
            numerical_cols = [col for col in df_input.columns if col not in self.categorical_cols]
            
            # Ensure numerical columns are float
            for col in numerical_cols:
                df_input[col] = pd.to_numeric(df_input[col], errors='coerce').fillna(0).astype(float)
            
            print(f"📊 Numerical columns ({len(numerical_cols)}): {numerical_cols[:5]}...")
            print(f"📊 Categorical columns ({len(self.categorical_cols)}): {self.categorical_cols}")
            
            # Encode categorical variables
            for col in self.categorical_cols:
                if col in self.label_encoders:
                    val = df_input[col].iloc[0]
                    try:
                        if val in self.label_encoders[col].classes_:
                            encoded_val = self.label_encoders[col].transform([val])[0]
                            df_input[col] = encoded_val
                            print(f"  ✅ Encoded {col}: '{val}' → {encoded_val}")
                        else:
                            print(f"  ⚠️ '{val}' not in encoder classes, using most common (0)")
                            df_input[col] = 0
                    except Exception as e:
                        print(f"  ⚠️ Error encoding {col}: {e}, using 0")
                        df_input[col] = 0
                else:
                    print(f"  ⚠️ No encoder for {col}, using 0")
                    df_input[col] = 0
            
            # Scale numerical features
            print(f"\n📊 Scaling {len(numerical_cols)} numerical features...")
            
            # Get numerical columns in correct order
            numerical_cols_ordered = [col for col in self.expected_features if col not in self.categorical_cols]
            df_input[numerical_cols_ordered] = self.scaler.transform(df_input[numerical_cols_ordered])
            
            # Ensure final column order matches training
            if self.feature_names:
                # Reorder columns to match training
                df_input = df_input[self.feature_names]
                print(f"✅ Reordered columns to match training: {len(df_input.columns)} columns")
            else:
                # Use expected_features order
                df_input = df_input[self.expected_features]
                print(f"✅ Using expected feature order: {len(df_input.columns)} columns")
            
            print("✅ Preprocessing completed successfully")
            return df_input
            
        except Exception as e:
            print(f"❌ Error in preprocess_input: {e}")
            import traceback
            traceback.print_exc()
            raise
    
    def predict(self, input_data):
        """Make career prediction"""
        if self.model is None:
            return {"error": "Model not loaded", "success": False}
        
        try:
            print("\n" + "="*60)
            print("🔮 MAKING PREDICTION")
            print("="*60)
            
            # Preprocess input
            processed_data = self.preprocess_input(input_data)
            print(f"\n📊 Processed data shape: {processed_data.shape}")
            
            # Make prediction
            prediction = self.model.predict(processed_data)[0]
            probabilities = self.model.predict_proba(processed_data)[0]
            
            print(f"\n✅ Predicted career: {prediction}")
            print(f"✅ Confidence: {max(probabilities):.2%}")
            
            # Get top 3 suggestions
            career_classes = self.model.classes_
            top_3_idx = np.argsort(probabilities)[-3:][::-1]
            top_3_careers = career_classes[top_3_idx]
            top_3_probs = probabilities[top_3_idx]
            
            print("\n📊 Top 3 predictions:")
            for career, prob in zip(top_3_careers, top_3_probs):
                print(f"  - {career}: {prob:.2%}")
            
            # Generate explanation
            explanation = self.generate_explanation(input_data, prediction)
            
            # Generate improvement suggestions
            suggestions = self.generate_suggestions(input_data, prediction)
            
            # Analyze strengths
            strengths = self.analyze_strengths(input_data)
            
            result = {
                'success': True,
                'predicted_career': prediction,
                'confidence': float(np.max(probabilities)),
                'top_careers': [
                    {'career': str(career), 'probability': float(prob)} 
                    for career, prob in zip(top_3_careers, top_3_probs)
                ],
                'all_probabilities': {
                    str(career): float(prob) 
                    for career, prob in zip(career_classes, probabilities)
                },
                'explanation': explanation,
                'suggestions': suggestions,
                'strength_analysis': strengths,
                'feature_importance': self.get_feature_importance(),
                'feature_importance_chart': self.generate_feature_importance_chart(),
                'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
            
            print("\n✅ Prediction successful!")
            return result
            
        except Exception as e:
            print(f"❌ Error in predict: {e}")
            import traceback
            traceback.print_exc()
            return {"error": str(e), "success": False}
    
    def generate_explanation(self, input_data, prediction):
        """Generate explanation for the prediction"""
        explanations = {
            'IT': "Your strong programming skills, logical reasoning, and interest in technology make you well-suited for a career in IT.",
            'Engineering': "Your excellent analytical and mathematical abilities, combined with a strong science background, point toward Engineering.",
            'Management': "Your leadership qualities, communication skills, and business interest align perfectly with Management roles.",
            'Finance': "Your strong quantitative skills, attention to detail, and conscientiousness are ideal for Finance.",
            'Creative Arts': "Your high creativity, openness to experience, and artistic interest suggest a career in Creative Arts.",
            'Healthcare': "Your strong science background, empathy, and helping nature are perfect for Healthcare.",
            'Government Services': "Your good social skills, extraversion, and interest in public service suit Government Services.",
            'Research': "Your analytical thinking, curiosity, and strong academic performance indicate Research as a great fit."
        }
        
        return explanations.get(prediction, "Based on your academic and personal profile, this career path suits you best.")
    
    def generate_suggestions(self, input_data, prediction):
        """Generate improvement suggestions"""
        suggestions = {
            'IT': [
                "Enhance your programming skills with online courses (Python, Java, Web Development)",
                "Participate in hackathons and coding competitions",
                "Build a portfolio of projects on GitHub",
                "Get certified in cloud computing or cybersecurity"
            ],
            'Engineering': [
                "Strengthen your mathematical foundations with advanced courses",
                "Participate in engineering competitions and workshops",
                "Learn CAD software and engineering tools",
                "Seek internships in engineering firms"
            ],
            'Management': [
                "Develop leadership through student organizations",
                "Take business and economics courses",
                "Improve public speaking and communication",
                "Consider MBA programs after graduation"
            ],
            'Finance': [
                "Learn financial modeling and Excel",
                "Understand stock markets and economics",
                "Develop attention to detail",
                "Consider CFA or financial certifications"
            ],
            'Creative Arts': [
                "Build a strong portfolio with creative projects",
                "Learn design tools (Photoshop, Illustrator, Blender)",
                "Participate in art exhibitions and competitions",
                "Collaborate with other artists"
            ],
            'Healthcare': [
                "Volunteer at hospitals or healthcare facilities",
                "Take advanced biology and chemistry courses",
                "Develop empathy and patient communication",
                "Consider medical entrance exam preparation"
            ],
            'Government Services': [
                "Stay updated with current affairs",
                "Develop public speaking and writing skills",
                "Participate in social service activities",
                "Prepare for civil services examinations"
            ],
            'Research': [
                "Develop strong research methodology skills",
                "Learn statistical analysis tools (SPSS, R, Python)",
                "Read academic papers in your field",
                "Seek research assistant opportunities"
            ]
        }
        
        return suggestions.get(prediction, [
            "Continue developing your core skills",
            "Explore various career options through internships",
            "Seek guidance from career counselors",
            "Network with professionals in your field of interest"
        ])
    
    def analyze_strengths(self, input_data):
        """Analyze student strengths"""
        strengths = []
        
        # Academic strengths
        if input_data.get('gpa', 0) > 8.0:
            strengths.append("Strong Academic Performance")
        if input_data.get('math_score', 0) > 85:
            strengths.append("Excellent Mathematical Skills")
        if input_data.get('computer_score', 0) > 85:
            strengths.append("Strong Computer Aptitude")
        if input_data.get('verbal_ability', 0) > 80:
            strengths.append("Good Communication Skills")
        if input_data.get('logical_reasoning', 0) > 80:
            strengths.append("Strong Logical Thinking")
        
        # Personality strengths
        if input_data.get('conscientiousness', 0) > 75:
            strengths.append("Highly Conscientious and Organized")
        if input_data.get('openness', 0) > 75:
            strengths.append("Open to New Experiences")
        if input_data.get('extraversion', 0) > 75:
            strengths.append("Outgoing and Social")
        if input_data.get('agreeableness', 0) > 75:
            strengths.append("Cooperative and Empathetic")
        
        # Skill strengths
        if input_data.get('programming_skill', 0) > 75:
            strengths.append("Strong Programming Skills")
        if input_data.get('analytical_skill', 0) > 75:
            strengths.append("Excellent Analytical Abilities")
        if input_data.get('leadership_skill', 0) > 70:
            strengths.append("Natural Leadership Potential")
        if input_data.get('communication_skill', 0) > 75:
            strengths.append("Effective Communication")
        
        return strengths if strengths else ["Good foundation in multiple areas"]
    
    def get_feature_importance(self):
        """Get feature importance from the trained model"""
        if self.model is None or not hasattr(self.model, 'feature_importances_'):
            return None
        
        try:
            importances = self.model.feature_importances_
            feature_names = self.feature_names if self.feature_names else self.expected_features
            
            # Create DataFrame for easy sorting
            importance_df = pd.DataFrame({
                'feature': feature_names,
                'importance': importances
            }).sort_values('importance', ascending=False)
            
            return importance_df.to_dict('records')
        except Exception as e:
            print(f"❌ Error getting feature importance: {e}")
            return None
    
    def generate_feature_importance_chart(self):
        """Generate a feature importance chart as base64"""
        try:
            if self.model is None or not hasattr(self.model, 'feature_importances_'):
                return None
            
            importances = self.model.feature_importances_
            feature_names = self.feature_names if self.feature_names else self.expected_features
            
            # Get top 15 features
            indices = np.argsort(importances)[-15:][::-1]
            top_importances = importances[indices]
            top_features = [feature_names[i] for i in indices]
            
            # Create figure
            fig, ax = plt.subplots(figsize=(10, 6))
            colors = plt.cm.viridis(np.linspace(0, 1, len(top_features)))
            ax.barh(range(len(top_features)), top_importances, color=colors)
            ax.set_yticks(range(len(top_features)))
            ax.set_yticklabels(top_features)
            ax.set_xlabel('Importance Score', fontsize=11, fontweight='bold')
            ax.set_title('Top 15 Features for Career Prediction', fontsize=13, fontweight='bold')
            ax.invert_yaxis()
            plt.tight_layout()
            
            # Convert to base64
            buffer = io.BytesIO()
            plt.savefig(buffer, format='png', dpi=100, bbox_inches='tight')
            buffer.seek(0)
            image_base64 = base64.b64encode(buffer.read()).decode()
            plt.close(fig)
            
            return image_base64
        except Exception as e:
            print(f"❌ Error generating chart: {e}")
            return None

# Initialize predictor
predictor = CareerPredictor()

# ==================== ROUTES ====================

@app.route('/')
def home():
    """Redirect based on login status and role"""
    if 'user_id' in session:
        if session.get('role') == 'admin':
            return redirect(url_for('admin_dashboard'))
        else:
            return redirect(url_for('student_dashboard'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    """Handle user login"""
    if request.method == 'POST':
        username = request.form.get('username')
        password = hashlib.sha256(request.form.get('password').encode()).hexdigest()
        
        conn = sqlite3.connect('users.db')
        c = conn.cursor()
        c.execute("SELECT * FROM users WHERE username=? AND password=?", (username, password))
        user = c.fetchone()
        conn.close()
        
        if user:
            session['user_id'] = user[0]
            session['username'] = user[1]
            session['role'] = user[4]
            
            # Redirect based on role
            if user[4] == 'admin':
                return redirect(url_for('admin_dashboard'))
            else:
                return redirect(url_for('student_dashboard'))
        else:
            return render_template('login.html', error="Invalid credentials")
    
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    """Handle user registration"""
    if request.method == 'POST':
        username = request.form.get('username')
        password = hashlib.sha256(request.form.get('password').encode()).hexdigest()
        email = request.form.get('email')
        
        try:
            conn = sqlite3.connect('users.db')
            c = conn.cursor()
            c.execute("INSERT INTO users (username, password, email, role, created_at) VALUES (?, ?, ?, ?, ?)",
                     (username, password, email, 'student', datetime.now()))
            conn.commit()
            conn.close()
            return redirect(url_for('login'))
        except sqlite3.IntegrityError:
            return render_template('login.html', error="Username already exists")
    
    return render_template('login.html', register=True)

@app.route('/logout')
def logout():
    """Handle user logout"""
    session.clear()
    return redirect(url_for('login'))

@app.route('/student-dashboard')
@login_required
@student_required
def student_dashboard():
    """Render student dashboard"""
    # Get user's prediction history
    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    c.execute("""SELECT * FROM predictions 
                 WHERE user_id=? ORDER BY created_at DESC LIMIT 5""", 
              (session['user_id'],))
    predictions = c.fetchall()
    
    # Get test history
    c.execute("""SELECT * FROM tests 
                 WHERE user_id=? ORDER BY taken_at DESC""", 
              (session['user_id'],))
    tests = c.fetchall()
    conn.close()
    
    return render_template('dashboard.html', 
                         username=session['username'],
                         predictions=predictions,
                         tests=tests,
                         role='student')

@app.route('/admin-dashboard')
@login_required
@admin_required
def admin_dashboard():
    """Admin dashboard"""
    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    
    # Get statistics
    c.execute("SELECT COUNT(*) FROM users WHERE role='student'")
    total_students = c.fetchone()[0]
    
    c.execute("SELECT COUNT(*) FROM predictions")
    total_predictions = c.fetchone()[0]
    
    c.execute("SELECT COUNT(*) FROM tests")
    total_tests = c.fetchone()[0]
    
    # Get career distribution
    c.execute("""SELECT predicted_career, COUNT(*) as count 
                 FROM predictions GROUP BY predicted_career ORDER BY count DESC""")
    career_stats = c.fetchall()
    
    # Get recent predictions with user details
    c.execute("""SELECT users.username, predictions.predicted_career, 
                        predictions.confidence, predictions.created_at 
                 FROM predictions JOIN users ON predictions.user_id = users.id 
                 ORDER BY predictions.created_at DESC LIMIT 10""")
    recent_predictions = c.fetchall()
    
    # Get user list
    c.execute("SELECT id, username, email, role, created_at FROM users ORDER BY created_at DESC")
    users = c.fetchall()
    
    conn.close()
    
    return render_template('admin.html',
                         username=session['username'],
                         total_students=total_students,
                         total_predictions=total_predictions,
                         total_tests=total_tests,
                         career_stats=career_stats,
                         recent_predictions=recent_predictions,
                         users=users)

# Keep the old dashboard route for backward compatibility
@app.route('/dashboard')
@login_required
def dashboard():
    """Redirect to appropriate dashboard based on role"""
    if session.get('role') == 'admin':
        return redirect(url_for('admin_dashboard'))
    else:
        return redirect(url_for('student_dashboard'))

@app.route('/take-test')
@login_required
@student_required
def take_test():
    """Render aptitude test page"""
    return render_template('test.html')

@app.route('/submit-test', methods=['POST'])
@login_required
@student_required
def submit_test():
    """Submit aptitude test results"""
    data = request.json
    
    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    c.execute("""INSERT INTO tests (user_id, test_type, score, taken_at)
                 VALUES (?, ?, ?, ?)""",
              (session['user_id'], data['test_type'], data['score'], datetime.now()))
    conn.commit()
    conn.close()
    
    return jsonify({'success': True})

@app.route('/enter-details')
@login_required
@student_required
def enter_details():
    """Render student details form - Professional Enhanced version"""
    return render_template('index_enhanced_pro.html')

@app.route('/predict', methods=['POST'])
@login_required
@student_required
def predict():
    """Handle career prediction request with comprehensive validation"""
    try:
        print("\n" + "="*80)
        print("🚀 CAREER PREDICTION REQUEST")
        print("="*80)
        
        # Get raw form data
        print("\n📝 Step 1: Receiving form data...")
        form_data = request.form.to_dict()
        
        # Get multi-select values (hobbies, priorities)
        form_data['hobbies'] = request.form.getlist('hobbies')
        form_data['career_priorities'] = request.form.getlist('career_priorities')
        
        print(f"✓ Received {len(form_data)} form fields")
        print(f"  - Hobbies selected: {len(form_data.get('hobbies', []))}")
        print(f"  - Career priorities: {len(form_data.get('career_priorities', []))}")
        
        # Step 2: Validate form data
        print("\n✓ Step 2: Validating form data...")
        is_valid, errors = validate_form_data(form_data)
        if not is_valid:
            print(f"❌ Validation failed with {len(errors)} errors:")
            for error in errors:
                print(f"   - {error}")
            return jsonify({
                'success': False,
                'error': 'Form validation failed',
                'details': errors
            }), 400
        print("✓ All validations passed")
        
        # Step 3: Process form data using comprehensive processor
        print("\n✓ Step 3: Processing form data...")
        processor = FormDataProcessor()
        processed_data = processor.process(form_data)
        print("✓ Data processing complete")
        
        # Step 4: Prepare data for ML model
        print("\n✓ Step 4: Preparing features for ML model...")
        student_name = form_data.get('student_name', session['username'])
        
        # Create feature vector in correct order for model
        # The model expects specific features in specific order
        model_input = prepared_data = pd.DataFrame([processed_data])
        print(f"✓ Created feature matrix: {model_input.shape}")
        
        # Step 5: Make prediction
        print("\n✓ Step 5: Making career prediction...")
        result = predictor.predict(processed_data)
        
        if not result.get('success', False):
            error_msg = result.get('error', 'Unknown prediction error')
            print(f"❌ Prediction failed: {error_msg}")
            return jsonify({
                'success': False,
                'error': error_msg
            }), 500
        
        print(f"✓ Prediction successful!")
        print(f"  - Top career: {result.get('predicted_career')}")
        print(f"  - Confidence: {result.get('confidence', 0):.2%}")
        
        # Step 6: Save prediction to database
        print("\n✓ Step 6: Saving to database...")
        try:
            conn = sqlite3.connect('users.db')
            c = conn.cursor()
            c.execute("""INSERT INTO predictions 
                         (user_id, student_name, predicted_career, confidence, input_data, created_at)
                         VALUES (?, ?, ?, ?, ?, ?)""",
                      (session['user_id'], student_name, 
                       result['predicted_career'], result['confidence'],
                       json.dumps(processed_data, default=str), datetime.now()))
            conn.commit()
            prediction_id = c.lastrowid
            conn.close()
            print(f"✓ Prediction saved (ID: {prediction_id})")
        except Exception as db_error:
            print(f"⚠️  Database save failed: {str(db_error)}")
            # Don't fail the entire request if DB save fails
            prediction_id = None
        
        # Step 7: Return results
        print("\n" + "="*80)
        print("✅ PREDICTION COMPLETE")
        print("="*80)
        
        result['student_name'] = student_name
        result['prediction_id'] = prediction_id
        
        return render_template('result.html', result=result)
    
    except Exception as e:
        print(f"\n❌ UNEXPECTED ERROR: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': f"System error: {str(e)}"
        }), 500

@app.route('/download-report')
@login_required
@student_required
def download_report():
    """Download prediction report"""
    # Get latest prediction
    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    c.execute("""SELECT * FROM predictions 
                 WHERE user_id=? ORDER BY created_at DESC LIMIT 1""", 
              (session['user_id'],))
    prediction = c.fetchone()
    conn.close()
    
    if prediction:
        # Generate report (simplified - in real app, generate PDF)
        report_data = {
            'student_name': prediction[2],
            'predicted_career': prediction[3],
            'confidence': prediction[4],
            'date': prediction[6]
        }
        return jsonify(report_data)
    else:
        return jsonify({'error': 'No predictions found'})

@app.route('/admin')
@login_required
@admin_required
def admin_panel():
    """Admin panel (redirect to admin dashboard)"""
    return redirect(url_for('admin_dashboard'))

# API Endpoints
@app.route('/api/predict', methods=['POST'])
def api_predict():
    """API endpoint for career prediction"""
    try:
        data = request.json
        result = predictor.predict(data)
        return jsonify(result)
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/careers')
def get_careers():
    """Get list of career domains"""
    careers = [
        'IT', 'Engineering', 'Management', 'Finance',
        'Creative Arts', 'Healthcare', 'Government Services', 'Research'
    ]
    return jsonify({'careers': careers})

@app.route('/api/stats')
def get_stats():
    """Get system statistics"""
    return jsonify({
        'status': 'active',
        'model_loaded': predictor.model is not None,
        'timestamp': datetime.now().isoformat(),
        'version': '1.0.0'
    })

@app.route('/api/feature-importance')
def api_feature_importance():
    """Get feature importance data"""
    try:
        importance = predictor.get_feature_importance()
        if importance:
            return jsonify({
                'success': True,
                'feature_importance': importance
            })
        else:
            return jsonify({
                'success': False,
                'error': 'Feature importance not available'
            })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        })

@app.route('/api/model-stats')
@login_required
@admin_required
def api_model_stats():
    """Get detailed model statistics for admin"""
    try:
        conn = sqlite3.connect('users.db')
        c = conn.cursor()
        
        # Get prediction distribution
        c.execute("""SELECT predicted_career, COUNT(*) as count 
                     FROM predictions GROUP BY predicted_career""")
        career_distribution = dict(c.fetchall())
        
        # Get average confidence per career
        c.execute("""SELECT predicted_career, AVG(confidence) as avg_confidence 
                     FROM predictions GROUP BY predicted_career""")
        career_confidence = dict(c.fetchall())
        
        # Get temporal stats
        c.execute("""SELECT DATE(created_at) as date, COUNT(*) as count 
                     FROM predictions GROUP BY DATE(created_at)""")
        daily_predictions = c.fetchall()
        
        conn.close()
        
        return jsonify({
            'success': True,
            'career_distribution': career_distribution,
            'career_confidence': {k: float(v) for k, v in career_confidence.items()},
            'daily_predictions': daily_predictions,
            'total_careers': len(career_distribution),
            'avg_confidence': float(np.mean(list(career_confidence.values()))) if career_confidence else 0
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        })

@app.route('/export-pdf/<int:prediction_id>')
@login_required
def export_pdf(prediction_id):
    """Export prediction as PDF"""
    try:
        conn = sqlite3.connect('users.db')
        c = conn.cursor()
        c.execute("SELECT * FROM predictions WHERE id=? AND user_id=?", 
                 (prediction_id, session['user_id']))
        prediction = c.fetchone()
        conn.close()
        
        if not prediction:
            return jsonify({'error': 'Prediction not found'}), 404
        
        # Extract data
        student_name = prediction[2]
        career = prediction[3]
        confidence = prediction[4]
        input_data = json.loads(prediction[5])
        created_at = prediction[6]
        
        # Create HTML for PDF
        html_content = f"""
        <html>
        <head>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 40px; }}
                h1 {{ color: #2c3e50; border-bottom: 3px solid #3498db; padding-bottom: 10px; }}
                h2 {{ color: #3498db; margin-top: 20px; }}
                .result {{ background: #ecf0f1; padding: 15px; border-radius: 5px; margin: 10px 0; }}
                .confidence {{ font-size: 24px; color: #27ae60; font-weight: bold; }}
                table {{ width: 100%; border-collapse: collapse; margin: 10px 0; }}
                table, th, td {{ border: 1px solid #bdc3c7; padding: 10px; text-align: left; }}
                .footer {{ margin-top: 30px; color: #7f8c8d; font-size: 12px; }}
            </style>
        </head>
        <body>
            <h1>Career Prediction Report</h1>
            <p><strong>Student Name:</strong> {student_name}</p>
            <p><strong>Report Date:</strong> {created_at}</p>
            
            <h2>Predicted Career Path</h2>
            <div class="result">
                <p><strong>Career Domain:</strong> {career}</p>
                <p><strong>Confidence Level:</strong> <span class="confidence">{confidence*100:.1f}%</span></p>
            </div>
            
            <h2>Input Profile</h2>
            <table>
                <tr><th>Category</th><th>Value</th></tr>
        """
        
        # Add input data to table
        for key, value in sorted(input_data.items()):
            html_content += f"<tr><td>{key.replace('_', ' ').title()}</td><td>{value}</td></tr>"
        
        html_content += """
            </table>
            <div class="footer">
                <p>This is an automated career prediction report generated on {} by CareerPredict Pro v1.0</p>
            </div>
        </body>
        </html>
        """.format(datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        
        # For now, return as JSON with HTML content
        # In production, use reportlab to generate PDF
        return jsonify({
            'success': True,
            'html': html_content,
            'filename': f'career_prediction_{prediction_id}.html'
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        })

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)

    