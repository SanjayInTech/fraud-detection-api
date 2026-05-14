from dataclasses import dataclass
from typing import Tuple, Optional
from src.core.logging import logger


@dataclass
class RuleResult:
    triggered: bool
    rule_name: Optional[str]
    explanation: str


class RuleEngine:
    """
    Hard-coded business rules for fraud detection.
    These rules are evaluated BEFORE ML model predictions.
    """
    
    RULES = {
        "ABSOLUTE_AMOUNT_LIMIT": {
            "threshold": 1000000,
            "message": "Transaction exceeds absolute limit of ₹10,00,000"
        },
        "HIGH_INTERNATIONAL_TRANSFER": {
            "threshold": 300000,
            "message": "High transfer amount to international location"
        },
        "LATE_NIGHT_HIGH_AMOUNT": {
            "time_range": (1, 5),
            "threshold": 150000,
            "message": "Abnormally large transaction during late-night hours"
        },
        "SUSPICIOUS_COMBINATION": {
            "threshold": 500000,
            "message": "Suspicious combination: online + international + late night"
        }
    }
    
    def evaluate(
        self,
        amount: float,
        time_hour: int,
        transaction_type: str,
        location: str
    ) -> RuleResult:
        amount = float(amount)
        time_hour = int(time_hour)
        transaction_type = str(transaction_type).lower()
        location = str(location).lower()
        
        is_international = location in ["international", "1", "2"]
        is_digital = transaction_type in ["digital", "online", "1", "2"]
        is_late_night = 1 <= time_hour <= 5
        
        logger.debug(
            f"Evaluating rules: amount={amount}, time={time_hour}, "
            f"type={transaction_type}, location={location}"
        )
        
        if amount >= self.RULES["ABSOLUTE_AMOUNT_LIMIT"]["threshold"]:
            return RuleResult(
                triggered=True,
                rule_name="ABSOLUTE_AMOUNT_LIMIT",
                explanation=self.RULES["ABSOLUTE_AMOUNT_LIMIT"]["message"]
            )
        
        if is_international and amount >= self.RULES["HIGH_INTERNATIONAL_TRANSFER"]["threshold"]:
            return RuleResult(
                triggered=True,
                rule_name="HIGH_INTERNATIONAL_TRANSFER",
                explanation=self.RULES["HIGH_INTERNATIONAL_TRANSFER"]["message"]
            )
        
        if is_late_night and amount >= self.RULES["LATE_NIGHT_HIGH_AMOUNT"]["threshold"]:
            return RuleResult(
                triggered=True,
                rule_name="LATE_NIGHT_HIGH_AMOUNT",
                explanation=self.RULES["LATE_NIGHT_HIGH_AMOUNT"]["message"]
            )
        
        if (is_digital and is_international and is_late_night and 
            amount >= self.RULES["SUSPICIOUS_COMBINATION"]["threshold"]):
            return RuleResult(
                triggered=True,
                rule_name="SUSPICIOUS_COMBINATION",
                explanation=self.RULES["SUSPICIOUS_COMBINATION"]["message"]
            )
        
        return RuleResult(
            triggered=False,
            rule_name=None,
            explanation="Transaction passed all business rules"
        )


rule_engine = RuleEngine()
