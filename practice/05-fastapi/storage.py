from sqlalchemy import CheckConstraint, ForeignKey, create_engine, update, event
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column

class Base(DeclarativeBase):
    pass

class Book(Base):
    __tablename__ = "book"
    __table_args__ = (CheckConstraint("stock >= 0"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    stock: Mapped[int]

class Loan(Base):
    __tablename__ = "loan"
    id: Mapped[int] = mapped_column(primary_key=True)
    book_id: Mapped[int] = mapped_column(ForeignKey("book.id"))
    quantity: Mapped[int]

def initialise(path):
    engine = create_engine("sqlite:///" + str(path), echo=False)
    @event.listens_for(engine, "connect")
    def enable_foreign_keys(connection, _):
        connection.execute("PRAGMA foreign_keys=ON")
    Base.metadata.create_all(engine)
    with Session(engine) as db, db.begin():
        if db.get(Book, 1) is None:
            db.add(Book(id=1, stock=2))
            db.add(Book(id=2, stock=0))
    return engine

def deduct(db, book_id, count):
    change = (update(Book)
              .where(Book.id == book_id, Book.stock >= count)
              .values(stock=Book.stock - count)
              .returning(Book.stock))
    return db.scalar(change)
