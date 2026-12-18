import time
import hmac
from fastapi import Header, HTTPException
import conexionDB, hash

DURACION = 2 * 60 * 60  # 8 horas

def crearToken(correo):
    id_usuario = conexionDB.obtenerIdUsuario(correo)
    datos = f"{id_usuario}.{int(time.time()) + DURACION}"
    return f"{datos}.{hash.hash('sesion:' + datos)}"

def escuelaActual(authorization: str = Header("")):
    """Devuelve la escuela del token, o responde 401 si no es válido."""
    try:
        id_usuario, expira, firma = authorization.removeprefix("Bearer ").split(".")
        esperada = hash.hash(f"sesion:{id_usuario}.{expira}")
        valido = hmac.compare_digest(firma.encode(), esperada.encode()) and int(expira) > time.time()
    except ValueError:
        valido = False

    if valido:
        escuela = conexionDB.obtenerEscuelaDeUsuario(id_usuario)
        if escuela:
            return escuela

    raise HTTPException(status_code=401, detail="Inicia sesión de nuevo")
