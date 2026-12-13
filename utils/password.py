import hashlib, hmac, os

def hash_password(password):
    salt = os.urandom(16)
    digest = hashlib.pbkdf2_hmac('sha256', password.encode(), salt, 100_000)
    return salt.hex() + '$' + digest.hex()

def verify_password(password, stored_hash):
    salt, digest = stored_hash.split('$')
    actual = hashlib.pbkdf2_hmac('sha256', password.encode(), bytes.fromhex(salt), 100_000).hex()
    return hmac.compare_digest(actual, digest)
