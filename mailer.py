import smtplib
import random
import os
from email.message import EmailMessage
from dotenv import load_dotenv

load_dotenv()

# Prende i dati dal file .env
EMAIL_MITTENTE = os.getenv("EMAIL_USER")
PASSWORD_APP = os.getenv("EMAIL_PASS")" 

def invia_codice_verifica(email_destinatario):
    codice = str(random.randint(100000, 999999))
    
    msg = EmailMessage()
    msg.set_content(f"Il tuo codice di verifica per ANDY23 Vault è: {codice}")
    msg['Subject'] = "Codice di Verifica ANDY23"
    msg['From'] = EMAIL_MITTENTE
    msg['To'] = email_destinatario

    try:
        with smtplib.SMTP_SSL('smtp.gmail.com', 465) as smtp:
            smtp.login(EMAIL_MITTENTE, PASSWORD_APP)
            smtp.send_message(msg)
        return codice # Restituiamo il codice per confrontarlo nell'app
    except Exception as e:
        print(f"Errore invio email: {e}")
        return None