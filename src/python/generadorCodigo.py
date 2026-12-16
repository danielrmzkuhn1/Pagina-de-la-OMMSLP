import hmac
import hashlib
import random

with open(".claveHash.txt", "r", encoding="utf-8") as f:
    clave = f.read()

def generarCodigo():
    codigo = random.randint(0, 999999)
    return str(codigo)

def hash(codigo):
    return hmac.new(
            clave.encode(),
            codigo.encode(),
            hashlib.sha256
        ).hexdigest()

