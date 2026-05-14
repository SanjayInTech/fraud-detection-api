from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey, Text, Enum
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from src.db.database import Base


class TransactionType(str, enum.Enum):
    PHYSICAL = "physical"
    DIGITAL = "digital"


class TransactionLocation(str, enum.Enum):
    DOMESTIC = "domestic"
    INTERNATIONAL = "international"


class DetectionMethod(str, enum.Enum):
    RULE_ENGINE = "rule_engine"
    MACHINE_LEARNING = "machine_learning"
    HYBRID = "hybrid"


class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    email = Column(String(100), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True)
    is_admin = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    transactions = relationship("Transaction", back_populates="user")


class Transaction(Base):
    __tablename__ = "transactions"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    amount = Column(Float, nullable=False, index=True)
    time_hour = Column(Integer, nullable=False)
    transaction_type = Column(Enum(TransactionType), nullable=False)
    location = Column(Enum(TransactionLocation), nullable=False)
    
    is_fraud = Column(Boolean, nullable=False, index=True)
    fraud_probability = Column(Float, nullable=False)
    detection_method = Column(Enum(DetectionMethod), nullable=False)
    rule_triggered = Column(String(100), nullable=True)
    
    explanation = Column(Text, nullable=True)
    ip_address = Column(String(45), nullable=True)
    user_agent = Column(String(255), nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    
    user = relationship("User", back_populates="transactions")


class ModelVersion(Base):
    __tablename__ = "model_versions"
    
    id = Column(Integer, primary_key=True, index=True)
    version = Column(String(20), unique=True, nullable=False, index=True)
    model_path = Column(String(255), nullable=False)
    metrics = Column(Text, nullable=True)
    feature_names = Column(Text, nullable=True)
    is_active = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    trained_at = Column(DateTime, nullable=True)
