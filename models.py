from sqlalchemy.orm import declarative_base, relationship
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Table
from datetime import datetime

# This base is what all of the models will inherit from
Base = declarative_base()


class Author(Base):

    __tablename__ = "authors"

    id = Column(Integer,primary_key=True)
    name = Column(String,nullable=False)
    bio = Column(Text)
    birth_yr = Column(Integer)
    books = relationship("Book", back_populates="author")

    def __repr__(self):
        return f"{self.name}"

class User(Base):

    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    email = Column(String, nullable=False, unique=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    ratings = relationship("Rating", back_populates="user")
    reviews = relationship("Review", back_populates="user")

class Book(Base):

    __tablename__ = "books"

    id = Column(Integer,primary_key=True)
    title = Column(String, nullable=False)

    # Tells the database about relationship at schema level
    author_id = Column(Integer, ForeignKey("authors.id"), nullable=False)
    
    # relationship keyword gives us a pythonic way to access related objects
    author = relationship("Author", back_populates="books")

    genres = relationship(
        "Genre",
        secondary="book_genres",
        back_populates="books"
    )

    ratings = relationship("Rating", back_populates="book")
    reviews = relationship("Review", back_populates="book")


class Rating(Base):

    __tablename__ = "ratings"

    id = Column(Integer,primary_key=True)
    
    # Store raw user_id foreign key in ratings table
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    # Gives you .user on a ratings object (full user model)
    user = relationship("User", back_populates="ratings")

    # Store raw
    book_id = Column(Integer, ForeignKey("books.id"), nullable=False)
    
    book = relationship("Book", back_populates="ratings")

    rating = Column(Integer,nullable=False)

    timestamp = Column(DateTime, default=datetime.utcnow)


# This table will just store genre names
class Genre(Base):

    __tablename__ = "genres"

    id = Column(Integer,primary_key=True)

    name = Column(String, unique=True, nullable=False)

    # Gives access to all books in this genre
    books = relationship(
        "Book",
        secondary="book_genres",
        back_populates="genres"
    )


# Not a model table - just a raw table that links books to genres (many-to-many)
book_genres = Table(
    "book_genres",
    Base.metadata,
    Column("book_id", Integer, ForeignKey("books.id"), primary_key=True),
    Column("genre_id", Integer, ForeignKey("genres.id"), primary_key=True)
)

class Review(Base):

    __tablename__ = "reviews"

    id = Column(Integer, primary_key=True)
    
    book_id = Column(Integer, ForeignKey("books.id"), nullable=False)

    book = relationship("Book",back_populates="reviews")

    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    user = relationship("User", back_populates="reviews")

    review_text = Column(Text, nullable=False)

    timestamp = Column(DateTime, default=datetime.utcnow)


