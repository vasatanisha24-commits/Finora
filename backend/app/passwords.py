"""Versioned, salted scrypt password hashes; no plaintext storage."""
import hashlib
import hmac
import secrets
from threading import BoundedSemaphore

# Portable standard-library scrypt configuration; benchmark for production.
N,R,P=2**15,8,3
DKLEN=32
MAXMEM=64*1024*1024
HASH_CAPACITY=BoundedSemaphore(2)
DUMMY_HASH='scrypt-v1$'+'00'*16+'$'+'00'*DKLEN


def _derive(password,salt):
    with HASH_CAPACITY:
        return hashlib.scrypt(password.encode('utf-8'),salt=salt,n=N,r=R,p=P,dklen=DKLEN,maxmem=MAXMEM)


def hash_password(password):
    if not isinstance(password,str) or not 12<=len(password)<=128:
        raise ValueError('Password must contain 12 to 128 characters')
    salt=secrets.token_bytes(16)
    return 'scrypt-v1$'+salt.hex()+'$'+_derive(password,salt).hex()


def verify_password(password,encoded):
    try:
        if not isinstance(password,str) or not 1<=len(password)<=128:
            return False
        version,salt_hex,digest_hex=encoded.split('$')
        salt,digest=bytes.fromhex(salt_hex),bytes.fromhex(digest_hex)
        if version!='scrypt-v1' or len(salt)!=16 or len(digest)!=DKLEN:
            return False
        return hmac.compare_digest(_derive(password,salt),digest)
    except (ValueError,TypeError,AttributeError):
        return False
