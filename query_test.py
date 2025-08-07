from database import SessionLocal
from models import User, Author, Book, Genre, Rating, Review

db = SessionLocal()

books = db.query(Book).all()

for book in books:
    print(f"{book.id}: {book.title}")

# 1. Fetch the first user and print their email
user = db.query(User).first()
print(f"User: {user.email}")

# 2. Fetch the first book and print its title and author
book = db.query(Book).first()
print(f"Book: {book.title} by {book.author}")

# 3. Print genres associated with that book
print("Genres:")
for genre in book.genres:
    print(f" - {genre.name}")

# 4. Print all ratings for the book
print("Ratings:")
for rating in book.ratings:
    print(f" - {rating.user.email} rated it: {rating.rating}/5")

# 5. Print all reviews for the book
for review in book.reviews:
    print(f" - {review.user.email} wrote: {review.review_text}")
