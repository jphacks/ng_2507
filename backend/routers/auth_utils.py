# backend/routers/auth_utils.py

### handles auth tokens ###

import os
from dotenv import load_dotenv
from datetime import datetime, timedelta, timezone
from jose import JWTError, jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from typing import Optional, cast

load_dotenv()
SECRET_KEY = os.getenv("SECRET_KEY", "YOUR_ULTRA_SECURE_DEFAULT_SECRET_KEY")
ALGORITHM = "HS256" 
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24 * 7 #(min)


oauth2_scheme = OAuth2PasswordBearer(tokenUrl="user/login") 


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    """
    Creates a JWT using the provided data (user_id, role) and signs it with the SECRET_KEY.
    """
    to_encode = data.copy()

    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:

        expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    

    to_encode.update({"exp": expire.timestamp()})


    encoded_jwt = jwt.encode(
        to_encode, 
        SECRET_KEY, 
        algorithm=ALGORITHM
    )
    
    return encoded_jwt

async def get_current_user(token: str = Depends(oauth2_scheme)) -> int:
    """
    Verifies the JWT, extracts the user_id, and raises an exception if the token is invalid.
    Returns the user_id (int) upon success.
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    try:

        payload = jwt.decode(
            token, 
            SECRET_KEY, 
            algorithms=[ALGORITHM]
        )
        

        user_id = payload.get("user_id")
        

        if user_id is None:
            raise credentials_exception
        

        assert isinstance(user_id, int), "User ID found in token is not an integer."
        
        return user_id

    except JWTError:
        raise credentials_exception