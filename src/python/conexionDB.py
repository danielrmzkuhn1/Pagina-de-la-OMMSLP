import mysql.connector
import os 
from datetime import datetime, timedelta

def hacerConsulta(consulta):
    conexion = mysql.connector.connect(
        host="localhost",
        user="root",
        password= os.environ["DB_PASSWORD"],
        database="omm_slp"
    )

    cursor = conexion.cursor()

    cursor.execute(consulta)
    resultado = cursor.fetchall()
    conexion.commit()
    return resultado

def buscarMailVerificacion(correo):
    consulta = f"SELECT codigo FROM verificaciones WHERE correo = \"{correo}\""
    resultado = hacerConsulta(consulta)

    if len(resultado) == 0:
        return "No se han enviado codigos de verificación"
    else:
        return resultado[0][0]

def insertarVerificacion(correo, codigo):
    try:
        consulta = f"INSERT INTO verificaciones (correo, codigo, expiracion, usado) VALUES (\"{correo}\", {codigo}, \"{datetime.now() + timedelta(minutes=10)}\", FALSE)"
        hacerConsulta(consulta)
        return True
    except Exception as e:
        print("Ocurrio un error:", e)
        return False


if insertarVerificacion("hola@gmail.com", 123456):
    print("Se inserto el registro")
print(buscarMailVerificacion("hola@gmail.com"))
