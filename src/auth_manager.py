from datetime import datetime, timedelta
import jwt
import hashlib
import os
from typing import Optional

class AuthManager:
    def __init__(self, secret_key: Optional[str] = None):
        self.secret_key = secret_key or os.urandom(32).hex()
    
    def create_token(self, username: str, expire_days: int = 30) -> str:
        """JWT ?좏겙 ?앹꽦"""
        expiration = datetime.utcnow() + timedelta(days=expire_days)
        payload = {
            "username": username,
            "exp": expiration
        }
        return jwt.encode(payload, self.secret_key, algorithm="HS256")
    
    def verify_token(self, token: str) -> bool:
        """?좏겙 寃利?""
        try:
            jwt.decode(token, self.secret_key, algorithms=["HS256"])
            return True
        except:
            return False
    
    def hash_password(self, password: str) -> str:
        """鍮꾨?踰덊샇 ?댁떛"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    def verify_password(self, password: str, hashed: str) -> bool:
        """鍮꾨?踰덊샇 寃利?""
        return self.hash_password(password) == hashed

