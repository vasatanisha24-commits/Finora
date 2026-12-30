import sqlite3
import time
from fastapi import APIRouter,Depends,HTTPException,Request
from .login_throttle import reserve_attempt,reserve_source
from fastapi.security import HTTPAuthorizationCredentials
from .database import get_db
from .account_schemas import AccountPublic,Credentials,Registration,ProfileUpdate,PasswordChange
from .passwords import DUMMY_HASH,hash_password,verify_password
from .sessions import SESSION_SECONDS,digest_token,get_current_user,issue_session,revoke_session,security,unauthorized

router=APIRouter(prefix='/api/account',tags=['Account'])


@router.post('/register',response_model=AccountPublic,status_code=201)
def register(data:Registration,request:Request,db=Depends(get_db)):
    source=request.client.host if request.client else 'unknown'
    if not reserve_source(db,'register',source,15):
        raise HTTPException(429,'Too many registration attempts',headers={'Retry-After':'300'})
    try:
        with db:
            cursor=db.execute('INSERT INTO accounts(username,display_name,password_hash,created_at) VALUES (?,?,?,?)',
                              (data.username,data.display_name,hash_password(data.password),int(time.time())))
        return {'id':cursor.lastrowid,'username':data.username,'display_name':data.display_name}
    except sqlite3.IntegrityError:
        raise HTTPException(409,'Username is unavailable')


@router.post('/login')
def login(data:Credentials,request:Request,db=Depends(get_db)):
    source=request.client.host if request.client else 'unknown'
    if not reserve_source(db,'login',source,40):
        raise HTTPException(429,'Too many login attempts',headers={'Retry-After':'300'})
    if not reserve_attempt(db,data.username,source):raise HTTPException(429,'Too many login attempts',headers={'Retry-After':'300'})
    row=db.execute('SELECT id,password_hash,is_active FROM accounts WHERE username=?',(data.username,)).fetchone()
    valid=verify_password(data.password,row['password_hash'] if row else DUMMY_HASH)
    if not row or not row['is_active'] or not valid:raise unauthorized()
    token=issue_session(db,row['id'],verified_hash=row['password_hash'])
    if token is None:raise unauthorized()
    return {'access_token':token,'token_type':'bearer','expires_in':SESSION_SECONDS}


@router.get('/me',response_model=AccountPublic)
def profile(user=Depends(get_current_user)):
    return user


@router.post('/logout',status_code=204)
def logout(credentials:HTTPAuthorizationCredentials=Depends(security),user=Depends(get_current_user),db=Depends(get_db)):
    revoke_session(db,credentials.credentials,user['id'])


@router.put('/profile',response_model=AccountPublic)
def update_profile(data:ProfileUpdate,user=Depends(get_current_user),db=Depends(get_db)):
    with db:
        db.execute('UPDATE accounts SET display_name=? WHERE id=?',(data.display_name,user['id']))
    return {**user,'display_name':data.display_name}


@router.post('/password',status_code=204)
def change_password(data:PasswordChange,user=Depends(get_current_user),db=Depends(get_db)):
    if not reserve_source(db,'password',str(user['id']),8):
        raise HTTPException(429,'Too many password attempts',headers={'Retry-After':'300'})
    row=db.execute('SELECT password_hash FROM accounts WHERE id=?',(user['id'],)).fetchone()
    if not row or not verify_password(data.current_password,row['password_hash']):
        raise HTTPException(400,'Current password is incorrect')
    if data.current_password==data.new_password:
        raise HTTPException(400,'Choose a different password')
    new_hash=hash_password(data.new_password)
    with db:
        db.execute('BEGIN IMMEDIATE')
        changed=db.execute('UPDATE accounts SET password_hash=? WHERE id=? AND password_hash=? AND is_active=1',
                           (new_hash,user['id'],row['password_hash'])).rowcount
        if changed!=1:raise HTTPException(409,'Password changed concurrently; sign in again')
        db.execute('DELETE FROM sessions WHERE owner_id=?',(user['id'],))


@router.get('/sessions')
def sessions(user=Depends(get_current_user),db=Depends(get_db)):
    active=db.execute('SELECT count(*) FROM sessions WHERE owner_id=? AND expires_at>?',(user['id'],int(time.time()))).fetchone()[0]
    return {'active_sessions':active}


@router.post('/sessions/revoke-others')
def revoke_others(credentials:HTTPAuthorizationCredentials=Depends(security),user=Depends(get_current_user),db=Depends(get_db)):
    with db:
        removed=db.execute('DELETE FROM sessions WHERE owner_id=? AND token_hash<>? AND expires_at>?',
                           (user['id'],digest_token(credentials.credentials),int(time.time()))).rowcount
    return {'revoked':removed}
