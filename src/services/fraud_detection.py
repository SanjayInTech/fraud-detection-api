from typing import Dict, Any, Optional
from dataclasses import dataclass
from src.services.rule_engine import rule_engine, RuleResult
from src.services.ml_model import model_manager
from src.db.models import DetectionMethod
from src.core.logging import logger


@dataclass
class FraudDetectionResult:
    is_fraud: bool
    fraud_probability: float
    detection_method: str
    rule_triggered: Optional[str]
    explanation: str
    model_version: str


class FraudDetectionService:
    """
    Hybrid fraud detection combining rule-based engine + ML model.
    Layer 1: Rule Engine (absolute thresholds)
    Layer 2: ML Model (pattern recognition)
    """
    
    def __init__(self):
        self.ml_threshold = 0.5
    
    def detect(
        self,
        amount: float,
        time_hour: int,
        transaction_type: str,
        location: str
    ) -> FraudDetectionResult:
        logger.info(
            f"Processing fraud detection: amount={amount}, time={time_hour}, "
            f"type={transaction_type}, location={location}"
        )
        
        rule_result: RuleResult = rule_engine.evaluate(
            amount, time_hour, transaction_type, location
        )
        
        if rule_result.triggered:
            logger.info(f"Rule triggered: {rule_result.rule_name}")
            return FraudDetectionResult(
                is_fraud=True,
                fraud_probability=100.0,
                detection_method=DetectionMethod.RULE_ENGINE.value,
                rule_triggered=rule_result.rule_name,
                explanation=rule_result.explanation,
                model_version=model_manager.model_version or "N/A"
            )
        
        try:
            ml_result = model_manager.predict(
                amount=amount,
                time_hour=time_hour,
                transaction_type=self._encode_transaction_type(transaction_type),
                location=self._encode_location(location)
            )
            
            is_fraud = ml_result["prediction"] == 1
            probability = ml_result["probability"] * 100
            
            if is_fraud:
                explanation = (
                    "The ML algorithm detected suspicious patterns combining "
                    "amount, time, transaction type, and location typical of fraud."
                )
            else:
                explanation = (
                    "Both the business rules and the ML algorithm cleared this transaction."
                )
            
            logger.info(
                f"ML prediction: fraud={is_fraud}, probability={probability:.2f}%"
            )
            
            return FraudDetectionResult(
                is_fraud=is_fraud,
                fraud_probability=round(probability, 2),
                detection_method=DetectionMethod.MACHINE_LEARNING.value,
                rule_triggered=None,
                explanation=explanation,
                model_version=ml_result["model_version"]
            )
            
        except RuntimeError as e:
            logger.error(f"ML model unavailable: {e}")
            return FraudDetectionResult(
                is_fraud=False,
                fraud_probability=0.0,
                detection_method=DetectionMethod.RULE_ENGINE.value,
                rule_triggered=None,
                explanation="ML model unavailable. Transaction cleared by rules only.",
                model_version="unavailable"
            )
    
    def _encode_transaction_type(self, trans_type: str) -> int:
        trans_type_lower = str(trans_type).lower()
        if trans_type_lower in ["digital", "online", "1", "2"]:
            return 1
        return 0
    
    def _encode_location(self, location: str) -> int:
        location_lower = str(location).lower()
        if location_lower in ["international", "1", "2"]:
            return 1
        return 0


fraud_detection_service = FraudDetectionService()
