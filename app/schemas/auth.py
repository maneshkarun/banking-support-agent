from pydantic import BaseModel

class UserLoginRequest(BaseModel):
    customer_id: int
    password: str

class UserLoginResponse(BaseModel):
    access_token:str
    refresh_token: str
    token_type: str = "bearer"