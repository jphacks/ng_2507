from pydantic import BaseModel

class BabyNameEntry(BaseModel):
    user_id: int
    baby_name: str

class BabyNameUpdate(BaseModel):
    baby_name: str