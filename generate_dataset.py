import pandas as pd
import numpy as np
import random
from datetime import datetime

def generate_student_dataset(num_samples=1500):
    """Generate synthetic student dataset for career prediction"""
    
    np.random.seed(42)
    random.seed(42)
    
    # Career domains
    career_domains = ['IT', 'Engineering', 'Management', 'Finance', 
                     'Creative Arts', 'Healthcare', 'Government Services', 'Research']
    
    # Academic streams
    streams = ['Science', 'Commerce', 'Arts', 'Vocational']
    
    # Personality types
    personalities = ['Analytical', 'Creative', 'Social', 'Enterprising', 
                    'Conventional', 'Realistic']
    
    data = []
    
    for i in range(num_samples):
        student_id = f'STU{10000 + i}'
        
        # Academic Performance (0-100 scale)
        math_score = np.random.normal(75, 15)
        science_score = np.random.normal(78, 14)
        english_score = np.random.normal(80, 12)
        computer_score = np.random.normal(82, 13)
        social_score = np.random.normal(76, 14)
        
        # Ensure scores are within 0-100 range
        math_score = min(max(math_score, 0), 100)
        science_score = min(max(science_score, 0), 100)
        english_score = min(max(english_score, 0), 100)
        computer_score = min(max(computer_score, 0), 100)
        social_score = min(max(social_score, 0), 100)
        
        # Calculate GPA (0-10 scale)
        gpa = (math_score + science_score + english_score + computer_score + social_score) / 50
        
        # Aptitude Scores
        logical_reasoning = np.random.normal(75, 12)
        logical_reasoning = min(max(logical_reasoning, 0), 100)
        
        verbal_ability = np.random.normal(78, 11)
        verbal_ability = min(max(verbal_ability, 0), 100)
        
        quantitative_aptitude = np.random.normal(72, 14)
        quantitative_aptitude = min(max(quantitative_aptitude, 0), 100)
        
        # Personality traits (Big Five: 0-100)
        openness = np.random.normal(70, 15)
        openness = min(max(openness, 0), 100)
        
        conscientiousness = np.random.normal(75, 12)
        conscientiousness = min(max(conscientiousness, 0), 100)
        
        extraversion = np.random.normal(65, 18)
        extraversion = min(max(extraversion, 0), 100)
        
        agreeableness = np.random.normal(72, 14)
        agreeableness = min(max(agreeableness, 0), 100)
        
        neuroticism = np.random.normal(40, 10)
        neuroticism = min(max(neuroticism, 0), 100)
        
        # Interest scores (0-100)
        interest_tech = np.random.normal(80, 15) if random.random() > 0.3 else np.random.normal(40, 15)
        interest_tech = min(max(interest_tech, 0), 100)
        
        interest_business = np.random.normal(75, 16)
        interest_business = min(max(interest_business, 0), 100)
        
        interest_creative = np.random.normal(65, 18)
        interest_creative = min(max(interest_creative, 0), 100)
        
        interest_science = np.random.normal(70, 17)
        interest_science = min(max(interest_science, 0), 100)
        
        # Skill levels (0-100)
        programming_skill = np.random.normal(interest_tech * 0.8, 10)
        programming_skill = min(max(programming_skill, 0), 100)
        
        communication_skill = np.random.normal(verbal_ability * 0.9, 8)
        communication_skill = min(max(communication_skill, 0), 100)
        
        analytical_skill = np.random.normal(logical_reasoning * 0.85, 9)
        analytical_skill = min(max(analytical_skill, 0), 100)
        
        leadership_skill = np.random.normal(extraversion * 0.7, 12)
        leadership_skill = min(max(leadership_skill, 0), 100)
        
        # Calculate scores for each career to determine the best match
        it_score = (programming_skill * 0.3 + computer_score * 0.3 + 
                   logical_reasoning * 0.2 + interest_tech * 0.2)
        
        engineering_score = (math_score * 0.3 + science_score * 0.3 + 
                            analytical_skill * 0.2 + interest_science * 0.2)
        
        management_score = (leadership_skill * 0.3 + communication_skill * 0.3 + 
                           extraversion * 0.2 + interest_business * 0.2)
        
        finance_score = (math_score * 0.3 + quantitative_aptitude * 0.3 + 
                        conscientiousness * 0.2 + interest_business * 0.2)
        
        creative_arts_score = (openness * 0.4 + interest_creative * 0.4 + 
                              extraversion * 0.2)
        
        healthcare_score = (science_score * 0.4 + agreeableness * 0.3 + 
                           interest_science * 0.3)
        
        government_score = (social_score * 0.3 + verbal_ability * 0.3 + 
                           extraversion * 0.2 + agreeableness * 0.2)
        
        research_score = (analytical_skill * 0.3 + openness * 0.3 + 
                         interest_science * 0.2 + science_score * 0.2)
        
        # Add some random noise
        scores = {
            'IT': it_score + np.random.normal(0, 5),
            'Engineering': engineering_score + np.random.normal(0, 5),
            'Management': management_score + np.random.normal(0, 5),
            'Finance': finance_score + np.random.normal(0, 5),
            'Creative Arts': creative_arts_score + np.random.normal(0, 5),
            'Healthcare': healthcare_score + np.random.normal(0, 5),
            'Government Services': government_sco  re + np.random.normal(0, 5),
            'Research': research_score + np.random.normal(0, 5)
        }
        
        # Select career with highest score
        career = max(scores, key=scores.get)
        
        # Extra features
        stream = random.choice(streams)
        personality = random.choice(personalities)
        extracurricular_hours = np.random.normal(10, 4)
        extracurricular_hours = min(max(extracurricular_hours, 0), 40)
        internship_experience = 1 if random.random() > 0.6 else 0
        
        student_data = {
            'student_id': student_id,
            'gpa': round(gpa, 2),
            'math_score': round(math_score),
            'science_score': round(science_score),
            'english_score': round(english_score),
            'computer_score': round(computer_score),
            'social_score': round(social_score),
            'logical_reasoning': round(logical_reasoning),
            'verbal_ability': round(verbal_ability),
            'quantitative_aptitude': round(quantitative_aptitude),
            'openness': round(openness),
            'conscientiousness': round(conscientiousness),
            'extraversion': round(extraversion),
            'agreeableness': round(agreeableness),
            'neuroticism': round(neuroticism),
            'interest_tech': round(interest_tech),
            'interest_business': round(interest_business),
            'interest_creative': round(interest_creative),
            'interest_science': round(interest_science),
            'programming_skill': round(programming_skill),
            'communication_skill': round(communication_skill),
            'analytical_skill': round(analytical_skill),
            'leadership_skill': round(leadership_skill),
            'stream': stream,
            'personality_type': personality,
            'extracurricular_hours': round(extracurricular_hours, 1),
            'internship_experience': internship_experience,
            'career_domain': career
        }
        
        data.append(student_data)
    
    df = pd.DataFrame(data)
    return df

# Generate and save dataset
if __name__ == "__main__":
    df = generate_student_dataset(1500)
    df.to_csv('student_data.csv', index=False)
    print("=" * 60)
    print("DATASET GENERATION COMPLETE")
    print("=" * 60)
    print(f"Total samples generated: {len(df)}")
    print(f"Total features: {len(df.columns) - 2}")  # Excluding student_id and career_domain
    print("\nCareer Distribution:")
    print(df['career_domain'].value_counts())
    print("\nSample of first 5 records:")
    print(df.head())
    print("\n✅ Dataset saved as 'student_data.csv'")