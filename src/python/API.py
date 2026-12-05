from fastapi import FastAPI, Body
from fastapi.middleware.cors import CORSMiddleware
import correo 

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

codigo = None 
enviado = False 

@app.post("/enviar-correo")
async def enviarCorreo(datos: dict = Body(...)):
    global codigo, enviado
    codigo = correo.enviarCorreo(datos["correo"])
    enviado = True
    return "Correo enviado con exito"

@app.post("/verificar-codigo")
async def verificarCorreo(datos: dict = Body(...)):
    if enviado == False:
        return "No se ha enviado ningun codigo"
    
    global codigo 
    print(codigo, datos["codigo"])
    if(int(datos["codigo"]) == codigo):
        return "codigo correcto"
    else:
        return "codigo incorrecto"