from sqlmodel import SQLModel, Field
from typing import Optional
class BookBase(SQLModel):
    title: str = Field(min_length=2, max_length=120)
    author: str = Field(min_length=2, max_length=100)
    isbn: str = Field(min_length=13, max_length=13)
    genre: str = Field(min_length=2, max_length=100)
    publication_year: int = Field(gt=0)
    available: bool = True

class Book(BookBase, table=True):
     id : Optional[int] = Field(default=None, primary_key=True)

class BookCreate(BookBase):
    pass

class BookRead(BookBase):
     id : int

class BookUpdate(SQLModel):
    title: Optional[str] = Field(default=None, min_length=2, max_length=120)
    author: Optional[str] = Field(default=None, min_length=2, max_length=100)
    isbn: Optional[str] = Field(default=None, min_length=13, max_length=13)
    genre: Optional[str] = Field(default=None, min_length=2, max_length=100)
    publication_year: Optional[int] = Field(default=None, gt=0)
    available: Optional[bool] = None

     
     