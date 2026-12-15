from sqlalchemy.orm import Mapped,mapped_column
from datetime import datetime
from sqlalchemy import Integer,String,ForeignKey,Enum as sqlenum,DateTime,func,Index,text
from app.database import Base
from typing import Optional


class FraudAlert(Base):
    __tablename__="fraud_alerts"

    alert_id:Mapped[int]=mapped_column(Integer,primary_key=True,autoincrement=True)
    user_id:Mapped[int]=mapped_column(Integer,ForeignKey("users.user_id"),nullable=False)
    transaction_id:Mapped[Optional[int]]=mapped_column(Integer,ForeignKey("transactions.transaction_id"))
    alert_type:Mapped[str]=mapped_column(String(50),nullable=False)
    description:Mapped[Optional[str]]=mapped_column(String(255),nullable=True)
    severity:Mapped[str]=mapped_column(sqlenum("LOW","MEDIUM","HIGH"),server_default=text("'MEDIUM'"),nullable=False)
    status:Mapped[str]=mapped_column(sqlenum("OPEN","REVIEWED","DISMISSED"),server_default =text("'OPEN'"),nullable=False)
    created_at:Mapped[datetime]=mapped_column(DateTime,nullable=False,server_default=func.current_timestamp())
    


    __table_args__=(
        Index("idx_alert_status_created", "status", "created_at"),
    )