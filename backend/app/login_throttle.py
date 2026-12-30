import hashlib
import time

LIMIT=8
WINDOW=300


def throttle_key(username,source):
    return hashlib.sha256((source+'\x00'+username).encode('utf-8')).hexdigest()


def _reserve(db,key,limit,now=None):
    now=int(time.time()) if now is None else now
    with db:
        db.execute('BEGIN IMMEDIATE')
        db.execute('DELETE FROM login_attempts WHERE started_at<=?',(now-WINDOW,))
        current=db.execute('SELECT attempts FROM login_attempts WHERE attempt_key=?',(key,)).fetchone()
        if current and current['attempts']>=limit:return False
        db.execute('INSERT INTO login_attempts(attempt_key,attempts,started_at) VALUES (?,1,?) ON CONFLICT(attempt_key) DO UPDATE SET attempts=attempts+1',(key,now))
    return True


def reserve_attempt(db,username,source,now=None):
    return _reserve(db,throttle_key(username,source),LIMIT,now)


def reserve_source(db,scope,source,limit,now=None):
    # Scope is a server-chosen operation, never user input.
    key=hashlib.sha256(('source\x00'+scope+'\x00'+source).encode('utf-8')).hexdigest()
    return _reserve(db,key,limit,now)
