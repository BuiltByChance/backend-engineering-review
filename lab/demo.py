"""Two readers, one copy. Run with Python 3 and its standard sqlite3 module."""

import sqlite3
import sys
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing, contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Barrier
from typing import NamedTuple


class Request(NamedTuple):
    reader: str
    key: str
    book: int


class SimulatedFailure(Exception):
    """故意打断一次借阅，让测试检查事务是否完整回滚。"""


class KeyConflict(Exception):
    """同一读者用相同请求标识借了另一本书。"""


def connect(path):
    # 显式使用 SQL 控制事务，避免不同 Python 版本自动开启事务。
    mode = {"autocommit": True} if sys.version_info >= (3, 12) else {"isolation_level": None}
    db = sqlite3.connect(path, timeout=5, **mode)
    db.execute("PRAGMA foreign_keys = ON")
    return db


def prepare(path):
    with closing(connect(path)) as db:
        db.executescript("""
            CREATE TABLE books (
                id INTEGER PRIMARY KEY,
                stock INTEGER NOT NULL CHECK (stock >= 0)
            );
            INSERT INTO books VALUES (42, 1), (43, 1);

            CREATE TABLE loans (
                id INTEGER PRIMARY KEY,
                reader TEXT NOT NULL,
                book INTEGER NOT NULL REFERENCES books(id)
            );
            CREATE TABLE receipts (
                reader TEXT NOT NULL,
                request_key TEXT NOT NULL,
                book INTEGER NOT NULL REFERENCES books(id),
                loan_id INTEGER UNIQUE REFERENCES loans(id),
                PRIMARY KEY (reader, request_key)
            );
        """)


@contextmanager
def write_transaction(db):
    db.execute("BEGIN IMMEDIATE")
    try:
        yield
        db.execute("COMMIT")
    except BaseException:
        if db.in_transaction:
            db.execute("ROLLBACK")
        raise


def borrow(path, request, gate=None, fail=False):
    """返回借阅单号。无库存时返回 None，并将这次拒绝也记入回执。"""
    reader, key, book = request
    with closing(connect(path)) as db:
        if gate is not None:
            gate.wait(timeout=10)  # 在申请写事务之前，让两个连接同时就绪。
        with write_transaction(db):
            previous = db.execute(
                "SELECT book, loan_id FROM receipts WHERE reader=? AND request_key=?",
                (reader, key),
            ).fetchone()
            if previous is not None:
                if previous[0] != book:
                    raise KeyConflict(request)
                return previous[1]

            changed = db.execute(
                "UPDATE books SET stock=stock-1 WHERE id=? AND stock>0", (book,)
            ).rowcount
            loan_id = None
            if changed == 1:
                if fail:
                    raise SimulatedFailure
                loan_id = db.execute(
                    "INSERT INTO loans(reader, book) VALUES (?, ?)", (reader, book)
                ).lastrowid
            elif db.execute("SELECT 1 FROM books WHERE id=?", (book,)).fetchone() is None:
                raise LookupError(book)

            db.execute(
                "INSERT INTO receipts(reader, request_key, book, loan_id) VALUES (?, ?, ?, ?)",
                (reader, key, book, loan_id),
            )
            return loan_id


def race(path, first, second):
    gate = Barrier(2)
    with ThreadPoolExecutor(max_workers=2) as pool:
        jobs = [pool.submit(borrow, path, req, gate) for req in (first, second)]
        return [job.result() for job in jobs]


def snapshot(path, book):
    # 每次验证都开新连接，读取已经提交的库存、借阅单数、回执数。
    with closing(connect(path)) as db:
        return db.execute("""
            SELECT stock,
                   (SELECT count(*) FROM loans WHERE book=books.id),
                   (SELECT count(*) FROM receipts WHERE book=books.id)
            FROM books WHERE id=?
        """, (book,)).fetchone()


def check(condition, message):
    if not condition:
        raise AssertionError(message)


def verify(path, book, expected, step, label):
    stock, loans, receipts = actual = snapshot(path, book)
    check(actual == expected, f"book {book}: expected {expected}, got {actual}")
    print(f"{step} PASS  {label:<16} stock={stock} loans={loans} receipts={receipts}")


def run(path):
    prepare(path)
    anna = Request("Anna", "A1", 42)
    bo = Request("Bo", "B1", 42)
    try:
        borrow(path, anna, fail=True)
    except SimulatedFailure:
        verify(path, 42, (1, 0, 0), 1, "rollback")
    else:
        raise AssertionError("failure injection did not run")

    replies = race(path, anna, bo)
    check(replies.count(None) == 1, "expected one accepted and one rejected request")
    winner = anna if replies[0] is not None else bo
    verify(path, 42, (0, 1, 2), 2, f"winner={winner.reader}")

    repeated = [borrow(path, req) for req in (anna, bo)]
    check(repeated == replies, "retry returned a different receipt")
    check(snapshot(path, 42) == (0, 1, 2), "retry modified book 42")
    print("3 PASS  replay           same success and same rejection")

    try:
        borrow(path, winner._replace(book=43))
    except KeyConflict:
        verify(path, 43, (1, 0, 0), 4, "key conflict")
    else:
        raise AssertionError("expected a key conflict")

    new_request = Request("Chen", "C1", 43)
    left, right = race(path, new_request, new_request)
    check(left is not None and left == right, "concurrent retries must agree")
    verify(path, 43, (0, 1, 1), 5, "concurrent retry")


if __name__ == "__main__":
    with TemporaryDirectory(prefix="library-demo-") as folder:
        run(Path(folder) / "loans.sqlite3")
