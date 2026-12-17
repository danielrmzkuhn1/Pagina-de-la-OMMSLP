import hmac
import hashlib

with open(".claveHash.txt", "r", encoding="utf-8") as f:
    clave = f.read()

def hash(codigo):
    return hmac.new(
            clave.encode(),
            codigo.encode(),
            hashlib.sha256
        ).hexdigest()