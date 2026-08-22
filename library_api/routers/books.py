from typing import Annotated, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlmodel import Session, select

from database import get_session
from models import Book, BookCreate, BookRead, BookUpdate

router = APIRouter()

SessionDep = Annotated[Session, Depends(get_session)]


def is_isbn_taken(
    session: Session, isbn: str, exclude_book_id: Optional[int] = None
) -> bool:
    statement = select(Book).where(Book.isbn == isbn)
    if exclude_book_id is not None:
        statement = statement.where(Book.id != exclude_book_id)

    existing_book = session.exec(statement).first()
    return existing_book is not None


@router.post(
    "/",
    response_model=BookRead,
    status_code=status.HTTP_201_CREATED,
)
async def create_book(session: SessionDep, bookcreate: BookCreate):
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


@router.get(
    "/",
    response_model=list[BookRead],
    status_code=status.HTTP_200_OK,
)
async def read_books(
    session: SessionDep,
    genre: Optional[str] = None,
    available: Optional[bool] = None,
    author: Optional[str] = None,
    offset: int = 0,
    limit: Annotated[int, Query(le=100)] = 100,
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


@router.get(
    "/{book_id}",
    response_model=BookRead,
    status_code=status.HTTP_200_OK,
)
async def read_book(book_id: int, session: SessionDep):
    book = session.get(Book, book_id)
    if not book:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Book not found"
        )
    return book


@router.put(
    "/{book_id}",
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

    if is_isbn_taken(session, book_in.isbn, exclude_book_id=book_id):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Book with ISBN '{book_in.isbn}' already exists.",
        )

    update_data = book_in.model_dump()
    db_book.sqlmodel_update(update_data)

    session.add(db_book)
    session.commit()
    session.refresh(db_book)
    return db_book


@router.patch(
    "/{book_id}",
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

    update_data = book_in.model_dump(exclude_unset=True)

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

    db_book.sqlmodel_update(update_data)

    session.add(db_book)
    session.commit()
    session.refresh(db_book)
    return db_book


@router.delete("/{book_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_book(book_id: int, session: SessionDep):
    book = session.get(Book, book_id)
    if not book:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Book not found"
        )
    session.delete(book)
    session.commit()
    return None