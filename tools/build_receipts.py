#!/usr/bin/env python3
"""Encrypts the receipts/expenses list for the app.
Usage: python3 tools/build_receipts.py items.json PASSPHRASE
items.json = JSON array of objects:
  id, label, from, subject, date (ISO)              – required
  amount (number, ILS, positive) or null            – total of the document
  cur ("ILS"/"USD"/...), cat (expense category), kind ("income"/"expense"),
  dup (true = same payment already counted by another document), checked (true = amount was looked for)
Writes receipts.enc (AES-256-GCM, key = PBKDF2-SHA256(passphrase, salt, 200000)).
"""
import json, os, sys, base64, datetime
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes

KEYS = ('id', 'label', 'from', 'subject', 'date', 'amount', 'cur', 'cat', 'kind', 'dup', 'checked')
src, pw = sys.argv[1], sys.argv[2]
items = json.load(open(src, encoding='utf-8'))
seen, clean = set(), []
for x in items:
    if not x.get('id') or x['id'] in seen:
        continue
    seen.add(x['id'])
    y = {k: x.get(k) for k in KEYS if x.get(k) not in (None, '')}
    a = y.get('amount')
    if isinstance(a, str):
        try: y['amount'] = float(a.replace('₪', '').replace(',', '').strip())
        except ValueError: y.pop('amount')
    clean.append(y)
clean.sort(key=lambda x: x['date'], reverse=True)
payload = json.dumps({'updated': datetime.datetime.now(datetime.timezone.utc).isoformat(), 'items': clean[:600]}, ensure_ascii=False).encode()
salt, iv = os.urandom(16), os.urandom(12)
key = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=salt, iterations=200000).derive(pw.encode())
ct = AESGCM(key).encrypt(iv, payload, None)
b = lambda v: base64.b64encode(v).decode()
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'receipts.enc')
json.dump({'v': 2, 'salt': b(salt), 'iv': b(iv), 'data': b(ct)}, open(out, 'w'))
with_amt = sum(1 for x in clean[:600] if isinstance(x.get('amount'), (int, float)))
print(f'wrote {len(clean[:600])} items ({with_amt} with amount) to receipts.enc')
