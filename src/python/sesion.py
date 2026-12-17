import time
import hmac
from fastapi import Header, HTTPException
import conexionDB, hash

DURACION = 8 * 60 * 60  # 8 horas

def crearToken(correo):
    consulta = "SELECT id_usuario FROM usuario WHERE correo = %s"
    id_usuario = conexionDB.hacerConsulta(consulta, (correo,))[0][0]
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
        consulta = """
            SELECT e.cct, e.nombre FROM usuario u
            JOIN escuela e ON e.cct = u.cct
            WHERE u.id_usuario = %s AND u.estado = 'activo'
        """
        resultado = conexionDB.hacerConsulta(consulta, (id_usuario,))
        if resultado:
            return {"cct": resultado[0][0], "nombre": resultado[0][1]}

    raise HTTPException(status_code=401, detail="Inicia sesión de nuevo")
