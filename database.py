import sqlite3
from pathlib import Path

BASE = Path(__file__).resolve().parent
(DATA_DIR := BASE / "data").mkdir(exist_ok=True)
DB_PATH = DATA_DIR / "medicare.db"

def connect():
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA foreign_keys=ON")
    return con

def init_db():
    with connect() as con:
        con.executescript("""
        CREATE TABLE IF NOT EXISTS specialites(
          id INTEGER PRIMARY KEY AUTOINCREMENT, nom TEXT NOT NULL UNIQUE,
          description TEXT DEFAULT '');
        CREATE TABLE IF NOT EXISTS medecins(
          id INTEGER PRIMARY KEY AUTOINCREMENT, nom TEXT NOT NULL, prenom TEXT NOT NULL,
          telephone TEXT NOT NULL, email TEXT DEFAULT '', adresse TEXT DEFAULT '',
          specialite_id INTEGER, FOREIGN KEY(specialite_id) REFERENCES specialites(id) ON DELETE SET NULL);
        CREATE TABLE IF NOT EXISTS patients(
          id INTEGER PRIMARY KEY AUTOINCREMENT, nom TEXT NOT NULL, prenom TEXT NOT NULL,
          cin TEXT UNIQUE, telephone TEXT NOT NULL, email TEXT DEFAULT '',
          date_naissance TEXT DEFAULT '', sexe TEXT DEFAULT '', adresse TEXT DEFAULT '',
          date_inscription TEXT DEFAULT CURRENT_DATE);
        CREATE TABLE IF NOT EXISTS utilisateurs(
          id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT UNIQUE NOT NULL,
          password TEXT NOT NULL, role TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS rendez_vous(
          id INTEGER PRIMARY KEY AUTOINCREMENT, patient_id INTEGER NOT NULL,
          medecin_id INTEGER NOT NULL, date_rdv TEXT NOT NULL, heure_rdv TEXT NOT NULL,
          motif TEXT DEFAULT '', statut TEXT DEFAULT 'En attente',
          FOREIGN KEY(patient_id) REFERENCES patients(id) ON DELETE CASCADE,
          FOREIGN KEY(medecin_id) REFERENCES medecins(id) ON DELETE CASCADE);
        """)
        for n,d in [("Cardiologie","Maladies du cœur"),("Dermatologie","Maladies de la peau"),
                    ("Pédiatrie","Santé des enfants"),("Médecine générale","Consultations générales")]:
            con.execute("INSERT OR IGNORE INTO specialites(nom,description) VALUES(?,?)",(n,d))
        con.execute("INSERT OR IGNORE INTO utilisateurs(username,password,role) VALUES('admin','admin123','secretaire')")
        con.execute("INSERT OR IGNORE INTO utilisateurs(username,password,role) VALUES('medecin','medecin123','medecin')")

def all_rows(sql, args=()):
    with connect() as con:
        return con.execute(sql,args).fetchall()

def run(sql,args=()):
    with connect() as con:
        cur=con.execute(sql,args)
        return cur.lastrowid
