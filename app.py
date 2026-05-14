from flask import Flask, render_template, request
import joblib
import pandas as pd
import os

app = Flask(__name__)

MODEL_PATH = 'model_hybrid.pkl'

def rule_engine(amount, time, trans_type, location):
    """
    Evaluates hard-coded business rules before passing to ML.
    Returns: (is_fraud_detected, rule_explanation)
    """
    # Rule 1: Absolute Amount Limit
    if amount >= 1000000:
        return True, "Rule Triggered: Transaction heavily exceeds standard ₹10,00,000 limit."
        
    # Rule 2: High International Transfer
    if location == 1 and amount >= 300000:
        return True, "Rule Triggered: High transfer amount to an International location."
        
    # Rule 3: Late Night High Amount
    if (time >= 1 and time <= 5) and amount >= 150000:
        return True, "Rule Triggered: Abnormally large transaction during late-night hours."
        
    return False, "Passed all business rules."

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/predict', methods=['POST'])
def predict():
    if not os.path.exists(MODEL_PATH):
        return render_template('result.html', error="Model not loaded. Please run train_model.py first.")
        
    try:
        model = joblib.load(MODEL_PATH)
        
        amount = float(request.form['amount'])
        time = int(request.form['time'])
        trans_type = int(request.form['transaction_type'])
        location = int(request.form['location'])
        
        # 1. RUN RULE ENGINE (Hybrid System Layer 1)
        rule_flag, rule_reason = rule_engine(amount, time, trans_type, location)
        
        if rule_flag:
            result = "Fraudulent"
            probability = 100.0  # Rules are absolute
            detected_by = "Rule-Based Engine"
            explanation = rule_reason
        else:
            # 2. RUN ML PREDICTION (Hybrid System Layer 2)
            input_data = pd.DataFrame([[amount, time, trans_type, location]], 
                                      columns=['Amount', 'Time', 'TransactionType', 'Location'])
            
            prediction_prob = model.predict_proba(input_data)[0][1]
            prediction = 1 if prediction_prob > 0.5 else 0
            
            probability = round(prediction_prob * 100, 2)
            detected_by = "Machine Learning (Logistic Regression)"
            
            if prediction == 1:
                result = "Fraudulent"
                explanation = "The ML algorithm detected suspicious patterns combining the amount, time, and location typical of fraud."
            else:
                result = "Legitimate"
                explanation = "Both the business rules and the ML algorithm cleared this transaction."

        # Format display variables
        trans_type_str = "Digital (Online)" if trans_type == 1 else "Physical (In-Store)"
        location_str = "International" if location == 1 else "Domestic"
        time_str = f"{time}:00"
        
        return render_template('result.html', 
                               result=result, 
                               probability=probability,
                               detected_by=detected_by,
                               explanation=explanation,
                               amount=amount,
                               time=time_str,
                               trans_type=trans_type_str,
                               location=location_str)
                               
    except Exception as e:
        return render_template('result.html', error=str(e))

if __name__ == '__main__':
    app.run(debug=True, port=5000)
