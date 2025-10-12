# backend/services/users_service.py

from typing import Optional, Dict, Union
from passlib.context import CryptContext
from models import Users, UserCreate, BabyNameUpdate
from routers.supabase_client import supabase
from postgrest.exceptions import APIError as PostgrestAPIError
import asyncio

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def hash_password(password: str):
    return pwd_context.hash(password)

def _verify_password(plain_password: str, hashed_password: str):
    return pwd_context.verify(plain_password, hashed_password)

async def authenticate_user_login(email: str, password: str) -> Optional[dict]:
    try:
        auth_from_db = supabase.table("users").select("password, user_id, mom_or_dad, partner_id").eq("email", email).single().execute()
        
        user_record = auth_from_db.data
        
        if not user_record:
            return None
        
        if _verify_password(password, user_record["password"]):
            return {
                "user_id": user_record["user_id"], 
                "mom_or_dad": user_record["mom_or_dad"],
                "partner_id": user_record["partner_id"]
            }
        
        return None
        
    except PostgrestAPIError:
        return None
    except Exception:
        return None

async def get_user_by_id(user_id: int) -> Optional[Users]:
    try:
        response = supabase.table("users").select("*").eq("user_id", user_id).single().execute()
        return Users.model_validate(response.data)
    except PostgrestAPIError:
        return None
    except Exception:
        return None

async def create_new_user(user_data: UserCreate) -> Users:
    
    existing_user_res = supabase.table("users").select("count()").eq("email", user_data.email).execute()
    count_value = existing_user_res.data[0]['count']
    if count_value and count_value > 0:
        raise ValueError("USER_EXISTS") 

    partner_id = None
    if user_data.mom_or_dad == "dad":
        if not user_data.partner_email or not user_data.partner_password:
             raise ValueError("MISSING_PARTNER_CREDENTIALS")
            
        partner_auth = await authenticate_user_login(
            email=user_data.partner_email, 
            password=user_data.partner_password
        )

        if not partner_auth:
            raise ValueError("PARTNER_AUTH_FAILED")
        
        if partner_auth["mom_or_dad"] != "mom":
            raise ValueError("PARTNER_INVALID_ROLE")
            
        partner_id = partner_auth["user_id"]
    
    hashed_password = hash_password(user_data.password)

    user_dict = user_data.model_dump(
        exclude={"partner_email", "partner_password", "partner_id"}
    )
    user_dict["password"] = hashed_password
    user_dict["partner_id"] = partner_id 

    try:
        response = supabase.table("users").insert(user_dict).execute()

        if not response.data or not isinstance(response.data, list) or len(response.data) == 0:
            raise Exception("DB_INSERT_FAILED")

        return Users.model_validate(response.data[0])

    except Exception:
        raise Exception("DB_ERROR")


async def get_partner_details(user_id: int) -> Dict[str, Union[int, str]]:
    
    auth_user_res = supabase.table("users").select("partner_id, mom_or_dad, email").eq("user_id", user_id).single().execute()
    auth_user = auth_user_res.data
    
    if not auth_user:
        raise ValueError("USER_NOT_FOUND")

    partner_id = auth_user.get("partner_id")

    if not partner_id:
        raise ValueError("PARTNER_NOT_LINKED")
    
    partner_res = supabase.table("users").select("user_id, email").eq("user_id", partner_id).single().execute()
    partner = partner_res.data
    
    if not partner:
        raise ValueError("PARTNER_ACCOUNT_MISSING")

    return partner


async def get_babyname_info(user_id: int) -> Optional[str]:
    
    user_response = supabase.table("users").select("mom_or_dad, babyname, partner_id").eq("user_id", user_id).single().execute()
    user = user_response.data

    if not user:
        raise ValueError("USER_NOT_FOUND")

    mom_or_dad = user.get("mom_or_dad")
    
    if mom_or_dad == "mom":
        return user.get("babyname")

    elif mom_or_dad == "dad":
        partner_id = user.get("partner_id")
        
        if not partner_id:
            raise ValueError("DAD_NOT_LINKED")
            
        mom_response = supabase.table("users").select("babyname").eq("user_id", partner_id).single().execute()
        mom = mom_response.data
        
        if not mom:
            raise ValueError("LINKED_PARTNER_NOT_FOUND")
            
        return mom.get("babyname")

    raise ValueError("INVALID_USER_ROLE")



async def set_babyname_for_mom(user_id: int, update: BabyNameUpdate) -> None:
    
    try:
        user_response = supabase.table("users").select("mom_or_dad").eq("user_id", user_id).single().execute()
        user = user_response.data
    except PostgrestAPIError:
        raise ValueError("USER_NOT_FOUND") 

    if not user:
        raise ValueError("USER_NOT_FOUND") 

    if user.get("mom_or_dad") != "mom":
        raise ValueError("FORBIDDEN_MOM_ONLY") 

    try:
        supabase.table("users").update({"babyname": update.babyname}).eq("user_id", user_id).execute()
    except PostgrestAPIError as e:
        raise Exception(f"DB_UPDATE_FAILED: {e}")


async def delete_babyname_by_user_id(user_id: int) -> None:
    
    user_response = supabase.table("users").select("mom_or_dad").eq("user_id", user_id).single().execute()
    user = user_response.data

    if not user or user.get("mom_or_dad") != "mom":
        raise ValueError("FORBIDDEN_MOM_ONLY")

    supabase.table("users").update({"babyname": None}).eq("user_id", user_id).execute()