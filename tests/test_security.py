import pytest
from src.core.security import get_password_hash, verify_password, create_access_token, decode_token


class TestPasswordHashing:
    
    def test_hash_password(self):
        password = "test123"
        hashed = get_password_hash(password)
        
        assert hashed != password
        assert len(hashed) > 0
    
    def test_verify_correct_password(self):
        password = "test123"
        hashed = get_password_hash(password)
        
        assert verify_password(password, hashed) is True
    
    def test_verify_incorrect_password(self):
        password = "test123"
        wrong_password = "wrong"
        hashed = get_password_hash(password)
        
        assert verify_password(wrong_password, hashed) is False


class TestJWTTokens:
    
    def test_create_access_token(self):
        data = {"sub": 1, "role": "user"}
        token = create_access_token(data)
        
        assert token is not None
        assert len(token) > 0
    
    def test_decode_valid_token(self):
        data = {"sub": "1", "role": "admin"}
        token = create_access_token(data)
        
        decoded = decode_token(token)
        
        assert decoded["sub"] == "1"
        assert decoded["role"] == "admin"
    
    def test_decode_invalid_token(self):
        with pytest.raises(Exception):
            decode_token("invalid.token.here")
