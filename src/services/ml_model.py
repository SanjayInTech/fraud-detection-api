import os
import joblib
import numpy as np
import pandas as pd
from typing import Optional, Dict, Any
from pathlib import Path
from src.core.config import get_settings
from src.core.logging import logger

settings = get_settings()


class ModelManager:
    """
    Manages ML model loading, versioning, and inference.
    Supports model hot-swapping without application restart.
    """
    
    def __init__(self):
        self.model: Optional[Any] = None
        self.model_version: Optional[str] = None
        self.feature_names: list = ["Amount", "Time", "TransactionType", "Location"]
        self._load_model()
    
    def _load_model(self) -> None:
        model_path = Path(settings.model_path)
        
        if not model_path.exists():
            logger.warning(f"Model not found at {model_path}. Run train_model.py first.")
            return
        
        try:
            self.model = joblib.load(model_path)
            self.model_version = settings.model_version
            logger.info(f"Model loaded successfully: version {self.model_version}")
        except Exception as e:
            logger.error(f"Failed to load model: {e}")
            raise
    
    def reload_model(self, model_path: Optional[str] = None) -> bool:
        if model_path:
            settings.model_path = model_path
        
        try:
            self._load_model()
            return True
        except Exception as e:
            logger.error(f"Failed to reload model: {e}")
            return False
    
    def predict(self, amount: float, time_hour: int, 
                transaction_type: int, location: int) -> Dict[str, Any]:
        if self.model is None:
            raise RuntimeError("Model not loaded")
        
        input_data = pd.DataFrame(
            [[amount, time_hour, transaction_type, location]],
            columns=self.feature_names
        )
        
        probability = self.model.predict_proba(input_data)[0][1]
        prediction = 1 if probability > 0.5 else 0
        
        return {
            "prediction": int(prediction),
            "probability": float(probability),
            "model_version": self.model_version
        }
    
    def get_model_info(self) -> Dict[str, Any]:
        return {
            "loaded": self.model is not None,
            "version": self.model_version,
            "path": str(settings.model_path),
            "features": self.feature_names
        }


model_manager = ModelManager()
