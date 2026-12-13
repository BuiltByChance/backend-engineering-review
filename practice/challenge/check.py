"""Run in this directory using Python 3.10+."""
import sys
import unittest
if sys.argv[1:] == ["--answer"]:
    import answer as solution
elif sys.argv[1:]:
    raise SystemExit("Usage: python check.py [--answer]")
else:
    import work as solution


import sqlite3
import tempfile
import threading
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from pathlib import Path


class LoanTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.file = Path(tmp.name) / "test.db"
        with closing(self.connect()) as db:
            db.executescript("""
                CREATE TABLE stock(id TEXT PRIMARY KEY, free INTEGER NOT NULL);
                INSERT INTO stock VALUES('A',2),('B',0);
                CREATE TABLE loan(ticket TEXT PRIMARY KEY, book TEXT NOT NULL);
            """)

    def connect(self):
        return sqlite3.connect(self.file, timeout=8)

    def call(self, book, ticket):
        with closing(self.connect()) as db:
            return solution.borrow(db, book, ticket)

    def state(self):
        with closing(self.connect()) as db:
            return db.execute("""
                SELECT (SELECT free FROM stock WHERE id='A'),
                       (SELECT free FROM stock WHERE id='B'), count(*) FROM loan
            """).fetchone()

    def test_success(self):
        self.assertEqual(self.call("A", "first"), 200)
        self.assertEqual(self.state(), (1, 0, 1))

    def test_unknown_and_empty(self):
        self.assertEqual(self.call("Z", "u"), 404)
        self.assertEqual(self.call("B", "v"), 409)
        self.assertEqual(self.state(), (2, 0, 0))

    def test_rollback_on_write_failure(self):
        self.call("A", "first")
        with self.assertRaises(sqlite3.IntegrityError):
            self.call("A", "first")
        self.assertEqual(self.state(), (1, 0, 1))

    def test_competing_connections(self):
        workers = 10
        start = threading.Barrier(workers, timeout=10)

        def one(i):
            start.wait()
            return self.call("A", str(i))

        with ThreadPoolExecutor(max_workers=workers) as pool:
            statuses = sorted(pool.map(one, range(workers)))
        self.assertEqual(statuses, [200]*2 + [409]*(workers-2))
        self.assertEqual(self.state(), (0, 0, 2))


if __name__ == "__main__":
    unittest.main(argv=[sys.argv[0]], verbosity=2)
