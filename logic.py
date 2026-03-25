from cryptography.fernet import Fernet
import os

def genera_chiave():
    return Fernet.generate_key()

def salva_password(servizio, username, password, chiave_path):
    with open(chiave_path, "rb") as f:
        key = f.read()
    f_obj = Fernet(key)
    
    dati = f"{servizio} | {username} | {password}\n"
    dati_criptati = f_obj.encrypt(dati.encode())
    
    with open("vault_data.bin", "ab") as f:
        f.write(dati_criptati + b"---END---")

def leggi_tutto(chiave_path):
    if not os.path.exists("vault_data.bin"):
        return "Vault vuoto o file non trovato."
    
    with open(chiave_path, "rb") as f:
        key = f.read()
    f_obj = Fernet(key)
    
    with open("vault_data.bin", "rb") as f:
        contenuto = f.read()
    
    blocchi = contenuto.split(b"---END---")
    risultato = ""
    for blocco in blocchi:
        if blocco:
            try:
                dec = f_obj.decrypt(blocco).decode()
                risultato += dec
            except:
                continue
    return risultato if risultato else "Nessun dato decriptato correttamente."