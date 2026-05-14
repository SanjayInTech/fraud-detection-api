import pytest
from pydantic import ValidationError
from src.schemas import TransactionCreate, UserCreate, FraudDetectionResult


class TestTransactionSchema:
    
    def test_valid_transaction(self):
        transaction = TransactionCreate(
            amount=50000,
            time_hour=14,
            transaction_type="digital",
            location="domestic"
        )
        
        assert transaction.amount == 50000
        assert transaction.time_hour == 14
        assert transaction.transaction_type.value == "digital"
        assert transaction.location.value == "domestic"
    
    def test_invalid_negative_amount(self):
        with pytest.raises(ValidationError):
            TransactionCreate(
                amount=-100,
                time_hour=14,
                transaction_type="physical",
                location="domestic"
            )
    
    def test_invalid_zero_amount(self):
        with pytest.raises(ValidationError):
            TransactionCreate(
                amount=0,
                time_hour=14,
                transaction_type="physical",
                location="domestic"
            )
    
    def test_invalid_time_hour(self):
        with pytest.raises(ValidationError):
            TransactionCreate(
                amount=50000,
                time_hour=25,
                transaction_type="physical",
                location="domestic"
            )
    
    def test_amount_exceeds_maximum(self):
        with pytest.raises(ValidationError):
            TransactionCreate(
                amount=20000000,
                time_hour=14,
                transaction_type="physical",
                location="domestic"
            )


class TestUserSchema:
    
    def test_valid_user(self):
        user = UserCreate(
            username="testuser",
            email="test@example.com",
            password="securepassword123"
        )
        
        assert user.username == "testuser"
        assert user.email == "test@example.com"
    
    def test_invalid_email(self):
        with pytest.raises(ValidationError):
            UserCreate(
                username="testuser",
                email="invalid-email",
                password="securepassword123"
            )
    
    def test_short_username(self):
        with pytest.raises(ValidationError):
            UserCreate(
                username="ab",
                email="test@example.com",
                password="securepassword123"
            )
    
    def test_short_password(self):
        with pytest.raises(ValidationError):
            UserCreate(
                username="testuser",
                email="test@example.com",
                password="short"
            )


class TestFraudDetectionResult:
    
    def test_fraud_result(self):
        result = FraudDetectionResult(
            is_fraud=True,
            fraud_probability=85.5,
            detection_method="machine_learning",
            rule_triggered=None,
            explanation="Suspicious pattern detected",
            model_version="1.0.0"
        )
        
        assert result.is_fraud is True
        assert result.fraud_probability == 85.5
        assert result.detection_method == "machine_learning"
    
    def test_legitimate_result(self):
        result = FraudDetectionResult(
            is_fraud=False,
            fraud_probability=15.0,
            detection_method="rule_engine",
            rule_triggered=None,
            explanation="Passed all checks",
            model_version="1.0.0"
        )
        
        assert result.is_fraud is False
        assert result.fraud_probability == 15.0
