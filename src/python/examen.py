import re
import time
import hmac
from typing import List, Optional
from fastapi import APIRouter, Depends, Header, HTTPException
from pydantic import BaseModel, Field
import conexionDB, hash

router = APIRouter()

DURACION = 3 * 60 * 60  # el token del examen dura 3 horas

class Inicio(BaseModel):
    codigo: str = Field(max_length=20)
    nombre: str = Field(max_length=120)
    apellidos: str = Field(max_length=180)

class Respuesta(BaseModel):
    id_problema: int
    valor: Optional[str] = Field(None, max_length=20)

class Envio(BaseModel):
    respuestas: List[Respuesta] = Field(max_length=200)

def crearToken(id_aplicacion):
    datos = f"{id_aplicacion}.{int(time.time()) + DURACION}"
    return f"{datos}.{hash.hash('examen:' + datos)}"

def aplicacionActual(authorization: str = Header("")):
    """Devuelve la aplicación del examen del token, o responde 401 si no hay un código válido."""
    try:
        id_aplicacion, expira, firma = authorization.removeprefix("Bearer ").split(".")
        esperada = hash.hash(f"examen:{id_aplicacion}.{expira}")
        if hmac.compare_digest(firma.encode(), esperada.encode()) and int(expira) > time.time():
            return int(id_aplicacion)
    except ValueError:
        pass

    raise HTTPException(status_code=401, detail="Necesitas un código para presentar el examen")

@router.post("/examen/iniciar")
def iniciar(datos: Inicio):
    try:
        nombre = " ".join(datos.nombre.split())
        apellidos = " ".join(datos.apellidos.split())
        if not nombre or not apellidos:
            raise ValueError("Escribe tu nombre y apellidos")

        horario = conexionDB.buscarHorarioPorClave(datos.codigo.strip().upper())
        if horario is None:
            raise ValueError("Código no válido")
        if horario["id_categoria"] is None:
            raise ValueError("Este código no tiene un grado asignado. Pide a tu escuela que agende el examen de nuevo")

        examen = conexionDB.buscarExamenDisponible(horario["id_edicion"], horario["id_categoria"])
        if examen is None:
            raise ValueError("Todavía no hay un examen disponible para tu grado")

        id_participacion = conexionDB.buscarParticipacion(
            horario["cct"], horario["id_edicion"], horario["id_categoria"], nombre, apellidos
        )
        if id_participacion is None:
            raise ValueError("No encontramos tu registro. Revisa tu nombre o pide a tu profesor que te registre")

        id_aplicacion = conexionDB.iniciarAplicacion(id_participacion, examen["id"])
        return {"token": crearToken(id_aplicacion), "titulo": examen["titulo"]}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        print("Ocurrio un error:", e)
        raise HTTPException(status_code=500, detail="No se pudo iniciar el examen")

@router.get("/examen/preguntas")
def preguntas(id_aplicacion = Depends(aplicacionActual)):
    try:
        return conexionDB.obtenerPreguntasDeAplicacion(id_aplicacion)
    except ValueError as e:
        raise HTTPException(status_code=409, detail=str(e))
    except Exception as e:
        print("Ocurrio un error:", e)
        raise HTTPException(status_code=500, detail="No se pudo cargar el examen")

@router.post("/examen/enviar")
def enviar(datos: Envio, id_aplicacion = Depends(aplicacionActual)):
    respuestas = {}
    for r in datos.respuestas:
        valor = (r.valor or "").strip()
        if valor and not re.fullmatch(r"-?\d+(\.\d+)?", valor):
            raise HTTPException(status_code=400, detail="Las respuestas deben ser números")
        respuestas[r.id_problema] = valor or None

    try:
        conexionDB.guardarRespuestas(id_aplicacion, respuestas)
        return {"mensaje": "Respuestas recibidas"}
    except ValueError as e:
        raise HTTPException(status_code=409, detail=str(e))
    except Exception as e:
        print("Ocurrio un error:", e)
        raise HTTPException(status_code=500, detail="No se pudieron guardar las respuestas")
