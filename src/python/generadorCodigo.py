import secrets

def generarCodigo():
    codigo = secrets.randbelow(1000000)
    return str(codigo)

