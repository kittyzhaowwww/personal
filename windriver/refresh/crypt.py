#!/usr/bin/env python3
"""Encrypt / decrypt the Wind River dashboard data with the viewer passcode.

The published files (data.enc.json and the snapshot inside index.html) hold only
ciphertext: AES-256-GCM with a key derived from the passcode by PBKDF2-SHA256.
The page decrypts in the browser after the passcode is entered (Web Crypto), so
crawlers and scrapers that fetch the files get nothing readable.

The passcode is read from the WR_DASH_PASSCODE environment variable. It is never
stored in this repository.

    WR_DASH_PASSCODE=... python3 windriver/refresh/crypt.py decrypt   # data.enc.json -> data.json (local only, git-ignored)
    WR_DASH_PASSCODE=... python3 windriver/refresh/crypt.py encrypt   # data.json -> data.enc.json
"""
import base64
import json
import os
import sys

from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

ITERATIONS = 310000
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PLAIN = os.path.join(ROOT, 'data.json')
ENC = os.path.join(ROOT, 'data.enc.json')


def passcode():
    p = os.environ.get('WR_DASH_PASSCODE', '')
    if not p:
        sys.exit('Set WR_DASH_PASSCODE to the dashboard passcode.')
    return p


def _key(pw, salt, iterations=ITERATIONS):
    return PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=salt, iterations=iterations).derive(pw.encode('utf-8'))


def encrypt(obj, pw):
    salt, iv = os.urandom(16), os.urandom(12)
    ct = AESGCM(_key(pw, salt)).encrypt(iv, json.dumps(obj, ensure_ascii=False, separators=(',', ':')).encode('utf-8'), None)
    b = lambda x: base64.b64encode(x).decode('ascii')
    return {'v': 1, 'alg': 'AES-256-GCM', 'kdf': 'PBKDF2-SHA256', 'iter': ITERATIONS, 'salt': b(salt), 'iv': b(iv), 'ct': b(ct)}


def decrypt(env, pw):
    d = lambda k: base64.b64decode(env[k])
    try:
        raw = AESGCM(_key(pw, d('salt'), int(env.get('iter', ITERATIONS)))).decrypt(d('iv'), d('ct'), None)
    except Exception:
        sys.exit('Could not decrypt: wrong passcode or damaged file.')
    return json.loads(raw.decode('utf-8'))


def load_data(pw=None):
    """Plain data.json if present (local working copy), else the decrypted data.enc.json."""
    if os.path.exists(PLAIN):
        return json.load(open(PLAIN, encoding='utf-8'))
    return decrypt(json.load(open(ENC, encoding='utf-8')), pw or passcode())


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else ''
    if cmd == 'decrypt':
        data = decrypt(json.load(open(ENC, encoding='utf-8')), passcode())
        json.dump(data, open(PLAIN, 'w', encoding='utf-8'), indent=2, ensure_ascii=False)
        print('OK: wrote', PLAIN, '(local only; do not commit)')
    elif cmd == 'encrypt':
        json.dump(encrypt(json.load(open(PLAIN, encoding='utf-8')), passcode()), open(ENC, 'w', encoding='utf-8'))
        print('OK: wrote', ENC)
    else:
        sys.exit(__doc__)
