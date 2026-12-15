from pydantic import BaseModel,Field,EmailStr,ConfigDict
from datetime import datetime

class UserCreate(BaseModel):
    full_name:str=Field(min_length=2)
    email:EmailStr
    password:str=Field(min_length=8)
    phone_number:str=Field(pattern=r"^\d{10}$")


class UserResponse(BaseModel):
    model_config=ConfigDict(from_attributes=True)

    user_id:int
    full_name:str
    email:EmailStr
    phone_number:str
    is_active:bool
    created_at:datetime


class UserLogin(BaseModel):
    email:EmailStr
    password:str=Field(min_length=8)

class TokenResponse(BaseModel):

    access_token:str
    token_type:str
    

