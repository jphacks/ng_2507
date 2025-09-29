from fastapi import APIRouter, HTTPException
from models import Users, BabyNameUpdate
from routers.supabase_client import supabase

babyname = APIRouter(prefix="/{user_id}/babyname")


### Endpoints ###

# GET: retrieve baby name for a user
@babyname.get("")
async def get_babyname(user_id: int):
    # Step 1: Fetch user
    user_response = supabase.table("users").select("*").eq("user_id", user_id).single().execute()
    user = user_response.data

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    role = user.get("role")

    if not role:
        raise HTTPException(status_code=400, detail="User role is undefined")

    # Step 2: If mom, return her babyname
    if role == "mom":
        return {"user_id": user_id, "babyname": user.get("babyname")}

    # Step 3: If supporter, fetch mom's babyname via partner_id
    elif role == "dad":
        partner_id = user.get("partner_id")
        if not partner_id:
            raise HTTPException(status_code=404, detail="Supporter has no linked partner")
        mom_response = supabase.table("users").select("babyname").eq("user_id", partner_id).single().execute()
        mom = mom_response.data
        if not mom:
            raise HTTPException(status_code=404, detail="Linked mom not found")
        return {"user_id": partner_id, "babyname": mom.get("babyname")}

    # Step 4: Unknown role
    raise HTTPException(status_code=400, detail=f"Invalid role: {role}")



# PATCH: update baby name for a user
@babyname.patch("")
async def set_babyname(user_id: int, update: BabyNameUpdate):
    user = supabase.table("users").select("*").eq("user_id", user_id).single().execute()
    if user.data["role"] != "mom":
        raise HTTPException(status_code=403, detail="Only moms can set babyname")
    supabase.table("users").update({"babyname": update.babyname}).eq("user_id", user_id).execute()
    return {"status": "babyname set"}



# DELETE: remove baby name entry for a user
@babyname.delete("")
async def delete_babyname(user_id: int):
    user = supabase.table("users").select("*").eq("user_id", user_id).single().execute()
    if user.data["role"] != "mom":
        raise HTTPException(status_code=403, detail="Only moms can delete babyname")
    supabase.table("users").update({"babyname": None}).eq("user_id", user_id).execute()
    return {"status": "babyname deleted"}
