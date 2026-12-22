from sqlalchemy.orm import Session
from app.models.account import Account
from sqlalchemy import select

from typing import List

class AccountRepository:
    def __init__(self, db: Session):
        self.db = db

    def create_account(self, account: Account):
        self.db.add(account)
        self.db.commit()
        self.db.refresh(account)
        return account
    
    def get_by_account_number(self,
                              customer_id: int, 
                              account_number: str) -> Account | None:
        query = select(Account).where(
            Account.customer_id == customer_id, 
            Account.account_number == account_number
            )
        return self.db.scalars(query).one_or_none()
    
    def list_by_customer_id(self, customer_id) -> List[Account]:
        query = select(Account).where(
            Account.customer_id == customer_id
        )
        return list(self.db.scalars(query).all())