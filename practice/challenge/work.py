def borrow(db, book, ticket):
    with db:
        db.execute("UPDATE stock SET free=free-1 WHERE id=?", (book,))
    with db:
        db.execute("INSERT INTO loan(ticket,book) VALUES(?,?)", (ticket, book))
    return 200
