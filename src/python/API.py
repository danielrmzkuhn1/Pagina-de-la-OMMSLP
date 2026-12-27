from fastapi import FastAPI, Body, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import correo, conexionDB, generadorCodigo, hash
import examen, sesion, panel
from typing import List, Optional

app = FastAPI()
app.include_router(examen.router)
app.include_router(panel.router)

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

@app.post("/enviar-correo")
async def enviarCorreo(datos: dict = Body(...)):
    try:
        codigo = generadorCodigo.generarCodigo()
        conexionDB.insertarVerificacion(datos["correo"], hash.hash(codigo))
        correo.enviarCorreo(datos["correo"], codigo)

    except Exception as e:
        print("Ocurrio un error:", e)
        raise HTTPException(status_code=500, detail="Ya se ha enviado un codigo a este correo")

@app.post("/verificar-codigo")
async def verificarCodigo(datos: dict = Body(...)):
    try:
        codigo = conexionDB.buscarMailVerificacion(datos["correo"])
        print(hash.hash(datos["codigo"]))
        if(hash.hash(datos["codigo"]) == codigo):
            return "codigo correcto"
        else:
            return "codigo incorrecto"
    except Exception as e:
        print("Ocurrio un error:", e)

@app.post("/encontrar-escuela")
async def encontrarEscuela(datos: dict = Body(...)):
    try:
        escuela = conexionDB.buscarEscuelaCCT(datos["cct"])
        return escuela
    except Exception as e:
        print("Ocurrio un error:", e)

@app.post("/guardar-cuenta")
async def guardarDatosEscuela(datos: dict = Body(...)):
    try:
        conexionDB.agregarCuentaEscuela(datos)
    except Exception as e:
        print("Ocurrio un error:", e)

@app.post("/iniciar-sesion")
async def iniciarSesion(datos: dict = Body(...)):
    try:
        resultado = conexionDB.intentarIniciarSesion(datos["correo"], datos["contrasena"])
        token = None
        tipo = None
        if resultado == "Contraseña correcta":
            token = sesion.crearToken(datos["correo"])
            tipo = conexionDB.obtenerTipoDeUsuario(datos["correo"])
        return {"resultado": resultado, "token": token, "tipo": tipo}
    except Exception as e:
        print("Ocurrio un error:", e)
