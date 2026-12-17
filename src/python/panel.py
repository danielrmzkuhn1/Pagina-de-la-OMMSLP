import os
import secrets
from datetime import datetime, timezone
from typing import List
import mysql.connector
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
import conexionDB
from sesion import escuelaActual

router = APIRouter()

class Alumno(BaseModel):
    nombre: str = Field(max_length=120)
    apellidos: str = Field(max_length=180)
    genero: str
    id_categoria: int

class Alumnos(BaseModel):
    alumnos: List[Alumno] = Field(min_length=1, max_length=200)

class Horario(BaseModel):
    fecha_hora: datetime

def conectar():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password=os.environ["DB_PASSWORD"],
        database="omm_slp"
    )

def edicionActual(cursor):
    anio = datetime.now().year
    cursor.execute("INSERT IGNORE INTO edicion (anio) VALUES (%s)", (anio,))
    cursor.execute("SELECT id_edicion FROM edicion WHERE anio = %s", (anio,))
    return cursor.fetchone()[0]

@router.get("/mi-cuenta")
def miCuenta(escuela = Depends(escuelaActual)):
    return escuela

@router.get("/categorias")
def categorias(escuela = Depends(escuelaActual)):
    consulta = "SELECT id_categoria, nombre FROM categoria ORDER BY id_categoria"
    return [{"id": i, "nombre": n} for i, n in conexionDB.hacerConsulta(consulta)]

@router.post("/registrar-alumnos")
def registrarAlumnos(datos: Alumnos, escuela = Depends(escuelaActual)):
    conexion = conectar()
    try:
        cursor = conexion.cursor(buffered=True)
        cct = escuela["cct"]
        id_edicion = edicionActual(cursor)

        cursor.execute("INSERT IGNORE INTO escuela_edicion (cct, id_edicion) VALUES (%s, %s)", (cct, id_edicion))
        # FOR UPDATE evita que dos envíos simultáneos dupliquen alumnos
        cursor.execute("SELECT id_escuela_edicion FROM escuela_edicion WHERE cct = %s AND id_edicion = %s FOR UPDATE", (cct, id_edicion))
        id_escuela_edicion = cursor.fetchone()[0]

        for numero, alumno in enumerate(datos.alumnos, start=1):
            nombre = " ".join(alumno.nombre.split())
            apellidos = " ".join(alumno.apellidos.split())
            if not nombre or not apellidos:
                raise HTTPException(400, f"Alumno {numero}: falta nombre o apellidos")
            if alumno.genero not in ("MASCULINO", "FEMENINO", "OTRO", "NO_ESPECIFICADO"):
                raise HTTPException(400, f"Alumno {numero}: género no válido")
            cursor.execute("SELECT 1 FROM categoria WHERE id_categoria = %s", (alumno.id_categoria,))
            if not cursor.fetchone():
                raise HTTPException(400, f"Alumno {numero}: grado no válido")

            cursor.execute("""
                SELECT 1 FROM participacion p
                JOIN participante a ON a.id_participante = p.id_participante
                WHERE p.cct = %s AND p.id_edicion = %s AND a.nombre = %s AND a.apellidos = %s
            """, (cct, id_edicion, nombre, apellidos))
            if cursor.fetchone():
                raise HTTPException(409, f"Alumno {numero}: {nombre} {apellidos} ya está registrado")

            cursor.execute("INSERT INTO participante (nombre, apellidos, genero) VALUES (%s, %s, %s)",
                           (nombre, apellidos, alumno.genero))
            cursor.execute("""
                INSERT INTO participacion
                    (id_participante, id_edicion, cct, id_categoria, id_escuela_edicion, medio_registro)
                VALUES (%s, %s, %s, %s, %s, 'escuela')
            """, (cursor.lastrowid, id_edicion, cct, alumno.id_categoria, id_escuela_edicion))

        conexion.commit()
        return {"registrados": len(datos.alumnos)}
    finally:
        conexion.close()  # sin commit no se guarda nada

@router.post("/agendar-horario")
def agendarHorario(datos: Horario, escuela = Depends(escuelaActual)):
    if datos.fecha_hora.tzinfo is None:
        raise HTTPException(400, "La fecha debe incluir zona horaria")
    fecha = datos.fecha_hora.astimezone(timezone.utc).replace(tzinfo=None)
    if fecha <= datetime.now(timezone.utc).replace(tzinfo=None):
        raise HTTPException(400, "Elige una fecha futura")

    letras = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"  # sin 0/O ni 1/I
    clave = "".join(secrets.choice(letras) for _ in range(8))

    conexion = conectar()
    try:
        cursor = conexion.cursor(buffered=True)
        cursor.execute("""
            INSERT INTO horario_examen (cct, id_edicion, fecha_hora, clave_acceso)
            VALUES (%s, %s, %s, %s)
        """, (escuela["cct"], edicionActual(cursor), fecha, clave))
        conexion.commit()
    except mysql.connector.IntegrityError:
        raise HTTPException(409, "Ya tienes un examen agendado en ese horario")
    finally:
        conexion.close()
    return {"clave": clave}

@router.get("/mis-horarios")
def misHorarios(escuela = Depends(escuelaActual)):
    consulta = "SELECT fecha_hora, clave_acceso FROM horario_examen WHERE cct = %s ORDER BY fecha_hora"
    return [{"fecha_hora": f.isoformat() + "Z", "clave": c}
            for f, c in conexionDB.hacerConsulta(consulta, (escuela["cct"],))]
