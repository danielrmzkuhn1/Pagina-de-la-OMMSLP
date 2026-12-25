import mysql.connector, os
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent.parent / "src" / "python"))

import hash

with open("contrasena.txt", "r", encoding="utf-8") as archivo:
    contrasena = archivo.read()

conexion = mysql.connector.connect(
    host="localhost",
    user="root",
    password= os.environ["DB_PASSWORD"],
    database="omm_slp"
)

consulta = """
        INSERT INTO usuario (nombre, correo, telefono, password_hash, tipo, cct)
        VALUES (%s, %s, %s, %s, "Administrador", %s)
        """

parametros = ("administrador1", "danielrmzkuhn@gmail.com", "4444444444", hash.hash(contrasena), None)


cursor = conexion.cursor()
cursor.execute(consulta, parametros)
conexion.commit()
conexion.close()
