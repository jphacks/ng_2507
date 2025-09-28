from fastapi import APIRouter, HTTPException
from models import BabyNameEntry, BabyNameUpdate

router = APIRouter(prefix="/babyname")

# In-memory store
babyname = {}  # key: user_id, value: baby_name


### Endpoints ###

# GET: retrieve baby name for a user
@router.get("/{user_id}")
def get_babyname(user_id: int):
    if user_id not in babyname:
        raise HTTPException(status_code=404, detail="No name found")
    return {"user_id": user_id, "baby_name": babyname[user_id]}

# POST: add a new baby name for a user
@router.post("")
def add_babyname(entry: BabyNameEntry):
    babyname[entry.user_id] = entry.baby_name
    return {"status": "added", "entry": entry}

# PATCH: update baby name for a user
@router.patch("/{user_id}")
def update_babyname(user_id: int, update: BabyNameUpdate):
    if user_id not in babyname:
        raise HTTPException(status_code=404, detail="No name found for this user")
    babyname[user_id] = update.baby_name
    return {"status": "updated", "user_id": user_id, "baby_name": update.baby_name}

# DELETE: remove baby name entry for a user
@router.delete("/{user_id}")
def delete_babyname(user_id: int):
    if user_id not in babyname:
        raise HTTPException(status_code=404, detail="No name found to delete")
    del babyname[user_id]
    return {"status": "deleted", "user_id": user_id}