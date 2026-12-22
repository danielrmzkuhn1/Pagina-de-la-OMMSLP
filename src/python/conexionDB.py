import mysql.connector
import os
import hash
from datetime import datetime, timedelta

cursor = None

def hacerConsulta(consulta, parametros = None):
    global cursor
    conexion = mysql.connector.connect(
        host="localhost",
        user="root",
        password= os.environ["DB_PASSWORD"],
        database="omm_slp"
    )

    cursor = conexion.cursor()
    cursor.execute(consulta, parametros)
    resultado = cursor.fetchall()
    conexion.commit()
    conexion.close()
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

def agregarCuentaEscuela(datos):
    try:
        consulta = """
                INSERT INTO usuario (nombre, correo, telefono, password_hash, tipo, cct)
                VALUES (%s, %s, %s, %s, "Escuela", %s)
                """
        parametros = (datos["cct"], datos["correo"], datos["telefono"], hash.hash(datos["contrasena"]), datos["cct"])
        hacerConsulta(consulta, parametros)
    except Exception as e:
        print("Ocurrio un error:", e)
        raise Exception(f"No se pudo insertar a la DB: {e}")


def intentarIniciarSesion(correo, contrasena):
    try:
        consulta = """
                SELECT password_hash FROM usuario
                WHERE correo = %s
                """
        parametros = (correo, )
        respuesta = hacerConsulta(consulta, parametros)

        if len(respuesta) == 0 :
            return "Correo innexistente"
        
        elif respuesta[0][0] !=  hash.hash(contrasena): 
            return "Contraseña incorrecta"
        else:
            return "Contraseña correcta"
    except Exception as e:
        print("Ocurrio un error:", e)
        raise Exception(f"No se pudo iniciar sesion: {e}")

def obtenerTipoDeUsuario(correo):
    consulta = "SELECT tipo FROM usuario WHERE correo = %s"
    resultado = hacerConsulta(consulta, (correo,))

    if len(resultado) == 0:
        return None

    return resultado[0][0]

def obtenerCategorias():
    consulta = "SELECT id_categoria, nombre FROM categoria ORDER BY id_categoria"
    return [{"id": i, "nombre": n} for i, n in hacerConsulta(consulta)]

def obtenerResultadosCategoria(id_categoria):
    consulta = """SELECT p.nombre, p.apellidos, e.nombre, puntaje_total FROM aplicacion_examen a
                JOIN participacion part ON part.id_participacion = a.id_participacion
                JOIN participante p ON p.id_participante = part.id_participante
                JOIN escuela e ON e.cct = part.cct
                WHERE part.id_categoria = %s
                """

    return hacerConsulta(consulta, (id_categoria, ))