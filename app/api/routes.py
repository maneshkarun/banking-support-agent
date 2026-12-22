"""Version 1 banking API routes."""

import json
from typing import Annotated, List, Any

from fastapi import APIRouter, Depends, Query, status

from app.models.customer import Customer
from app.models.account import Account

from app.schemas.account import AccountCreate, AccountResponse, BalanceResponse
from app.schemas.customer import CustomerCreate, CustomerResponse
from app.schemas.transaction import TransactionCreate, TransactionResponse
from app.schemas.chat import ChatRequest, ChatResponse

from app.services.account_service import AccountService
from app.services.customer_service import CustomerService
from app.services.transaction_service import TransactionService

from app.core.dependencies import get_customer_service
from app.core.dependencies import get_account_service
from app.core.dependencies import get_transaction_service
from app.agents.dependencies import get_banking_agent
from app.core.dependencies import get_current_user

router = APIRouter(prefix="/api/v1")
# DbSession = Annotated[Session, Depends(get_db)]

BankingAgent = Annotated[Any, Depends(get_banking_agent)]
CustomerServiceDep = Annotated[CustomerService, Depends(get_customer_service)]
AccountServiceDep = Annotated[AccountService, Depends(get_account_service)]
TransactionServiceDep = Annotated[TransactionService, Depends(get_transaction_service)]

@router.post("/me", response_model=CustomerResponse, 
             status_code=status.HTTP_201_CREATED)
def create_customer(payload: CustomerCreate, 
                    service: CustomerServiceDep) -> CustomerResponse:
    """Register a new customer."""

    return CustomerResponse.model_validate(service.create(payload))

@router.get("/me", response_model=CustomerResponse)
def get_customer(current_user: Customer = Depends(get_current_user)):
    """Retrieve customer information."""

    return CustomerResponse.model_validate(current_user)

@router.get("/me/accounts",
            response_model=List[AccountResponse])
def get_customer_accounts(service: AccountServiceDep, 
                          current_user: Customer = Depends(get_current_user)
                          ) -> List[Account]:
    """Gets account no linked to a specific customer"""
    return service.get_customer_accounts(current_user)

@router.post("/me/accounts", response_model=AccountResponse, status_code=status.HTTP_201_CREATED)
def create_account(payload: AccountCreate,
                   current_user: Customer = Depends(get_current_user), 
                   service: AccountService=Depends(get_account_service)
                   ) -> AccountResponse:
    """Open an account for an existing customer."""

    return AccountResponse.model_validate(service.create(current_user.id, payload))

@router.get("/me/accounts/{account_number}", 
            response_model=AccountResponse)
def get_account(customer_id: int, account_number: str, service: AccountService=Depends(get_account_service)) -> AccountResponse:
    """Retrieve account information."""

    return AccountResponse.model_validate(service.get(customer_id, account_number))


@router.get("/me/accounts/{account_number}/balance", response_model=BalanceResponse)
def get_balance(customer_id: int, 
                account_number: str, 
                service: AccountService=Depends(get_account_service)
                ) -> BalanceResponse:
    """Retrieve the current account balance."""

    return service.get_balance(customer_id, account_number)

@router.post(
    "/me/accounts/{account_number}/transactions",
    response_model=TransactionResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_transaction(
    customer_id: int, account_number: str, payload: TransactionCreate, service: TransactionService=Depends(get_transaction_service)
) -> TransactionResponse:
    """Post a credit or debit transaction."""

    return TransactionResponse.model_validate(
        service.create(customer_id, account_number, payload)
    )

@router.get(
    "/customers/{customer_id}/accounts/{account_number}/transactions", response_model=list[TransactionResponse]
)
def list_transactions(
    customer_id: int,
    account_number: str,
    service: TransactionServiceDep,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> list[TransactionResponse]:
    """Retrieve paginated transaction history."""

    transactions = service.list_for_account(customer_id, account_number, limit, offset)
    return [TransactionResponse.model_validate(transaction) for transaction in transactions]

@router.post("/chat", response_model=ChatResponse)
def chat(
    payload: ChatRequest,
    agent: BankingAgent,
):
    result = agent.invoke(
        {"messages": [{"role": "user", "content": payload.message}]},
        config={
            "run_name": "banking-chat",
            "tags": ["banking-agent"],
            "metadata": {
                "environment": "development",
                "agent_version": "v1",
            },
            "configurable": {
                "thread_id": "conversation-123"
            }
        },
    )

    return ChatResponse(
        response=result["messages"][-1].content,
        account_options=_account_options_from_tool_result(result["messages"]),
    )


def _account_options_from_tool_result(messages: list[Any]) -> list[AccountResponse]:
    """Expose account-list tool results as typed UI data, when the agent used that tool."""

    for message in reversed(messages):
        if getattr(message, "name", None) != "get_customer_accounts":
            continue
        content = message.content
        if isinstance(content, str):
            try:
                content = json.loads(content)
            except json.JSONDecodeError:
                return []
        if not isinstance(content, list):
            return []
        try:
            return [AccountResponse.model_validate(account) for account in content]
        except (TypeError, ValueError):
            return []
    return []
