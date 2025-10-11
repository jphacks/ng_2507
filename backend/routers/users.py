# backend/routers/users.py

from fastapi import APIRouter, HTTPException, status, Depends
from models import Users, UserLogin, UserCreate, BabyNameUpdate # <-- Added BabyNameUpdate
from auth_utils import create_access_token # JWT issuance
from services import users_service # <<< Import the Service Layer!
from datetime import timedelta
from auth_utils import ACCESS_TOKEN_EXPIRE_MINUTES
from auth_utils import get_current_user # Dependency for authenticated users

user = APIRouter(prefix="/user", tags=["User & Auth"])

# --- 1. USER REGISTRATION ---
@user.post("", response_model=Users, status_code=status.HTTP_201_CREATED, summary="Register a new Mom or Dad user.")
async def create_user(user_data: UserCreate):
    """Registers a new user (mom or dad), delegating all business logic to the service."""
    
    try:
        # ALL LOGIC is handled by the service. The router just calls it.
        created_user = await users_service.create_new_user(user_data)
        
        # Router cleans up the password field before returning 
        created_user.password = "***"
        return created_user

    except ValueError as e:
        # Translate the specific internal service error codes into public HTTP responses
        error_detail = str(e)
        if "USER_EXISTS" in error_detail:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="A user with this email already exists.")
        elif "MISSING_PARTNER_CREDENTIALS" in error_detail:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Dads must provide partner's email and password for linking.")
        elif "PARTNER_AUTH_FAILED" in error_detail:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Partner email or password is incorrect. Cannot link accounts.")
        elif "PARTNER_INVALID_ROLE" in error_detail:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Partner must have the role 'mom' to be linked.")
        else:
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="An unexpected registration error occurred.")

    except Exception:
         raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Database error during user creation.")


# --- 2. USER LOGIN ---
@user.post("/login", summary="Authenticate a user and issue a JWT.")
async def login_user(login_data: UserLogin):
    """
    Authenticates a user by calling the service layer and returns an access token (JWT) on success.
    """
    
    # 1. Authenticate the user by calling the service
    user_record = await users_service.authenticate_user_login(login_data.email, login_data.password)

    if not user_record:
        # Router throws the HTTP error
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # 2. SUCCESS! Router handles the non-business logic (JWT generation)
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    
    access_token = create_access_token(
        data={"user_id": user_record["user_id"], "role": user_record["role"]},
        expires_delta=access_token_expires
    )
    
    # 3. Router returns the final response body
    return {
        "access_token": access_token, 
        "token_type": "bearer",
        "user_id": user_record["user_id"], 
        "role": user_record["role"]
    }


# --- 3. BABY NAME ENDPOINTS (CONSOLIDATED FROM babyname.py) ---

@user.get("/babyname", summary="Retrieve the baby name for the authenticated couple")
async def get_babyname(
    user_id: int = Depends(get_current_user)
):
    """
    Retrieves the baby name by calling the service layer, which handles Mom/Dad/partner logic.
    """
    try:
        # Service handles all complexity (role check, partner ID lookup)
        babyname_str = await users_service.get_babyname_by_user_id(user_id)
        return {"babyname": babyname_str}

    except ValueError as e:
        error_detail = str(e)
        
        # Translate service errors into HTTP exceptions
        if "USER_NOT_FOUND" in error_detail:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Authenticated user not found.")
        elif "DAD_NOT_LINKED" in error_detail:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Dad account is not linked to a partner (Mom).")
        elif "LINKED_PARTNER_NOT_FOUND" in error_detail:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Linked partner (Mom) not found.")
        elif "INVALID_USER_ROLE" in error_detail:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid user role.")
        
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="An unexpected error occurred during name retrieval.")


@user.patch("/babyname", status_code=status.HTTP_200_OK, summary="Update the baby name (Mom only)")
async def set_babyname(update: BabyNameUpdate, user_id: int = Depends(get_current_user)):
    """Allows only the Mom to set or change the baby name."""
    
    try:
        # Service handles the role check and the database update
        await users_service.set_babyname_by_user_id(user_id, update)
        
        return {"status": "success", "message": "Baby name updated."}

    except ValueError as e:
        if "FORBIDDEN_MOM_ONLY" in str(e):
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only the Mom can update the baby name.")
        
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Database error during update.")


@user.delete("/babyname", status_code=status.HTTP_204_NO_CONTENT, summary="Remove the baby name (Mom only)")
async def delete_babyname(user_id: int = Depends(get_current_user)):
    """Allows only the Mom to remove the baby name."""
    
    try:
        # Service handles the role check and the database deletion (setting to NULL)
        await users_service.delete_babyname_by_user_id(user_id)
        return

    except ValueError as e:
        if "FORBIDDEN_MOM_ONLY" in str(e):
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only the Mom can remove the baby name.")
        
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Database error during deletion.")