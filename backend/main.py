#main.py

import sys
import os
from fastapi import FastAPI

app = FastAPI()

# 1. Users Router
from routers.users import user as user_router
app.include_router(user_router)

# 2. Converter Router (Unique Name: converter_router)
from routers.converter import converter as converter_router
app.include_router(converter_router)