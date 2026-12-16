from fastapi import FastAPI, Body
from fastapi.middleware.cors import CORSMiddleware
import correo, conexionDB, generadorCodigo
from typing import List, Optional

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5500",
        "http://localhost:5500"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

@app.post("/guardar-respuestas")
async def guardar_respuestas(respuestas: List[Optional[int]]):

    print(respuestas)

    return {"mensaje": "Respuestas recibidas"}

@app.post("/enviar-correo")
async def enviarCorreo(datos: dict = Body(...)):
    try:
        codigo = generadorCodigo.generarCodigo()
        conexionDB.insertarVerificacion(datos["correo"], generadorCodigo.hash(codigo))
        correo.enviarCorreo(datos["correo"], codigo)

    except Exception as e:
        print("Ocurrio un error:", e)

@app.post("/verificar-codigo")
async def verificarCorreo(datos: dict = Body(...)):
    try:
        codigo = conexionDB.buscarMailVerificacion(datos["correo"])
        if(generadorCodigo.hash(datos["codigo"]) == codigo):
            return "codigo correcto"
        else:
            return "codigo incorrecto"
    except Exception as e:
        print("Ocurrio un error:", e)

@app.post("/encontrar-escuela")
async def verificarCorreo(datos: dict = Body(...)):
    try:
        escuela = conexionDB.buscarEscuelaCCT(datos["cct"])
        return escuela
    except Exception as e:
        print("Ocurrio un error:", e)