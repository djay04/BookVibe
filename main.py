from fastapi import FastAPI,APIRouter, Query, HTTPException, Depends
from typing import List
from sqlalchemy.orm import Session
from database import SessionLocal
from models import Book, Author, Genre, Rating, Review, User
from schemas import BookOut, RatingCreate, ReviewCreate,UserCreate,BookCreate,BookDetailOut
import pandas as pd

recommendations_df = pd.read_csv("user_recommendations.csv")

app = FastAPI()
router = APIRouter()
app.include_router(router)

# Dependency to get DB session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.get("/")
def read_root():
    return {"message": "Book Vibe backend is running"}


@router.post("/users",status_code=201)
def create_user(payload: UserCreate, db: Session = Depends(get_db)):

    existing = db.query(User).filter_by(email=payload.email).first()

    if existing:
        raise HTTPException(status_code=400,detail="Email already registered")
    
    user = User(email=payload.email)
    db.add(user)
    db.commit()
    db.refresh(user)

    return {"message": "User created", "user_id": user.id}

@router.post("/books",status_code=201)
def create_book(payload: BookCreate, db: Session = Depends(get_db)):
    author = db.query(Author).filter(Author.id == payload.author_id).first()

    if not author:
        raise HTTPException(status_code=404,detail="Author not found")
    
    genres = db.query(Genre).filter(Genre.id.in_(payload.genre_ids)).all()

    if not genres:
        raise HTTPException(status_code=404,detail="Genres not found")
    
    book = Book(title=payload.title, author_id=payload.author_id,genres=genres)

    db.add(book)
    db.commit()
    db.refresh(book)

    return {"message": "Book Created", "book_id": book.id}

@router.get("/users/{user_id}")
def get_user(user_id: int, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()

    if not user:
        raise HTTPException(status_code=404,detail="User not found")
    
    return user


# GET /search
# Search books by title, author name, or genre name
@router.get("/search", response_model=List[BookOut])
def search_books(q: str = Query(...), db: Session = Depends(get_db)):

    query = (
        db.query(Book)
        .join(Book.author)
        .outerjoin(Book.genres)
        .filter(
            Book.title.ilike(f"%{q}%")
            | Author.name.ilike(f"%{q}%")
            | Genre.name.ilike(f"%{q}%")
        )
        .distinct()
    )

    results = query.all()

    return results
@router.get("/books", response_model=List[BookOut])
# You can uncomment response_model once your BookOut schema is ready and has orm_mode = True
# def get_books(genre: str = Query(None), db: Session = Depends(get_db)) -> List[BookOut]:
def get_books(genre: str = Query(None), db: Session = Depends(get_db)):
    query = db.query(Book)

    if genre:
        query = query.join(Book.genres).filter(Genre.name.ilike(f"%{genre}%"))

    books = query.all()

    return books


@router.get("/books/{book_id}", response_model=BookDetailOut)
def get_book(book_id: int, db: Session = Depends(get_db)):

    # 1. Get the book and join author and genres
    book = db.query(Book).filter(Book.id == book_id).first()

    if not book:
        raise HTTPException(status_code=404, detail="Could not find book")

    # 2. Get ratings
    ratings = db.query(Rating).filter(Rating.book_id == book_id).all()
    rating_values = [r.rating for r in ratings]
    avg_rating = round(sum(rating_values) / len(rating_values), 2) if ratings else 0.0

    # 3. Get reviews and eager-load users
    reviews = (
        db.query(Review)
        .filter(Review.book_id == book.id)
        .join(User)
        .all()
    )

    # 4. Return response using pydantic schema
    return {
        "id": book.id,
        "title": book.title,
        "author": book.author,
        "genres": book.genres,
        "ratings": rating_values,
        "avg_rating": avg_rating,
        "reviews": reviews,
    }


@router.post("/ratings", status_code=201)
def create_rating(payload: RatingCreate, db: Session = Depends(get_db)):
    existing = db.query(Rating).filter_by(
        user_id=payload.user_id,
        book_id=payload.book_id,
    ).first()

    if existing:
        raise HTTPException(status_code=400, detail="User already rated this book")

    new_rating = Rating(
        user_id=payload.user_id,
        book_id=payload.book_id,
        rating=payload.rating,
    )

    db.add(new_rating)
    db.commit()
    db.refresh(new_rating)

    return {"message": "Rating added", "rating_id": new_rating.id}


@router.post("/reviews", status_code=201)
def create_review(payload: ReviewCreate, db: Session = Depends(get_db)):
    existing = db.query(Review).filter_by(
        user_id=payload.user_id,
        book_id=payload.book_id,
    ).first()

    if existing:
        raise HTTPException(status_code=400, detail="User already reviewed this book")

    review = Review(
        user_id=payload.user_id,
        book_id=payload.book_id,
        review_text=payload.review_text,
    )

    db.add(review)
    db.commit()
    db.refresh(review)

    return {"message": "Review added", "review_id": review.id}


@router.get("/recommendations/{user_id}")
def get_recommendations(user_id: int, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    user_recs = recommendations_df[recommendations_df["user_id"] == user_id]

    if user_recs.empty:
        raise HTTPException(status_code=404,detail="No recommendations found for this user")

    recs = user_recs[["book_id","rating"]].to_dict(orient="records")
    return {
        "user_id": user_id,
        "recommendations": [
            {"book_id": rec["book_id"], "predicted_rating": rec["rating"]}
            for rec in recs
        ]
    }


    


