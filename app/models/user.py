from sqlalchemy.orm import Mapped,mapped_column
from app.database import Base
from datetime import datetime
from sqlalchemy import String,Boolean,func,text,DateTime,FetchedValue


class User(Base):
    __tablename__="users"

    user_id:Mapped[int]=mapped_column(
        primary_key=True ,
        autoincrement=True
    )
    full_name:Mapped[str]=mapped_column(String(100),nullable=False)
    email:Mapped[str]=mapped_column(String(150),unique=True,nullable=False)
    password_hash:Mapped[str]=mapped_column(String(255),nullable=False)
    phone_number:Mapped[str]=mapped_column(String(15),unique=True,nullable=False)
    is_active:Mapped[bool]=mapped_column(Boolean,nullable=False,server_default=text("true"))
    created_at:Mapped[datetime]=mapped_column(DateTime,nullable=False,server_default=func.current_timestamp())
    updated_at:Mapped[datetime]=mapped_column(DateTime,nullable=False,server_default=func.current_timestamp(),server_onupdate=FetchedValue())


   
