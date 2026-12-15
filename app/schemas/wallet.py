from pydantic import BaseModel,ConfigDict
from decimal import Decimal


class WalletResponse(BaseModel):
    model_config=ConfigDict(from_attributes=True)

    wallet_id:int
    balance:Decimal
