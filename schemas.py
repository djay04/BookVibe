from typing import List
from pydantic import BaseModel

class AuthorOut(BaseModel):
    id: int
    name: str

    class Config:
        orm_mode = True

class GenreOut(BaseModel):
    id: int
    name: str

    class Config:
        orm_mode = True

class UserOut(BaseModel):
    id: int
    email: str

    class Config:
        orm_mode = True

class ReviewOut(BaseModel):
    id: int
    user_id: int
    review_text: str
    user: UserOut

    class Config:
        orm_mode = True

class BookOut(BaseModel):
    id: int
    title: str
    author: AuthorOut
    genres: List[GenreOut]

    class Config:
        orm_mode = True

class BookDetailOut(BaseModel):
    id: int
    title: str
    author: AuthorOut
    genres: List[GenreOut]
    ratings: List[int]
    avg_rating: float
    reviews: List[ReviewOut]

    class Config:
        orm_mode = True

class RatingOut(BaseModel):
    id: int
    user_id: int
    rating: int

    class Config:
        orm_mode = True

class RatingCreate(BaseModel):
    user_id: int
    book_id: int
    rating: int

class ReviewCreate(BaseModel):
    user_id: int
    book_id: int
    review_text: str

class UserCreate(BaseModel):
    email: str

class BookCreate(BaseModel):
    title: str
    author_id: int
    genre_ids: List[int]

class UserProfileOut(BaseModel):
    id: int
    email: str
    reviews: List[str]
    ratings: List[str]

    class Config:
        orm_mode = True
