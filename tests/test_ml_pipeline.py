import pytest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from ml_pipeline.train import create_synthetic_data, train_model, evaluate_model
import pandas as pd


class TestMLPipeline:
    
    def test_create_synthetic_data(self):
        X, y = create_synthetic_data(n_samples=1000)
        
        assert isinstance(X, pd.DataFrame)
        assert isinstance(y, pd.Series)
        assert len(X) == len(y) == 1000
        
        assert 'Amount' in X.columns
        assert 'Time' in X.columns
        assert 'TransactionType' in X.columns
        assert 'Location' in X.columns
    
    def test_data_ranges(self):
        X, y = create_synthetic_data(n_samples=500)
        
        assert X['Amount'].min() >= 0
        assert X['Time'].min() >= 0
        assert X['Time'].max() <= 23
        assert X['TransactionType'].isin([0, 1]).all()
        assert X['Location'].isin([0, 1]).all()
    
    def test_train_model(self):
        X, y = create_synthetic_data(n_samples=500)
        
        model = train_model(X, y)
        
        assert model is not None
        assert hasattr(model, 'predict')
        assert hasattr(model, 'predict_proba')
    
    def test_model_predictions(self):
        X, y = create_synthetic_data(n_samples=200)
        model = train_model(X[:150], y[:150])
        
        X_test = X[150:]
        predictions = model.predict(X_test)
        probabilities = model.predict_proba(X_test)
        
        assert len(predictions) == len(X_test)
        assert probabilities.shape[1] == 2
    
    def test_evaluate_model(self):
        X, y = create_synthetic_data(n_samples=500)
        model = train_model(X[:400], y[:400])
        
        metrics = evaluate_model(model, X[400:], y[400:])
        
        assert 'accuracy' in metrics
        assert 'roc_auc' in metrics
        assert 'f1_score' in metrics
        assert 'confusion_matrix' in metrics
        
        assert 0 <= metrics['accuracy'] <= 1
        assert 0 <= metrics['roc_auc'] <= 1
