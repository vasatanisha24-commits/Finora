import sqlite3
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from app.database import initialize,connect
from app.backup import backup_database


class BackupTests(TestCase):
    def test_snapshot_and_no_overwrite(self):
        with TemporaryDirectory() as d:
            src=Path(d)/'source.db';dst=Path(d)/'backup.db';initialize(src)
            with closing(connect(src)) as db:
                db.execute("INSERT INTO accounts(username,display_name,password_hash,created_at) VALUES ('sample','Demo','hash',1)");db.commit()
                self.assertEqual(backup_database(src,dst),dst.resolve())
            with closing(sqlite3.connect(dst)) as copy:
                self.assertEqual(copy.execute('SELECT username FROM accounts').fetchone(),('sample',))
                self.assertEqual(copy.execute('PRAGMA integrity_check').fetchone(),('ok',))
            before=dst.read_bytes()
            with self.assertRaises(FileExistsError):backup_database(src,dst)
            self.assertEqual(dst.read_bytes(),before)

    def test_missing_source_never_creates_backup(self):
        with TemporaryDirectory() as d:
            src=Path(d)/'missing.db';dst=Path(d)/'backup.db'
            with self.assertRaises(FileNotFoundError):backup_database(src,dst)
            self.assertFalse(dst.exists())
