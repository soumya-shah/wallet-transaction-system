from app.schemas.user import UserCreate
from pydantic import ValidationError


user=UserCreate(
    
    full_name= "Aarav Sharma",
    email= "aarav@gmail.com",
    password= "Aarav@123",
    phone_number= "9876543210"
)

print(user)
print(user.model_dump())

user1=UserCreate(
    
    full_name= "Aarav Sharma",
    email= "aaravgmail.com",
    password= "abc123",
    phone_number= "98765"
)

try:
    print(user1)
    print(user1.model_dump())
except ValidationError as e:
     print(e)
