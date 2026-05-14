import pytest
from src.services.rule_engine import RuleEngine, rule_engine


class TestRuleEngine:
    
    def setup_method(self):
        self.engine = RuleEngine()
    
    def test_absolute_amount_limit_triggered(self):
        result = self.engine.evaluate(
            amount=1500000,
            time_hour=10,
            transaction_type="physical",
            location="domestic"
        )
        
        assert result.triggered is True
        assert result.rule_name == "ABSOLUTE_AMOUNT_LIMIT"
        assert "exceeds absolute limit" in result.explanation
    
    def test_high_international_transfer_triggered(self):
        result = self.engine.evaluate(
            amount=400000,
            time_hour=10,
            transaction_type="physical",
            location="international"
        )
        
        assert result.triggered is True
        assert result.rule_name == "HIGH_INTERNATIONAL_TRANSFER"
    
    def test_late_night_high_amount_triggered(self):
        result = self.engine.evaluate(
            amount=200000,
            time_hour=3,
            transaction_type="physical",
            location="domestic"
        )
        
        assert result.triggered is True
        assert result.rule_name == "LATE_NIGHT_HIGH_AMOUNT"
    
    def test_suspicious_combination_triggered(self):
        result = self.engine.evaluate(
            amount=600000,
            time_hour=3,
            transaction_type="digital",
            location="international"
        )
        
        assert result.triggered is True
        assert result.rule_name in ["SUSPICIOUS_COMBINATION", "HIGH_INTERNATIONAL_TRANSFER"]
    
    def test_normal_transaction_passes(self):
        result = self.engine.evaluate(
            amount=5000,
            time_hour=14,
            transaction_type="physical",
            location="domestic"
        )
        
        assert result.triggered is False
        assert result.rule_name is None
        assert "passed all business rules" in result.explanation
    
    def test_encoding_transaction_types(self):
        result_digital = self.engine.evaluate(5000, 14, "digital", "domestic")
        result_online = self.engine.evaluate(5000, 14, "online", "domestic")
        result_1 = self.engine.evaluate(5000, 14, "1", "domestic")
        
        assert result_digital.triggered == result_online.triggered == result_1.triggered
    
    def test_encoding_locations(self):
        result_international = self.engine.evaluate(5000, 14, "physical", "international")
        result_1 = self.engine.evaluate(5000, 14, "physical", "1")
        
        assert result_international.triggered == result_1.triggered


class TestRuleEngineSingleton:
    
    def test_singleton_instance(self):
        assert rule_engine is not None
        assert isinstance(rule_engine, RuleEngine)
