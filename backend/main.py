#main.py

from fastapi import FastAPI

app = FastAPI()

# 1. Users Router
from routers.users import user as user_router
app.include_router(user_router)

# 2. Message Router (Unique Name: message_router)
from routers.message import message as message_router
app.include_router(message_router)