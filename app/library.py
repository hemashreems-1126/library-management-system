"""Business logic for the Library Management System.

This file has NO Flask code in it. It only knows about books, so it is
easy to unit test and easy to explain:

    Library  ->  keeps a list of Book objects
    Book     ->  id, title, author, and who has borrowed it (if anyone)
"""

from dataclasses import dataclass, asdict
from typing import Optional


class LibraryError(Exception):
    """Raised when an action is not allowed (bad input, book not found, ...)."""


@dataclass
class Book:
    id: int
    title: str
    author: str
    issued_to: Optional[str] = None  # None means the book is on the shelf

    @property
    def is_available(self) -> bool:
        return self.issued_to is None

    def to_dict(self) -> dict:
        data = asdict(self)
        data["available"] = self.is_available
        return data


class Library:
    """Stores books in memory (data resets when the app restarts)."""

    def __init__(self):
        self._books: dict[int, Book] = {}
        self._next_id = 1

    # ---------- add / list / find ----------
    def add_book(self, title: str, author: str) -> Book:
        title = (title or "").strip()
        author = (author or "").strip()
        if not title:
            raise LibraryError("Title is required.")
        if not author:
            raise LibraryError("Author is required.")
        book = Book(id=self._next_id, title=title, author=author)
        self._books[book.id] = book
        self._next_id += 1
        return book

    def list_books(self) -> list[Book]:
        return list(self._books.values())

    def get_book(self, book_id: int) -> Book:
        book = self._books.get(book_id)
        if book is None:
            raise LibraryError(f"Book {book_id} not found.")
        return book

    def search(self, text: str) -> list[Book]:
        text = (text or "").strip().lower()
        if not text:
            return self.list_books()
        return [
            b for b in self._books.values()
            if text in b.title.lower() or text in b.author.lower()
        ]

    # ---------- issue / return / delete ----------
    def issue_book(self, book_id: int, member: str) -> Book:
        member = (member or "").strip()
        if not member:
            raise LibraryError("Member name is required to issue a book.")
        book = self.get_book(book_id)
        if not book.is_available:
            raise LibraryError(f"'{book.title}' is already issued to {book.issued_to}.")
        book.issued_to = member
        return book

    def return_book(self, book_id: int) -> Book:
        book = self.get_book(book_id)
        if book.is_available:
            raise LibraryError(f"'{book.title}' is not issued, so it cannot be returned.")
        # book.issued_to = None
        return book

    def delete_book(self, book_id: int) -> None:
        book = self.get_book(book_id)
        if not book.is_available:
            raise LibraryError("Cannot delete a book that is currently issued.")
        del self._books[book_id]

    # ---------- numbers for the dashboard ----------
    def stats(self) -> dict:
        books = self.list_books()
        issued = sum(1 for b in books if not b.is_available)
        return {"total": len(books), "issued": issued, "available": len(books) - issued}
