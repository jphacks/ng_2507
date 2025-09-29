from fastapi import FastAPI
from routers.babyname import babyname as babyname_router

app = FastAPI()
app.include_router(babyname_router)

from routers.seed_users import seed
app.include_router(seed)
app