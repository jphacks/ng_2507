from fastapi import APIRouter
from routers.supabase_client import supabase

seed = APIRouter()

@seed.post("/seed-users")
async def seed_users():
    # Insert mom
    mom_response = supabase.table("users").insert({
        "user_id": 1,
        "email": "mom@example.com",
        "password": "securepassword",
        "role": "mom",
        "concieved_date": "2025-01-01",
        "expected_delivery_date": "2025-10-01",
        "babyname": "Sakura"
    }).execute()

    # Insert dad
    dad_response = supabase.table("users").insert({
        "user_id": 2,
        "email": "dad@example.com",
        "password": "securepassword",
        "role": "dad",
        "partner_id": 1
    }).execute()

    return {
        "mom": mom_response.data,
        "dad": dad_response.data
    }