import pandas as pd
import numpy as np
from sklearn.preprocessing import LabelEncoder
import warnings
warnings.filterwarnings('ignore')

class EnhancedDatasetGenerator:
    def __init__(self):
        self.careers = [
            'Software Development', 'Data Science', 'Web Development', 'Cybersecurity',
            'Cloud Computing', 'AI/Machine Learning', 'DevOps', 'Mobile Development',
            'Civil Engineering', 'Mechanical Engineering', 'Electrical Engineering', 'Chemical Engineering',
            'Business Management', 'Finance', 'Accounts', 'Marketing',
            'Human Resources', 'Digital Marketing', 'Product Management',
            'Graphic Design', 'UX/UI Design', 'Animation', 'Architec', 'Interior Design',
            'Medicine', 'Nursing', 'Pharmacy', 'Dentistry', 'Veterinary', 'Physiotherapy',
            'Jou', 'Mass Communication', 'Public Relations',
            'Psychology', 'Social Work', 'Law', 'Government Services',
            'Academics', 'Research', 'PhD Programs'
        ]
        
        self.streams = ['Science (PCM)', 'Science (PCB)', 'Commerce', 'Arts']
        self.personality_types = ['Analytical', 'Creative', 'Practical', 'Social', 'Leader']
        self.subjects_10th = ['English', 'Hindi', 'Mathematics', 'Science', 'Social Studies']
        self.subjects_12th_pcm = ['English', 'Physics', 'Chemistry', 'Mathematics', 'Computer Science']
        self.subjects_12th_pcb = ['English', 'Physics', 'Chemistry', 'Biology', 'Psychology']
        self.subjects_12th_commerce = ['English', 'Economics', 'Accounts', 'Business Studies', 'Informatics']
        self.subjects_12th_arts = ['English', 'History', 'Geography', 'Economics', 'Political Science']
        
        self.extracurriculars = [
            'Cricket', 'Football', 'Badminton', 'Tennis', 'Basketball', 'Volleyball',
            'Swimming', 'Running', 'Chess', 'Athletics',
            'Classical Singing', 'Western Singing', 'Piano', 'Guitar', 'Drums', 'Violin',
            'Kathak Dance', 'Bharatanatyam Dance', 'Hip Hop', 'Western Dance',
            'Debate', 'Public Speaking', 'Elocution', 'Quiz Club',
            'Coding', 'Robotics', 'IoT Projects', '3D Printing',
            'Painting', 'Photography', 'Video Editing', 'Content Creation',
            'Theatre', 'Theatre Acting', 'Cultural Programs',
            'NSS Volunteer', 'Social Service', 'Environmental Clubs',
            'Science Club', 'Maths Club', 'Literature Club'
        ]
    
    def generate_dataset(self, n_samples=15000):
        """Generate enhanced dataset with more features"""
        
        data = {
            # 10th Grade
            'grade_10_overall': np.random.uniform(50, 100, n_samples),
            'grade_10_english': np.random.uniform(40, 100, n_samples),
            'grade_10_hindi': np.random.uniform(40, 100, n_samples),
            'grade_10_maths': np.random.uniform(30, 100, n_samples),
            'grade_10_science': np.random.uniform(30, 100, n_samples),
            'grade_10_social': np.random.uniform(40, 100, n_samples),
            
            # 12th Grade
            'stream': np.random.choice(self.streams, n_samples),
            'grade_12_overall': np.random.uniform(50, 100, n_samples),
            'grade_12_english': np.random.uniform(40, 100, n_samples),
            'grade_12_subject1': np.random.uniform(30, 100, n_samples),  # Physics/Economics/History
            'grade_12_subject2': np.random.uniform(30, 100, n_samples),  # Chemistry/Accounts/Geography
            'grade_12_subject3': np.random.uniform(30, 100, n_samples),  # Maths/Business/Political Science
            'grade_12_subject4': np.random.uniform(30, 100, n_samples),  # Optional
            
            # Aptitude & Assessment Scores
            'logical_reasoning': np.random.uniform(20, 100, n_samples),
            'verbal_ability': np.random.uniform(20, 100, n_samples),
            'quantitative_ability': np.random.uniform(20, 100, n_samples),
            'data_interpretation': np.random.uniform(20, 100, n_samples),
            'english_proficiency': np.random.uniform(20, 100, n_samples),
            'gk_general_awareness': np.random.uniform(20, 100, n_samples),
            
            # Skills Self-Assessment (1-100)
            'programming_skill': np.random.uniform(0, 100, n_samples),
            'communication_skill': np.random.uniform(0, 100, n_samples),
            'leadership_skill': np.random.uniform(0, 100, n_samples),
            'teamwork_skill': np.random.uniform(0, 100, n_samples),
            'problem_solving': np.random.uniform(0, 100, n_samples),
            'time_management': np.random.uniform(0, 100, n_samples),
            'creativity': np.random.uniform(0, 100, n_samples),
            'analytical_ability': np.random.uniform(0, 100, n_samples),
            'stress_management': np.random.uniform(0, 100, n_samples),
            'documentation_skill': np.random.uniform(0, 100, n_samples),
            
            # Personality Big Five (1-100)
            'openness': np.random.uniform(20, 100, n_samples),
            'conscientiousness': np.random.uniform(20, 100, n_samples),
            'extraversion': np.random.uniform(20, 100, n_samples),
            'agreeableness': np.random.uniform(20, 100, n_samples),
            'neuroticism': np.random.uniform(20, 100, n_samples),
            'personality_type': np.random.choice(self.personality_types, n_samples),
            
            # Interest Domains (1-10 scale)
            'interest_technology': np.random.uniform(1, 10, n_samples),
            'interest_business': np.random.uniform(1, 10, n_samples),
            'interest_science': np.random.uniform(1, 10, n_samples),
            'interest_creative': np.random.uniform(1, 10, n_samples),
            'interest_social': np.random.uniform(1, 10, n_samples),
            'interest_medical': np.random.uniform(1, 10, n_samples),
            'interest_law': np.random.uniform(1, 10, n_samples),
            'interest_engineering': np.random.uniform(1, 10, n_samples),
            'interest_arts': np.random.uniform(1, 10, n_samples),
            
            # Experience Indicators
            'internship_count': np.random.randint(0, 5, n_samples),
            'project_count': np.random.randint(0, 10, n_samples),
            'certification_count': np.random.randint(0, 8, n_samples),
            'competition_count': np.random.randint(0, 5, n_samples),
            'publication_count': np.random.randint(0, 3, n_samples),
            
            # Extracurricular Activities
            'sports_score': np.random.uniform(0, 100, n_samples),
            'music_score': np.random.uniform(0, 100, n_samples),
            'dance_score': np.random.uniform(0, 100, n_samples),
            'debate_score': np.random.uniform(0, 100, n_samples),
            'coding_projects': np.random.randint(0, 20, n_samples),
            'volunteer_hours': np.random.randint(0, 200, n_samples),
            'leadership_roles': np.random.randint(0, 5, n_samples),
            
            # Work Readiness
            'computer_literacy': np.random.uniform(20, 100, n_samples),
            'internet_knowledge': np.random.uniform(20, 100, n_samples),
            'financial_awareness': np.random.uniform(20, 100, n_samples),
            'entrepreneurial_mindset': np.random.uniform(20, 100, n_samples),
            'innovation_index': np.random.uniform(20, 100, n_samples),
            
            # Additional Factors
            'family_background_educational': np.random.uniform(0, 1, n_samples),  # 0=first generation, 1=highly educated
            'socioeconomic_status': np.random.choice(['Low', 'Middle', 'High'], n_samples),
            'career_clarity': np.random.uniform(0, 10, n_samples),  # How clear is career goal
            'risk_appetite': np.random.uniform(0, 10, n_samples),  # Risk taking ability
            'adaptability': np.random.uniform(20, 100, n_samples),
            'learning_ability': np.random.uniform(20, 100, n_samples),
        }
        
        df = pd.DataFrame(data)
        
        # Generate target variable based on features
        df['career_domain'] = self._assign_careers(df)
        
        # Add student ID
        df.insert(0, 'student_id', range(1, n_samples + 1))
        
        return df
    
    def _assign_careers(self, df):
        """Intelligently assign careers based on features"""
        careers = []
        
        for idx, row in df.iterrows():
            score = 0
            
            # Technology careers
            if row['programming_skill'] > 70 or row['grade_12_subject3'] > 75:
                if row['interest_technology'] > 7:
                    if row['problem_solving'] > 70:
                        careers.append(np.random.choice(['Software Development', 'Data Science', 'AI/Machine Learning']))
                    else:
                        careers.append(np.random.choice(['Web Development', 'Mobile Development']))
                else:
                    careers.append(np.random.choice(['Cloud Computing', 'DevOps']))
            
            # Engineering careers
            elif row['grade_12_subject2'] > 75 or row['analytical_ability'] > 80:
                if row['interest_engineering'] > 7:
                    careers.append(np.random.choice(['Mechanical Engineering', 'Civil Engineering', 'Electrical Engineering']))
                else:
                    careers.append('Chemical Engineering')
            
            # Medical careers
            elif row['stream'] == 'Science (PCB)' and row['grade_12_subject2'] > 70:
                if row['interest_medical'] > 7:
                    careers.append(np.random.choice(['Medicine', 'Nursing', 'Pharmacy']))
                else:
                    careers.append(np.random.choice(['Physiotherapy', 'Dentistry']))
            
            # Business/Finance careers
            elif row['stream'] == 'Commerce' or row['interest_business'] > 7:
                if row['quantitative_ability'] > 70:
                    careers.append(np.random.choice(['Finance', 'Accounts']))
                else:
                    careers.append(np.random.choice(['Business Management', 'Marketing', 'Digital Marketing']))
            
            # Creative careers
            elif row['creativity'] > 75 or row['interest_creative'] > 8:
                careers.append(np.random.choice(['Graphic Design', 'UX/UI Design', 'Animation']))
            
            # Social/Legal/Governance
            elif row['communication_skill'] > 75 and row['extraversion'] > 70:
                if row['interest_law'] > 7:
                    careers.append(np.random.choice(['Law', 'Government Services']))
                else:
                    careers.append(np.random.choice(['Human Resources', 'Social Work']))
            
            # Academic/Research
            elif row['learning_ability'] > 80 and row['openness'] > 75:
                careers.append(np.random.choice(['Academics', 'Research', 'PhD Programs']))
            
            # Default
            else:
                careers.append(np.random.choice(self.careers))
        
        return careers
    
    def save_dataset(self, df, filename='student_data_enhanced.csv'):
        """Save dataset to CSV"""
        df.to_csv(filename, index=False)
        print(f"✅ Enhanced dataset saved: {filename}")
        print(f"   Samples: {len(df)}")
        print(f"   Features: {len(df.columns)}")
        print(f"   Careers: {df['career_domain'].nunique()}")
        return df

if __name__ == '__main__':
    print("🚀 Generating Enhanced Dataset...")
    generator = EnhancedDatasetGenerator()
    df = generator.generate_dataset(n_samples=15000)
    generator.save_dataset(df)
    
    print("\n📊 Dataset Preview:")
    print(df.head())
    print("\n📈 Career Distribution:")
    print(df['career_domain'].value_counts())
