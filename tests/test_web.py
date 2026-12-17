"""Tests for the web pages and endpoints, using Flask's built-in test client.

The test client sends fake HTTP requests to the app without starting a server.
"""

import pytest

from app import create_app


@pytest.fixture
def client():
    app = create_app(seed=False)
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client


def add(client, title="Dune", author="Frank Herbert"):
    return client.post("/books", data={"title": title, "author": author}, follow_redirects=True)


def test_health_endpoint_returns_up(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.get_json()["status"] == "UP"


def test_home_page_shows_form_and_title(client):
    response = client.get("/")
    html = response.get_data(as_text=True)
    assert response.status_code == 200
    assert "Library Management System" in html
    assert "Add Book" in html


def test_add_book_through_form_shows_it_in_table(client):
    response = add(client, "Clean Code", "Robert C. Martin")
    html = response.get_data(as_text=True)
    assert response.status_code == 200
    assert "Clean Code" in html
    assert "Added" in html


def test_add_book_with_missing_title_shows_error(client):
    response = add(client, "", "Somebody")
    assert "Title is required" in response.get_data(as_text=True)


def test_issue_and_return_through_web(client):
    add(client)
    issued = client.post("/books/1/issue", data={"member": "Asha"}, follow_redirects=True)
    assert "Issued to Asha" in issued.get_data(as_text=True)

    returned = client.post("/books/1/return", follow_redirects=True)
    html = returned.get_data(as_text=True)
    assert "Returned" in html
    assert "Issued to Asha" not in html


def test_api_books_returns_json_list(client):
    add(client)
    data = client.get("/api/books").get_json()
    assert len(data) == 1
    assert data[0]["title"] == "Dune"
    assert data[0]["available"] is True


def test_search_filters_table(client):
    add(client, "Dune", "Frank Herbert")
    add(client, "Clean Code", "Robert C. Martin")
    html = client.get("/?q=dune").get_data(as_text=True)
    assert "Dune" in html
    assert "Clean Code" not in html


def test_unknown_page_returns_404(client):
    assert client.get("/does-not-exist").status_code == 404


def test_api_stats_counts_books(client):
    add(client)
    data = client.get("/api/stats").get_json()
    assert data == {"total": 1, "issued": 0, "available": 1}
