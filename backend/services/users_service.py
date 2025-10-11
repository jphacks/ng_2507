# services/user_service.py

from typing import Optional, Dict
from passlib.context import CryptContext
from models import Users, UserCreate, UserLogin, BabyNameUpdate
from routers.supabase_client import supabase # The only external dependency: the DB client
from postgrest.exceptions import APIError as PostgrestAPIError

# --- CONFIG & HELPERS  ---
# Hashing context setup: bcrypt
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Helper function for password hashing
def hash_password(password: str):
    """Hashes a plain-text password."""
    return pwd_context.hash(password)

# Internal helper function to verify password
def _verify_password(plain_password: str, hashed_password: str):
    """Compares a plain-text password with a hashed password securely."""
    return pwd_context.verify(plain_password, hashed_password)

# --- CORE SERVICE FUNCTIONS ---

async def authenticate_user_login(email: str, password: str) -> Optional[dict]:
    """
    Authenticates a user for login. 
    Verifies credentials and returns user data (user_id, role) on success, or None on failure.
    (Combines the old 'authenticate' logic)
    """
    try:
        # 1. Fetch user by email
        auth_from_db = supabase.table("users").select("password, user_id, role").eq("email", email).single().execute()
        
        user_record = auth_from_db.data
        
        if not user_record:
            return None # User not found
        
        # 2. Verify the password
        if _verify_password(password, user_record["password"]):
            # Success -> Return the user's essential data (without password hash)
            return {"user_id": user_record["user_id"], "role": user_record["role"]}
        
        return None # Password mismatch
        
    except PostgrestAPIError:
        # Handle cases where .single() fails if user is not found
        return None
    except Exception:
        # Generic DB error
        return None

async def create_new_user(user_data: UserCreate) -> Users:
    """
    Handles all registration logic: partner verification, password hashing, and DB insertion.
    Raises ValueError on business logic failure (e.g., partner auth fail, user exists).
    """
    # 0. Check for existing user (Moved from Router)
    existing_user_res = supabase.table("users").select("user_id").eq("email", user_data.email).execute().data
    if existing_user_res:
        # Throw Python Exception - the Router will catch and translate to HTTP 409
        raise ValueError("USER_EXISTS") 

    # 1. Dad's partner verification (Moved from Router)
    if user_data.mom_or_dad == "dad":
        # Check if the required fields were provided (Router should handle initial Pydantic validation)
        if not user_data.partner_email or not user_data.partner_password:
             raise ValueError("MISSING_PARTNER_CREDENTIALS")
            
        # Authenticate the partner (Mom)
        partner_auth = await authenticate_user_login(
            email=user_data.partner_email, 
            password=user_data.partner_password
        )

        if not partner_auth:
            raise ValueError("PARTNER_AUTH_FAILED")
        
        # Security check: Ensure the partner is a 'mom'
        if partner_auth["role"] != "mom":
            raise ValueError("PARTNER_INVALID_ROLE")
            
        # LINKING SUCCESS: Set the partner_id in the dad's data
        user_data.partner_id = partner_auth["user_id"]


    # 2. Hash the user's password
    hashed_password = hash_password(user_data.password)

    # 3. Prepare data for database insertion
    user_dict = user_data.model_dump(
        exclude={"partner_email", "partner_password"}
    )
    user_dict["password"] = hashed_password # Replace plain password with hash

    # 4. Insert into Supabase
    try:
        response = supabase.table("users").insert(user_dict).execute()

        if not response.data:
            raise Exception("DB_INSERT_FAILED")

        # The service returns the final, clean Pydantic model
        return Users.model_validate(response.data[0])

    except Exception:
        raise Exception("DB_ERROR")

# --- BABY NAME SERVICE FUNCTIONS ---

async def get_babyname_by_user_id(user_id: int) -> Optional[str]:
    """
    Retrieves the baby name, handling the logic for Mom (direct read) and Dad (read via partner_id).
    Raises ValueError if the authenticated user or partner is not found, or if role is invalid.
    """
    
    # 1. Fetch authenticated user's details (we need role and partner_id)
    user_response = supabase.table("users").select("role, babyname, partner_id").eq("user_id", user_id).single().execute()
    user = user_response.data

    if not user:
        raise ValueError("USER_NOT_FOUND")

    role = user.get("role")
    
    # 2. Case 1: Mom (direct read)
    if role == "mom":
        return user.get("babyname")

    # 3. Case 2: Dad (read via partner link)
    elif role == "dad":
        partner_id = user.get("partner_id")
        
        if not partner_id:
            raise ValueError("DAD_NOT_LINKED")
            
        # Fetch the Mom's record using the partner_id
        mom_response = supabase.table("users").select("babyname").eq("user_id", partner_id).single().execute()
        mom = mom_response.data
        
        if not mom:
            raise ValueError("LINKED_PARTNER_NOT_FOUND")
            
        return mom.get("babyname")

    # 4. Fallback for unexpected roles
    raise ValueError("INVALID_USER_ROLE")


async def set_babyname_by_user_id(user_id: int, update: BabyNameUpdate) -> None:
    """
    Updates the baby name for the user, but only if the user is a 'mom'.
    Raises ValueError on authorization failure.
    """
    
    # 1. Fetch role to check authorization
    user_response = supabase.table("users").select("role").eq("user_id", user_id).single().execute()
    user = user_response.data

    if not user or user.get("role") != "mom":
        # Deny access if not found or not a mom
        raise ValueError("FORBIDDEN_MOM_ONLY")

    # 2. Update the babyname field
    supabase.table("users").update({"babyname": update.babyname}).eq("user_id", user_id).execute()
    
    # Note: No return value needed for successful update.


async def delete_babyname_by_user_id(user_id: int) -> None:
    """
    Removes the baby name (sets it to NULL), but only if the user is a 'mom'.
    Raises ValueError on authorization failure.
    """
    
    # 1. Fetch role to check authorization
    user_response = supabase.table("users").select("role").eq("user_id", user_id).single().execute()
    user = user_response.data

    if not user or user.get("role") != "mom":
        # Deny access if not found or not a mom
        raise ValueError("FORBIDDEN_MOM_ONLY")

    # 2. Update the babyname field to NULL (None in Python)
    supabase.table("users").update({"babyname": None}).eq("user_id", user_id).execute()
    