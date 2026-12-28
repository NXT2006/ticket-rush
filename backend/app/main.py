from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.api.healthy import router as health_router
from app.api.seats import router as seats_router
from app.db import engine

@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        yield
    finally:
        await engine.dispose()   # pool closes when uvicorn stops

# python -m uvicorn app.main:app --reload
app = FastAPI(lifespan=lifespan)
app.include_router(health_router)
app.include_router(seats_router)

@app.get("/")
async def root():
    return {"message": "Hello World!"}
