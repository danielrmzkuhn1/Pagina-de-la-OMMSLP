import hmac
import hashlib
from pathlib import Path

ruta = Path(__file__).parent / ".claveHash.txt"
with open(ruta, "r", encoding="utf-8") as f:
    clave = f.read()

def hash(codigo):
    return hmac.new(
            clave.encode(),
            codigo.encode(),
            hashlib.sha256
        ).hexdigest()