# backend/routers/auth_utils.py

import os
from dotenv import load_dotenv
from datetime import datetime, timedelta, timezone
from jose import JWTError, jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from typing import Optional, cast # We only need cast if not using assert or proper checks

# Load environment variables (needed for the SECRET_KEY)
load_dotenv()

# --- SECURITY CONSTANTS ---
SECRET_KEY = os.getenv("SECRET_KEY", "YOUR_ULTRA_SECURE_DEFAULT_SECRET_KEY")
ALGORITHM = "HS256" # Standard hashing algorithm
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24 * 7 # Token lasts 7 days (7 * 24 * 60 minutes)

# This object is used by FastAPI to extract the token from the 'Authorization' header
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="user/login") 

# Pydantic model for the token payload (the data we embed inside the token)
# We need to define this later, but for the utils file, we just focus on the functions.

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    """
    Creates a JWT using the provided data (user_id, role) and signs it with the SECRET_KEY.
    """
    to_encode = data.copy()
    
    # 1. Calculate expiration time
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        # If no custom delta, use the default 7-day expiration
        expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    
    # 2. Add expiration time to the data payload
    to_encode.update({"exp": expire.timestamp()})
    
    # 3. Sign and encode the token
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
        # 1. Decode and verify the token signature and expiration
        payload = jwt.decode(
            token, 
            SECRET_KEY, 
            algorithms=[ALGORITHM]
        )
        
        # 2. Extract the user ID from the token payload
        # Pylance sees payload.get("user_id") as Any | None.
        user_id = payload.get("user_id")
        
        # CRITICAL FIX: Handle the 'None' case immediately before asserting the type.
        if user_id is None:
            raise credentials_exception
        
        # 3. Assert the type at runtime and satisfy Pylance
        # Pylance now knows 'user_id' is NOT None, and we confirm it's an int.
        assert isinstance(user_id, int), "User ID found in token is not an integer."
        
        return user_id # Returns the now-confirmed integer user_id

    except JWTError:
        # This catches if the token is expired, tampered with, or improperly formatted
        raise credentials_exception