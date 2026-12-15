import bcrypt
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

def hash_password(password : str):
    bpasssw=password.encode("utf-8")
    if len(bpasssw)>72:
        raise ValueError("password length cannot exceed 72 bytes")
    else:
        salt=bcrypt.gensalt()
        hpassw=bcrypt.hashpw(bpasssw,salt)
        return hpassw.decode("utf-8")

def verify_password(plain_password: str,hashed_password: str):
    bppassw=plain_password.encode("utf-8")
    bhpassw=hashed_password.encode("utf-8")
    vpassw=bcrypt.checkpw(bppassw,bhpassw)
    return vpassw

from datetime import datetime,timedelta,timezone
import jwt

from app.config import(
    JWT_SECRET_KEY,
    JWT_ALGORITHM,
    ACCESS_TOKEN_EXPIRE_MINUTES
)

def create_access_token(user_id:int):
    expire_time=datetime.now(timezone.utc)+timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)

    payload={
        "sub":str(user_id),
        "iat":datetime.now(timezone.utc),
        "exp":expire_time
    }

    token=jwt.encode(
        payload,
        JWT_SECRET_KEY,
        algorithm=JWT_ALGORITHM

    )
    return token

def verify_access_token(token:str):
# Token is automatically extracted from the client's Authorization: Bearer header by FastAPI and passed to this function.

    verify_token=jwt.decode(
        token,
        key=JWT_SECRET_KEY,
        algorithms=[JWT_ALGORITHM]
    )
    return verify_token


from fastapi.security import OAuth2PasswordBearer
from fastapi import Depends,HTTPException
from app.database import get_db
from sqlalchemy.orm import Session
from app.models.user import User


oauth2_scheme = HTTPBearer()


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
):
    token = credentials.credentials

    try:
        verify_token = verify_access_token(token)
        verify_sub = verify_token.get("sub")

        if verify_sub is None:
            raise HTTPException(
                status_code=401,
                detail="user_id is absent"
            )

        verify_sub = int(verify_sub)

    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=401,
            detail="token has expired"
        )

    except (jwt.InvalidTokenError, ValueError):
        raise HTTPException(
            status_code=401,
            detail="Invalid authentication credentials"
        )


    result = db.query(User).filter(
        User.user_id == verify_sub
    ).first()

    if result is None:
        raise HTTPException(
            status_code=401,
            detail="user not found"
        )

    if result.is_active is False:
        raise HTTPException(
            status_code=403,
            detail="forbidden"
        )

    return result




    
