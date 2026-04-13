import pandas as pd
import numpy as np
import pickle
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
import warnings
warnings.filterwarnings('ignore')

class CareerPredictionModel:
    def __init__(self):
        self.model = None
        self.scaler = StandardScaler()
        self.label_encoders = {}
        self.feature_names = None
        
    def load_data(self, filepath='student_data.csv'):
        """Load and preprocess dataset"""
        try:
            df = pd.read_csv(filepath)
            print(f"✅ Dataset loaded: {df.shape[0]} rows, {df.shape[1]} columns")
            return df
        except FileNotFoundError:
            print(f"❌ Error: {filepath} not found. Please run generate_dataset.py first.")
            return None
    
    def preprocess_data(self, df):
        """Preprocess the dataset"""
        # Separate features and target
        X = df.drop(['student_id', 'career_domain'], axis=1)
        y = df['career_domain']
        
        # Store feature names
        self.feature_names = X.columns.tolist()
        
        # Encode categorical variables
        categorical_cols = ['stream', 'personality_type']
        for col in categorical_cols:
            le = LabelEncoder()
            X[col] = le.fit_transform(X[col])
            self.label_encoders[col] = le
            print(f"  - Encoded {col}: {len(le.classes_)} categories")
        
        # Scale numerical features
        numerical_cols = [col for col in X.columns if col not in categorical_cols]
        X[numerical_cols] = self.scaler.fit_transform(X[numerical_cols])
        
        print(f"  - Scaled {len(numerical_cols)} numerical features")
        
        return X, y
    
    def train_model(self, X, y):
        """Train Random Forest Classifier"""
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42, stratify=y
        )
        
        print(f"\n📊 Data Split:")
        print(f"  - Training samples: {X_train.shape[0]}")
        print(f"  - Testing samples: {X_test.shape[0]}")
        
        # Initialize and train Random Forest
        self.model = RandomForestClassifier(
            n_estimators=100,  # Reduced for faster training
            max_depth=10,
            min_samples_split=5,
            min_samples_leaf=2,
            random_state=42,
            class_weight='balanced',
            n_jobs=-1
        )
        
        print("\n🔄 Training Random Forest model...")
        self.model.fit(X_train, y_train)
        
        # Make predictions
        y_pred = self.model.predict(X_test)
        
        # Evaluate model
        accuracy = accuracy_score(y_test, y_pred)
        print(f"\n📈 Model Performance:")
        print(f"  - Accuracy: {accuracy:.4f} ({accuracy*100:.2f}%)")
        
        # Classification report
        print("\n📋 Classification Report:")
        print(classification_report(y_test, y_pred))
        
        # Feature importance
        feature_importance = pd.DataFrame({
            'feature': self.feature_names,
            'importance': self.model.feature_importances_
        }).sort_values('importance', ascending=False)
        
        print("\n🔝 Top 10 Most Important Features:")
        for i, row in feature_importance.head(10).iterrows():
            print(f"  {i+1}. {row['feature']}: {row['importance']:.4f}")
        
        return X_train, X_test, y_train, y_test, y_pred
    
    def save_model(self, model_path='career_model.pkl'):
        """Save trained model and preprocessing objects"""
        # Save model
        with open(model_path, 'wb') as f:
            pickle.dump(self.model, f)
        print(f"\n💾 Model saved as '{model_path}'")
        
        # Save scaler
        with open('scaler.pkl', 'wb') as f:
            pickle.dump(self.scaler, f)
        print(f"💾 Scaler saved as 'scaler.pkl'")
        
        # Save label encoders
        with open('label_encoders.pkl', 'wb') as f:
            pickle.dump(self.label_encoders, f)
        print(f"💾 Label encoders saved as 'label_encoders.pkl'")
        
        # Save feature names for reference
        with open('feature_names.pkl', 'wb') as f:
            pickle.dump(self.feature_names, f)
        print(f"💾 Feature names saved as 'feature_names.pkl'")
    
    def test_prediction(self):
        """Test the model with sample data"""
        print("\n" + "=" * 60)
        print("🔍 TESTING MODEL WITH SAMPLE DATA")
        print("=" * 60)
        
        sample_data = {
            'gpa': 8.5,
            'math_score': 85,
            'science_score': 82,
            'english_score': 78,
            'computer_score': 90,
            'social_score': 75,
            'logical_reasoning': 88,
            'verbal_ability': 76,
            'quantitative_aptitude': 82,
            'openness': 85,
            'conscientiousness': 78,
            'extraversion': 65,
            'agreeableness': 72,
            'neuroticism': 35,
            'interest_tech': 92,
            'interest_business': 68,
            'interest_creative': 45,
            'interest_science': 75,
            'programming_skill': 88,
            'communication_skill': 72,
            'analytical_skill': 85,
            'leadership_skill': 68,
            'stream': 'Science',
            'personality_type': 'Analytical',
            'extracurricular_hours': 12,
            'internship_experience': 1
        }
        
        try:
            # Convert to DataFrame
            df_input = pd.DataFrame([sample_data])
            
            # Encode categorical variables
            for col in ['stream', 'personality_type']:
                if col in df_input.columns and col in self.label_encoders:
                    val = df_input[col].iloc[0]
                    if val in self.label_encoders[col].classes_:
                        df_input[col] = self.label_encoders[col].transform([val])[0]
                    else:
                        print(f"  ⚠ Warning: '{val}' not in encoder classes, using default")
                        df_input[col] = 0
            
            # Scale numerical features
            numerical_cols = [col for col in df_input.columns 
                             if col not in ['stream', 'personality_type']]
            df_input[numerical_cols] = self.scaler.transform(df_input[numerical_cols])
            
            # Make prediction
            prediction = self.model.predict(df_input)[0]
            probabilities = self.model.predict_proba(df_input)[0]
            
            # Get top 3
            top_3_idx = np.argsort(probabilities)[-3:][::-1]
            
            print(f"\n✅ Prediction successful!")
            print(f"\n🎯 Predicted Career: {prediction}")
            print(f"   Confidence: {max(probabilities):.2%}")
            
            print("\n📊 Top 3 Career Matches:")
            for idx in top_3_idx:
                career = self.model.classes_[idx]
                prob = probabilities[idx]
                print(f"   {idx+1}. {career}: {prob:.2%}")
            
        except Exception as e:
            print(f"❌ Error in test prediction: {e}")

def main():
    """Main training pipeline"""
    print("=" * 60)
    print("🎓 STUDENT CAREER PREDICTION MODEL TRAINING")
    print("=" * 60)
    
    # Initialize model
    career_model = CareerPredictionModel()
    
    # Load data
    df = career_model.load_data()
    if df is None:
        return
    
    print("\n📋 Dataset Overview:")
    print(f"  - Total samples: {len(df)}")
    print(f"  - Features: {len(df.columns) - 2}")
    print(f"  - Career domains: {df['career_domain'].nunique()}")
    
    # Preprocess data
    print("\n🔄 Preprocessing data...")
    X, y = career_model.preprocess_data(df)
    
    # Train model
    X_train, X_test, y_train, y_test, y_pred = career_model.train_model(X, y)
    
    # Save model
    career_model.save_model()
    
    # Test with sample data
    career_model.test_prediction()
    
    print("\n" + "=" * 60)
    print("✅ TRAINING COMPLETE - MODEL READY FOR PREDICTIONS")
    print("=" * 60)

if __name__ == "__main__":
    main()