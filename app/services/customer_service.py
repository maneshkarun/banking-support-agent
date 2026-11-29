"""Customer business operations."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.customer import Customer
from app.schemas.customer import CustomerCreate, CustomerResponse
from app.services.exceptions import ConflictError, NotFoundError
from app.repositories.customer_repository import CustomerRepository

from app.services.auth_service import validate_password, hash_password

from fastapi import HTTPException, status
from app.services.auth_service import AuthService

class CustomerService:
    """Provide customer registration and retrieval operations."""

    def __init__(self, auth_service: AuthService, repository: CustomerRepository) -> None:
        """Initialize the service with a database session."""

        self.repository = repository
        self.auth_service = auth_service

    def create(self, payload: CustomerCreate) -> Customer:
        """Register a customer after enforcing email uniqueness."""

        if self.repository.check_email_phone_details(payload.email, payload.phone):
            raise ConflictError("A customer with this email or phone no. already exists")
        pass_strenght = validate_password(payload.password)
        if pass_strenght <= 3:
            raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Weak password"
        )
        pwd_hash = hash_password(payload.password)
        payload.password = pwd_hash        
        return self.repository.create(pwd_hash, payload)
       

    def get(self, customer_id: int) -> Customer:
        """Return a customer by identifier or raise a not-found error."""

        customer = self.repository.get_by_customer_id(customer_id)
        if customer is None:
            raise NotFoundError("Customer not found")
        return customer 
    