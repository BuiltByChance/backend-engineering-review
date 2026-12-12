from contextlib import asynccontextmanager
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from storage import Book, Loan, initialise, deduct

class Order(BaseModel):
    count: int = Field(strict=True, ge=1, le=3)

def create_app(path="books.db"):
    @asynccontextmanager
    async def lifespan(app):
        app.state.engine = initialise(path)
        try:
            yield
        finally:
            app.state.engine.dispose()

    app = FastAPI(lifespan=lifespan)

    @app.get("/", include_in_schema=False)
    def page():
        return FileResponse(Path(__file__).with_name("index.html"))

    @app.get("/books/{book_id}")
    def show(book_id: int):
        with Session(app.state.engine) as db:
            book = db.get(Book, book_id)
            if book is None:
                raise HTTPException(404, "unknown book")
            return {"id": book.id, "stock": book.stock}

    @app.post("/books/{book_id}/loans", status_code=201)
    def lend(book_id: int, order: Order):
        with Session(app.state.engine) as db, db.begin():
            left = deduct(db, book_id, order.count)
            if left is None:
                if db.get(Book, book_id) is None:
                    raise HTTPException(404, "unknown book")
                raise HTTPException(409, "not enough copies")
            loan = Loan(book_id=book_id, quantity=order.count)
            db.add(loan)
            db.flush()
            result = {"loan": loan.id, "stock": left}
        return result
    return app

app = create_app()
