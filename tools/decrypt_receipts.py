#!/usr/bin/env python3
"""Prints the decrypted receipts list (JSON) – used by the scheduled job to keep earlier analysis.
Usage: python3 tools/decrypt_receipts.py PASSPHRASE [path/to/receipts.enc] > /tmp/prev.json
Never commit its output."""
import json, sys, base64, os
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes
pw = sys.argv[1]
p = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'receipts.enc')
e = json.load(open(p)); d = lambda k: base64.b64decode(e[k])
key = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=d('salt'), iterations=200000).derive(pw.encode())
print(AESGCM(key).decrypt(d('iv'), d('data'), None).decode())
