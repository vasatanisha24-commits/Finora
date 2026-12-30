import hashlib
import secrets
import time
from fastapi import Depends,HTTPException
from fastapi.security import HTTPBearer,HTTPAuthorizationCredentials
from .database import get_db

SESSION_SECONDS=3600
security=HTTPBearer(auto_error=False)


def digest_token(token):
    if not isinstance(token,str) or len(token)!=43:
        return None
    try:
        return hashlib.sha256(token.encode('ascii')).hexdigest()
    except UnicodeEncodeError:
        return None


def issue_session(db,owner_id,now=None,verified_hash=None):
    now=int(time.time()) if now is None else now
    token=secrets.token_urlsafe(32)
    with db:
        db.execute('BEGIN IMMEDIATE')
        if verified_hash is not None:
            row=db.execute('SELECT password_hash,is_active FROM accounts WHERE id=?',(owner_id,)).fetchone()
            if not row or not row['is_active'] or row['password_hash']!=verified_hash:return None
        db.execute('DELETE FROM sessions WHERE expires_at<=?',(now,))
        db.execute('INSERT INTO sessions(token_hash,owner_id,expires_at) VALUES (?,?,?)',
                   (digest_token(token),owner_id,now+SESSION_SECONDS))
    return token


def session_owner(db,token,now=None):
    now=int(time.time()) if now is None else now
    digest=digest_token(token)
    if digest is None:return None
    row=db.execute('SELECT a.id,a.username,a.display_name FROM accounts a JOIN sessions s ON a.id=s.owner_id WHERE s.token_hash=? AND s.expires_at>? AND a.is_active=1',(digest,now)).fetchone()
    return dict(row) if row else None


def revoke_session(db,token,owner_id):
    with db:
        db.execute('DELETE FROM sessions WHERE token_hash=? AND owner_id=?',(digest_token(token),owner_id))


def unauthorized():
    return HTTPException(401,'Invalid or expired session',headers={'WWW-Authenticate':'Bearer'})


def get_current_user(credentials: HTTPAuthorizationCredentials | None=Depends(security),db=Depends(get_db)):
    user=session_owner(db,credentials.credentials) if credentials else None
    if user is None:raise unauthorized()
    return user
