import os
import json
import joblib
import numpy as np
import pandas as pd
from datetime import datetime
from pathlib import Path
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import (
    classification_report, confusion_matrix, 
    roc_auc_score, precision_recall_curve, f1_score
)
from typing import Dict, Any, Tuple

MODEL_DIR = Path("ml_pipeline/models")
MODEL_DIR.mkdir(parents=True, exist_ok=True)


def create_synthetic_data(n_samples: int = 5000, fraud_ratio: float = 0.15) -> Tuple[pd.DataFrame, pd.Series]:
    np.random.seed(42)
    
    amount = np.random.exponential(25000, n_samples)
    amount = np.clip(amount, 100, 500000)
    
    time_hour = np.random.randint(0, 24, n_samples)
    trans_type = np.random.randint(0, 2, n_samples)
    location = np.random.randint(0, 2, n_samples)
    
    late_night = np.where((time_hour >= 1) & (time_hour <= 4), 2.0, 0)
    
    score = (
        (amount * 0.00003) +
        (trans_type * 1.5) +
        (location * 1.8) +
        late_night +
        np.random.normal(0, 0.5, n_samples)
    )
    
    prob = 1 / (1 + np.exp(-(score - 5)))
    
    y = np.random.binomial(1, prob)
    
    y[np.random.rand(n_samples) > fraud_ratio] = 0
    
    X = pd.DataFrame({
        'Amount': amount,
        'Time': time_hour,
        'TransactionType': trans_type,
        'Location': location
    })
    
    return X, pd.Series(y, name='is_fraud')


def train_model(X_train: pd.DataFrame, y_train: pd.Series) -> Pipeline:
    model = Pipeline([
        ('scaler', StandardScaler()),
        ('classifier', LogisticRegression(
            class_weight='balanced',
            max_iter=1000,
            random_state=42
        ))
    ])
    
    model.fit(X_train, y_train)
    return model


def evaluate_model(model: Pipeline, X_test: pd.DataFrame, y_test: pd.Series) -> Dict[str, Any]:
    y_pred = model.predict(X_test)
    y_proba = model.predict_proba(X_test)[:, 1]
    
    cv_scores = cross_val_score(model, X_test, y_test, cv=5, scoring='roc_auc')
    
    metrics = {
        "accuracy": float((y_pred == y_test).mean()),
        "roc_auc": float(roc_auc_score(y_test, y_proba)),
        "cross_val_auc_mean": float(cv_scores.mean()),
        "cross_val_auc_std": float(cv_scores.std()),
        "f1_score": float(f1_score(y_test, y_pred)),
        "confusion_matrix": confusion_matrix(y_test, y_pred).tolist(),
        "classification_report": classification_report(y_test, y_pred, output_dict=True)
    }
    
    return metrics


def save_model(
    model: Pipeline,
    metrics: Dict[str, Any],
    version: str,
    X: pd.DataFrame
) -> str:
    model_path = MODEL_DIR / f"model_v{version}.pkl"
    
    model_package = {
        "model": model,
        "version": version,
        "trained_at": datetime.utcnow().isoformat(),
        "feature_names": list(X.columns),
        "metrics": metrics
    }
    
    joblib.dump(model_package, model_path)
    
    current_link = MODEL_DIR / "model_hybrid.pkl"
    if current_link.exists():
        current_link.unlink()
    joblib.dump(model_package, current_link)
    
    return str(model_path)


def main():
    print("=" * 60)
    print("Fraud Detection ML Pipeline")
    print("=" * 60)
    
    version = datetime.utcnow().strftime("%Y%m%d.%H%M%S")
    
    print("\n[1/5] Generating synthetic training data...")
    X, y = create_synthetic_data(n_samples=5000)
    print(f"    Generated {len(X)} samples with {y.sum()} fraud cases ({y.mean()*100:.1f}%)")
    
    print("\n[2/5] Splitting data...")
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    print(f"    Training: {len(X_train)}, Testing: {len(X_test)}")
    
    print("\n[3/5] Training model...")
    model = train_model(X_train, y_train)
    print("    Model trained successfully")
    
    print("\n[4/5] Evaluating model...")
    metrics = evaluate_model(model, X_test, y_test)
    print(f"    ROC-AUC: {metrics['roc_auc']:.4f}")
    print(f"    F1-Score: {metrics['f1_score']:.4f}")
    print(f"    Accuracy: {metrics['accuracy']:.4f}")
    print(f"    Cross-Val AUC: {metrics['cross_val_auc_mean']:.4f} ± {metrics['cross_val_auc_std']:.4f}")
    
    print("\n[5/5] Saving model...")
    model_path = save_model(model, metrics, version, X)
    print(f"    Saved to: {model_path}")
    
    print("\n" + "=" * 60)
    print("Training complete!")
    print("=" * 60)


if __name__ == "__main__":
    main()
