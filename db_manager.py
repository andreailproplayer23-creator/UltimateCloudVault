import sqlite3
import hashlib

def init_db():
    conn = sqlite3.connect("users_data.db")
    cursor = conn.cursor()
    # PRIMARY KEY su email garantisce che non esistano MAI due righe con la stessa mail
    cursor.execute('''CREATE TABLE IF NOT EXISTS users 
                      (email TEXT PRIMARY KEY, nome TEXT, cognome TEXT, password TEXT, tipo_account TEXT)''')
    cursor.execute('''CREATE TABLE IF NOT EXISTS session (id INTEGER PRIMARY KEY, email TEXT, stay_logged INTEGER)''')
    conn.commit()
    conn.close()

def email_esiste(email):
    """Controlla se l'email è già nel sistema (Standard o Social)."""
    conn = sqlite3.connect("users_data.db")
    cursor = conn.cursor()
    cursor.execute("SELECT email FROM users WHERE LOWER(email)=LOWER(?)", (email.strip(),))
    res = cursor.fetchone()
    conn.close()
    return res is not None

def registra_utente(nome, cognome, email, password):
    """Registrazione standard con form."""
    email_clean = email.strip().lower()
    if email_esiste(email_clean):
        return False
        
    conn = sqlite3.connect("users_data.db")
    cursor = conn.cursor()
    pw_hash = hashlib.sha256(password.encode()).hexdigest()
    try:
        cursor.execute("INSERT INTO users VALUES (?, ?, ?, ?, ?)", 
                       (email_clean, nome, cognome, pw_hash, "Standard"))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()

def registra_o_aggiorna_social(nome, email, tipo):
    """Registrazione tramite Google o GitHub."""
    email_clean = email.strip().lower()
    
    # Se l'utente esiste già, non aggiungiamo una nuova riga (evita duplicati)
    if email_esiste(email_clean):
        print(f"Utente {email_clean} già presente. Accesso social consentito.")
        return True 

    conn = sqlite3.connect("users_data.db")
    cursor = conn.cursor()
    try:
        # Se non esiste, lo creiamo come utente Social
        cursor.execute("INSERT INTO users VALUES (?, ?, ?, ?, ?)", 
                       (email_clean, nome, f"{tipo}User", "SOCIAL_AUTH", tipo))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return True # Già gestito dal controllo sopra, ma per sicurezza ritorniamo True
    finally:
        conn.close()

# --- FUNZIONI SESSIONE E LOGIN (Invariate) ---
def salva_sessione(email, stay_logged):
    conn = sqlite3.connect("users_data.db")
    cursor = conn.cursor()
    cursor.execute("DELETE FROM session") 
    cursor.execute("INSERT INTO session (email, stay_logged) VALUES (?, ?)", (email.lower(), 1 if stay_logged else 0))
    conn.commit()
    conn.close()

def recupera_sessione():
    conn = sqlite3.connect("users_data.db")
    cursor = conn.cursor()
    cursor.execute("SELECT email FROM session WHERE stay_logged = 1")
    res = cursor.fetchone()
    conn.close()
    return res[0] if res else None

def cancella_sessione():
    conn = sqlite3.connect("users_data.db")
    cursor = conn.cursor()
    cursor.execute("DELETE FROM session")
    conn.commit()
    conn.close()

def verifica_login(email, password):
    conn = sqlite3.connect("users_data.db")
    cursor = conn.cursor()
    pw_hash = hashlib.sha256(password.encode()).hexdigest()
    cursor.execute("SELECT * FROM users WHERE LOWER(email)=LOWER(?) AND password=? AND tipo_account='Standard'", 
                   (email.strip(), pw_hash))
    res = cursor.fetchone()
    conn.close()
    return res is not None

def ottieni_tipo_account(email):
    conn = sqlite3.connect("users_data.db")
    cursor = conn.cursor()
    cursor.execute("SELECT tipo_account FROM users WHERE LOWER(email) = LOWER(?)", (email.strip(),))
    res = cursor.fetchone()
    conn.close()
    return res[0] if res else None