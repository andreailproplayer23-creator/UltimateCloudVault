import customtkinter as ctk
from tkinter import messagebox, filedialog
import smtplib, random, os, csv
from email.message import EmailMessage
from cryptography.fernet import Fernet
import db_manager 
from social_auth import SocialAuth
auth_social = SocialAuth()
from dotenv import load_dotenv

load_dotenv()

EMAIL_USER = os.getenv("EMAIL_USER")
EMAIL_PASS = os.getenv("EMAIL_PASS")

db_manager.init_db()
ctk.set_appearance_mode("dark")

class PassApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("ANDY23 | ULTIMATE CLOUD VAULT")
        self.geometry("1100x850")
        
        self.chiave_f = None 
        self.codice_generato = None
        self.temp_user = None
        self.pending_stay_logged = False
        
        self.container = ctk.CTkFrame(self, fg_color="transparent")
        self.container.pack(fill="both", expand=True)
        
        session_email = db_manager.recupera_sessione()
        if session_email:
            self.show_main_vault()
        else:
            self.show_welcome()

    def clear_screen(self):
        for widget in self.container.winfo_children(): widget.destroy()

    def invia_otp(self, email_dest):
        self.codice_generato = str(random.randint(100000, 999999))
        
        msg = EmailMessage()
        msg['Subject'] = f"🔑 {self.codice_generato} è il tuo codice di verifica ANDY23"
        msg['From'] = f"ANDY23 SECURITY <{EMAIL_USER}>"
        msg['To'] = email_dest
        msg['Reply-To'] = EMAIL_USER  # Se rispondono, arriva a te
        msg['X-Priority'] = '1 (Highest)' # Priorità massima per consegna istantanea

        # Versione Testo Semplice (per chi non vede l'HTML)
        msg.set_content(f"Il tuo codice di verifica ANDY23 è: {self.codice_generato}\nNon condividere questo codice con nessuno.")

        # --- IL TUO TEMPLATE HTML (Quello di prima) ---
        html_content = f"""
        <html>
            <body style="font-family: 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; background-color: #0f0f0f; color: #ffffff; margin: 0; padding: 0;">
                <div style="max-width: 600px; margin: 20px auto; background-color: #1a1a1a; border: 1px solid #00fbff; border-radius: 15px; overflow: hidden;">
                    <div style="background-color: #00fbff; padding: 20px; text-align: center;">
                        <h1 style="color: #000000; margin: 0; font-family: 'Impact', sans-serif; letter-spacing: 4px;">A N D Y 2 3</h1>
                    </div>
                    <div style="padding: 40px; text-align: center;">
                        <h2 style="color: #ffffff; font-weight: 300;">Verifica Identità</h2>
                        <div style="margin: 30px 0; padding: 20px; background-color: #2b2b2b; border-radius: 10px; border-left: 5px solid #00fbff;">
                            <span style="font-family: 'Courier New', Courier, monospace; font-size: 42px; font-weight: bold; color: #00fbff; letter-spacing: 8px;">
                                {self.codice_generato}
                            </span>
                        </div>
                        <p style="color: #666666; font-size: 12px;">Codice generato dal protocollo di sicurezza ANDY23.</p>
                    </div>
                </div>
            </body>
        </html>
        """
        
        # Aggiungiamo l'HTML come alternativa al testo semplice
        msg.add_alternative(html_content, subtype='html')

        try:
            with smtplib.SMTP_SSL('smtp.gmail.com', 465) as smtp:
                smtp.login(EMAIL_USER, EMAIL_PASS)
                smtp.send_message(msg)
            return "OK"
        except Exception as e:
            print(f"Errore tecnico: {e}")
            return "ERROR"

    def attempt_login(self, em, ps):
        if not em or not ps:
            messagebox.showwarning("Andy23", "Riempi tutti i campi!")
            return
        if db_manager.verifica_login(em, ps):
            res = self.invia_otp(em)
            if res == "OK":
                self.pending_stay_logged = self.stay_logged_var.get()
                messagebox.showinfo("Andy23", f"Codice OTP inviato a {em}")
                self.show_otp_screen(em, "vault")
            else:
                messagebox.showerror("Errore Mail", "Impossibile inviare l'email. Controlla connessione.")
        else:
            messagebox.showerror("Errore", "Credenziali non valide o account non esistente.")

    def handle_social_auth(self, user_data, tipo, mode="login"):
        if user_data:
            email = user_data['email'].lower().strip()
            tipo_esistente = db_manager.ottieni_tipo_account(email)

            # CONTROLLO INCROCIATO
            if tipo_esistente and tipo_esistente != tipo:
                messagebox.showerror("Conflitto Account", 
                    f"Questa email è già associata a un account {tipo_esistente}.\n"
                    f"Per favore, accedi usando {tipo_esistente}.")
                return

            # Se è una registrazione e l'utente esiste già con lo stesso metodo
            if mode == "register" and tipo_esistente == tipo:
                messagebox.showwarning("Andy23", "Account già esistente. Effettua il login.")
                return

            # Se tutto ok, procedi
            db_manager.registra_o_aggiorna_social(user_data['nome'], email, tipo)
            
            if self.invia_otp(email) == "OK":
                self.show_otp_screen(email, "vault")
            else:
                messagebox.showerror("Errore", "Invio OTP fallito.")

    def show_welcome(self):
        self.clear_screen()
        f = ctk.CTkFrame(self.container, corner_radius=20, border_width=2, border_color="#00fbff")
        f.place(relx=0.5, rely=0.5, anchor="center", relwidth=0.4, relheight=0.5)
        ctk.CTkLabel(f, text="A N D Y 2 3", font=("Impact", 60), text_color="#00fbff").pack(pady=30)
        ctk.CTkButton(f, text="ACCEDI", height=50, width=250, fg_color="#00fbff", text_color="black", font=("Roboto", 18, "bold"), command=self.show_login).pack(pady=10)
        ctk.CTkButton(f, text="REGISTRATI", height=50, width=250, fg_color="transparent", border_width=2, border_color="#00fbff", font=("Roboto", 18, "bold"), command=self.show_register).pack(pady=10)

    def show_login(self):
        self.clear_screen()
        f = ctk.CTkFrame(self.container, corner_radius=20)
        f.place(relx=0.5, rely=0.5, anchor="center", relwidth=0.4, relheight=0.85)
        ctk.CTkLabel(f, text="ACCESSO", font=("Impact", 35)).pack(pady=15)
        em = ctk.CTkEntry(f, placeholder_text="Email", width=300, height=45); em.pack(pady=10)
        ps = ctk.CTkEntry(f, placeholder_text="Password", show="*", width=300, height=45); ps.pack(pady=10)
        self.stay_logged_var = ctk.BooleanVar(value=False)
        ctk.CTkCheckBox(f, text="Rimani connesso", variable=self.stay_logged_var).pack(pady=5)
        ctk.CTkButton(f, text="ENTRA", fg_color="#2ecc71", text_color="black", width=300, height=50, command=lambda: self.attempt_login(em.get(), ps.get())).pack(pady=10)
        ctk.CTkButton(f, text="ACCEDI CON GOOGLE", 
                      fg_color="#ffffff", text_color="black", 
                      font=("Roboto", 16, "bold"), height=45, width=300,
                      command=lambda: self.handle_social_auth(auth_social.login_google(), "Google", "login")).pack(pady=10)
        ctk.CTkButton(f, text="ACCEDI CON GITHUB", 
                      fg_color="#24292e", text_color="white", 
                      font=("Roboto", 16, "bold"), height=45, width=300,
                      command=lambda: auth_social.login_github(lambda u: self.after(0, lambda: self.handle_social_auth(u, "GitHub", "login")))).pack(pady=10)
        ctk.CTkButton(f, text="Password dimenticata?", text_color="gray", fg_color="transparent", command=self.forgot_pw).pack()
        ctk.CTkButton(f, text="← Indietro", fg_color="transparent", command=self.show_welcome).pack(pady=5)

    # --- MODIFICATA: BLOCCO DOPPIA REGISTRAZIONE ---
    def show_register(self):
        self.clear_screen()
        f = ctk.CTkFrame(self.container, corner_radius=20); f.place(relx=0.5, rely=0.5, anchor="center", relwidth=0.45, relheight=0.9)
        ctk.CTkLabel(f, text="REGISTRAZIONE", font=("Impact", 35)).pack(pady=15)
        n_frame = ctk.CTkFrame(f, fg_color="transparent"); n_frame.pack(pady=5)
        n_e = ctk.CTkEntry(n_frame, placeholder_text="Nome", width=145); n_e.pack(side="left", padx=5)
        c_e = ctk.CTkEntry(n_frame, placeholder_text="Cognome", width=145); c_e.pack(side="left", padx=5)
        em_e = ctk.CTkEntry(f, placeholder_text="Email", width=300); em_e.pack(pady=5)
        p_e = ctk.CTkEntry(f, placeholder_text="Password", show="*", width=300); p_e.pack(pady=5)
        cp_e = ctk.CTkEntry(f, placeholder_text="Conferma Password", show="*", width=300); cp_e.pack(pady=5)

        def attempt():
            email_pulita = em_e.get().strip().lower()
            if not all([n_e.get(), c_e.get(), email_pulita, p_e.get(), cp_e.get()]):
                messagebox.showwarning("Andy23", "Compila tutti i campi!")
                return
            
            # BLOCCO: Controlla se esiste PRIMA di mandare l'OTP
            if db_manager.email_esiste(email_pulita):
                messagebox.showerror("Account Esistente", "Questa email è già registrata! Prova ad accedere.")
                return

            if p_e.get() != cp_e.get():
                messagebox.showerror("Errore", "Le password non coincidono.")
                return
            
            if self.invia_otp(email_pulita) == "OK":
                messagebox.showinfo("Andy23", "Codice OTP inviato per confermare l'identità.")
                self.temp_user = (n_e.get(), c_e.get(), email_pulita, p_e.get())
                self.show_otp_screen(email_pulita, "reg")
            else:
                messagebox.showerror("Errore", "Errore nell'invio della mail di verifica.")

        ctk.CTkButton(f, text="REGISTRATI ORA", fg_color="#00fbff", text_color="black", width=300, height=45, command=attempt).pack(pady=10)
        ctk.CTkButton(f, text="REGISTRATI CON GOOGLE", 
                      fg_color="#ffffff", text_color="black", 
                      font=("Roboto", 16, "bold"), height=45, width=300,
                      command=lambda: self.handle_social_auth(auth_social.login_google(), "Google", "register")).pack(pady=10)
        ctk.CTkButton(f, text="REGISTRATI CON GITHUB", 
                      fg_color="#24292e", text_color="white", 
                      font=("Roboto", 16, "bold"), height=45, width=300,
                      command=lambda: auth_social.login_github(lambda u: self.after(0, lambda: self.handle_social_auth(u, "GitHub", "register")))).pack(pady=10)
        ctk.CTkButton(f, text="← Indietro", fg_color="transparent", command=self.show_welcome).pack()

    def show_otp_screen(self, email, target):
        self.clear_screen()
        f = ctk.CTkFrame(self.container, corner_radius=20, border_width=2, border_color="#f1c40f")
        f.place(relx=0.5, rely=0.5, anchor="center", relwidth=0.4, relheight=0.4)
        ctk.CTkLabel(f, text="VERIFICA OTP", font=("Impact", 35), text_color="#f1c40f").pack(pady=20)
        otp_e = ctk.CTkEntry(f, placeholder_text="Codice", width=200, height=50, font=("Roboto", 24), justify="center"); otp_e.pack(pady=10)

        def verify():
            if otp_e.get() == self.codice_generato:
                if target == "reg":
                    if db_manager.registra_utente(*self.temp_user):
                        messagebox.showinfo("Successo", "Registrazione completata!")
                        self.show_welcome()
                    else:
                        messagebox.showerror("Errore", "Impossibile completare la registrazione.")
                elif target == "reset": self.show_new_pw(email)
                else: 
                    if self.pending_stay_logged: db_manager.salva_sessione(email, True)
                    self.show_main_vault()
            else: messagebox.showerror("Andy23", "Codice errato!")

        ctk.CTkButton(f, text="CONFERMA", fg_color="#f1c40f", text_color="black", width=200, command=verify).pack(pady=20)

    def show_main_vault(self):
        self.clear_screen()
        header = ctk.CTkFrame(self.container, fg_color="#1a1a1a", height=70)
        header.pack(fill="x", side="top")
        ctk.CTkLabel(header, text="A N D Y 2 3  |  V A U L T", font=("Impact", 30), text_color="#00fbff").pack(side="left", padx=30)
        ctk.CTkButton(header, text="LOGOUT", width=120, height=35, fg_color="#e74c3c", font=("Roboto", 12, "bold"), command=self.logout).pack(side="right", padx=30)
        
        self.tabs = ctk.CTkTabview(self.container, segmented_button_selected_color="#00fbff", segmented_button_unselected_color="#2b2b2b")
        self.tabs.pack(fill="both", expand=True, padx=20, pady=10)
        self.t1 = self.tabs.add("🔐 VAULT"); self.t2 = self.tabs.add("➕ AGGIUNGI"); self.t3 = self.tabs.add("📂 IMPORTA CSV"); self.t4 = self.tabs.add("❌ ELIMINA")
        self.setup_vault(); self.setup_add(); self.setup_import(); self.setup_delete()

    def logout(self):
        if messagebox.askyesno("Logout", "Vuoi uscire e terminare la sessione?"):
            db_manager.cancella_sessione()
            self.show_welcome()

    def refresh_vault(self):
        if not self.chiave_f or not os.path.exists(VAULT_FILE): return
        self.txt.delete("0.0", "end")
        with open(VAULT_FILE, "rb") as f_bin:
            for line in f_bin:
                try:
                    dec = self.chiave_f.decrypt(line.strip()).decode()
                    self.txt.insert("end", dec + "\n")
                except: continue

    def setup_vault(self):
        self.txt = ctk.CTkTextbox(self.t1, font=("Consolas", 15), border_width=1, border_color="#00fbff")
        self.txt.pack(fill="both", expand=True, padx=15, pady=15)
        f = ctk.CTkFrame(self.t1, fg_color="transparent"); f.pack(pady=10)
        def load_k():
            path = filedialog.askopenfilename(filetypes=[("Key", "*.key")])
            if path:
                if self.set_key(path):
                    messagebox.showinfo("Andy23", "Chiave Caricata!")
                    self.refresh_vault()
                else: messagebox.showerror("Errore", "Chiave non valida.")
        ctk.CTkButton(f, text="CARICA CHIAVE (.key)", width=250, command=load_k).pack(side="left", padx=10)

    def setup_add(self):
        f = ctk.CTkFrame(self.t2, fg_color="transparent"); f.place(relx=0.5, rely=0.5, anchor="center")
        s = ctk.CTkEntry(f, placeholder_text="Servizio", width=350); s.pack(pady=10)
        u = ctk.CTkEntry(f, placeholder_text="User", width=350); u.pack(pady=10)
        p = ctk.CTkEntry(f, placeholder_text="Pass", width=350); p.pack(pady=10)
        def save():
            if not self.chiave_f: messagebox.showwarning("Andy23", "Carica la chiave prima!"); return
            if s.get() and u.get() and p.get():
                criptato = self.chiave_f.encrypt(f"{s.get()} | {u.get()} | {p.get()}".encode())
                with open(VAULT_FILE, "ab") as f_bin: f_bin.write(criptato + b"\n")
                messagebox.showinfo("Salvato", "Dati salvati.")
                self.refresh_vault(); self.setup_delete()
        ctk.CTkButton(f, text="SALVA NEL VAULT", fg_color="#2ecc71", text_color="black", command=save).pack(pady=20)

    def setup_import(self):
        def imp():
            if not self.chiave_f: messagebox.showwarning("Andy23", "Carica la chiave prima!"); return
            path = filedialog.askopenfilename(filetypes=[("CSV", "*.csv")])
            if path:
                try:
                    count = 0
                    with open(path, "r") as f_csv:
                        reader = csv.reader(f_csv)
                        for row in reader:
                            if len(row) == 3:
                                c = self.chiave_f.encrypt(f"{row[0]} | {row[1]} | {row[2]}".encode())
                                with open(VAULT_FILE, "ab") as f_bin: f_bin.write(c + b"\n")
                                count += 1
                    messagebox.showinfo("CSV", f"Importate {count} password correttamente!")
                    self.refresh_vault(); self.setup_delete()
                except: messagebox.showerror("Errore", "Errore nel caricamento del file CSV.")
        ctk.CTkButton(self.t3, text="SELEZIONA FILE CSV", command=imp).pack(pady=20)

    def setup_delete(self):
        for widget in self.t4.winfo_children(): widget.destroy()
        opzioni = []; mappa = {}
        if self.chiave_f and os.path.exists(VAULT_FILE):
            with open(VAULT_FILE, "rb") as f:
                for r in f.readlines():
                    try:
                        dec = self.chiave_f.decrypt(r.strip()).decode()
                        opzioni.append(dec); mappa[dec] = r
                    except: continue
        self.pick = ctk.CTkOptionMenu(self.t4, values=opzioni if opzioni else ["Nessun dato"], width=400)
        self.pick.pack(pady=20)
        def del_now():
            sel = self.pick.get()
            if sel in mappa and messagebox.askyesno("Andy23", "Eliminare?"):
                with open(VAULT_FILE, "rb") as f: righe = f.readlines()
                with open(VAULT_FILE, "wb") as f:
                    for r in righe:
                        if r != mappa[sel]: f.write(r)
                messagebox.showinfo("OK", "Rimosso."); self.refresh_vault(); self.setup_delete()
        ctk.CTkButton(self.t4, text="ELIMINA SELEZIONATO", fg_color="#e74c3c", command=del_now).pack(pady=10)

    def forgot_pw(self):
        email = ctk.CTkInputDialog(text="Email di recupero:", title="Recupero").get_input()
        if email and db_manager.email_esiste(email):
            if self.invia_otp(email) == "OK": self.show_otp_screen(email, "reset")
    def show_new_pw(self, email):
        self.clear_screen()
        f = ctk.CTkFrame(self.container); f.place(relx=0.5, rely=0.5, anchor="center")
        p1 = ctk.CTkEntry(f, placeholder_text="Nuova Pass", show="*")
        p1.pack(pady=10)
        def save():
            db_manager.aggiorna_password(email, p1.get())
            messagebox.showinfo("OK", "Aggiornata!"); self.show_welcome()
        ctk.CTkButton(f, text="SALVA", command=save).pack(pady=10)
    def set_key(self, path):
        try:
            with open(path, "rb") as f: key = f.read()
            self.chiave_f = Fernet(key); return True
        except: return False

if __name__ == "__main__":
    app = PassApp(); app.mainloop()