from sqlalchemy.orm import Session
from app.models.account import Account

class AccountRepository:
    def __init__(self, db: Session):
        self.db = db

    def create_account(self):
        pass

    def check_account(self, customer_id: str, account_no: str):
        account = self.db.query(Account).filter(
            Account.account_number == account_no and 
            Account.customer_id == customer_id
            )
        return account