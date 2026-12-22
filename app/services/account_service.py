"""Account business operations."""

from secrets import token_hex

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.account import Account
from app.models.customer import Customer
from app.schemas.account import AccountCreate, BalanceResponse, AccountResponse
from app.services.exceptions import NotFoundError

from typing import List

from fastapi import HTTPException, status

from app.repositories.account_repository import AccountRepository
# from app.repositories.customer_repository import CustomerRepository
class AccountService:
    """Provide account opening, information, and balance operations."""

    def __init__(self, repository: AccountRepository) -> None:
        """Initialize the service with a database session."""

        self.repository = repository

    def create(self, customer_id: int, payload: AccountCreate) -> Account:
        """Open an account for an existing customer with a unique number."""

        account = Account(
            account_number=f"AC{token_hex(8).upper()}",
            customer_id=customer_id,
            account_type=payload.account_type,
            currency=payload.currency,
            balance=payload.opening_balance,
        )
        return self.repository.create_account(account)

    def get(self, customer_id: int, 
            account_number: str) -> Account:
        """Return account information by account number."""

        account = self.repository.get_by_account_number(customer_id, account_number)
        if account is None:
            raise NotFoundError("Account not found")
        return account  
       
    def get_customer_accounts(self, customer: Customer) -> List[Account]:
        accounts = self.repository.list_by_customer_id(customer_id=customer.id)
        return accounts
        
    def get_balance(
        self, customer_id: int, 
        account_number: str
                    ) -> BalanceResponse:
        """Return the current ledger balance for an account."""

        account = self.repository.get_by_account_number(customer_id, account_number)
        
        if account is None:
            raise NotFoundError("Account not found")
        return BalanceResponse(
            account_number= account.account_number,
            currency= account.currency,
            balance= account.balance
        )
