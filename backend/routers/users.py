from fastapi import APIRouter, HTTPException
from routers.supabase_client import supabase

router = APIRouter(prefix="/user")

