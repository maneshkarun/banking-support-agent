import bcrypt
from zxcvbn import zxcvbn

import uuid
from datetime import datetime, timedelta, timezone
from jose import jwt, JWTError
from app.core.config import get_settings

from app.repositories.customer_repository import CustomerRepository
from app.schemas.auth import UserLoginRequest, UserLoginResponse

settings = get_settings()

SECRET_KEY = settings.jwt_secret_key
ALGORITHM = settings.jwt_algorithm
ACCESS_TOKEN_EXPIRY_MINUTES = settings.access_token_expiry_minutes
REFRESH_TOKEN_EXPIRY_DAYS = settings.refresh_token_expiry_days

def validate_password(password: str) -> int:
    result = zxcvbn(password)
    return result['score']

def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return bcrypt.checkpw(plain_password.encode("utf-8"), hashed_password.encode("utf-8"))

def create_access_token(customer_id: int) -> str:
    expiry = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRY_MINUTES)
    payload ={
        "sub": str(customer_id),
        "type": "access",
        "jti": str(uuid.uuid4()),
        "iat": datetime.now(timezone.utc),
        "exp": expiry,
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)

def create_refresh_token(customer_id: int) -> str:
    expiry = datetime.now(timezone.utc) + timedelta(days=REFRESH_TOKEN_EXPIRY_DAYS)
    payload ={
        "sub": str(customer_id),
        "type": "refresh",
        "jti": str(uuid.uuid4()),
        "iat": datetime.now(timezone.utc),
        "exp": expiry
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)

def decode_token(token: str) -> dict:
    payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    return payload

class AuthService:
    def __init__(self, repository: CustomerRepository ) -> None:
        self.repository = repository

    def login(self, request: UserLoginRequest) -> UserLoginResponse:
        user = self.repository.get_by_customer_id(request.customer_id)
        if not user or not verify_password(request.password, user.password_hash):
            raise 
        return UserLoginResponse(
            access_token=create_access_token(user.id),
            refresh_token=create_refresh_token(user.id),
        )