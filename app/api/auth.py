from fastapi import APIRouter, Depends

from typing import Annotated
from sqlalchemy.orm import Session

from app.schemas.auth import UserLoginRequest, UserLoginResponse
from app.core.database import get_db
from app.services.auth_service import AuthService

from app.core.dependencies import get_auth_service

router = APIRouter(prefix="/api/v1/auth", tags=["auth"])
DbSession = Annotated[Session, Depends(get_db)]
AuthServiceDep = Annotated[AuthService, Depends(get_auth_service)]

@router.post("/login")
def customer_login(request: UserLoginRequest, service: AuthServiceDep) -> UserLoginResponse:
    return (service.login(request))