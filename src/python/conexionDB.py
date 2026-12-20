import mysql.connector
import os
import json
import hash
from datetime import datetime, timedelta

cursor = None

def conectar():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password= os.environ["DB_PASSWORD"],
        database="omm_slp"
    )

def hacerConsulta(consulta, parametros = None):
    global cursor
    conexion = conectar()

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

def buscarHorarioPorClave(clave):
    consulta = "SELECT cct, id_edicion, id_categoria FROM horario_examen WHERE clave_acceso = %s"
    resultado = hacerConsulta(consulta, (clave,))

    if len(resultado) == 0:
        return None

    return {"cct": resultado[0][0], "id_edicion": resultado[0][1], "id_categoria": resultado[0][2]}

def buscarExamenDisponible(id_edicion, id_categoria):
    # Las fechas de la base están en UTC
    consulta = """
        SELECT ex.id_examen, ex.titulo
        FROM examen ex
        JOIN etapa e ON e.id_etapa = ex.id_etapa
        JOIN examen_categoria ec ON ec.id_examen = ex.id_examen
        WHERE e.id_edicion = %s AND ec.id_categoria = %s AND ex.estado = 'publicado'
          AND (ex.disponible_desde IS NULL OR ex.disponible_desde <= UTC_TIMESTAMP())
          AND (ex.disponible_hasta IS NULL OR ex.disponible_hasta >= UTC_TIMESTAMP())
        ORDER BY e.fecha_inicio DESC, ex.id_examen DESC
        LIMIT 1
    """
    resultado = hacerConsulta(consulta, (id_edicion, id_categoria))

    if len(resultado) == 0:
        return None

    return {"id": resultado[0][0], "titulo": resultado[0][1]}

def buscarParticipacion(cct, id_edicion, id_categoria, nombre, apellidos):
    consulta = """
        SELECT p.id_participacion
        FROM participacion p
        JOIN participante a ON a.id_participante = p.id_participante
        WHERE p.cct = %s AND p.id_edicion = %s AND p.id_categoria = %s
          AND a.nombre = %s AND a.apellidos = %s
    """
    resultado = hacerConsulta(consulta, (cct, id_edicion, id_categoria, nombre, apellidos))

    if len(resultado) == 0:
        return None

    return resultado[0][0]

def iniciarAplicacion(id_participacion, id_examen):
    """Registra que el alumno empezó el examen. Si ya lo había empezado sin enviarlo, lo retoma."""
    consulta = "SELECT id_aplicacion, estado FROM aplicacion_examen WHERE id_participacion = %s AND id_examen = %s"

    for _ in range(2):
        existente = hacerConsulta(consulta, (id_participacion, id_examen))
        if len(existente) > 0:
            if existente[0][1] != "en_progreso":
                raise ValueError("Ya presentaste este examen")
            return existente[0][0]

        conexion = conectar()
        try:
            cursor = conexion.cursor()
            cursor.execute("""
                INSERT INTO aplicacion_examen
                    (id_participacion, id_examen, modalidad, tipo_datos_recibidos, estado, fecha_inicio)
                VALUES (%s, %s, 'en_linea_escuela', 'respuestas', 'en_progreso', UTC_TIMESTAMP())
            """, (id_participacion, id_examen))
            conexion.commit()
            return cursor.lastrowid
        except mysql.connector.IntegrityError:
            continue  # alguien la creó al mismo tiempo, se vuelve a buscar
        finally:
            conexion.close()

    raise Exception("No se pudo iniciar el examen")

def obtenerPreguntasDeAplicacion(id_aplicacion):
    consulta = """
        SELECT ex.id_examen, ex.titulo, a.estado
        FROM aplicacion_examen a
        JOIN examen ex ON ex.id_examen = a.id_examen
        WHERE a.id_aplicacion = %s
    """
    resultado = hacerConsulta(consulta, (id_aplicacion,))

    if len(resultado) == 0 or resultado[0][2] != "en_progreso":
        raise ValueError("Este examen ya fue enviado")

    id_examen, titulo = resultado[0][0], resultado[0][1]
    consulta = "SELECT id_problema, contenido_editor FROM problema WHERE id_examen = %s ORDER BY orden"
    preguntas = [{"id": i, "enunciado": json.loads(c)["enunciado"]}
                 for i, c in hacerConsulta(consulta, (id_examen,))]

    return {"titulo": titulo, "preguntas": preguntas}

def guardarRespuestas(id_aplicacion, respuestas):
    """respuestas: diccionario {id_problema: valor o None}. Guarda todo o nada."""
    conexion = conectar()
    try:
        cursor = conexion.cursor(buffered=True)

        # FOR UPDATE evita que se envíe dos veces el mismo examen
        cursor.execute("SELECT id_examen, estado FROM aplicacion_examen WHERE id_aplicacion = %s FOR UPDATE", (id_aplicacion,))
        fila = cursor.fetchone()
        if fila is None or fila[1] != "en_progreso":
            raise ValueError("Este examen ya fue enviado")

        cursor.execute("SELECT id_problema FROM problema WHERE id_examen = %s", (fila[0],))
        problemas = {r[0] for r in cursor.fetchall()}
        if not set(respuestas).issubset(problemas):
            raise ValueError("Las respuestas no corresponden a este examen")

        # Se guarda una fila por pregunta; las que quedaron en blanco van como NULL
        for id_problema in problemas:
            cursor.execute(
                "INSERT INTO respuesta (id_aplicacion, id_problema, valor_respuesta) VALUES (%s, %s, %s)",
                (id_aplicacion, id_problema, respuestas.get(id_problema))
            )

        cursor.execute("""
            UPDATE aplicacion_examen SET estado = 'entregada', fecha_entrega = UTC_TIMESTAMP()
            WHERE id_aplicacion = %s
        """, (id_aplicacion,))

        conexion.commit()
    finally:
        conexion.close()  # si no hubo commit, no se guarda nada