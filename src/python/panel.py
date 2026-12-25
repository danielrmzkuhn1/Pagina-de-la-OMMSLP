from datetime import datetime, timezone
from typing import List
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
import conexionDB
from sesion import escuelaActual

router = APIRouter()

class Alumno(BaseModel):
    nombre: str = Field(max_length=120)
    apellidos: str = Field(max_length=180)
    genero: str
    puntaje: int = Field(ge=0)

class Alumnos(BaseModel):
    id_categoria: int
    alumnos: List[Alumno] = Field(min_length=1, max_length=200)

class Horario(BaseModel):
    id_categoria: int
    fecha_hora: datetime

@router.get("/mi-cuenta")
def miCuenta(escuela = Depends(escuelaActual)):
    return escuela

@router.get("/categorias")
def categorias(escuela = Depends(escuelaActual)):
    return conexionDB.obtenerCategorias()

@router.post("/registrar-alumnos")
def registrarAlumnos(datos: Alumnos, escuela = Depends(escuelaActual)):
    try:
        alumnos = [alumno.model_dump() for alumno in datos.alumnos]
        registrados = conexionDB.registrarAlumnos(escuela["cct"], datos.id_categoria, alumnos, "Registro manual", escuela["id_usuario"])
        return {"registrados": registrados}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        print("Ocurrio un error:", e)
        raise HTTPException(status_code=500, detail="No se pudieron registrar los alumnos")

@router.post("/agendar-horario")
def agendarHorario(datos: Horario, escuela = Depends(escuelaActual)):
    #print(datos, escuela)
    if datos.fecha_hora.tzinfo is None:
        raise HTTPException(status_code=400, detail="La fecha debe incluir zona horaria")
    fecha = datos.fecha_hora.astimezone(timezone.utc).replace(tzinfo=None)
    if fecha <= datetime.now(timezone.utc).replace(tzinfo=None):
        raise HTTPException(status_code=400, detail="Elige una fecha futura")

    try:
        clave = conexionDB.agendarHorario(escuela["cct"], datos.id_categoria, fecha)
        return {"clave": clave}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        print("Ocurrio un error:", e)
        raise HTTPException(status_code=500, detail="No se pudo agendar el examen")

@router.get("/mis-horarios")
def misHorarios(escuela = Depends(escuelaActual)):
    return conexionDB.obtenerHorarios(escuela["cct"])

@router.get("/resultados_grado")
def resultados(id_categoria: int): 
    return conexionDB.obtenerResultadosCategoria(id_categoria)
