import smtplib
import random
from email.mime.text import MIMEText

remitente = "olimpiadamatematicasslp@gmail.com"
destinatario = "danielrmzkuhn@gmail.com"

codigo = random.randint(0, 999999)
s = str(codigo).zfill(6)
strCodigo = s[:3] + " " + s[3:]

contenido = "Hola este es un correo de verificacion\n"
contenido += "Ingrese el siguiente codigo sin espacios\n"
contenido += strCodigo 

mensaje = MIMEText(contenido)
mensaje["Subject"] = "Prueba de Python"
mensaje["From"] = remitente
mensaje["To"] = destinatario

with open(".contrasenaMail.txt", "r", encoding="utf-8") as f:
    password = f.read()

with smtplib.SMTP_SSL("smtp.gmail.com", 465) as servidor:
    servidor.login(remitente, password)
    servidor.send_message(mensaje)

print("Correo enviado")
print("Ingrese el codigo")
entrada = int(input())

if entrada == codigo:
    print("Codigo correcto")
else:
    print("Codigo incorrecto")