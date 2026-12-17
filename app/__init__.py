"""Flask web layer for the Library Management System.

create_app() builds a fresh app (with its own empty Library).
Tests call create_app() so every test starts with clean data.
"""

import os

from flask import Flask, flash, jsonify, redirect, render_template, request, url_for

from .library import Library, LibraryError

APP_VERSION = os.environ.get("APP_VERSION", "1.0.0")


def create_app(seed: bool = False) -> Flask:
    app = Flask(__name__)
    # Only used to sign the flash messages. Not a real password.
    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-only-not-secret")

    library = Library()
    app.config["LIBRARY"] = library

    if seed:
        library.add_book("Clean Code", "Robert C. Martin")
        library.add_book("The Pragmatic Programmer", "Andrew Hunt")
        library.add_book("Head First Java", "Kathy Sierra")

    # ---------------- web pages ----------------
    @app.get("/")
    def index():
        query = request.args.get("q", "")
        return render_template(
            "index.html",
            books=library.search(query),
            stats=library.stats(),
            query=query,
            version=APP_VERSION,
        )

    @app.post("/books")
    def add_book():
        try:
            book = library.add_book(request.form.get("title"), request.form.get("author"))
            flash(f"Added '{book.title}'.", "success")
        except LibraryError as e:
            flash(str(e), "error")
        return redirect(url_for("index"))

    @app.post("/books/<int:book_id>/issue")
    def issue_book(book_id):
        try:
            book = library.issue_book(book_id, request.form.get("member"))
            flash(f"Issued '{book.title}' to {book.issued_to}.", "success")
        except LibraryError as e:
            flash(str(e), "error")
        return redirect(url_for("index"))

    @app.post("/books/<int:book_id>/return")
    def return_book(book_id):
        try:
            book = library.return_book(book_id)
            flash(f"Returned '{book.title}'.", "success")
        except LibraryError as e:
            flash(str(e), "error")
        return redirect(url_for("index"))

    @app.post("/books/<int:book_id>/delete")
    def delete_book(book_id):
        try:
            library.delete_book(book_id)
            flash("Book deleted.", "success")
        except LibraryError as e:
            flash(str(e), "error")
        return redirect(url_for("index"))

    # ---------------- JSON endpoints ----------------
    @app.get("/health")
    def health():
        return jsonify(status="UP", version=APP_VERSION), 200

    @app.get("/api/books")
    def api_books():
        return jsonify([b.to_dict() for b in library.list_books()])

    @app.get("/api/stats")
    def api_stats():
        return jsonify(library.stats())

    return app
