import mysql.connector
import os 
from datetime import datetime, timedelta

conexion = mysql.connector.connect(
    host="localhost",
    user="root",
    password= os.environ["DB_PASSWORD"],
    database="omm_slp"
)

cursor = conexion.cursor()

def hacerConsulta(consulta, parametros = None):
    cursor.execute(consulta, parametros)
    resultado = cursor.fetchall()
    conexion.commit()
    return resultado

def buscarMailVerificacion(correo):
    consulta = "SELECT codigo FROM verificaciones WHERE correo = %s"
    resultado = hacerConsulta(consulta, (correo,))

    if len(resultado) == 0:
        raise Exception("No se han enviado codigos de verificación")
    
    return resultado[0][0]

def insertarVerificacion(correo, codigo):
    try:
        consulta = """
        INSERT INTO verificaciones (correo, codigo, expiracion, usado)
        VALUES (%s, %s, %s, FALSE)
        """

        parametros = (correo, codigo, datetime.now() + timedelta(minutes=10))
        hacerConsulta(consulta, parametros)
    except Exception as e:
        print("Ocurrio un error:", e)
        raise Exception(f"No se pudo insertar a la DB: {e}")

def buscarEscuelaCCT(CCT):
    consulta = "SELECT * FROM escuela WHERE cct = %s"
    resultado = hacerConsulta(consulta, (CCT,))

    columnas = [columna[0] for columna in cursor.description]

    respuesta = dict(zip(columnas, resultado[0]))
    
    return respuesta


# if insertarVerificacion("hola@gmail.com", 123456):
#     print("Se inserto el registro")
# print(buscarMailVerificacion("hola@gmail.com"))