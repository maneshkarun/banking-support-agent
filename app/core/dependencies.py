from sqlalchemy.orm import Session
from fastapi import Depends
from app.core.database import get_db
from app.services.customer_service import CustomerService
from app.services.account_service import AccountService
from app.services.transaction_service import TransactionService
from app.services.auth_service import AuthService

from app.repositories.customer_repository import CustomerRepository
from app.repositories.transaction_repository import TransactionRepository
from app.repositories.account_repository import AccountRepository

from fastapi.security import OAuth2PasswordBearer, HTTPBearer, HTTPAuthorizationCredentials
from app.services.auth_service import decode_token

from fastapi import status, HTTPException

# oauth_bearer = OAuth2PasswordBearer(tokenUrl="/api/v1/login")
bearer_scheme = HTTPBearer()

def get_current_user(db: Session, credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme)):
        token = credentials.credentials
        payload = decode_token(token)
        if payload.get("type") != "access":
            raise HTTPException(
                            status_code= status.HTTP_400_BAD_REQUEST,
                            detail="Invalid Token"
                        )
        customer = payload.get("sub")
        if not customer:
            raise HTTPException(
                status_code= status.HTTP_400_BAD_REQUEST,
                detail="Invalid Token"
            )
        repository = CustomerRepository(db)
        customer = repository.get_by_customer_id
        if not customer:
            raise HTTPException(
                            status_code= status.HTTP_400_BAD_REQUEST,
                            detail="Invalid Token"
                        )
        return customer

def get_customer_service(db: Session=Depends(get_db)) -> CustomerService:
    repository = CustomerRepository(db)
    auth_service = get_auth_service(db)
    return CustomerService(auth_service, repository)

def get_account_service(db: Session=Depends(get_db)) -> AccountService:
    repository = AccountRepository(db)
    return AccountService(repository)

def get_transaction_service(db: Session=Depends(get_db)) -> TransactionService:
    repository = TransactionRepository(db)
    account_service = get_account_service(db)
    return TransactionService(repository, account_service)

def get_auth_service(db: Session=Depends(get_db)) -> AuthService:
    repository = CustomerRepository(db)
    return AuthService(repository)

