import os
import webbrowser
import requests
import threading
from flask import Flask, request
from google_auth_oauthlib.flow import InstalledAppFlow
from dotenv import load_dotenv

# Carica le variabili dal file .env
load_dotenv()

class SocialAuth:
    def __init__(self):
        # --- DATI LETTI DAL FILE .ENV ---
        self.GOOGLE_CLIENT_ID = os.getenv("GOOGLE_CLIENT_ID")
        self.GOOGLE_CLIENT_SECRET = os.getenv("GOOGLE_CLIENT_SECRET")
        
        self.GITHUB_CLIENT_ID = os.getenv("GITHUB_CLIENT_ID")
        self.GITHUB_CLIENT_SECRET = os.getenv("GITHUB_CLIENT_SECRET")
        
        # Callback per GitHub
        self.GITHUB_REDIRECT_URI = "http://localhost:5000/github_callback"

    # --- GOOGLE AUTH ---
    def login_google(self):
        try:
            # Verifica che le chiavi esistano
            if not self.GOOGLE_CLIENT_ID or not self.GOOGLE_CLIENT_SECRET:
                print("Errore: Chiavi Google non trovate nel file .env")
                return None

            scopes = [
                'openid', 
                'https://www.googleapis.com/auth/userinfo.email', 
                'https://www.googleapis.com/auth/userinfo.profile'
            ]
            
            # CONFIGURAZIONE DINAMICA
            client_config = {
                "installed": {
                    "client_id": self.GOOGLE_CLIENT_ID,
                    "client_secret": self.GOOGLE_CLIENT_SECRET,
                    "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                    "token_uri": "https://oauth2.googleapis.com/token"
                }
            }
            
            flow = InstalledAppFlow.from_client_config(client_config, scopes=scopes)
            credentials = flow.run_local_server(
                port=0, 
                authorization_prompt_message="Accedi col tuo browser..."
            )
            
            info = requests.get(
                f"https://www.googleapis.com/oauth2/v3/userinfo?access_token={credentials.token}"
            ).json()
            
            return {"email": info['email'], "nome": info.get('given_name', 'User')}
            
        except Exception as e:
            print(f"Errore Google: {e}")
            return None

    # --- GITHUB AUTH ---
    def login_github(self, callback_success):
        if not self.GITHUB_CLIENT_ID or not self.GITHUB_CLIENT_SECRET:
            print("Errore: Chiavi GitHub non trovate nel file .env")
            return

        # 1. Apri il browser per l'autorizzazione
        url = f"https://github.com/login/oauth/authorize?client_id={self.GITHUB_CLIENT_ID}&redirect_uri={self.GITHUB_REDIRECT_URI}&scope=user:email"
        webbrowser.open(url)
        
        # 2. Avvia un server Flask temporaneo
        app = Flask(__name__)
        
        @app.route('/github_callback')
        def callback():
            code = request.args.get('code')
            if code:
                # Scambia il codice con il token
                res = requests.post("https://github.com/login/oauth/access_token", data={
                    'client_id': self.GITHUB_CLIENT_ID,
                    'client_secret': self.GITHUB_CLIENT_SECRET,
                    'code': code
                }, headers={'Accept': 'application/json'}).json()
                
                token = res.get('access_token')
                user_data = requests.get(
                    "https://api.github.com/user", 
                    headers={'Authorization': f'token {token}'}
                ).json()
                
                # Restituisce i dati tramite la funzione di callback
                callback_success({
                    "email": user_data.get('email') or user_data.get('login'), 
                    "nome": user_data.get('login')
                })
                return "Accesso GitHub eseguito! Puoi chiudere questa pagina."
            return "Errore durante l'accesso."

        # Esegue il server in un thread separato
        threading.Thread(target=lambda: app.run(port=5000), daemon=True).start()