from datetime import timedelta
from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException, status, Query, Request
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from sqlalchemy import desc
from src.db.database import get_db
from src.db.models import User, Transaction, TransactionType, TransactionLocation, DetectionMethod
from src.schemas import (
    TransactionCreate, TransactionResponse, TransactionListResponse,
    FraudDetectionResult, UserCreate, UserResponse, Token
)
from src.api.dependencies import get_current_user, get_client_info
from src.core.security import verify_password, get_password_hash, create_access_token
from src.core.config import get_settings
from src.services import fraud_detection_service

router = APIRouter(prefix="/api/v1", tags=["API"])
settings = get_settings()


@router.post("/auth/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register_user(user_data: UserCreate, db: Session = Depends(get_db)):
    existing = db.query(User).filter(
        (User.username == user_data.username) | (User.email == user_data.email)
    ).first()
    
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username or email already registered"
        )
    
    user = User(
        username=user_data.username,
        email=user_data.email,
        hashed_password=get_password_hash(user_data.password)
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    
    return user


@router.post("/auth/token", response_model=Token)
async def login(
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(User.username == form_data.username).first()
    
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Inactive user"
        )
    
    access_token = create_access_token(
        data={"sub": user.id, "role": "admin" if user.is_admin else "user"}
    )
    
    return Token(access_token=access_token)


@router.post("/transactions/predict", response_model=FraudDetectionResult)
async def predict_fraud(
    transaction: TransactionCreate,
    request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    client_info = get_client_info(request)
    
    result = fraud_detection_service.detect(
        amount=transaction.amount,
        time_hour=transaction.time_hour,
        transaction_type=transaction.transaction_type.value,
        location=transaction.location.value
    )
    
    db_transaction = Transaction(
        user_id=current_user.id,
        amount=transaction.amount,
        time_hour=transaction.time_hour,
        transaction_type=TransactionType(transaction.transaction_type.value),
        location=TransactionLocation(transaction.location.value),
        is_fraud=result.is_fraud,
        fraud_probability=result.fraud_probability,
        detection_method=DetectionMethod(result.detection_method),
        rule_triggered=result.rule_triggered,
        explanation=result.explanation,
        ip_address=client_info.get("ip_address"),
        user_agent=client_info.get("user_agent")
    )
    db.add(db_transaction)
    db.commit()
    db.refresh(db_transaction)
    
    return FraudDetectionResult(
        transaction_id=db_transaction.id,
        is_fraud=result.is_fraud,
        fraud_probability=result.fraud_probability,
        detection_method=result.detection_method,
        rule_triggered=result.rule_triggered,
        explanation=result.explanation,
        model_version=result.model_version
    )


@router.get("/transactions", response_model=TransactionListResponse)
async def list_transactions(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    fraud_only: bool = Query(False),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    query = db.query(Transaction).filter(Transaction.user_id == current_user.id)
    
    if fraud_only:
        query = query.filter(Transaction.is_fraud == True)
    
    total = query.count()
    transactions = query.order_by(desc(Transaction.created_at)).offset(skip).limit(limit).all()
    
    return TransactionListResponse(
        total=total,
        transactions=[
            TransactionResponse(
                id=t.id,
                amount=t.amount,
                time_hour=t.time_hour,
                transaction_type=t.transaction_type.value,
                location=t.location.value,
                is_fraud=t.is_fraud,
                fraud_probability=t.fraud_probability,
                detection_method=t.detection_method.value,
                rule_triggered=t.rule_triggered,
                explanation=t.explanation,
                created_at=t.created_at
            ) for t in transactions
        ]
    )


@router.get("/transactions/{transaction_id}", response_model=TransactionResponse)
async def get_transaction(
    transaction_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    transaction = db.query(Transaction).filter(
        Transaction.id == transaction_id,
        Transaction.user_id == current_user.id
    ).first()
    
    if not transaction:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Transaction not found"
        )
    
    return TransactionResponse(
        id=transaction.id,
        amount=transaction.amount,
        time_hour=transaction.time_hour,
        transaction_type=transaction.transaction_type.value,
        location=transaction.location.value,
        is_fraud=transaction.is_fraud,
        fraud_probability=transaction.fraud_probability,
        detection_method=transaction.detection_method.value,
        rule_triggered=transaction.rule_triggered,
        explanation=transaction.explanation,
        created_at=transaction.created_at
    )


@router.get("/health")
async def health_check():
    return {"status": "healthy", "version": settings.app_version}
