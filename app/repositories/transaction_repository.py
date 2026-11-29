from sqlalchemy.orm import Session

from sqlalchemy import select
from app.models.transaction import Transaction

from app.models.account import Account


class TransactionRepository:
    def __init__(self, db: Session):
        self.db = db

    def check_for_account(self, customer_id: int, account_no: str) -> Account| None:
        return (self.db.query(Account).filter(Account.customer_id==customer_id, 
                                                Account.account_number==account_no
                                                ).with_for_update().one_or_none()
        )
    
    def add_transaction(self, transaction: Transaction) -> Transaction:
        """Persist a transaction."""
        self.db.add(transaction)
        self.db.commit()
        self.db.refresh(transaction)
        return transaction
    
    def list_transactions(
        self, account_id: int, limit: int, offset: int
    ) -> list[Transaction]:
        """Retrieve paginated transactions for an account."""

        statement = (
            select(Transaction)
            .where(Transaction.account_id == account_id)
            .order_by(
                Transaction.created_at.desc(),
                Transaction.id.desc()
            )
            .limit(limit)
            .offset(offset)
        )

        return list(self.db.scalars(statement).all())