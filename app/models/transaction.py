from sqlalchemy.orm import Mapped,mapped_column
from datetime import datetime
from app.database import Base
from sqlalchemy import Integer,String,Numeric,Enum as sqlalchemyenum,DateTime,func,FetchedValue,ForeignKey,text,CheckConstraint,UniqueConstraint,Index
from decimal import Decimal
from typing import Optional

class Transaction(Base):
    __tablename__="transactions"

    transaction_id:Mapped[int]=mapped_column(Integer,primary_key=True,autoincrement=True)
    source_wallet_id:Mapped[Optional[int]]=mapped_column(Integer,ForeignKey("wallets.wallet_id"),nullable=True)
    destination_wallet_id:Mapped[int]=mapped_column(Integer,ForeignKey("wallets.wallet_id"),nullable=False)
    transaction_type:Mapped[str]=mapped_column(sqlalchemyenum('ADD_MONEY', 'TRANSFER'),nullable=False)
    initiated_by:Mapped[int]=mapped_column(Integer,ForeignKey("users.user_id"),nullable=False)
    idempotency_key:Mapped[str]=mapped_column(String(64),nullable=False)
    amount:Mapped[Decimal]=mapped_column(Numeric(15,2),nullable=False)
    status:Mapped[str]=mapped_column(sqlalchemyenum("PENDING","SUCCESS","FAILED"),nullable=False,server_default=text("'PENDING'"))
    description:Mapped[Optional[str ]]=mapped_column(String(255),nullable=True)
    created_at:Mapped[datetime]=mapped_column(DateTime,nullable=False,server_default=func.current_timestamp())
    updated_at:Mapped[datetime]=mapped_column(DateTime,nullable=False,server_default=func.current_timestamp(),server_onupdate=FetchedValue())

    __table_args__=(
        CheckConstraint("amount>0"),UniqueConstraint("initiated_by","idempotency_key"),
        CheckConstraint (
            "(transaction_type = 'ADD_MONEY' AND source_wallet_id IS NULL)"
            "OR"
            "(transaction_type = 'TRANSFER'AND source_wallet_id IS NOT NULL"
            "AND source_wallet_id <> destination_wallet_id)"
            
        ),
        Index ("idx_source_created","source_wallet_id", "created_at"),
        Index("idx_destination_created","destination_wallet_id", "created_at"),
        Index("idx_status_created","status", "created_at")
    )
    




