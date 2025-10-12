# backend/routers/users.py

from fastapi import APIRouter, HTTPException, status, Depends
from models import Users, UserLogin, UserCreate, BabyNameUpdate, UserSafeResponse 
from routers.auth_utils import create_access_token 
from services import users_service 
from datetime import timedelta
from routers.auth_utils import ACCESS_TOKEN_EXPIRE_MINUTES
from routers.auth_utils import get_current_user 

user = APIRouter(prefix="/user", #tags=["User & Auth"]
                 )

@user.post("", response_model=UserSafeResponse, status_code=status.HTTP_201_CREATED, summary="Register a new Mom or Dad user.")
async def create_user(user_data: UserCreate):
    try:
        created_user = await users_service.create_new_user(user_data) 
        return UserSafeResponse.model_validate(created_user)

    except ValueError as e:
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


@user.post("/login", summary="Authenticate a user and issue a JWT.")
async def login_user(login_data: UserLogin):
    
    user_record = await users_service.authenticate_user_login(login_data.email, login_data.password)

    if not user_record:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    
    access_token = create_access_token(
        data={"user_id": user_record["user_id"], "role": user_record["mom_or_dad"]},
        expires_delta=access_token_expires
    )
    
    return {
        "access_token": access_token, 
        "token_type": "bearer",
        "user_id": user_record["user_id"], 
        "role": user_record["mom_or_dad"]
    }


# @user.get("/babyname", summary="Retrieve the baby name for the authenticated couple")
# async def get_babyname(
#     user_id: int = Depends(get_current_user)
# ):
#     try:
#         babyname_str = await users_service.get_babyname_info(user_id)
#         return {"babyname": babyname_str}

#     except ValueError as e:
#         error_detail = str(e)
        
#         if "USER_NOT_FOUND" in error_detail:
#             raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Authenticated user not found.")
#         elif "DAD_NOT_LINKED" in error_detail:
#             raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Dad account is not linked to a partner (Mom).")
#         elif "LINKED_PARTNER_NOT_FOUND" in error_detail:
#             raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Linked partner (Mom) not found.")
#         elif "INVALID_USER_ROLE" in error_detail:
#             raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid user role.")
        
#         raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="An unexpected error occurred during name retrieval.")


# @user.patch("/babyname", status_code=status.HTTP_200_OK, summary="Update the baby name (Mom only)")
# async def set_babyname(update: BabyNameUpdate, user_id: int = Depends(get_current_user)
# ):
    
#     try:
#         await users_service.set_babyname_for_mom(user_id, update)
        
#         return {"status": "success", "message": "Baby name updated."}

#     except ValueError as e:
#         if "FORBIDDEN_MOM_ONLY" in str(e):
#             raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only the Mom can update the baby name.")
        
#         raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Database error during update.")


# @user.delete("/babyname", status_code=status.HTTP_204_NO_CONTENT, summary="Remove the baby name (Mom only)")
# async def delete_babyname(user_id: int = Depends(get_current_user)
# ):
    
#     try:
#         await users_service.delete_babyname_by_user_id(user_id)
#         return

#     except ValueError as e:
#         if "FORBIDDEN_MOM_ONLY" in str(e):
#             raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only the Mom can remove the baby name.")
        
#         raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Database error during deletion.")


# backend/routers/user.py (関連部分)



from models import UserIdRequest, BabyNameUpdate

# --- ROUTER DEFINITION ---
user = APIRouter(
    prefix="/user", 
    tags=["User & Baby Name Management"],
)

# ---------------------------------------------------------------------
# JSONボディ (UserIdRequest) からIDを受け取る
# ---------------------------------------------------------------------

# ---------------------------------------------------------------------
# 1. 赤ちゃん名を取得する (/babyname/retrieve - POST)
# ---------------------------------------------------------------------
@user.post("/babyname/retrieve", summary="Retrieve the baby name for the couple (via JSON ID)")
async def get_babyname(request: UserIdRequest):
    
    user_id = request.user_id 
    
    try:
        babyname_str = await users_service.get_babyname_info(user_id)
        return {"babyname": babyname_str}

    except ValueError as e:
        error_detail = str(e)
        
        if "USER_NOT_FOUND" in error_detail:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Authenticated user not found.")
        elif "DAD_NOT_LINKED" in error_detail:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Dad account is not linked to a partner (Mom).")
        elif "LINKED_PARTNER_NOT_FOUND" in error_detail:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Linked partner (Mom) not found.")
        elif "INVALID_USER_ROLE" in error_detail:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid user role.")

        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, 
                            detail=f"An unexpected service error occurred: {error_detail}")
    
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, 
                            detail=f"An unexpected system error occurred: {e}")


# ---------------------------------------------------------------------
# 2. 赤ちゃん名を更新する (/babyname - PATCH)
# ---------------------------------------------------------------------
@user.patch("/babyname", status_code=status.HTTP_200_OK, summary="Update the baby name (Mom only)")
async def set_babyname(update: BabyNameUpdate):
    
    user_id = update.user_id 
    
    try:
        await users_service.set_babyname_for_mom(user_id, update)
        
        return {"status": "success", "message": "Baby name updated."}

    except ValueError as e:
        error_detail = str(e)
        
        if "USER_NOT_FOUND" in error_detail:
             raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Target user not found.")
        elif "FORBIDDEN_MOM_ONLY" in error_detail:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only the Mom can update the baby name.")
        
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, 
                            detail=f"An unexpected service error occurred during update: {error_detail}")

    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, 
                            detail=f"Database or system error during update: {e}")


# ---------------------------------------------------------------------
# 3. 赤ちゃん名を削除する (/babyname/remove - POST)
# ---------------------------------------------------------------------
@user.post("/babyname/remove", status_code=status.HTTP_200_OK, summary="Remove the baby name (Mom only) ")
async def delete_babyname(request: UserIdRequest):
    
    user_id = request.user_id 
    
    try:
        await users_service.delete_babyname_by_user_id(user_id)
        return {"status": "success", "message": "Baby name removed."} 

    except ValueError as e:
        error_detail = str(e)
        
        if "USER_NOT_FOUND" in error_detail:
             raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Target user not found.")
        elif "FORBIDDEN_MOM_ONLY" in error_detail:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only the Mom can remove the baby name.")
        
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, 
                            detail=f"An unexpected service error occurred during deletion: {error_detail}")

    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, 
                            detail=f"Database or system error during deletion: {e}")