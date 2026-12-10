import json, pandas, os
import mysql.connector

def encontrarZona(municipio): 
    with open("municipiosSLP.json", "r", encoding="utf-8") as archivo:
        zonas = json.load(archivo)

    if municipio in zonas:
        return zonas[municipio]
    else:
        return "Por confirmar"


df = pandas.read_excel("../Datos/DatosEscuelas.xlsx")

conexion = mysql.connector.connect(
    host="localhost",
    user="root",
    password= os.environ["DB_PASSWORD"],
    database="omm_slp"
)

cursor = conexion.cursor()

for _, fila in df.iterrows():
    #print(fila["CCT"], fila["NOMBRE"], fila["SOSTENIMIENTO"], fila["MUNICIPIO"], fila["LOCALIDAD"], fila["NIVEL"])
    consulta = """
        INSERT INTO escuela (cct, nombre, municipio, localidad, sostenimiento, nivel, zona)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
        """
    cursor.execute(consulta, (fila["CCT"], fila["NOMBRE"], fila["MUNICIPIO"], fila["LOCALIDAD"], fila["SOSTENIMIENTO"], fila["NIVEL"], encontrarZona(fila["MUNICIPIO"])))

conexion.commit()
conexion.close()
