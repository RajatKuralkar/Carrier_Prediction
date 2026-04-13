"""
Enhanced Career Prediction Model Training
Using 70+ features for improved accuracy
"""

import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
import joblib
import os
from datetime import datetime

class EnhancedCareerPredictor:
    """
    Enhanced Career Prediction Model using Random Forest
    Trained on 70+ student features
    """
    
    def __init__(self, n_estimators=1000, random_state=42):
        self.model = RandomForestClassifier(
            n_estimators=n_estimators,
            max_depth=20,
            min_samples_split=5,
            min_samples_leaf=2,
            random_state=random_state,
            n_jobs=-1,
            verbose=1
        )
        self.feature_names = None
        self.le_career = LabelEncoder()
        self.label_encoders = {}
        self.feature_importance_dict = {}
        
    def preprocess_data(self, df):
        """
        Preprocess and feature engineer the data
        """
        df_processed = df.copy()
        
        # Handle missing values
        df_processed = df_processed.fillna(df_processed.mean(numeric_only=True))
        
        # Encode categorical features
        categorical_cols = df_processed.select_dtypes(include=['object']).columns
        for col in categorical_cols:
            if col != 'career':
                if col not in self.label_encoders:
                    self.label_encoders[col] = LabelEncoder()
                    df_processed[col] = self.label_encoders[col].fit_transform(df_processed[col].astype(str))
                else:
                    df_processed[col] = self.label_encoders[col].transform(df_processed[col].astype(str))
        
        return df_processed
    
    def train(self, csv_path='student_data_enhanced.csv'):
        """
        Train the model on enhanced dataset
        """
        print("=" * 80)
        print("Enhanced Career Prediction Model Training")
        print("=" * 80)
        
        # Load dataset
        print(f"\n[1/5] Loading enhanced dataset from {csv_path}...")
        if not os.path.exists(csv_path):
            print(f"ERROR: Dataset not found at {csv_path}")
            print("Please run: python generate_dataset_enhanced.py")
            return False
        
        df = pd.read_csv(csv_path)
        print(f"✓ Loaded {len(df)} student records")
        print(f"✓ Features shape: {df.shape[1]} features")
        # Handle both 'career' and 'career_domain' column names
        career_col = 'career_domain' if 'career_domain' in df.columns else 'career'
        print(f"✓ Unique careers: {df[career_col].nunique()}")
        
        # Display feature info
        print(f"\nFeatures in dataset:")
        feature_list = [col for col in df.columns if col not in ['career', 'career_domain', 'student_id']]
        for i, feature in enumerate(feature_list, 1):
            print(f"  {i:2d}. {feature}")
        
        self.feature_names = feature_list
        
        # Prepare features and target
        print(f"\n[2/5] Preprocessing data...")
        X = df[feature_list].copy()
        y = df[career_col].copy()
        
        # Encode career labels
        y_encoded = self.le_career.fit_transform(y)
        
        # Preprocess features
        X_processed = self.preprocess_data(X)
        print(f"✓ Data preprocessed successfully")
        print(f"  - Features: {X_processed.shape[1]}")
        print(f"  - Records: {X_processed.shape[0]}")
        print(f"  - Career classes: {len(np.unique(y_encoded))}")
        
        # Split data
        print(f"\n[3/5] Splitting dataset (80% train, 20% test)...")
        X_train, X_test, y_train, y_test = train_test_split(
            X_processed, y_encoded, test_size=0.2, random_state=42, stratify=y_encoded
        )
        print(f"✓ Training set: {len(X_train)} samples")
        print(f"✓ Test set: {len(X_test)} samples")
        
        # Train model
        print(f"\n[4/5] Training Random Forest model...")
        print(f"  - Estimators: 1000")
        print(f"  - Max depth: 20")
        print(f"  - Min samples split: 5")
        self.model.fit(X_train, y_train)
        print(f"✓ Model training completed")
        
        # Evaluate model
        print(f"\n[5/5] Evaluating model performance...")
        y_train_pred = self.model.predict(X_train)
        y_test_pred = self.model.predict(X_test)
        
        train_accuracy = accuracy_score(y_train, y_train_pred)
        test_accuracy = accuracy_score(y_test, y_test_pred)
        
        print(f"\n{'=' * 80}")
        print("MODEL PERFORMANCE METRICS")
        print(f"{'=' * 80}")
        print(f"Training Accuracy: {train_accuracy:.4f} ({train_accuracy*100:.2f}%)")
        print(f"Testing Accuracy:  {test_accuracy:.4f} ({test_accuracy*100:.2f}%)")
        
        # Feature importance
        print(f"\n{'=' * 80}")
        print("TOP 20 MOST IMPORTANT FEATURES")
        print(f"{'=' * 80}")
        
        importances = self.model.feature_importances_
        feature_importance = pd.DataFrame({
            'feature': self.feature_names,
            'importance': importances
        }).sort_values('importance', ascending=False)
        
        self.feature_importance_dict = dict(
            zip(feature_importance['feature'], feature_importance['importance'])
        )
        
        print(f"\n{'Rank':<5} {'Feature':<35} {'Importance':<15} {'%'}")
        print("-" * 65)
        for idx, (feature, importance) in enumerate(feature_importance.head(20).values, 1):
            print(f"{idx:<5} {feature:<35} {importance:<15.6f} {importance*100:<6.2f}%")
        
        # Classification report
        print(f"\n{'=' * 80}")
        print("CLASSIFICATION REPORT (Top 10 Career Paths)")
        print(f"{'=' * 80}\n")
        
        careers = self.le_career.classes_
        report_dict = {}
        for i, career in enumerate(careers[:10]):
            career_mask = (y_test == i)
            if career_mask.sum() > 0:
                accuracy = (y_test_pred[career_mask] == y_test[career_mask]).mean()
                count = career_mask.sum()
                report_dict[career] = {'samples': count, 'accuracy': accuracy}
                print(f"{career:<30} Samples: {count:>4}  Accuracy: {accuracy:.2%}")
        
        # Save model
        print(f"\n{'=' * 80}")
        print("SAVING MODEL")
        print(f"{'=' * 80}")
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        model_path = f"model_enhanced_{timestamp}.pkl"
        
        model_data = {
            'model': self.model,
            'feature_names': self.feature_names,
            'label_encoder_career': self.le_career,
            'label_encoders': self.label_encoders,
            'feature_importance': self.feature_importance_dict,
            'metadata': {
                'training_date': timestamp,
                'train_accuracy': float(train_accuracy),
                'test_accuracy': float(test_accuracy),
                'n_features': len(self.feature_names),
                'n_classes': len(careers),
                'n_estimators': 1000
            }
        }
        
        joblib.dump(model_data, model_path)
        print(f"✓ Model saved: {model_path}")
        
        # Also save as default for app.py
        joblib.dump(model_data, 'model.pkl')
        print(f"✓ Default model saved: model.pkl")
        
        print(f"\n{'=' * 80}")
        print("MODEL TRAINING COMPLETED SUCCESSFULLY!")
        print(f"{'=' * 80}\n")
        
        return True
    
    def load_model(self, model_path='model.pkl'):
        """Load pre-trained model"""
        if os.path.exists(model_path):
            model_data = joblib.load(model_path)
            self.model = model_data['model']
            self.feature_names = model_data['feature_names']
            self.le_career = model_data['label_encoder_career']
            self.label_encoders = model_data['label_encoders']
            self.feature_importance_dict = model_data.get('feature_importance', {})
            print(f"✓ Model loaded from {model_path}")
            return True
        print(f"ERROR: Model not found at {model_path}")
        return False
    
    def predict(self, features_dict):
        """
        Make prediction for a student
        
        Args:
            features_dict: Dictionary with feature values
            
        Returns:
            Tuple of (career, probability)
        """
        # Create feature vector in correct order
        feature_vector = []
        for feature in self.feature_names:
            feature_vector.append(features_dict.get(feature, 0))
        
        feature_vector = np.array([feature_vector])
        
        # Make prediction
        prediction_idx = self.model.predict(feature_vector)[0]
        prediction_proba = self.model.predict_proba(feature_vector)[0]
        
        career = self.le_career.classes_[prediction_idx]
        confidence = prediction_proba[prediction_idx]
        
        # Get top 5 predictions
        top_indices = np.argsort(prediction_proba)[::-1][:5]
        top_careers = [
            {
                'career': self.le_career.classes_[idx],
                'probability': float(prediction_proba[idx])
            }
            for idx in top_indices
        ]
        
        return {
            'primary_career': career,
            'confidence': float(confidence),
            'top_5_careers': top_careers,
            'all_probabilities': dict(
                zip(self.le_career.classes_, prediction_proba)
            )
        }

def main():
    """Main training script"""
    print("\n")
    predictor = EnhancedCareerPredictor(n_estimators=1000)
    
    # Check if enhanced dataset exists
    if not os.path.exists('student_data_enhanced.csv'):
        print("ERROR: Enhanced dataset not found!")
        print("Please generate the dataset first:")
        print("  python generate_dataset_enhanced.py")
        return
    
    # Train model
    success = predictor.train('student_data_enhanced.csv')
    
    if success:
        print("\n✓ Training pipeline completed successfully!")
        print("\nNext steps:")
        print("1. Update app.py to use the new enhanced form")
        print("2. Use index_enhanced.html instead of index.html")
        print("3. The model automatically handles all 70+ features")
        print("4. Test with sample predictions")

if __name__ == "__main__":
    main()
