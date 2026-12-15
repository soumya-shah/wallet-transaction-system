from pydantic import BaseModel,Field,ConfigDict
from decimal import Decimal
from datetime import datetime
from typing import Optional

class AddMoneyRequest(BaseModel):

    amount:Decimal=Field(gt=0,max_digits=15,
        decimal_places=2)

    # it is to validate the request 

class TransactionResponse(BaseModel):
    model_config=ConfigDict(from_attributes=True)

    transaction_id: int
    transaction_type: str
    idempotency_key: str
    status: str
    created_at: datetime
    updated_at: datetime
    initiated_by: int
    source_wallet_id: Optional[int]
    destination_wallet_id: int
    amount: Decimal
    description: Optional[str]


class TransferRequest(BaseModel):
    receiver_id:int=Field(gt=0)
    amount:Decimal=Field(gt=0,max_digits=15,decimal_places=2)


