from datetime import datetime, timedelta
import jwt
import hashlib
import os
from typing import Optional

class AuthManager:
    def __init__(self, secret_key: Optional[str] = None):
        self.secret_key = secret_key or os.urandom(32).hex()
    
    def create_token(self, username: str, expire_days: int = 30) -> str:
        """JWT 토큰 생성"""
        expiration = datetime.utcnow() + timedelta(days=expire_days)
        payload = {
            "username": username,
            "exp": expiration
        }
        return jwt.encode(payload, self.secret_key, algorithm="HS256")
    
    def verify_token(self, token: str) -> bool:
        """토큰 검증"""
        try:
            jwt.decode(token, self.secret_key, algorithms=["HS256"])
            return True
        except:
            return False
    
    def hash_password(self, password: str) -> str:
        """비밀번호 해싱"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    def verify_password(self, password: str, hashed: str) -> bool:
        """비밀번호 검증"""
        return self.hash_password(password) == hashed
