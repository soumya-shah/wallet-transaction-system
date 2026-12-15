from fastapi import APIRouter,Depends,HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.schemas.user import UserCreate,UserResponse,UserLogin,TokenResponse
from app.core.security import hash_password,verify_password,create_access_token
from app.models.wallet import Wallet
router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)

# creating registration endpoint
# http method is post.. route is /register.. 
# full url will be /auth/register
# request schema is usercreate 
# response schema is user response

@router.post("/register",response_model=UserResponse)
def register_user(user:UserCreate,db:Session=Depends(get_db)):
    existing_user=db.query(User).filter(User.email==user.email).first()
    if existing_user is not None:
        raise HTTPException(
            status_code=409,
            detail="email already registered"
        )
    existing_user=db.query(User).filter(User.phone_number==user.phone_number).first()
    if existing_user is not None:
        raise HTTPException(
            status_code=409,
            detail="phone number already registered"
        )
    # generating first hashed password 
    hashed_password=hash_password(user.password)
    new_user=User(
        full_name=user.full_name,
        email=user.email,
        password_hash=hashed_password,
        phone_number=user.phone_number
    )
    try:
        db.add(new_user)
        db.flush()
    
        
    # as this flush inserted the user and genrated the id 
        new_wallet=Wallet(
            user_id=new_user.user_id
        # this refers to the user id of the newly created user 
        )
        db.add(new_wallet)
        db.commit()
        
# both in one session cause if wallet creation fails we dont want any user with no wallet 
        db.refresh(new_user)
    # fetches latest data from mysql including server generated fields like created_at 
        return new_user
# send the created user to fastapi which converts it into our UserResponse schema
    except Exception as e:
        db.rollback()
        print(e)
        raise HTTPException(
            status_code=500,
            detail="registration failed"
        )
    

@router.post("/login",response_model=TokenResponse)
def login_user(user:UserLogin,db:Session=Depends(get_db)):
    result=db.query(User).filter(User.email==user.email).first()
    # it is an sqlalchemy object which checks directly from database
    if result is None:
        raise HTTPException(
            status_code=401,
            detail="invalid email or password"
        )
    if not verify_password(user.password,result.password_hash):
        raise HTTPException(
            status_code=401,
            detail="invalid email or password"
        )
    if not result.is_active:
        raise HTTPException(
            status_code=403,
            detail="account is inactive"
        )
    access_token=create_access_token(result.user_id)
    return {
        "access_token":access_token,
        "token_type":"bearer"
    }

    
@router.get("/me")
def get_my_profile(current_user:User=Depends(get_current_user)):
    return {
        "user_id":current_user.user_id,
        "full_name":current_user.full_name,
        "email":current_user.email
    }








