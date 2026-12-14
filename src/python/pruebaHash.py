import hmac
import hashlib
import os

CLAVE_SECRETA = "Hola soy un clave muy secreta"

def crearHash(codigo):
    return hmac.new(
        CLAVE_SECRETA.encode(),
        codigo.encode(),
        hashlib.sha256
    ).hexdigest()

print(crearHash(str(000000)))