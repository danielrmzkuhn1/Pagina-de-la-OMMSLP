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

def iniciarExamenEnLinea(cct, id_edicion, id_categoria, id_examen, nombre, apellidos):
    """Registra al alumno (si no estaba) con la escuela y el grado del código y marca que empezó el examen.
    Si ya lo había empezado sin enviarlo, lo retoma. Lanza ValueError si ya lo presentó."""
    conexion = conectar()
    try:
        cursor = conexion.cursor(buffered=True)

        cursor.execute("INSERT IGNORE INTO escuela_edicion (cct, id_edicion) VALUES (%s, %s)", (cct, id_edicion))
        # FOR UPDATE evita que dos alumnos con el mismo nombre entren al mismo tiempo y se dupliquen
        cursor.execute("SELECT id_escuela_edicion FROM escuela_edicion WHERE cct = %s AND id_edicion = %s FOR UPDATE", (cct, id_edicion))
        id_escuela_edicion = cursor.fetchone()[0]

        cursor.execute("""
            SELECT p.id_participacion
            FROM participacion p
            JOIN participante a ON a.id_participante = p.id_participante
            WHERE p.cct = %s AND p.id_edicion = %s AND p.id_categoria = %s
              AND a.nombre = %s AND a.apellidos = %s
        """, (cct, id_edicion, id_categoria, nombre, apellidos))
        existente = cursor.fetchone()

        if existente:
            id_participacion = existente[0]

            cursor.execute("SELECT id_aplicacion, estado FROM aplicacion_examen WHERE id_participacion = %s AND id_examen = %s",
                           (id_participacion, id_examen))
            aplicacion = cursor.fetchone()
            if aplicacion:
                if aplicacion[1] != "en_progreso":
                    raise ValueError("Ya presentaste este examen")
                return aplicacion[0]
        else:
            cursor.execute("INSERT INTO participante (nombre, apellidos) VALUES (%s, %s)", (nombre, apellidos))
            cursor.execute("""
                INSERT INTO participacion
                    (id_participante, id_edicion, cct, id_categoria, id_escuela_edicion, medio_registro)
                VALUES (%s, %s, %s, %s, %s, 'En línea')
            """, (cursor.lastrowid, id_edicion, cct, id_categoria, id_escuela_edicion))
            id_participacion = cursor.lastrowid

        cursor.execute("""
            INSERT INTO aplicacion_examen
                (id_participacion, id_examen, modalidad, tipo_datos_recibidos, estado, fecha_inicio)
            VALUES (%s, %s, 'en_linea_escuela', 'respuestas', 'en_progreso', UTC_TIMESTAMP())
        """, (id_participacion, id_examen))
        id_aplicacion = cursor.lastrowid

        conexion.commit()
        return id_aplicacion
    finally:
        conexion.close()  # si no hubo commit, no se guarda nada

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
    #print(respuestas)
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
        puntaje_total = 0
        for id_problema in problemas:
            cursor.execute("SELECT respuesta_correcta, puntaje FROM problema WHERE id_problema = %s", (id_problema, ))
            correcta, puntaje = cursor.fetchone()
            puntaje_obtenido = 0
            if correcta == respuestas.get(id_problema): 
                puntaje_obtenido = puntaje
            cursor.execute(
                "INSERT INTO respuesta (id_aplicacion, id_problema, valor_respuesta, puntaje_obtenido) VALUES (%s, %s, %s, %s)",
                (id_aplicacion, id_problema, respuestas.get(id_problema), puntaje_obtenido)
            )
            puntaje_total+=puntaje_obtenido

        cursor.execute("""
            UPDATE aplicacion_examen SET estado = 'entregada', fecha_entrega = UTC_TIMESTAMP(), puntaje_total = %s
            WHERE id_aplicacion = %s
        """, (puntaje_total, id_aplicacion,))
    
        conexion.commit()
    finally:
        conexion.close()  # si no hubo commit, no se guarda nada