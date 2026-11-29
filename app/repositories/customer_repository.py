from sqlalchemy.orm import Session
from app.models.customer import Customer
from app.schemas.customer import CustomerCreate

class CustomerRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_by_customer_id(self, customer_id: int) -> Customer | None:
        return self.db.query(Customer).filter(Customer.id == customer_id).first()
    def check_email_phone_details(self, customer_email, customer_phone) -> bool:
        if (self.db.query(Customer).filter(Customer.email == customer_email) or 
            self.db.query(Customer).filter(Customer.phone == customer_phone)
            ):
            return False
        return True
    def create(self, pwd_hash: str, customer_data: CustomerCreate) -> Customer:
        customer = Customer(**customer_data.model_dump(exclude={"password"}),
                            password_hash = pwd_hash)
        self.db.add(customer)
        self.db.commit()
        self.db.refresh(customer)
        return customer