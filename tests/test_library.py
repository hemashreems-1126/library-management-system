"""Unit tests for the business logic (app/library.py). No web server needed."""

import pytest

from app.library import Library, LibraryError


@pytest.fixture
def library():
    return Library()


def test_add_book_assigns_id_and_is_available(library):
    book = library.add_book("Clean Code", "Robert C. Martin")
    assert book.id == 1
    assert book.title == "Clean Code"
    assert book.is_available


def test_ids_increase_for_each_new_book(library):
    first = library.add_book("Book A", "Author A")
    second = library.add_book("Book B", "Author B")
    assert second.id == first.id + 1
    assert len(library.list_books()) == 2


def test_add_book_trims_spaces(library):
    book = library.add_book("  Dune  ", "  Frank Herbert ")
    assert book.title == "Dune"
    assert book.author == "Frank Herbert"


@pytest.mark.parametrize("title,author", [("", "Someone"), ("Some title", ""), ("   ", "X")])
def test_add_book_requires_title_and_author(library, title, author):
    with pytest.raises(LibraryError):
        library.add_book(title, author)


def test_issue_book_marks_it_as_issued(library):
    book = library.add_book("Dune", "Frank Herbert")
    library.issue_book(book.id, "Asha")
    assert not book.is_available
    assert book.issued_to == "Asha"


def test_cannot_issue_already_issued_book(library):
    book = library.add_book("Dune", "Frank Herbert")
    library.issue_book(book.id, "Asha")
    with pytest.raises(LibraryError, match="already issued"):
        library.issue_book(book.id, "Ravi")


def test_issue_requires_member_name(library):
    book = library.add_book("Dune", "Frank Herbert")
    with pytest.raises(LibraryError):
        library.issue_book(book.id, "  ")


def test_return_book_makes_it_available_again(library):
    book = library.add_book("Dune", "Frank Herbert")
    library.issue_book(book.id, "Asha")
    library.return_book(book.id)
    assert book.is_available
    assert book.issued_to is None


def test_cannot_return_book_that_is_not_issued(library):
    book = library.add_book("Dune", "Frank Herbert")
    with pytest.raises(LibraryError, match="not issued"):
        library.return_book(book.id)


def test_unknown_book_id_raises_error(library):
    with pytest.raises(LibraryError, match="not found"):
        library.get_book(999)


def test_delete_available_book(library):
    book = library.add_book("Dune", "Frank Herbert")
    library.delete_book(book.id)
    assert library.list_books() == []


def test_cannot_delete_issued_book(library):
    book = library.add_book("Dune", "Frank Herbert")
    library.issue_book(book.id, "Asha")
    with pytest.raises(LibraryError):
        library.delete_book(book.id)


def test_search_by_title_or_author_ignores_case(library):
    library.add_book("Clean Code", "Robert C. Martin")
    library.add_book("Dune", "Frank Herbert")
    assert [b.title for b in library.search("dune")] == ["Dune"]
    assert [b.title for b in library.search("MARTIN")] == ["Clean Code"]
    assert len(library.search("")) == 2


def test_stats_counts_issued_and_available(library):
    a = library.add_book("A", "X")
    library.add_book("B", "Y")
    library.issue_book(a.id, "Asha")
    assert library.stats() == {"total": 2, "issued": 1, "available": 1}
