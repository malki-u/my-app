#!/usr/bin/env python3
"""Encrypts the receipts list for the app.
Usage: python3 tools/build_receipts.py items.json PASSPHRASE
items.json = JSON array of {"id","label","from","subject","date"(ISO), "amount"(optional)}
Writes receipts.enc (AES-256-GCM, key = PBKDF2-SHA256(passphrase, salt, 200000)).
"""
import json, os, sys, base64, datetime
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes

src, pw = sys.argv[1], sys.argv[2]
items = json.load(open(src, encoding='utf-8'))
seen, clean = set(), []
for x in items:
    if not x.get('id') or x['id'] in seen:
        continue
    seen.add(x['id'])
    clean.append({k: x.get(k, '') for k in ('id', 'label', 'from', 'subject', 'date', 'amount')})
clean.sort(key=lambda x: x['date'], reverse=True)
payload = json.dumps({'updated': datetime.datetime.now(datetime.timezone.utc).isoformat(), 'items': clean[:400]}, ensure_ascii=False).encode()
salt, iv = os.urandom(16), os.urandom(12)
key = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=salt, iterations=200000).derive(pw.encode())
ct = AESGCM(key).encrypt(iv, payload, None)
b = lambda v: base64.b64encode(v).decode()
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'receipts.enc')
json.dump({'v': 1, 'salt': b(salt), 'iv': b(iv), 'data': b(ct)}, open(out, 'w'))
print(f'wrote {len(clean[:400])} items to receipts.enc')
