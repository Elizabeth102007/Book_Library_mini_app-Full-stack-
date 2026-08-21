from typing import Annotated, Optional
from contextlib import asynccontextmanager
from database import engine , get_session
from dotenv import load_dotenv
from models import Book, BookCreate, BookRead, BookUpdate
from fastapi.middleware.cors import CORSMiddleware
from fastapi import Depends, FastAPI, HTTPException, Query, status
from fastapi.security import APIKeyHeader
from sqlmodel import SQLModel, Session, select

import os
load_dotenv()

API_KEY = os.getenv("BOOK_API_KEY")
api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)


def validate_api_key(x_api_key: str | None = Depends(api_key_header)):
    if x_api_key != API_KEY:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid API key",
        )
SessionDep = Annotated[Session, Depends(get_session)]

def create_db():
    SQLModel.metadata.create_all(engine)

@asynccontextmanager
async def lifespan(app:FastAPI):
    create_db()
    yield

app = FastAPI(lifespan=lifespan, dependencies=[Depends(validate_api_key)])


def is_isbn_taken(
    session: Session, isbn: str, exclude_book_id: Optional[int] = None
) -> bool:
    # Checks if an ISBN already exists in PostgreSQL
    statement = select(Book).where(Book.isbn == isbn)
    if exclude_book_id is not None:
        statement = statement.where(Book.id != exclude_book_id)

    existing_book = session.exec(statement).first()
    return existing_book is not None

app.add_middleware(CORSMiddleware, 
                   allow_origins=["*"],
                   allow_methods=["*"],
                   allow_credentials=True,
                   allow_headers=["*"])

@app.post("/books", 
          response_model=BookRead, 
          status_code= status.HTTP_201_CREATED)
async def create_book(session: SessionDep, bookcreate: BookCreate):
    # Check for duplicate ISBN in database
    if is_isbn_taken(session, bookcreate.isbn):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Book with ISBN '{bookcreate.isbn}' already exists.",
        )

    db_book = Book.model_validate(bookcreate)
    session.add(db_book)
    session.commit()
    session.refresh(db_book)
    return db_book


@app.get(
    "/books",
    response_model=list[BookRead],
    status_code=status.HTTP_200_OK
)

async def read_books(
    session: SessionDep,
    genre: Optional[str] = None,
    available: Optional[bool] = None,
    author: Optional[str] = None,
    offset: int = 0,
    limit: Annotated[int, Query(le=100)] = 100
):
    statement = select(Book)

    if genre is not None:
        statement = statement.where(Book.genre.ilike(genre))

    if available is not None:
        statement = statement.where(Book.available == available)

    if author is not None:
        statement = statement.where(Book.author.ilike(f"%{author}%"))

    statement = statement.offset(offset).limit(limit)

    books = session.exec(statement).all()
    return books


@app.get("/books/{book_id}", 
         response_model=BookRead, 
         status_code=status.HTTP_200_OK)
async def read_book(book_id: int, session: SessionDep):
    book = session.get(Book, book_id)
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    return book

@app.put(
    "/books/{book_id}",
    response_model=BookRead,
    status_code=status.HTTP_200_OK,
)
async def update_book_put(
    book_id: int, book_in: BookCreate, session: SessionDep
):
    db_book = session.get(Book, book_id)
    if not db_book:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Book not found"
        )

    # Check for duplicate ISBN, excluding current book ID
    if is_isbn_taken(session, book_in.isbn, exclude_book_id=book_id):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Book with ISBN '{book_in.isbn}' already exists.",
        )

    # Overwrite stored data with incoming data
    update_data = book_in.model_dump()
    db_book.sqlmodel_update(update_data)

    session.add(db_book)
    session.commit()
    session.refresh(db_book)
    return db_book


@app.patch(
    "/books/{book_id}",
    response_model=BookRead,
    status_code=status.HTTP_200_OK,
)
async def update_book_patch(
    book_id: int,
    book_in: BookUpdate,
    session: SessionDep,
):
    db_book = session.get(Book, book_id)

    if not db_book:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Book not found",
        )

    # Extract only explicitly provided fields
    update_data = book_in.model_dump(exclude_unset=True)

    # Validate duplicate ISBN only if ISBN is being updated
    if "isbn" in update_data:
        if is_isbn_taken(
            session,
            update_data["isbn"],
            exclude_book_id=book_id,
        ):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Book with ISBN '{update_data['isbn']}' already exists.",
            )

    # Apply the partial update
    db_book.sqlmodel_update(update_data)

    session.add(db_book)
    session.commit()
    session.refresh(db_book)

    return db_book


# DELETE BOOK
@app.delete("/books/{book_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_book(book_id: int, session: SessionDep):
    book = session.get(Book, book_id)
    if not book:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Book not found"
        )
    session.delete(book)
    session.commit()
    return None

