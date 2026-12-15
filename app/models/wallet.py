from sqlalchemy.orm import Mapped,mapped_column
from datetime import datetime
from app.database import Base
from sqlalchemy import Integer,Numeric,DateTime,func,FetchedValue,ForeignKey,text,CheckConstraint
from decimal import Decimal

class Wallet(Base):
    __tablename__="wallets"

    wallet_id:Mapped[int]=mapped_column(Integer,primary_key=True,autoincrement=True)
    user_id:Mapped[int]=mapped_column(Integer,ForeignKey("users.user_id"),unique=True,nullable=False)
    balance:Mapped[Decimal]=mapped_column(Numeric(15,2),nullable=False,server_default=text("0.00"))
    created_at:Mapped[datetime]=mapped_column(DateTime,nullable=False,server_default=func.current_timestamp())
    updated_at:Mapped[datetime]=mapped_column(DateTime,nullable=False,server_default=func.current_timestamp(),server_onupdate=FetchedValue())

    __table_args__=(
        CheckConstraint("balance>=0"),
    )

