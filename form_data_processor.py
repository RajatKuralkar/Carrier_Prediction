"""
Comprehensive Form Data Processor
Converts new professional form data to ML model features
"""

import pandas as pd
import numpy as np
from datetime import datetime

class FormDataProcessor:
    """
    Process form data from index_enhanced_pro.html and map to model features
    Handles all 70+ form fields and normalizes to 0-1 or categorical format
    """
    
    # Feature mappings from form to model
    FEATURE_MAPPINGS = {
        # Academic Features (from education section)
        'grade_10_score': {'type': 'numeric', 'normalize': True, 'max': 100, 'default': 0},
        'grade_12_score': {'type': 'numeric', 'normalize': True, 'max': 100, 'default': 0},
        'gpa': {'type': 'numeric', 'normalize': True, 'max': 4, 'default': 0},
        'course_stream': {'type': 'categorical', 'default': 'Science'},
        'education_level': {'type': 'categorical', 'default': '12th Passed'},
        
        # Skill Features (0-100 scale to 0-1)
        'programming_skill': {'type': 'numeric', 'normalize': True, 'max': 100, 'default': 50},
        'communication_skill': {'type': 'numeric', 'normalize': True, 'max': 100, 'default': 50},
        'leadership_skill': {'type': 'numeric', 'normalize': True, 'max': 100, 'default': 50},
        'teamwork_skill': {'type': 'numeric', 'normalize': True, 'max': 100, 'default': 50},
        'problem_solving': {'type': 'numeric', 'normalize': True, 'max': 100, 'default': 50},
        'creativity': {'type': 'numeric', 'normalize': True, 'max': 100, 'default': 50},
        'analytical_skill': {'type': 'numeric', 'normalize': True, 'max': 100, 'default': 50},
        'technical_writing': {'type': 'numeric', 'normalize': True, 'max': 100, 'default': 50},
        
        # Interest Features (1-10 scale to 0-1)
        'interest_technology': {'type': 'numeric', 'normalize': True, 'max': 10, 'default': 5},
        'interest_business': {'type': 'numeric', 'normalize': True, 'max': 10, 'default': 5},
        'interest_science': {'type': 'numeric', 'normalize': True, 'max': 10, 'default': 5},
        'interest_creative': {'type': 'numeric', 'normalize': True, 'max': 10, 'default': 5},
        'interest_social': {'type': 'numeric', 'normalize': True, 'max': 10, 'default': 5},
        'interest_medical': {'type': 'numeric', 'normalize': True, 'max': 10, 'default': 5},
        'interest_law': {'type': 'numeric', 'normalize': True, 'max': 10, 'default': 5},
        'interest_engineering': {'type': 'numeric', 'normalize': True, 'max': 10, 'default': 5},
        'interest_education': {'type': 'numeric', 'normalize': True, 'max': 10, 'default': 5},
        'interest_finance': {'type': 'numeric', 'normalize': True, 'max': 10, 'default': 5},
        'interest_trade': {'type': 'numeric', 'normalize': True, 'max': 10, 'default': 5},
        'interest_media': {'type': 'numeric', 'normalize': True, 'max': 10, 'default': 5},
        
        # Personality Features (0-100 scale to 0-1)
        'people_oriented': {'type': 'numeric', 'normalize': True, 'max': 100, 'default': 50},
        'structure_oriented': {'type': 'numeric', 'normalize': True, 'max': 100, 'default': 50},
        'stress_resilience': {'type': 'numeric', 'normalize': True, 'max': 100, 'default': 50},
        'learning_oriented': {'type': 'numeric', 'normalize': True, 'max': 100, 'default': 50},
        'entrepreneurial': {'type': 'numeric', 'normalize': True, 'max': 100, 'default': 50},
        'stability': {'type': 'numeric', 'normalize': True, 'max': 100, 'default': 50},
        'work_environment': {'type': 'categorical', 'default': 'Office'},
        
        # Experience Features
        'internship_count': {'type': 'numeric', 'normalize': False, 'default': 0},
        'project_count': {'type': 'numeric', 'normalize': False, 'default': 0},
        'certification_count': {'type': 'numeric', 'normalize': False, 'default': 0},
        'competition_count': {'type': 'numeric', 'normalize': False, 'default': 0},
        'leadership_roles': {'type': 'numeric', 'normalize': False, 'default': 0},
        'work_experience_years': {'type': 'numeric', 'normalize': True, 'max': 50, 'default': 0},
    }
    
    # Hobby score mappings
    HOBBY_SCORES = {
        'Coding': {'programming_skill': 15},
        'Sports': {'physical_activity': 20},
        'Music': {'creativity': 15},
        'Art': {'creativity': 20},
        'Writing': {'technical_writing': 15},
        'Reading': {'analytical_skill': 10},
        'Volunteering': {'people_oriented': 15},
        'Entrepreneurship': {'entrepreneurial': 20},
        'Travel': {'learning_oriented': 10},
        'Cooking': {'creativity': 10},
    }
    
    # Career priorities impact
    CAREER_PRIORITY_IMPACT = {
        'High Salary': {'interest_finance': 0.1, 'interest_business': 0.1},
        'Work-Life Balance': {'stability': 0.1, 'stress_resilience': 0.1},
        'Helping Others': {'interest_social': 0.1, 'interest_medical': 0.1},
        'Job Security': {'stability': 0.15},
        'Creativity': {'creativity': 0.15, 'interest_creative': 0.1},
        'Innovation': {'entrepreneurial': 0.15},
        'Leadership': {'leadership_skill': 0.15},
        'Learning': {'learning_oriented': 0.15},
    }
    
    def __init__(self):
        """Initialize the processor"""
        self.processed_data = {}
        self.validation_errors = []
        
    def process(self, form_data):
        """
        Process raw form data and return normalized features
        
        Args:
            form_data: Dict or request.form with all form fields
            
        Returns:
            Dict with processed features ready for ML model
        """
        print("\n" + "="*80)
        print("📊 PROCESSING FORM DATA")
        print("="*80)
        
        self.processed_data = {}
        self.validation_errors = []
        
        # Convert form_data to dict if needed
        if hasattr(form_data, 'to_dict'):
            form_data = form_data.to_dict()
        
        # Process basic features from mappings
        for feature_name, feature_config in self.FEATURE_MAPPINGS.items():
            value = form_data.get(feature_name, feature_config['default'])
            
            if feature_config['type'] == 'numeric':
                self.processed_data[feature_name] = self._normalize_numeric(
                    value, feature_config
                )
            elif feature_config['type'] == 'categorical':
                self.processed_data[feature_name] = self._process_categorical(
                    value, feature_config
                )
        
        # Process hobbies (checkboxes - multiple values)
        hobbies = form_data.getlist('hobbies') if hasattr(form_data, 'getlist') else form_data.get('hobbies', [])
        if isinstance(hobbies, str):
            hobbies = [hobbies]
        self._apply_hobby_impacts(hobbies)
        
        # Process career priorities (checkboxes - multiple values)
        priorities = form_data.getlist('career_priorities') if hasattr(form_data, 'getlist') else form_data.get('career_priorities', [])
        if isinstance(priorities, str):
            priorities = [priorities]
        self._apply_priority_impacts(priorities)
        
        # Add derived features
        self._calculate_derived_features()
        
        # Print summary
        self._print_summary()
        
        return self.processed_data
    
    def _normalize_numeric(self, value, config):
        """Convert and normalize numeric values"""
        try:
            numeric_value = float(value) if value else config['default']
            
            if config['normalize']:
                # Normalize to 0-1 range
                max_val = config['max']
                normalized = max(0, min(1, numeric_value / max_val))
                return round(normalized, 4)
            else:
                # Keep as is (count-based features)
                return numeric_value
        except (ValueError, TypeError):
            return config['default']
    
    def _process_categorical(self, value, config):
        """Process categorical features"""
        if not value:
            return config['default']
        return str(value).strip()
    
    def _apply_hobby_impacts(self, hobbies):
        """Apply skill bonuses based on selected hobbies"""
        print("\n🎯 Applying hobby impacts...")
        for hobby in hobbies:
            if hobby in self.HOBBY_SCORES:
                impacts = self.HOBBY_SCORES[hobby]
                for skill, boost in impacts.items():
                    if skill in self.processed_data:
                        old_val = self.processed_data[skill]
                        boost_normalized = boost / 100
                        new_val = min(1.0, old_val + boost_normalized)
                        self.processed_data[skill] = round(new_val, 4)
                        print(f"  ✓ {hobby} → {skill}: {old_val:.2f} → {new_val:.2f}")
    
    def _apply_priority_impacts(self, priorities):
        """Apply skill bonuses based on career priorities"""
        print("\n🎯 Applying career priority impacts...")
        for priority in priorities:
            if priority in self.CAREER_PRIORITY_IMPACT:
                impacts = self.CAREER_PRIORITY_IMPACT[priority]
                for interest, boost in impacts.items():
                    if interest in self.processed_data:
                        old_val = self.processed_data[interest]
                        new_val = min(1.0, old_val + boost)
                        self.processed_data[interest] = round(new_val, 4)
                        print(f"  ✓ {priority} → {interest}: {old_val:.2f} → {new_val:.2f}")
    
    def _calculate_derived_features(self):
        """Calculate derived features based on raw features"""
        print("\n🔧 Calculating derived features...")
        
        # Overall academic performance (average of grades)
        academic_scores = [
            self.processed_data.get('grade_10_score', 0),
            self.processed_data.get('grade_12_score', 0),
            self.processed_data.get('gpa', 0),
        ]
        self.processed_data['overall_academic_score'] = round(
            np.mean([x for x in academic_scores if x > 0]) if academic_scores else 0.5, 4
        )
        
        # Overall skill level
        skill_scores = [
            self.processed_data.get('programming_skill', 0),
            self.processed_data.get('communication_skill', 0),
            self.processed_data.get('analytical_skill', 0),
            self.processed_data.get('creativity', 0),
        ]
        self.processed_data['overall_skill_level'] = round(
            np.mean(skill_scores), 4
        )
        
        # Experience score (count-based)
        experience_count = (
            self.processed_data.get('internship_count', 0) +
            self.processed_data.get('project_count', 0) +
            self.processed_data.get('certification_count', 0) +
            self.processed_data.get('competition_count', 0) +
            self.processed_data.get('leadership_roles', 0)
        )
        self.processed_data['total_achievements'] = experience_count
        
        # Interest diversity (number of interests above average)
        interest_fields = [k for k in self.processed_data.keys() if k.startswith('interest_')]
        interest_values = [self.processed_data[k] for k in interest_fields if k in self.processed_data]
        avg_interest = np.mean(interest_values) if interest_values else 0.5
        self.processed_data['interest_diversity'] = sum(1 for v in interest_values if v > avg_interest)
        
        # Personality balance
        personality_scores = [
            self.processed_data.get('people_oriented', 0),
            self.processed_data.get('structure_oriented', 0),
            self.processed_data.get('stress_resilience', 0),
            self.processed_data.get('learning_oriented', 0),
        ]
        self.processed_data['personality_balance'] = round(
            np.std(personality_scores) if len(personality_scores) > 1 else 0, 4
        )
    
    def _print_summary(self):
        """Print processing summary"""
        print("\n" + "="*80)
        print("✅ PROCESSED FEATURES SUMMARY")
        print("="*80)
        
        numeric_features = {k: v for k, v in self.processed_data.items() 
                          if isinstance(v, (int, float))}
        categorical_features = {k: v for k, v in self.processed_data.items() 
                              if isinstance(v, str)}
        
        print(f"\n📊 Numeric Features: {len(numeric_features)}")
        for i, (k, v) in enumerate(numeric_features.items(), 1):
            if i <= 10 or i > len(numeric_features) - 5:
                print(f"  {i:3d}. {k:40s} = {v}")
            elif i == 11:
                print(f"  ... ({len(numeric_features) - 15} more features) ...")
        
        print(f"\n🏷️  Categorical Features: {len(categorical_features)}")
        for k, v in categorical_features.items():
            print(f"     {k:40s} = {v}")
        
        print("\n" + "="*80)
        print(f"✅ Total features: {len(self.processed_data)}")
        print(f"✅ Ready for model prediction")
        print("="*80)
        
        return self.processed_data


def validate_form_data(form_data):
    """
    Validate form data and return validation report
    
    Args:
        form_data: Raw form data
        
    Returns:
        Tuple (is_valid, errors)
    """
    errors = []
    
    # Required field validation
    required_fields = ['student_name', 'email', 'age', 'education_level']
    for field in required_fields:
        value = form_data.get(field, '').strip()
        if not value:
            errors.append(f"Missing required field: {field}")
    
    # Email validation
    email = form_data.get('email', '')
    if email and '@' not in email:
        errors.append("Invalid email format")
    
    # Age validation
    try:
        age = int(form_data.get('age', 0))
        if age < 14 or age > 65:
            errors.append("Age must be between 14 and 65")
    except ValueError:
        errors.append("Age must be a valid number")
    
    # Name validation
    name = form_data.get('student_name', '')
    if name and not all(c.isalpha() or c.isspace() for c in name):
        errors.append("Name can only contain letters and spaces")
    
    return len(errors) == 0, errors
