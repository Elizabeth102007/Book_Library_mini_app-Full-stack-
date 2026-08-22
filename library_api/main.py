from contextlib import asynccontextmanager
import os

from dotenv import load_dotenv
from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import APIKeyHeader
from sqlmodel import SQLModel

from database import engine
from routers import books

load_dotenv()

API_KEY = os.getenv("BOOK_API_KEY")
api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)


def validate_api_key(x_api_key: str | None = Depends(api_key_header)):
    if x_api_key != API_KEY:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid API key",
        )


def create_db():
    SQLModel.metadata.create_all(engine)


@asynccontextmanager
async def lifespan(app: FastAPI):
    create_db()
    yield


app = FastAPI(lifespan=lifespan, dependencies=[Depends(validate_api_key)])

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount the router with prefix and OpenAPI tags
app.include_router(
    books.router,
    prefix="/books",
    tags=["Books"],
)