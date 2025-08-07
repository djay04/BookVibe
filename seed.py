from database import SessionLocal
from models import User, Author, Book, Genre, Review, Rating
from datetime import datetime

db = SessionLocal()

# 1. Create user
user = User(email="ksaleh2004@gmail.com")
db.add(user)

# 2. Create Author
author = Author(name="J.K. Rowling",bio="British author", birth_yr=1965)
db.add(author)

# 3. Create Book
book = Book(title="Harry Potter and the Philosopher's Stone", author=author)
db.add(book)

# 4. Create Genre
genre = Genre(name="Fantasy")
db.add(genre)

# 5. Link Book to Genre (many-to-many)
book.genres.append(genre) # Magic of SQLAlchemy relationships

# 6. Add Rating
rating = Rating(user=user,book=book,rating=5)
db.add(rating)

# 7. Add Review
review = Review(user=user,book=book,review_text="Loved it!")
db.add(review)

# 8. Commit all changes
db.commit()
print("Seed data inserted!")