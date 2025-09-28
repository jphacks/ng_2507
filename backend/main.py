from fastapi import FastAPI
from routers.babyname import router as babyname_router

app = FastAPI()
app.include_router(babyname_router)
