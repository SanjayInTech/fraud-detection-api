from pydantic import BaseModel, Field, EmailStr, field_validator
from typing import Optional, List
from datetime import datetime
from enum import Enum


class TransactionTypeEnum(str, Enum):
    PHYSICAL = "physical"
    DIGITAL = "digital"


class LocationEnum(str, Enum):
    DOMESTIC = "domestic"
    INTERNATIONAL = "international"


class TransactionCreate(BaseModel):
    amount: float = Field(..., gt=0, le=10000000, description="Transaction amount (0 to 10,000,000)")
    time_hour: int = Field(..., ge=0, le=23, description="Hour of transaction (0-23)")
    transaction_type: TransactionTypeEnum
    location: LocationEnum
    
    @field_validator('amount')
    @classmethod
    def validate_amount(cls, v):
        if v <= 0:
            raise ValueError('Amount must be positive')
        return v


class TransactionResponse(BaseModel):
    id: int
    amount: float
    time_hour: int
    transaction_type: str
    location: str
    is_fraud: bool
    fraud_probability: float
    detection_method: str
    rule_triggered: Optional[str] = None
    explanation: Optional[str] = None
    created_at: datetime
    
    class Config:
        from_attributes = True


class TransactionListResponse(BaseModel):
    total: int
    transactions: List[TransactionResponse]


class FraudDetectionResult(BaseModel):
    transaction_id: Optional[int] = None
    is_fraud: bool
    fraud_probability: float
    detection_method: str
    rule_triggered: Optional[str] = None
    explanation: str
    model_version: str


class UserCreate(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=100)


class UserLogin(BaseModel):
    username: str
    password: str


class UserResponse(BaseModel):
    id: int
    username: str
    email: str
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    user_id: Optional[int] = None
    username: Optional[str] = None
    role: Optional[str] = None
