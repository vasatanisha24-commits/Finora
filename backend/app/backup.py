"""Create a consistent, private SQLite snapshot; never overwrite a destination."""
import argparse
import os
import sqlite3
from contextlib import closing
from pathlib import Path


def backup_database(source,destination):
    src=Path(source).resolve(strict=True);dst=Path(destination).resolve()
    if not src.is_file() or src==dst:raise ValueError('Choose a different backup file')
    fd=os.open(dst,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600)
    os.close(fd)
    try:
        with closing(sqlite3.connect(src.as_uri()+'?mode=ro',uri=True,timeout=5)) as live,closing(sqlite3.connect(dst)) as backup:
            live.backup(backup,pages=100)
            result=backup.execute('PRAGMA integrity_check').fetchall()
            if result!=[('ok',)]:raise RuntimeError('Backup integrity check failed')
    except BaseException:
        dst.unlink(missing_ok=True)
        raise
    return dst


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('source');p.add_argument('destination')
    args=p.parse_args()
    print('Backup created:',backup_database(args.source,args.destination))

if __name__=='__main__':main()
