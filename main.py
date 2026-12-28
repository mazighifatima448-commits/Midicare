import customtkinter as ctk
from tkinter import ttk, messagebox
from database import init_db, all_rows, run

ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("MediCare - Centre médical")
        self.geometry("1280x800")
        self.minsize(1050,650)
        self.login()

    def clear(self):
        for w in self.winfo_children(): w.destroy()

    def login(self):
        self.clear()
        box=ctk.CTkFrame(self,width=420,height=440,fg_color="white",corner_radius=20)
        box.place(relx=.5,rely=.5,anchor="center"); box.pack_propagate(False)
        ctk.CTkLabel(box,text="MediCare",font=("Arial",34,"bold"),text_color="#172554").pack(pady=(35,5))
        ctk.CTkLabel(box,text="Gestion d'un centre médical",text_color="#64748B").pack(pady=(0,25))
        self.u=ctk.CTkEntry(box,width=300,height=42,placeholder_text="Nom d'utilisateur"); self.u.pack(pady=10)
        self.p=ctk.CTkEntry(box,width=300,height=42,placeholder_text="Mot de passe",show="*"); self.p.pack(pady=10)
        self.p.bind("<Return>",lambda e:self.check_login())
        ctk.CTkButton(box,text="Se connecter",width=300,height=42,command=self.check_login).pack(pady=18)
        ctk.CTkLabel(box,text="Secrétaire : admin / admin123\\nMédecin : medecin / medecin123",
                     text_color="#64748B",font=("Arial",12)).pack(pady=8)

    def check_login(self):
        r=all_rows("SELECT * FROM utilisateurs WHERE username=? AND password=?",(self.u.get().strip(),self.p.get()))
        if not r: messagebox.showerror("Connexion","Identifiants incorrects."); return
        self.user=dict(r[0]); self.dashboard()

    def dashboard(self):
        self.clear()
        shell=ctk.CTkFrame(self,fg_color="#F1F5F9"); shell.pack(fill="both",expand=True)
        side=ctk.CTkFrame(shell,width=215,fg_color="#172554",corner_radius=0); side.pack(side="left",fill="y"); side.pack_propagate(False)
        ctk.CTkLabel(side,text="MediCare",font=("Arial",27,"bold"),text_color="white").pack(pady=30)
        ctk.CTkLabel(side,text=f"{self.user['username']}\\n{self.user['role']}",text_color="#CBD5E1").pack(pady=8)
        self.area=ctk.CTkFrame(shell,fg_color="#F1F5F9",corner_radius=0); self.area.pack(side="right",fill="both",expand=True)
        for label,fn in [("Dashboard",self.home),("Patients",self.patients),("Médecins",self.doctors),
                         ("Spécialités",self.specialties),("Rendez-vous",self.appointments)]:
            ctk.CTkButton(side,text=label,anchor="w",height=43,fg_color="transparent",
                          hover_color="#1E40AF",text_color="white",command=fn).pack(fill="x",padx=12,pady=5)
        ctk.CTkButton(side,text="Déconnexion",fg_color="#B91C1C",command=self.login).pack(side="bottom",fill="x",padx=12,pady=18)
        self.home()

    def clear_area(self):
        for w in self.area.winfo_children(): w.destroy()

    def heading(self,title,sub=""):
        self.clear_area()
        ctk.CTkLabel(self.area,text=title,font=("Arial",28,"bold"),text_color="#1E293B").pack(anchor="w",padx=28,pady=(25,3))
        if sub: ctk.CTkLabel(self.area,text=sub,text_color="#64748B").pack(anchor="w",padx=30,pady=(0,12))

    def home(self):
        self.heading("Dashboard","Vue générale de votre centre médical")
        stats=[("Patients","patients"),("Médecins","medecins"),("Rendez-vous","rendez_vous")]
        row=ctk.CTkFrame(self.area,fg_color="transparent"); row.pack(fill="x",padx=20,pady=20)
        for label,table in stats:
            n=all_rows(f"SELECT COUNT(*) n FROM {table}")[0]["n"]
            card=ctk.CTkFrame(row,fg_color="white",corner_radius=15,height=130); card.pack(side="left",fill="x",expand=True,padx=10); card.pack_propagate(False)
            ctk.CTkLabel(card,text=label,text_color="#64748B").pack(pady=(25,5))
            ctk.CTkLabel(card,text=str(n),font=("Arial",30,"bold"),text_color="#2563EB").pack()
        ctk.CTkLabel(self.area,text="Bienvenue dans votre centre médical !",font=("Arial",20)).pack(anchor="w",padx=30,pady=30)

    def table_page(self,title,sql,cols,add,edit,delete):
        self.heading(title)
        bar=ctk.CTkFrame(self.area,fg_color="transparent"); bar.pack(fill="x",padx=25,pady=8)
        for text,fn,color in [("＋ Ajouter",add,"#2563EB"),("Modifier",edit,"#D97706"),("Supprimer",delete,"#DC2626")]:
            ctk.CTkButton(bar,text=text,command=fn,fg_color=color).pack(side="left",padx=5)
        frame=ctk.CTkFrame(self.area,fg_color="white"); frame.pack(fill="both",expand=True,padx=25,pady=10)
        tree=ttk.Treeview(frame,columns=cols,show="headings")
        for c in cols: tree.heading(c,text=c); tree.column(c,width=125,minwidth=80)
        sy=ttk.Scrollbar(frame,orient="vertical",command=tree.yview); sx=ttk.Scrollbar(frame,orient="horizontal",command=tree.xview)
        tree.configure(yscrollcommand=sy.set,xscrollcommand=sx.set)
        tree.pack(fill="both",expand=True); sy.pack(side="right",fill="y"); sx.pack(side="bottom",fill="x")
        self.tree,self.sql=tree,sql
        self.reload()

    def reload(self):
        for x in self.tree.get_children(): self.tree.delete(x)
        for r in all_rows(self.sql): self.tree.insert("","end",values=tuple(r))

    def chosen(self):
        s=self.tree.selection()
        if not s: messagebox.showwarning("Sélection","Sélectionnez une ligne."); return None
        return self.tree.item(s[0])["values"][0]

    def form(self,title,fields,initial,save):
        win=ctk.CTkToplevel(self); win.title(title); win.geometry("450x620"); win.grab_set()
        ctk.CTkLabel(win,text=title,font=("Arial",22,"bold")).pack(pady=15)
        body=ctk.CTkScrollableFrame(win,fg_color="transparent"); body.pack(fill="both",expand=True,padx=20)
        widgets={}
        for key,label,kind,opts in fields:
            ctk.CTkLabel(body,text=label).pack(anchor="w",pady=(8,2))
            if kind=="choice":
                w=ctk.CTkOptionMenu(body,values=opts or ["-"])
                if initial and initial.get(key) in (opts or []): w.set(initial[key])
            else:
                w=ctk.CTkEntry(body,placeholder_text=label)
                if initial: w.insert(0,str(initial.get(key,"") or ""))
            w.pack(fill="x"); widgets[key]=w
        def submit():
            d={k:w.get().strip() for k,w in widgets.items()}
            required=[k for k,_,_,_ in fields if k not in ("email","cin","adresse","description","motif") and not d[k]]
            if required: messagebox.showwarning("Champs","Remplissez tous les champs obligatoires.",parent=win); return
            try: save(d); win.destroy(); self.reload()
            except Exception as e: messagebox.showerror("Erreur",str(e),parent=win)
        ctk.CTkButton(win,text="Enregistrer",command=submit).pack(fill="x",padx=20,pady=15)

    def remove(self,sql):
        i=self.chosen()
        if i and messagebox.askyesno("Confirmation","Confirmer la suppression ?"):
            run(sql,(i,)); self.reload()

    def patients(self):
        self.table_page("Gestion des patients","SELECT id,nom,prenom,cin,telephone,email,date_naissance,sexe,adresse FROM patients ORDER BY id DESC",
          ("ID","Nom","Prénom","CIN","Téléphone","Email","Naissance","Sexe","Adresse"),self.add_patient,self.edit_patient,lambda:self.remove("DELETE FROM patients WHERE id=?"))
    def patient_fields(self):
        return [("nom","Nom","text",None),("prenom","Prénom","text",None),("cin","CIN","text",None),("telephone","Téléphone","text",None),("email","Email","text",None),("date_naissance","Date naissance AAAA-MM-JJ","text",None),("sexe","Sexe","choice",["Homme","Femme"]),("adresse","Adresse","text",None)]
    def add_patient(self):
        self.form("Ajouter un patient",self.patient_fields(),{},lambda d:run("INSERT INTO patients(nom,prenom,cin,telephone,email,date_naissance,sexe,adresse) VALUES(?,?,?,?,?,?,?,?)",tuple(d[k] for k,_,_,_ in self.patient_fields())))
    def edit_patient(self):
        i=self.chosen()
        if not i:return
        r=all_rows("SELECT * FROM patients WHERE id=?",(i,))[0]; keys=["nom","prenom","cin","telephone","email","date_naissance","sexe","adresse"]
        self.form("Modifier patient",self.patient_fields(),{k:r[k] for k in keys},lambda d:run("UPDATE patients SET nom=?,prenom=?,cin=?,telephone=?,email=?,date_naissance=?,sexe=?,adresse=? WHERE id=?",tuple(d[k] for k in keys)+(i,)))

    def doctors(self):
        self.table_page("Gestion des médecins","SELECT m.id,m.nom,m.prenom,m.telephone,m.email,s.nom,m.adresse FROM medecins m LEFT JOIN specialites s ON s.id=m.specialite_id ORDER BY m.id DESC",
          ("ID","Nom","Prénom","Téléphone","Email","Spécialité","Adresse"),self.add_doctor,self.edit_doctor,lambda:self.remove("DELETE FROM medecins WHERE id=?"))
    def doctor_fields(self):
        specs=all_rows("SELECT id,nom FROM specialites ORDER BY nom")
        if not specs: raise ValueError("Ajoutez d'abord une spécialité.")
        names=[x["nom"] for x in specs]; return [("nom","Nom","text",None),("prenom","Prénom","text",None),("telephone","Téléphone","text",None),("email","Email","text",None),("specialite","Spécialité","choice",names),("adresse","Adresse","text",None)],{x["nom"]:x["id"] for x in specs}
    def add_doctor(self):
        try:f,m=self.doctor_fields()
        except ValueError as e:messagebox.showwarning("Spécialité",str(e));return
        self.form("Ajouter médecin",f,{},lambda d:run("INSERT INTO medecins(nom,prenom,telephone,email,specialite_id,adresse) VALUES(?,?,?,?,?,?)",(d["nom"],d["prenom"],d["telephone"],d["email"],m[d["specialite"]],d["adresse"])))
    def edit_doctor(self):
        i=self.chosen()
        if not i:return
        r=all_rows("SELECT m.*,s.nom spec FROM medecins m LEFT JOIN specialites s ON s.id=m.specialite_id WHERE m.id=?",(i,))[0]
        try:f,m=self.doctor_fields()
        except ValueError as e:messagebox.showwarning("Spécialité",str(e));return
        init={"nom":r["nom"],"prenom":r["prenom"],"telephone":r["telephone"],"email":r["email"],"adresse":r["adresse"],"specialite":r["spec"] or f[4][3][0]}
        self.form("Modifier médecin",f,init,lambda d:run("UPDATE medecins SET nom=?,prenom=?,telephone=?,email=?,specialite_id=?,adresse=? WHERE id=?",(d["nom"],d["prenom"],d["telephone"],d["email"],m[d["specialite"]],d["adresse"],i)))

    def specialties(self):
        self.table_page("Gestion des spécialités","SELECT id,nom,description FROM specialites ORDER BY nom",
          ("ID","Nom","Description"),self.add_spec,self.edit_spec,lambda:self.remove("DELETE FROM specialites WHERE id=?"))
    def spec_fields(self): return [("nom","Nom","text",None),("description","Description","text",None)]
    def add_spec(self): self.form("Ajouter spécialité",self.spec_fields(),{},lambda d:run("INSERT INTO specialites(nom,description) VALUES(?,?)",(d["nom"],d["description"])))
    def edit_spec(self):
        i=self.chosen()
        if not i:return
        r=all_rows("SELECT * FROM specialites WHERE id=?",(i,))[0]
        self.form("Modifier spécialité",self.spec_fields(),dict(r),lambda d:run("UPDATE specialites SET nom=?,description=? WHERE id=?",(d["nom"],d["description"],i)))

    def appointments(self):
        sql="""SELECT r.id,p.nom||' '||p.prenom,m.nom||' '||m.prenom,r.date_rdv,r.heure_rdv,r.motif,r.statut
        FROM rendez_vous r JOIN patients p ON p.id=r.patient_id JOIN medecins m ON m.id=r.medecin_id ORDER BY r.date_rdv DESC"""
        self.table_page("Gestion des rendez-vous",sql,("ID","Patient","Médecin","Date","Heure","Motif","Statut"),self.add_rdv,self.edit_rdv,lambda:self.remove("DELETE FROM rendez_vous WHERE id=?"))
    def rdv_fields(self):
        ps=all_rows("SELECT id,nom,prenom FROM patients"); ms=all_rows("SELECT id,nom,prenom FROM medecins")
        if not ps or not ms: raise ValueError("Ajoutez au moins un patient et un médecin.")
        pm={f"{x['nom']} {x['prenom']} #{x['id']}":x["id"] for x in ps}; mm={f"{x['nom']} {x['prenom']} #{x['id']}":x["id"] for x in ms}
        f=[("patient","Patient","choice",list(pm)),("medecin","Médecin","choice",list(mm)),("date","Date AAAA-MM-JJ","text",None),("heure","Heure HH:MM","text",None),("motif","Motif","text",None),("statut","Statut","choice",["En attente","Confirmé","Terminé","Annulé"])]
        return f,pm,mm
    def add_rdv(self):
        try:f,pm,mm=self.rdv_fields()
        except ValueError as e:messagebox.showwarning("Rendez-vous",str(e));return
        self.form("Nouveau rendez-vous",f,{},lambda d:run("INSERT INTO rendez_vous(patient_id,medecin_id,date_rdv,heure_rdv,motif,statut) VALUES(?,?,?,?,?,?)",(pm[d["patient"]],mm[d["medecin"]],d["date"],d["heure"],d["motif"],d["statut"])))
    def edit_rdv(self):
        i=self.chosen()
        if not i:return
        r=all_rows("SELECT * FROM rendez_vous WHERE id=?",(i,))[0]
        try:f,pm,mm=self.rdv_fields()
        except ValueError as e:messagebox.showwarning("Rendez-vous",str(e));return
        init={"patient":next(k for k,v in pm.items() if v==r["patient_id"]),"medecin":next(k for k,v in mm.items() if v==r["medecin_id"]),"date":r["date_rdv"],"heure":r["heure_rdv"],"motif":r["motif"],"statut":r["statut"]}
        self.form("Modifier rendez-vous",f,init,lambda d:run("UPDATE rendez_vous SET patient_id=?,medecin_id=?,date_rdv=?,heure_rdv=?,motif=?,statut=? WHERE id=?",(pm[d["patient"]],mm[d["medecin"]],d["date"],d["heure"],d["motif"],d["statut"],i)))

if __name__=="__main__":
    init_db()
    App().mainloop()
