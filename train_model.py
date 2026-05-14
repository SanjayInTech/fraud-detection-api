import pandas as pd
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
import joblib

def create_hybrid_data(n_samples=1500):
    np.random.seed(42)
    
    amount = np.random.exponential(15000, n_samples)
    time_hour = np.random.randint(0, 24, n_samples)
    trans_type = np.random.randint(0, 2, n_samples) # 0: Physical, 1: Online
    location = np.random.randint(0, 2, n_samples)   # 0: Domestic, 1: International
    
    # ML will learn patterns that the Rules Engine might miss
    # For instance, a medium amount (₹50000) online internationally at 3 AM
    late_night = np.where((time_hour >= 1) & (time_hour <= 4), 2.0, 0)
    
    score = (amount * 0.00005) + (trans_type * 1.2) + (location * 1.5) + late_night
    
    # Sigmoid function for probability
    prob = 1 / (1 + np.exp(-score + 4.5))
    y = np.random.binomial(1, prob)
    
    y[np.random.rand(n_samples) > 0.15] = 0
    
    X = pd.DataFrame({
        'Amount': amount, 
        'Time': time_hour, 
        'TransactionType': trans_type,
        'Location': location
    })
    
    return X, y

def main():
    print("Generating training dataset for Hybrid ML Model...")
    X, y = create_hybrid_data()
    
    print("Training Logistic Regression model...")
    model_pipeline = Pipeline([
        ('scaler', StandardScaler()),
        ('classifier', LogisticRegression(class_weight='balanced'))
    ])
    
    model_pipeline.fit(X, y)
    
    joblib.dump(model_pipeline, 'model_hybrid.pkl')
    print("Hybrid ML model successfully trained and saved as model_hybrid.pkl!")

if __name__ == '__main__':
    main()
