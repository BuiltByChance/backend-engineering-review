def borrow(db, book, ticket):
    with db:
        update = db.execute(
            "UPDATE stock SET free=free-1 WHERE id=? AND free>0", (book,)
        )
        if update.rowcount != 1:
            exists = db.execute("SELECT 1 FROM stock WHERE id=?", (book,)).fetchone()
            return 409 if exists else 404
        db.execute("INSERT INTO loan(ticket,book) VALUES(?,?)", (ticket, book))
        return 200
