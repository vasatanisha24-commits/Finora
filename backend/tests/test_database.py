from contextlib import closing
from tempfile import TemporaryDirectory
from pathlib import Path
from unittest import TestCase
from app.database import initialize, connect


class DatabaseTests(TestCase):
    def test_schema_is_idempotent_and_persistent(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / 'test.sqlite3'
            initialize(path)
            with closing(connect(path)) as db:
                db.execute("INSERT INTO transactions(direction, amount_minor, category, occurred_on) VALUES ('expense',125,'Food','2026-01-01')")
                db.commit()
            initialize(path)
            with closing(connect(path)) as db:
                self.assertEqual(db.execute('SELECT amount_minor FROM transactions').fetchone()[0], 125)
