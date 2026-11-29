"""Transaction business operations."""

from secrets import token_hex

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.account import Account, AccountStatus
from app.models.transaction import Transaction, TransactionType
from app.schemas.transaction import TransactionCreate
from app.services.exceptions import BusinessRuleError, NotFoundError

from app.services.account_service import AccountService
from app.repositories.transaction_repository import TransactionRepository
class TransactionService:
    """Post transactions and retrieve account transaction history."""

    def __init__(self, repository: TransactionRepository, account_service: AccountService) -> None:
        """Initialize the service with a database session."""
        self.repository = repository
        self.account_service = account_service

    def create(self, customer_id: int, account_no: str, payload: TransactionCreate) -> Transaction:
        """Atomically post a credit or debit and update the account balance."""

        account = self.repository.check_for_account(customer_id, account_no)
        if account is None:
            raise NotFoundError("Account not found")
        if account.status is not AccountStatus.ACTIVE:
            raise BusinessRuleError("Transactions are allowed only on active accounts")
        if payload.transaction_type is TransactionType.DEBIT and account.balance < payload.amount:
            raise BusinessRuleError("Insufficient funds")

        if payload.transaction_type is TransactionType.CREDIT:
            account.balance += payload.amount
        else:
            account.balance -= payload.amount

        transaction = Transaction(
            account_id=account.id,
            transaction_type=payload.transaction_type,
            amount=payload.amount,
            description=payload.description,
            reference=f"TXN-{token_hex(10).upper()}",
        )
        return self.repository.add_transaction(transaction)

    def list_for_account(self, customer_id: int, account_number: str, limit: int, offset: int) -> list[Transaction]:
        """Return reverse-chronological paginated transaction history."""

        account = self.repository.check_for_account(customer_id, account_number)
        if account is None:
            raise NotFoundError("Account not found")
        return self.repository.list_transactions(
                    account_id=account.id,
                    limit=limit,
                    offset=offset
                )

