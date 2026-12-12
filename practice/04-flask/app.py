from flask import Flask, jsonify, request

def validate_count(value):
    return type(value) is int and 1 <= value <= 3

def create_app(start=2):
    app = Flask(__name__)
    books = {1: start, 2: 0}
    loans = []

    @app.get("/books/<int:book_id>")
    def show(book_id):
        if book_id not in books:
            return jsonify(error="not found"), 404
        return jsonify(id=book_id, stock=books[book_id])

    @app.post("/books/<int:book_id>/loans")
    def lend(book_id):
        if book_id not in books:
            return jsonify(error="not found"), 404
        if not request.is_json:
            return jsonify(error="send JSON"), 415
        data = request.get_json(silent=True)
        if not isinstance(data, dict) or not validate_count(data.get("count")):
            return jsonify(error="count must be 1..3"), 400
        if books[book_id] < data["count"]:
            return jsonify(error="not enough copies"), 409
        books[book_id] -= data["count"]
        loans.append((book_id, data["count"]))
        return jsonify(loan=len(loans), id=book_id, stock=books[book_id]), 201

    return app
