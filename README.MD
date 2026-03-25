# 🔐 ANDY23 | ULTIMATE CLOUD VAULT
> **Secure, Modern & Cyberpunk Password Manager** 🚀

[![Python Version](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/)
[![UI Framework](https://img.shields.io/badge/UI-CustomTkinter-black.svg)](https://github.com/TomSchimansky/CustomTkinter)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

---

## 🌟 Visione del Progetto
**Ultimate Cloud Vault** non è il solito gestore di password. È un protocollo di sicurezza avanzato progettato per chi esige un'interfaccia **Dark Mode** aggressiva e una protezione a più livelli. 
Creato per gestire le tue credenziali con stile e massima privacy.

---

## 🛡️ Caratteristiche di Sicurezza
* **Multi-Login Social:** Integrazione nativa con **Google** e **GitHub** (con blocco intelligente dei duplicati).
* **Protocollo OTP:** Autenticazione a due fattori (2FA) via email con template HTML professionale.
* **Criptazione Militare:** I dati sono protetti tramite **Fernet (Symmetric Encryption)**. Nessuno legge i tuoi dati senza la tua chiave.
* **Session Persistence:** Funzione "Rimani Connesso" per un accesso rapido e sicuro.

---

### 3. Configurazione Sicurezza (.env)
Per far funzionare l'invio delle email OTP, devi configurare le tue credenziali:
1. Trova il file `.env.example` nella cartella.
2. Rinominalo in `.env` (togliendo ".example").
3. Apri il file e sostituisci i valori con la tua email e la tua "Password per le App" di Google.

> ⚠️ **ATTENZIONE:** Non caricare mai il tuo file `.env` personale su GitHub! Il file è già protetto dal nostro `.gitignore`.

---

**🛡️ Perché scegliere ANDY23 Vault?**
- Zero Database Online: I tuoi dati restano sul tuo PC, criptati con **Fernet**.
- Accesso Social: Entra istantaneamente con **Google** o **GitHub**.
- Email Security: Ricevi un codice **OTP** professionale ogni volta che tenti l'accesso.
- Interfaccia Dark: Progettato per non affaticare la vista e apparire al meglio.

---

## 🛠️ Guida all'Installazione (Passo dopo Passo)

Per far funzionare correttamente il Vault sul tuo computer, segui questi semplici passaggi:

### 1. Installazione di Python
Assicurati di avere **Python 3.10** o superiore installato. Puoi scaricarlo da [python.org](https://www.python.org/).

### 2. Installazione delle Dipendenze (FONDAMENTALE)
Il programma ha bisogno di alcune librerie esterne. Apri il terminale nella cartella del progetto e digita:
```bash
pip install -r requirements.txt