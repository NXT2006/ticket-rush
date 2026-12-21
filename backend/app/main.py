from contextlib import asynccontextmanager
from fastapi import FastAPI
from api.healthy import router as health_router
from db import engine

app = FastAPI()
app.include_router(health_router)

@app.get("/")
async def root():
    return {"message": "Hello World!"}

@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        yield
    finally:
        await engine.dispose()   # pool closes when uvicorn stops

app = FastAPI(lifespan=lifespan)