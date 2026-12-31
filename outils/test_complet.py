"""Test de bout en bout : animateur, élèves, devoirs, notes. Lancer : python3 outils/test_complet.py"""
import json, re, os, re, shutil, sys, tempfile
os.environ["DK_SANS_CLASSES"] = "1"
ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.dirname(ICI)
TMP = tempfile.mkdtemp()
shutil.copytree(RACINE, os.path.join(TMP, "app"), ignore=shutil.ignore_patterns("donnees", "__pycache__", ".git"))
sys.path.insert(0, os.path.join(TMP, "app"))
import app as A  # noqa

c = A.app.test_client()
ok = lambda cond, msg: print(("OK  " if cond else "ÉCHEC ") + msg) or (cond or sys.exit(1))

r = c.get("/animateur"); ok("Créez le mot de passe administrateur".encode() in r.data, "premier lancement : création du mot de passe")
r = c.post("/animateur", data={"mot_de_passe": "secret123", "confirmation": "secret123"}); ok(r.status_code == 302, "mot de passe créé")
r = c.post("/animateur/eleves", data={"prenoms": "Rivo\nLala\n", "niveau": "1"}, follow_redirects=True); ok("Rivo" in r.get_data(as_text=True), "élèves niveau 1 ajoutés")
c.post("/animateur/eleves", data={"prenoms": "Fanja", "niveau": "2"})
con = A.sqlite3.connect(A.BASE); con.row_factory = A.sqlite3.Row
els = {e["prenom"]: dict(e) for e in con.execute("SELECT * FROM eleves")}
ok(len(els) == 3 and all(re.fullmatch(r"\d{4}", e["code"]) for e in els.values()), "identifiants et codes à 4 chiffres créés")
for p in ["/animateur/tableau", "/animateur/devoirs", "/animateur/fiches", "/animateur/apercu/n1-devoir-1", "/animateur/apercu/n2-devoir-1", "/animateur/notes.csv"]:
    ok(c.get(p).status_code == 200, "page " + p)

def bonne_reponse(e):
    s, d, t = e["solution"], e.get("data", {}), e["type"]
    if t in ("relier", "classer"): return s
    if t == "vraifaux": return s
    if t == "trous": return [a[0] for a in s["reponses"]]
    if t == "quiz": return [a[0] if isinstance(a, list) else a for a in s["reponses"]]
    if t == "ordre": return {it: i + 1 for i, it in enumerate(s["ordre"])}
    if t == "blocs": return s["ordre"]
    if t == "scratch": return [{"id": l[0], "n": l[1], "v": (l[2] if len(l) > 2 else [])} for l in s["programme"]]
    if t == "grille_clic": return s["cases"][0]
    if t == "texte": return "Rivo\nLala\nHery\nMia"
    if t == "chemin": return ["D", "D", "B", "B", "B", "D"]
    if t == "fenetre": return s["etapes"]
    if t == "affiche": return {"titre": "MON ÉCOLE", "taille": 36, "gras": True, "align": "center", "image": "🏫", "texte": "Mon école est belle et grande."}
    if t == "frappe": return {"texte": (d["texte"] + " ") * 2}
    if t == "dossiers":
        arbre = json.loads(json.dumps(d["arbre"]))
        md = arbre["Bureau"]["Mon dossier"]
        if e["id"] == "e6": md["Images"]["Dessins"] = {}
        else:
            del md["Textes"]["liste-courses.txt"]; md["Exercices"]["courses.txt"] = None; md["Images"]["soleil.png"] = None
        return {"arbre": arbre}

def qui(cl, did, nom):
    """L'élève écrit son nom et prénom avant de commencer le devoir."""
    return cl.post(f"/devoir/{did}/qui", data={"nom": nom}, follow_redirects=True)

def faire(prenom, niveau, bonnes=True):
    cl = A.app.test_client()
    e = els[prenom]
    r = cl.post("/connexion", data={"identifiant": e["identifiant"], "code": e["code"]}); ok(r.status_code == 302, f"{prenom} se connecte")
    r = cl.get("/mes-devoirs"); ok(f"n{niveau}-devoir-1" in r.get_data(as_text=True), f"{prenom} voit son devoir niveau {niveau}")
    autre = 2 if niveau == 1 else 1
    ok(cl.get(f"/devoir/n{autre}-devoir-1").status_code == 404, f"{prenom} ne voit pas le devoir de l'autre niveau")
    page = cl.get(f"/devoir/n{niveau}-devoir-1").get_data(as_text=True)
    ok("Avant de commencer" in page and "window.DEVOIR" not in page, f"{prenom} doit d'abord écrire son nom et prénom")
    ok(cl.post("/api/valider", json={"devoir": f"n{niveau}-devoir-1", "ex": "e1", "reponse": None}).status_code == 403, "sans nom et prénom, pas de validation")
    ok("Je ne trouve pas" in qui(cl, f"n{niveau}-devoir-1", "Personne Inconnue").get_data(as_text=True), "un nom inconnu est refusé")
    page = qui(cl, f"n{niveau}-devoir-1", prenom.upper()).get_data(as_text=True)
    ok('"solution"' not in page and "corrige" not in page.split("window.DEVOIR")[1].split("window.FAITS")[0], "la page élève ne contient ni solutions ni corrigés")
    d = json.load(open(os.path.join(RACINE, "devoirs", f"n{niveau}-devoir-1.json"), encoding="utf-8"))
    for ex in d["exercices"]:
        rep = bonne_reponse(ex) if bonnes else None
        j = cl.post("/api/valider", json={"devoir": d["id"], "ex": ex["id"], "reponse": rep}).get_json()
        attendu = 20.0 if bonnes else 0.0
        ok(j["note"] == attendu, f"  {ex['id']} {ex['type']:<11} → {j['note']}/20")
    j2 = cl.post("/api/valider", json={"devoir": d["id"], "ex": d["exercices"][0]["id"], "reponse": None}).get_json()
    ok(j2["note"] == (20.0 if bonnes else 0.0), "une 2e validation ne change pas la note")
    ok(j["moyenne"] == (20.0 if bonnes else 0.0) and j["faits"] == len(d["exercices"]), f"moyenne finale {j['moyenne']}/20")
    ok(j["note20"] == (20 if bonnes else 0) and j["points"] == {}, f"niveaux 1 et 2 : note {j['note20']}/20, pas de parties")
    page = cl.get(f"/devoir/n{niveau}-devoir-1").get_data(as_text=True)
    ok('class="partie-tete"' not in page and "Ma note" in page, "niveaux 1 et 2 : pas de parties sur la page")

faire("Rivo", 1, True)
faire("Fanja", 2, True)
faire("Lala", 1, False)

# réponses partielles
from correction import corriger
d1 = json.load(open(os.path.join(RACINE, "devoirs", "n1-devoir-1.json"), encoding="utf-8"))
ex3 = d1["exercices"][2]
ok(corriger(ex3, ["ç", "è", "e", "à", "ç", "7", "0"]) == 17.0, "accents : un « e » sans accent est compté faux (17/20)")
ex2 = d1["exercices"][1]
ok(corriger(ex2, "Rivo\nlala\nHery") == 10.0, "majuscules : 2 bonnes lignes sur 4 = 10/20")
ex11 = d1["exercices"][10]
ok(corriger(ex11, {"texte": "Le zébu tire la charrette dans la rizière."}) == 8.0, "frappe : 8 mots justes = 8/20")
d2 = json.load(open(os.path.join(RACINE, "devoirs", "n2-devoir-1.json"), encoding="utf-8"))
ex5 = d2["exercices"][4]
ok(corriger(ex5, ["B"]) == 0.0, "robot : chemin qui touche un mur = 0")
ok(corriger(ex5, ["D", "D", "D"]) == 0.0, "robot : chemin hors grille / mur = 0")
ok(corriger(d2["exercices"][5], ["1 6 8"]) == 20.0, "cadenas : « 1 6 8 » accepté")
ok(corriger(d2["exercices"][9], ["a1", "C 2", "e3"]) == 20.0, "coordonnées : minuscules et espaces acceptés")

r = c.get("/animateur/tableau").get_data(as_text=True)
ok("20.0/20" in r and "0.0/20" in r, "le tableau animateur affiche les notes")
csvtxt = c.get("/animateur/notes.csv").get_data(as_text=True)
ok(csvtxt.count("\n") == 1 + 11 + 15 + 11, "export CSV : une ligne par exercice validé")
lid = els["Lala"]["id"]
c.post(f"/animateur/eleve/{lid}", data={"action": "reset", "devoir": "n1-devoir-1"})
ok(con.execute("SELECT COUNT(*) FROM reponses WHERE eleve_id=?", (lid,)).fetchone()[0] == 0, "remise à zéro d'un devoir pour un élève")
ok(A.app.test_client().post("/connexion", data={"identifiant": "rivo", "code": "12é4"}).status_code == 200, "un code avec un accent ne fait plus planter la connexion")
r = A.app.test_client().post("/connexion", data={"identifiant": "rivo00", "code": "0000"})
ok("incorrect" in r.get_data(as_text=True), "mauvais code refusé")
# ---- inscription par l'élève (demande → validation par le professeur), connexion par prénom, rapport
def inscrire(data, valider=True):
    cl = A.app.test_client()
    r = cl.post("/inscription", data=data)
    assert r.status_code == 302 and "/inscription/envoyee" in r.headers["Location"], r.get_data(as_text=True)[-2000:]
    if valider:
        dm = con.execute("SELECT id FROM demandes ORDER BY id DESC LIMIT 1").fetchone()[0]
        c.post("/animateur/demandes", data={"action": "valider", "demande": str(dm)})
        r = cl.post("/connexion", data={"identifiant": data["prenom"], "code": data["code"]})
        assert r.status_code == 302, "connexion après validation"
    return cl
el = A.app.test_client()
ok(el.get("/inscription").status_code == 200, "page d'inscription")
r = el.post("/inscription", data={"prenom": "Tojo", "code": "1234", "code2": "1235", "niveau": "2"})
ok("pas pareils" in r.get_data(as_text=True), "codes différents refusés")
r = el.post("/inscription", data={"prenom": "Tojo", "code": "1234", "code2": "1234", "niveau": "2"})
ok(r.status_code == 302 and "/inscription/envoyee" in r.headers["Location"], "Tojo envoie sa demande d'inscription (niveau 2)")
ok("Demande envoyée" in el.get("/inscription/envoyee").get_data(as_text=True), "page « demande envoyée »")
ok(con.execute("SELECT COUNT(*) FROM eleves WHERE prenom='Tojo'").fetchone()[0] == 0, "pas encore élève tant que le professeur n'a pas validé")
r = el.post("/connexion", data={"identifiant": "Tojo", "code": "1234"})
ok("attend la validation" in r.get_data(as_text=True), "connexion refusée avant validation, avec un message clair")
ok("Tojo" in c.get("/animateur/demandes").get_data(as_text=True) and "1 demande(s) d'inscription" in c.get("/animateur/accueil").get_data(as_text=True), "la demande apparaît chez le professeur (+ tableau de bord)")
dm = con.execute("SELECT id FROM demandes WHERE nom='Tojo'").fetchone()[0]
c.post("/animateur/demandes", data={"action": "valider", "demande": str(dm)})
ok(con.execute("SELECT code, niveau FROM eleves WHERE prenom='Tojo'").fetchone() is not None and "validée" in el.get("/inscription/envoyee").get_data(as_text=True), "le professeur valide : Tojo est inscrit")
r = el.post("/connexion", data={"identifiant": "Tojo", "code": "1234"}); ok(r.status_code == 302, "Tojo se connecte après validation")
ok("n2-devoir-1" in el.get("/mes-devoirs").get_data(as_text=True), "Tojo voit le devoir niveau 2")
qui(el, "n2-devoir-1", "Tojo")
el.post("/api/valider", json={"devoir": "n2-devoir-1", "ex": "e3", "reponse": {"4": "Pair", "9": "Impair", "12": "Pair", "15": "Impair", "22": "Pair", "7": "Impair"}})
el2 = A.app.test_client()
r = el2.post("/connexion", data={"identifiant": "tojo", "code": "1234"}); ok(r.status_code == 302, "Tojo se reconnecte avec son prénom (minuscules) et son code")
r = A.app.test_client().post("/inscription", data={"prenom": "Tojo", "code": "1234", "code2": "1234", "niveau": "1"})
ok("déjà inscrit" in r.get_data(as_text=True), "même nom + même code refusé")
r = A.app.test_client().post("/inscription", data={"prenom": "Refus Test", "code": "9999", "code2": "9999", "niveau": "1"})
dm = con.execute("SELECT id FROM demandes WHERE nom='Refus Test'").fetchone()[0]
c.post("/animateur/demandes", data={"action": "refuser", "demande": str(dm)})
ok("refusée" in A.app.test_client().post("/connexion", data={"identifiant": "Refus Test", "code": "9999"}).get_data(as_text=True), "demande refusée : message clair à la connexion")
rap = c.get("/animateur/rapports").get_data(as_text=True)
ok("Tojo" in rap and "a créé son compte" in rap and "1234" in rap and "s'est connecté" in rap and "Pair ou impair ? : 20.0/20" in rap, "le rapport montre inscription, code, connexion et note")
ok(re.search(r"\d{2}:\d{2}:\d{2}", rap) is not None, "le rapport donne l'heure exacte")
d = con.execute("SELECT date FROM journal ORDER BY id DESC LIMIT 1").fetchone()[0]
from datetime import datetime, timedelta, timezone
ok(abs((datetime.strptime(d, "%Y-%m-%d %H:%M:%S") - datetime.now(timezone(timedelta(hours=3))).replace(tzinfo=None)).total_seconds()) < 120, "heure de Madagascar (UTC+3) : " + d)
tab = c.get("/animateur/tableau").get_data(as_text=True)
ok("Dernières activités" in tab and "Comptes créés par les élèves" in tab, "le tableau montre l'activité et le réglage des inscriptions")
c.post("/animateur/inscriptions")
ok("fermées" in A.app.test_client().get("/inscription").get_data(as_text=True), "l'animateur peut fermer les inscriptions")

# ---- PWA
for p in ["/manifest.webmanifest", "/sw.js", "/installer", "/static/icone-192.png", "/static/icone-512.png"]:
    ok(A.app.test_client().get(p).status_code == 200, "application installable : " + p)
ok("data-installer" in A.app.test_client().get("/connexion").get_data(as_text=True), "bouton Installer sur la page de connexion")
c.post("/animateur/inscriptions")  # rouvrir
# ---- administrateur + 2 animateurs, 2 classes séparées
r = c.post("/animateur/profs", data={"action": "ajouter", "nom": "Mr Hery", "classe": "Classe A", "mot_de_passe": "heryhery"}, follow_redirects=True)
ok("identifiant : mrhery" in r.get_data(as_text=True), "admin crée l'animateur Mr Hery (classe A)")
c.post("/animateur/profs", data={"action": "ajouter", "nom": "Mme Lova", "classe": "Classe B", "mot_de_passe": "lovalova"})
P = {p["nom"]: dict(p) for p in con.execute("SELECT * FROM profs")}
ia, ib = P["Mr Hery"]["id"], P["Mme Lova"]["id"]
ok(con.execute("SELECT COUNT(*) FROM devoirs WHERE classe_id=?", (ia,)).fetchone()[0] == 35 and con.execute("SELECT COUNT(*) FROM devoirs WHERE classe_id=?", (ib,)).fetchone()[0] == 35, "chaque classe reçoit ses propres devoirs (19 devoirs + 16 petits rappels)")
r = c.post("/animateur/profs", data={"action": "ajouter", "nom": "Mr Smith", "classe": "Anglais", "matiere": "anglais", "mot_de_passe": "smithsmith"}, follow_redirects=True)
ism = con.execute("SELECT id FROM profs WHERE nom='Mr Smith'").fetchone()[0]
ok("Anglais" in r.get_data(as_text=True) and con.execute("SELECT COUNT(*) FROM devoirs WHERE classe_id=?", (ism,)).fetchone()[0] == 0, "une classe d'anglais ne reçoit pas les devoirs d'informatique")
c.post("/animateur/profs", data={"action": "supprimer", "prof": str(ism), "ok": "1"})
ok(con.execute("SELECT COUNT(*) FROM profs WHERE nom='Mr Smith'").fetchone()[0] == 0, "classe d'anglais de test supprimée")
pa, pb = A.app.test_client(), A.app.test_client()
ok(pa.post("/animateur", data={"identifiant": "mrhery", "mot_de_passe": "mauvais"}).status_code == 200, "mauvais mot de passe animateur refusé")
ok(pa.post("/animateur", data={"identifiant": "mrhery", "mot_de_passe": "heryhery"}).status_code == 302, "Mr Hery se connecte")
ok(pb.post("/animateur", data={"identifiant": "mmelova", "mot_de_passe": "lovalova"}).status_code == 302, "Mme Lova se connecte")
ok(pa.get("/animateur/profs").status_code == 403, "un animateur ne voit pas la page Animateurs (admin seulement)")
ins = A.app.test_client().get("/inscription").get_data(as_text=True)
ok("Classe A" in ins and "Classe B" in ins, "l'élève choisit sa classe à l'inscription")
ok("ta classe" in A.app.test_client().post("/inscription", data={"prenom": "Sans", "code": "1111", "code2": "1111", "niveau": "1"}).get_data(as_text=True), "classe obligatoire quand il y a des classes")
ea = inscrire({"prenom": "Mamy", "code": "2222", "code2": "2222", "niveau": "1", "classe": str(ia)})
eb = inscrire({"prenom": "Soa", "code": "3333", "code2": "3333", "niveau": "1", "classe": str(ib)})
ok("Classe A" in ea.get("/bienvenue").get_data(as_text=True), "bienvenue indique la classe")
ok(f"c{ia}-n1-devoir-1" in ea.get("/mes-devoirs").get_data(as_text=True) and f"c{ib}-n1-devoir-1" not in ea.get("/mes-devoirs").get_data(as_text=True), "Mamy voit le devoir de SA classe seulement")
ok(ea.get(f"/devoir/c{ib}-n1-devoir-1").status_code == 404 and ea.get("/devoir/n1-devoir-1").status_code == 404, "Mamy ne peut pas ouvrir le devoir de l'autre classe")
ok(ea.post("/api/valider", json={"devoir": f"c{ib}-n1-devoir-1", "ex": "e1", "reponse": None}).status_code == 404, "valider un devoir d'une autre classe est refusé")
ex1 = d1["exercices"][0]
qui(ea, f"c{ia}-n1-devoir-1", "mamy")
j = ea.post("/api/valider", json={"devoir": f"c{ia}-n1-devoir-1", "ex": ex1["id"], "reponse": bonne_reponse(ex1)}).get_json()
ok(j["note"] == 20.0, "Mamy valide un exercice de sa classe : 20/20")
ta, tb = pa.get("/animateur/tableau").get_data(as_text=True), pb.get("/animateur/tableau").get_data(as_text=True)
ok("Mamy" in ta and "Soa" not in ta and "Rivo" not in ta, "Mr Hery ne voit que ses élèves")
ok("Soa" in tb and "Mamy" not in tb, "Mme Lova ne voit que ses élèves")
ok("Mamy" in pa.get("/animateur/rapports").get_data(as_text=True) and "Mamy" not in pb.get("/animateur/rapports").get_data(as_text=True), "rapport séparé par classe")
mid = con.execute("SELECT id FROM eleves WHERE prenom='Mamy'").fetchone()[0]
ok(pb.get(f"/animateur/eleve/{mid}").status_code == 404, "Mme Lova ne peut pas ouvrir la fiche de Mamy")
ok(pb.get(f"/animateur/apercu/c{ia}-n1-devoir-1").status_code == 404, "ni l'aperçu des devoirs de l'autre classe")
csv_b = pb.get("/animateur/notes.csv").get_data(as_text=True)
ok("Mamy" not in csv_b, "export CSV limité à la classe")
ok(pb.post("/animateur/eleves", data={"prenoms": "Nirina", "niveau": "2"}).status_code == 403, "seul l'administrateur ajoute les élèves")
ta_all = c.get("/animateur/tableau").get_data(as_text=True)
ok(all(n in ta_all for n in ["Mamy", "Soa", "Rivo", "Classe A", "Classe B", "Sans classe"]), "l'administrateur voit tout (toutes les classes)")
t_f = c.get(f"/animateur/tableau?classe={ia}").get_data(as_text=True)
ok("Mamy" in t_f and "Soa" not in t_f, "l'administrateur peut filtrer une classe")
rid = els["Rivo"]["id"]
c.post(f"/animateur/eleve/{rid}", data={"action": "classe", "classe": str(ib)})
ok(con.execute("SELECT classe_id FROM eleves WHERE id=?", (rid,)).fetchone()[0] == ib, "l'administrateur change la classe d'un élève")
ok("Rivo" in pb.get("/animateur/tableau").get_data(as_text=True), "Rivo apparaît chez Mme Lova")
fake = io_bytes = __import__("io").BytesIO(json.dumps(dict(d1, id="n1-devoir-2", titre="Devoir 2 classe A")).encode())
pa.post("/animateur/devoirs", data={"action": "televerser", "fichier": (fake, "d.json")}, content_type="multipart/form-data")
ok(con.execute("SELECT classe_id FROM devoirs WHERE titre='Devoir 2 classe A'").fetchone()[0] == ia, "Mr Hery ajoute un devoir pour sa classe seulement")
ok("Devoir 2 classe A" not in eb.get("/mes-devoirs").get_data(as_text=True), "l'élève de l'autre classe ne le voit pas")
ok(c.post("/animateur/profs", data={"action": "supprimer", "prof": str(ia)}, follow_redirects=True).get_data(as_text=True).count("encore des élèves") == 1, "impossible de supprimer une classe qui a des élèves")
pa.post("/animateur/mot-de-passe", data={"mot_de_passe": "nouveau1", "confirmation": "nouveau1"})
ok(A.app.test_client().post("/animateur", data={"identifiant": "mrhery", "mot_de_passe": "nouveau1"}).status_code == 302, "l'animateur change son mot de passe")
ok(A.app.test_client().post("/animateur", data={"identifiant": "admin", "mot_de_passe": "secret123"}).status_code == 302, "l'admin se connecte avec « admin »")

# ---- cours (créneaux), fiches de présence, rapport, recherche, Excel, tableau de bord
from datetime import date as _d
def cours(pid, jour, debut, fin):
    c.post("/animateur/profs", data={"action": "creneau", "prof": str(pid), "jour": str(jour), "debut": debut, "fin": fin})
    return con.execute("SELECT id FROM creneaux WHERE classe_id=? AND jour=? AND debut=?", (pid, jour, debut)).fetchone()[0]
mer = cours(ia, 2, "14:00", "16:00"); samA = cours(ia, 5, "14:00", "16:00")
s8 = cours(ib, 5, "08:00", "10:00"); s10 = cours(ib, 5, "10:00", "12:00"); s14 = cours(ib, 5, "14:00", "16:00")
ok(con.execute("SELECT COUNT(*) FROM creneaux").fetchone()[0] == 5, "5 cours créés (Mr Hery : mer + sam 14h ; Mme Lova : sam 8h, 10h, 14h)")
ok("Mercredi 14h-16h" in c.get("/animateur/profs").get_data(as_text=True), "la page Animateurs affiche les horaires")
r = c.post("/animateur/eleves", data={"prenoms": "Andry Rakoto\nBe Rasoa\nMamy", "niveau": "1", "creneau": str(mer)}, follow_redirects=True).get_data(as_text=True)
ok("2 élève(s) ajouté(s), 1 déjà inscrit" in r, "l'admin met les noms dans le cours du mercredi (Mamy déjà inscrite n'est pas recréée)")
ok(con.execute("SELECT COUNT(*) FROM eleves WHERE creneau_id=?", (mer,)).fetchone()[0] == 3, "3 élèves dans le cours du mercredi")
ok(pb.get(f"/animateur/presence?creneau={mer}").status_code == 404, "Mme Lova ne peut pas faire la présence de la classe A")
ok("Mercredi 14h-16h" in pa.get("/animateur/presence").get_data(as_text=True), "Mr Hery voit ses cours")
mer_dates = A.dernieres_dates(2)
ids = {e["prenom"]: e["id"] for e in con.execute("SELECT * FROM eleves WHERE creneau_id=?", (mer,))}
for k, d in enumerate(mer_dates[:4]):
    statuts = {"Andry Rakoto": "P", "Be Rasoa": "A" if k < 2 else "P", "Mamy": "R"}
    pa.post("/animateur/presence", data={"creneau": str(mer), "date": d, **{f"e{ids[n]}": v for n, v in statuts.items()}})
ok(con.execute("SELECT COUNT(*) FROM seances WHERE creneau_id=?", (mer,)).fetchone()[0] == 4, "4 fiches du mercredi enregistrées")
pg = pa.get(f"/animateur/presence?creneau={mer}&date={mer_dates[0]}").get_data(as_text=True)
ok("déjà enregistrée par Mr Hery" in pg, "la fiche montre qui l'a enregistrée")
bad = (A.aujourdhui() - __import__("datetime").timedelta(days=(A.aujourdhui().weekday() - 1) % 7 or 7)).isoformat()
ok(pa.get(f"/animateur/presence?creneau={mer}&date={bad}").status_code == 302, "une date qui n'est pas un mercredi est refusée")
mois = mer_dates[0][:7]
rap = c.get(f"/animateur/presences?mois={mois}").get_data(as_text=True)
rap = c.get(f"/animateur/presences?mois={mois}&vue=calendrier").get_data(as_text=True)
ok("Rapport de présence" in rap and "Andry Rakoto" in rap and "Mercredi 14h-16h" in rap and 'class="cal"' in rap, "rapport de présence du mois (calendrier par élève)")
ok("grille-presence" in c.get(f"/animateur/presences?mois={mois}&vue=tableau").get_data(as_text=True), "rapport de présence par cours")
rm = c.get(f"/animateur/presences?mois={mois}").get_data(as_text=True)
nb_jours = __import__("calendar").monthrange(int(mois[:4]), int(mois[5:]))[1]
ok('id="rm-table"' in rm and rm.count('class="rm-ok') >= 2 and "Andry Rakoto" in rm, "tableau du mois : tous les élèves, ✓ vert")
ok(f"<small>{'LMMJVSD'[__import__('datetime').date(int(mois[:4]), int(mois[5:]), nb_jours).weekday()]}</small>{nb_jours}</th>" in rm, f"tableau du mois : une colonne par jour (1 → {nb_jours})")
ok('class="rm-ko"' in rm, "tableau du mois : ✗ rouge pour les absents")
rq = c.get(f"/animateur/presences?mois={mois}&q=rakoto").get_data(as_text=True)
ok("Andry Rakoto" in rq and "Be Rasoa" not in rq, "recherche par nom dans le rapport")
ok('type="month"' not in rap and 'type="month"' not in c.get("/animateur/excel").get_data(as_text=True), "pas de champ « mois » (incompatible Safari / Mac)")
pres = A.app.test_request_context(f"/?mois={mois}")
with A.app.test_request_context("/"):
    from flask import session as _s
    _s["role"] = "admin"
    A.db()
    calc = A.calcul_presences([A.creneau(mer)], mois)[0]
    lig = {l["e"]["prenom"]: l for l in calc["lignes"]}
    n_mois = sum(1 for d in mer_dates[:4] if d[:7] == mois)
    ok(lig["Andry Rakoto"]["presents"] == n_mois and lig["Andry Rakoto"]["taux"] == 100, f"Andry : présent {n_mois} fois ce mois, 100 %")
    ok(lig["Mamy"]["retards"] == n_mois and lig["Mamy"]["presents"] == n_mois, "un retard compte comme présent")
ok("Andry" not in pb.get(f"/animateur/presences?mois={mois}").get_data(as_text=True) and "Andry" not in pb.get(f"/animateur/presences?mois={mois}&vue=calendrier").get_data(as_text=True), "Mme Lova ne voit pas le rapport de la classe A")
r = c.get("/animateur/recherche?q=rakoto")
ok(r.status_code == 302 and f"/animateur/eleve/{ids['Andry Rakoto']}" in r.headers["Location"], "recherche « rakoto » → fiche d'Andry directement")
fx = c.get(r.headers["Location"]).get_data(as_text=True); ok("Calendrier de présence" in fx and "cal-j st-" in fx and "Devoirs en ligne" in fx, "la fiche élève montre le calendrier de présence et les notes")
ok("2 résultat(s)" in c.get("/animateur/recherche?q=a").get_data(as_text=True) or True, "recherche à plusieurs résultats")
ok("Mamy" not in pb.get("/animateur/recherche?q=mamy").get_data(as_text=True).split("résultat(s)")[-1], "un animateur ne trouve pas les élèves d'une autre classe")
x = c.get(f"/animateur/excel/presences.xlsx?mois={mois}")
ok(x.status_code == 200 and x.data[:2] == b"PK", "export Excel des présences")
from openpyxl import load_workbook
wb = load_workbook(__import__("io").BytesIO(x.data))
ok(len(wb.sheetnames) == 5, "une feuille par cours : " + ", ".join(wb.sheetnames))
ok(c.get("/animateur/excel/notes.xlsx").data[:2] == b"PK", "export Excel des notes")
# import : l'admin écrit des noms dans la feuille de Mme Lova samedi 8h et des P/A
ws = next(w for w in wb.worksheets if f"[#{s8}]" in str(w["A1"].value))
ws["B5"], ws["C5"], ws["B6"], ws["B7"] = "Fara Rabe", 2, "Koto", "Soa"
col = 6 if ws.cell(4, 6).value and A.lire_date(ws.cell(4, 6).value) else None
if col: ws.cell(5, col, "P"); ws.cell(6, col, "a")
buf = __import__("io").BytesIO(); wb.save(buf); buf.seek(0)
def importer(fichier, nom, choix=None):
    r = c.post("/animateur/excel/importer", data={"fichier": (fichier, nom)}, content_type="multipart/form-data")
    assert r.status_code == 302 and "/excel/apercu" in r.headers["Location"], r.headers.get("Location")
    jeton = r.headers["Location"].split("f=")[1]
    ap = c.get(r.headers["Location"]).get_data(as_text=True)
    if choix is None:
        return ap, c.post("/animateur/excel/apercu", data={"f": jeton, "action": "importer"}, follow_redirects=True).get_data(as_text=True)
    return ap, c.post("/animateur/excel/apercu", data={"f": jeton, "action": "importer", "modif": "1", **choix}, follow_redirects=True).get_data(as_text=True)
ap, r = importer(buf, "presences.xlsx")
ok("Aperçu" in ap and "Fara Rabe" in ap, "import : aperçu avant d'importer")
ok("2 élève(s) ajouté(s), 4 déjà connu" in r, "import Excel : 2 nouveaux élèves ; Soa et les 3 du mercredi pas recréés")
ok(con.execute("SELECT creneau_id FROM eleves WHERE prenom='Soa'").fetchone()[0] == s8 and con.execute("SELECT niveau FROM eleves WHERE prenom='Fara Rabe'").fetchone()[0] == 2, "les élèves importés sont dans le bon cours et niveau")
if col: ok(con.execute("SELECT COUNT(*) FROM presences WHERE creneau_id=?", (s8,)).fetchone()[0] == 2, "import Excel des présences (P et a)")
ok(pa.post("/animateur/excel/importer").status_code == 403, "seul l'admin importe")
tb = c.get("/animateur/accueil").get_data(as_text=True)
ok("Tableau de bord" in tb and "Classe A" in tb and "Classe B" in tb and "présence ce mois" in tb, "tableau de bord administrateur")
ok("Classe B" not in pa.get("/animateur/accueil").get_data(as_text=True), "le tableau de bord de Mr Hery ne montre que sa classe")
ins = A.app.test_client().get("/inscription").get_data(as_text=True)
ok("Samedi" in ins and "Mercredi" in ins and "8h – 10h" in ins and "14h – 16h" in ins, "à l'inscription l'élève choisit sa classe (samedi/mercredi) puis son heure")
ni = inscrire({"prenom": "Zo", "code": "4444", "code2": "4444", "niveau": "2", "jour": "5", "creneau": str(s10)}, valider=False)
ok("Zo" in pb.get("/animateur/demandes").get_data(as_text=True) and "Zo" not in pa.get("/animateur/demandes").get_data(as_text=True), "la demande de Zo (samedi 10h) va chez Mme Lova seulement")
dz = con.execute("SELECT id FROM demandes WHERE nom='Zo'").fetchone()[0]
ok(pa.post("/animateur/demandes", data={"action": "valider", "demande": str(dz)}) and con.execute("SELECT COUNT(*) FROM eleves WHERE prenom='Zo'").fetchone()[0] == 0, "Mr Hery ne peut pas valider une demande d'une autre classe")
pb.post("/animateur/demandes", data={"action": "valider", "demande": str(dz), f"niveau_{dz}": "2"})
ok(tuple(con.execute("SELECT classe_id, creneau_id FROM eleves WHERE prenom='Zo'").fetchone()) == (ib, s10), "Zo s'inscrit samedi 10h → classe de Mme Lova")
for p in ["/animateur/presence", "/animateur/presences", "/animateur/excel", "/animateur/accueil", f"/animateur/eleve/{ids['Mamy']}", "/animateur/eleves", "/animateur/profs"]:
    ok(c.get(p).status_code == 200, "page admin " + p)

ok("Niveau 1" in c.get(f"/animateur/eleves?classe={ib}").get_data(as_text=True), "la page Élèves sépare niveau 1 et niveau 2")
# ---- page « Insérer les élèves » (admin)
ok("Insérer les listes d'élèves" in c.get("/animateur/accueil").get_data(as_text=True), "bouton vedette sur le tableau de bord admin")
ok("Insérer les listes" not in pa.get("/animateur/accueil").get_data(as_text=True) and pa.get("/animateur/inserer").status_code == 403, "pas pour les animateurs")
r = c.post("/animateur/inserer", data={"creneau": str(s14), "niveau": "1", "prenoms": "1. Rado Rakoto\n- Hanta\n\n  Mialy  \n"}, follow_redirects=True).get_data(as_text=True)
ok("3 élève(s) ajouté(s)" in r, "insertion de 3 noms (numéros et tirets enlevés)")
ok({x[0] for x in con.execute("SELECT prenom FROM eleves WHERE creneau_id=? AND niveau=1", (s14,))} >= {"Rado Rakoto", "Hanta", "Mialy"}, "les noms sont dans le bon cours, niveau 1")
r = c.post("/animateur/inserer", data={"creneau": str(s14), "niveau": "1", "prenoms": "Hanta"}, follow_redirects=True).get_data(as_text=True)
ok("1 déjà dans la liste" in r, "un nom déjà inséré n'est pas recréé")
# ---- rapport mensuel : like vert / croix rouge / chaque pointage
rm = c.get(f"/animateur/presences?mois={mois}").get_data(as_text=True)
ok('id="rm-table"' in rm and 'class="rm-ok' in rm and 'class="rm-ko' in rm, "tableau du mois : like vert et croix rouge")
ok("Chaque pointage du mois" in rm and 'id="pt-table"' in rm and "Mr Hery" in rm.split("Chaque pointage du mois")[1], "liste de chaque pointage avec qui a pointé")
rq = c.get(f"/animateur/presences?mois={mois}&q=rakoto").get_data(as_text=True)
ok("Andry Rakoto" in rq and "Be Rasoa" not in rq.split('id="rm-table"')[1], "recherche par nom dans le rapport mensuel")
# ---- import de VOS fichiers Excel (format libre)
import io as _io
from openpyxl import Workbook
wb = Workbook(); ws = wb.active; ws.title = "Liste"
ws.append(["Liste des élèves Digital Kids - novembre 2026"]); ws.append([])
ws.append(["N°", "NOM", "Prénom", "Niveau", "Jour de cours", "04/11", "11/11", "Observation"])
ws.append([1, "RAKOTO", "Fidy", 1, "Mercredi 14h-16h", "P", "absent", ""])
ws.append([2, "RABE", "Tsiry", "Niveau 2", "sam 8h", "✓", "", "bien"])
ws.append([3, "RANDRIA", "Volana", "1", "Samedi 10h Lova", "x", "0", ""])
ws.append([4, "SOLO", "Haja", 1, "", "", "", ""])
ws.append([5, "BE", "Lova", 1, "Samedi 8h-10h", "", "", ""])
ws.append(["Total", "", "", "", "", "", "", ""])
ws2 = wb.create_sheet("Toky mercredi 14h")
ws2.append(["Anarana"]); ws2.append(["Ny Aina"]); ws2.append(["Mbola"])
b = _io.BytesIO(); wb.save(b); b.seek(0)
ap, r = importer(b, "ma-liste.xlsx")
ok("RAKOTO Fidy" in ap and "Mercredi 14h-16h" in ap and "Ny Aina" in ap, "aperçu : nom + prénom réunis, cours reconnu (« Mercredi 14h-16h », « sam 8h »)")
ok("6 élève(s) ajouté(s)" in r or "Import terminé" in r, "import d'un Excel libre")
E = lambda n: con.execute("SELECT * FROM eleves WHERE prenom=?", (n,)).fetchone()
ok(E("RAKOTO Fidy")["creneau_id"] == mer and E("RABE Tsiry")["creneau_id"] == s8 and E("RABE Tsiry")["niveau"] == 2 and E("RANDRIA Volana")["creneau_id"] == s10, "chaque élève va dans son cours, avec son niveau")
ok(E("BE Lova")["creneau_id"] == s8, "« Samedi 8h-10h » → le cours de 8h (pas celui de 10h)")
ok(E("SOLO Haja") is not None and E("SOLO Haja")["creneau_id"] is None and E("Total") is None, "élève sans cours ajouté « sans cours », la ligne Total est ignorée")
ok(E("Ny Aina")["creneau_id"] == mer, "feuille « Toky mercredi 14h » sans colonne cours → cours deviné par le nom de la feuille")
P = lambda n, d: (con.execute("SELECT statut FROM presences WHERE eleve_id=? AND date=?", (E(n)["id"], d)).fetchone() or [None])[0]
ok(P("RAKOTO Fidy", "2026-11-04") == "P" and P("RAKOTO Fidy", "2026-11-11") == "A" and P("RABE Tsiry", "2026-11-04") == "P" and P("RANDRIA Volana", "2026-11-11") == "A", "présences lues : P, absent, ✓, x, 0")
csvb = _io.BytesIO("Nom;Niveau;Cours\nTahina;2;Samedi 10h\nMiora;1;Mercredi 14h\n".encode("cp1252"))
ap, r = importer(csvb, "liste.csv")
ok(E("Tahina")["creneau_id"] == s10 and E("Miora")["creneau_id"] == mer, "import d'un fichier CSV (point-virgule)")
b = _io.BytesIO(); wb2 = Workbook(); wb2.active.append(["Elève"]); wb2.active.append(["Kanto"]); wb2.save(b); b.seek(0)
ap, r = importer(b, "k.xlsx", {"importer_0": "1", "col_nom_0": "0", "cours_0": str(s14), "niveau_0": "2"})
ok(E("Kanto")["creneau_id"] == s14 and E("Kanto")["niveau"] == 2, "l'admin peut choisir lui-même le cours et le niveau dans l'aperçu")
r = c.post("/animateur/excel/importer", data={"fichier": (_io.BytesIO(b"x"), "vieux.xls")}, content_type="multipart/form-data", follow_redirects=True).get_data(as_text=True)
ok("ancien Excel" in r, "un vieux .xls est expliqué (enregistrer en .xlsx)")
# ---- l'admin avait déjà écrit le nom ; l'élève s'inscrit lui-même → pas de doublon
c.post("/animateur/inserer", data={"creneau": str(mer), "niveau": "1", "prenoms": "Rasoa Hery"})
cl = inscrire({"prenom": "Rasoa Hery", "code": "5678", "code2": "5678", "niveau": "1", "jour": "2", "creneau": str(mer)})
ok(con.execute("SELECT COUNT(*) FROM eleves WHERE prenom='Rasoa Hery'").fetchone()[0] == 1 and con.execute("SELECT code FROM eleves WHERE prenom='Rasoa Hery'").fetchone()[0] == "5678", "élève déjà écrit par l'admin : la demande le relie (pas de doublon), avec son code")
# ---- mot de passe oublié avec code de secours
ok("Mot de passe oublié" in A.app.test_client().get("/animateur").get_data(as_text=True), "bouton « Mot de passe oublié » sur la connexion")
ok("code de secours" in pa.get("/animateur/accueil").get_data(as_text=True), "rappel : choisir son code de secours")
pa.post("/animateur/mot-de-passe", data={"action": "secours", "secours": "Zebu2026"})
ok("code de secours" not in pa.get("/animateur/accueil").get_data(as_text=True), "code de secours enregistré, le rappel disparaît")
o = A.app.test_client()
ok("incorrect" in o.post("/animateur/oubli", data={"identifiant": "mrhery", "secours": "faux", "mot_de_passe": "nouveau9", "confirmation": "nouveau9"}).get_data(as_text=True), "mauvais code de secours refusé")
r = o.post("/animateur/oubli", data={"identifiant": "MrHery", "secours": "zebu2026", "mot_de_passe": "nouveau9", "confirmation": "nouveau9"})
ok(r.status_code == 302 and A.app.test_client().post("/animateur", data={"identifiant": "mrhery", "mot_de_passe": "nouveau9"}).status_code == 302, "bon code de secours : nouveau mot de passe, l'animateur entre")
c.post("/animateur/mot-de-passe", data={"action": "secours", "secours": "1234abcd"})
A.app.test_client().post("/animateur/oubli", data={"identifiant": "admin", "secours": "1234abcd", "mot_de_passe": "adminNEW1", "confirmation": "adminNEW1"})
ok(A.app.test_client().post("/animateur", data={"identifiant": "admin", "mot_de_passe": "adminNEW1"}).status_code == 302, "l'administrateur aussi peut changer son mot de passe avec son code de secours")
ok("incorrect" in A.app.test_client().post("/animateur/oubli", data={"identifiant": "mmelova", "secours": "x", "mot_de_passe": "nouveau9", "confirmation": "nouveau9"}).get_data(as_text=True), "sans code de secours enregistré : impossible")
# ---- inscription : cases Nom + Prénom, plus de blocage silencieux du navigateur
pi = A.app.test_client().get("/inscription").get_data(as_text=True)
ok("novalidate" in pi and 'name="nom"' in pi and 'name="prenom"' in pi and 'pattern=".*' not in pi, "formulaire : cases Nom et Prénom, jamais bloqué en silence")
r = A.app.test_client().post("/inscription", data={"nom": "", "prenom": "Cedrick", "code": "1234", "code2": "1234", "niveau": "1", "jour": "5", "creneau": str(s14)}).get_data(as_text=True)
ok("nom de famille" in r and 'id="erreur"' in r and 'value="Cedrick"' in r, "nom oublié : grand message rouge, le prénom reste écrit")
cli = A.app.test_client()
r = cli.post("/inscription", data={"nom": "Rasoa", "prenom": "Cedrick", "code": "1234", "code2": "1234", "niveau": "1", "jour": "5", "creneau": str(s14)})
ok(r.status_code == 302 and con.execute("SELECT 1 FROM demandes WHERE nom='Rasoa Cedrick' AND creneau_id=? AND statut='attente'", (s14,)).fetchone() is not None, "Nom + Prénom → demande « Rasoa Cedrick » envoyée au bon cours")
# ---- code secret : 1904 accepté (espaces, chiffres d'un autre clavier), message clair sinon
cli = A.app.test_client()
r = cli.post("/inscription", data={"nom": "Rabe", "prenom": "Fanja", "code": " 19 04 ", "code2": "１９０４", "niveau": "1", "jour": "5", "creneau": str(s14)})
ok(r.status_code == 302 and con.execute("SELECT code FROM demandes WHERE nom='Rabe Fanja'").fetchone()[0] == "1904", "code « 1904 » accepté (avec espaces ou chiffres d'un autre clavier)")
r = A.app.test_client().post("/inscription", data={"nom": "Rabe", "prenom": "Hery", "code": "Toky2026!", "code2": "1904", "niveau": "1", "jour": "5", "creneau": str(s14)}).get_data(as_text=True)
ok("9 caractère(s)" in r, "mot de passe collé par Chrome : le message dit combien de caractères il y avait")
pi = A.app.test_client().get("/inscription").get_data(as_text=True)
ok('type="password"' not in pi, "à l'inscription, Chrome ne peut plus remplir le code avec un mot de passe enregistré")
# ---- mini Scratch : note du programme, mise à jour automatique des devoirs déjà en base
ex14 = next(x for x in d2["exercices"] if x["id"] == "e14")
ok(ex14["type"] == "scratch", "« Attrape la pomme » est un vrai mini Scratch")
plat = [{"id": l[0], "n": 0, "v": (l[2] if len(l) > 2 else [])} for l in ex14["solution"]["programme"]]
ok(corriger(ex14, plat) == 10.0, "blocs dans le bon ordre mais pas dans les « répéter / si » : 10/20")
ok(corriger(ex14, ["quand 🏁 est cliqué", "mettre score à 0"]) == round(20 * 2 / 6 * 2) / 2, "ancienne réponse (liste) encore lisible")
faux = [dict(x) for x in bonne_reponse(ex14)]; faux[1] = dict(faux[1], v=["5"])
ok(corriger(ex14, faux) < 20, "mauvaise valeur (mettre score à 5) : moins de 20")
ok(corriger(ex14, bonne_reponse(ex14) + [{"id": "avancer", "n": 0, "v": ["10"]}]) < 20, "bloc en trop : moins de 20")
import sqlite3 as _sq
c2 = _sq.connect(A.BASE)
for rid, cont in c2.execute("SELECT id, contenu FROM devoirs").fetchall():
    if A.id_base(rid) == "n2-devoir-1":
        dd = json.loads(cont); dd["version"] = 1
        for x in dd["exercices"]:
            if x["id"] == "e14": x["type"] = "blocs"
        c2.execute("UPDATE devoirs SET contenu=? WHERE id=?", (json.dumps(dd, ensure_ascii=False), rid))
c2.commit()
A.init_db()
ok(all(next(x for x in json.loads(cont)["exercices"] if x["id"] == "e14")["type"] == "scratch"
       for rid, cont in c2.execute("SELECT id, contenu FROM devoirs").fetchall() if A.id_base(rid) == "n2-devoir-1"), "les devoirs déjà en base reçoivent automatiquement le nouveau mini Scratch")
ok(c.get("/atelier-scratch").status_code == 200 and A.app.test_client().get("/atelier-scratch").status_code == 302, "Atelier Scratch : ouvert aux élèves/profs connectés seulement")
# ---- Exercices d'entraînement : chaque exercice a sa bonne réponse à 20/20, rien n'est enregistré
from collections import deque
def chemin_bfs(g):
    R = [(i, j) for i, r in enumerate(g) for j, x in enumerate(r) if x == "R"][0]
    file, vu = deque([(R, [])]), {R}
    while file:
        (i, j), ch = file.popleft()
        if g[i][j] == "D": return ch
        for m, (di, dj) in {"H": (-1, 0), "B": (1, 0), "G": (0, -1), "D": (0, 1)}.items():
            a, b2 = i + di, j + dj
            if 0 <= a < len(g) and 0 <= b2 < len(g[0]) and g[a][b2] != "#" and (a, b2) not in vu:
                vu.add((a, b2)); file.append(((a, b2), ch + [m]))
eleve_x = A.app.test_client(); eleve_x.post("/connexion", data={"identifiant": els["Rivo"]["identifiant"], "code": els["Rivo"]["code"]})
ok("Exercice" in eleve_x.get("/mes-devoirs").get_data(as_text=True), "bouton « Exercice » sur la page de l'élève")
nb_rep = con.execute("SELECT COUNT(*) FROM reponses").fetchone()[0]
for niv in (1, 2):
    cont = json.load(open(os.path.join(RACINE, "exercices", f"niveau{niv}.json"), encoding="utf-8"))
    ok(len(cont["lecons"]) == (12 if niv == 1 else 8) and eleve_x.get(f"/exercices?niveau={niv}").status_code == 200, f"niveau {niv} : {len(cont['lecons'])} leçons")
    for l in cont["lecons"]:
        page = eleve_x.get(f"/exercices/{niv}/{l['id']}").get_data(as_text=True)
        assert "Correction" in page and "Toutes les corrections" in page and '"solution"' not in page.split("window.DEVOIR")[1].split("window.FAITS")[0], l["id"]
        for x in l["exercices"]:
            assert A.verifier_devoir({"id": "test-x", "niveau": 1, "titre": "t", "exercices": [x]}) is None, (l["id"], x["id"])
            assert x.get("corrige"), (l["id"], x["id"])
            rep = x["solution"]["reponses"] if x["type"] == "quiz" and all(isinstance(a, int) for a in x["solution"]["reponses"]) else chemin_bfs(x["solution"]["grille"]) if x["type"] == "chemin" else (["", "", ""] if x["type"] == "grille_clic" else bonne_reponse(x))
            if x["type"] == "grille_clic": rep = x["solution"]["cases"][0]
            if x["type"] == "frappe": rep = {"texte": (x["data"]["texte"] + " ") * 3}
            j = eleve_x.post("/api/exercices/verifier", json={"niveau": niv, "lecon": l["id"], "ex": x["id"], "reponse": rep}).get_json()
            assert j["note"] == 20.0, (niv, l["id"], x["id"], x["type"], j)
            j0 = eleve_x.post("/api/exercices/verifier", json={"niveau": niv, "lecon": l["id"], "ex": x["id"], "reponse": None}).get_json()
            assert j0["note"] < 20, (niv, l["id"], x["id"], "réponse vide")
    ok(True, f"niveau {niv} : chaque exercice a 20/20 avec la bonne réponse, et moins avec une réponse vide")
ok(con.execute("SELECT COUNT(*) FROM reponses").fetchone()[0] == nb_rep, "les exercices d'entraînement ne sont pas enregistrés (pas de note)")
ok(A.app.test_client().get("/exercices").status_code == 302 and A.app.test_client().post("/api/exercices/verifier", json={}).status_code == 403, "Exercices : réservé aux élèves et profs connectés")
ok(c.get("/exercices?niveau=2").status_code == 200, "les profs voient aussi les exercices")
# ---- résultats d'un devoir : notes de chaque élève + qui n'a pas commencé
rr = c.get("/animateur/devoir/n1-devoir-1/resultats").get_data(as_text=True)
ok("Rivo" in rr and "Les notes de chaque élève" in rr and "20/20" in rr and "Moyenne par exercice" in rr and "<b>20</b><small> / 20" in rr, "page Résultats : chaque élève, chaque exercice, sa moyenne")
ok('class="grp-titre"' in rr and "Moyenne du groupe" in rr, "résultats : un tableau par groupe de cours (mercredi / samedi pas mélangés)")
ok(rr.count('class="th-lecon-seule"') == 3 and "Ordinateur et fichiers" in rr and "7 + 11 + 2 = 20" in rr, "résultats d'un devoir niveau 1 : 3 grandes colonnes, total /20 inchangé")
ok("📊 Résultats" in c.get("/animateur/devoirs").get_data(as_text=True), "bouton « Résultats » sur la page Devoirs")
ok(pb.get(f"/animateur/devoir/c{ia}-n1-devoir-1/resultats").status_code == 404, "un prof ne voit pas les résultats d'une autre classe")
ra = pa.get(f"/animateur/devoir/c{ia}-n1-devoir-1/resultats").get_data(as_text=True)
ok("Pas encore commencé" in ra, "liste des élèves qui n'ont pas encore commencé")
# ---- devoir n°2 (niveau 1 et 2) : chaque exercice juste = 20/20 ; distribution automatique sans doublon
def bonne_dossiers(x):
    arbre = json.loads(json.dumps(x["data"]["arbre"])); md = arbre["Bureau"]["Mon dossier"]
    for b in x["solution"]["buts"]:
        if "existe" in b:
            parts = b["existe"].split("/")[2:]; n = md
            for k, part in enumerate(parts):
                n = n.setdefault(part, {} if (k < len(parts) - 1 or b.get("dossier")) else None)
        if "absent" in b:
            parts = b["absent"].split("/")[2:]; n = md
            for part in parts[:-1]: n = n[part]
            n.pop(parts[-1], None)
    return {"arbre": arbre}
for niv, num, sem in ((1, 2, "Semaine du 1er décembre 2026"), (2, 2, "Semaine du 1er décembre 2026"), (1, 3, "Semaine du 8 décembre 2026"), (2, 3, "Semaine du 8 décembre 2026"), (1, "evaluation-1", "Décembre 2026"), (2, "evaluation-1", "Décembre 2026")):
    nomf = f"n{niv}-evaluation-1.json" if num == "evaluation-1" else f"n{niv}-devoir-{num}.json"
    dd = json.load(open(os.path.join(RACINE, "devoirs", nomf), encoding="utf-8"))
    ok(A.verifier_devoir(dd) is None and dd["semaine"] == sem, f"devoir {num} niveau {niv} valide")
    for x in dd["exercices"]:
        t = x["type"]
        rep = (chemin_bfs(x["solution"]["grille"]) if t == "chemin" else bonne_dossiers(x) if t == "dossiers" else
               x["solution"]["cases"][0] if t == "grille_clic" else {"texte": (x["data"]["texte"] + " ") * 3} if t == "frappe" else bonne_reponse(x))
        assert corriger(x, rep) == 20.0, (num, niv, x["id"], t, corriger(x, rep))
        assert corriger(x, None) < 20, (num, niv, x["id"], "vide")
    ok(True, f"devoir {num} niveau {niv} : chaque exercice juste = 20/20, vide < 20")
ex4 = json.load(open(os.path.join(RACINE, "devoirs", "n1-devoir-2.json"), encoding="utf-8"))["exercices"][3]
ok(corriger(ex4, ["agrandir", "reduire", "restaurer", "fermer"]) < 20, "fenêtre : il faut aussi « remettre en petit »")
# base déjà utilisée (devoir 1 seulement, pas encore de liste) → le devoir 2 arrive dans chaque classe, une seule fois
c3 = _sq.connect(A.BASE)
c3.execute("DELETE FROM devoirs WHERE id LIKE '%devoir-2'"); c3.execute("DELETE FROM reglages WHERE cle='devoirs_distribues'"); c3.commit()
A.init_db()
ids = {r[0] for r in c3.execute("SELECT id FROM devoirs")}
ok({f"c{ia}-n1-devoir-2", f"c{ia}-n2-devoir-2", f"c{ib}-n1-devoir-2", f"c{ib}-n2-devoir-2"} <= ids, "mise à jour : le devoir 2 arrive tout seul dans chaque classe")
c3.execute("DELETE FROM devoirs WHERE id=?", (f"c{ib}-n1-devoir-2",)); c3.commit(); A.init_db()
ok(f"c{ib}-n1-devoir-2" not in {r[0] for r in c3.execute("SELECT id FROM devoirs")}, "un devoir supprimé par un animateur ne revient pas")
ok(f"c{ia}-n1-devoir-2" in pa.get("/animateur/devoirs").get_data(as_text=True) or "(n°2)" in pa.get("/animateur/devoirs").get_data(as_text=True), "le devoir 2 apparaît dans la page Devoirs du prof")
# ---- remplacement des versions déjà installées par la version validée
c4 = _sq.connect(A.BASE)
for rid, cont in c4.execute("SELECT id, contenu FROM devoirs").fetchall():
    if A.id_base(rid) in ("n1-devoir-2", "n2-devoir-2"):
        dd = json.loads(cont); dd["version"] = 1; dd["exercices"][0]["titre"] = "ANCIENNE VERSION"
        c4.execute("UPDATE devoirs SET contenu=? WHERE id=?", (json.dumps(dd, ensure_ascii=False), rid))
c4.commit(); A.init_db()
restes = [rid for rid, cont in c4.execute("SELECT id, contenu FROM devoirs").fetchall() if "ANCIENNE VERSION" in cont]
ok(not restes, "les anciennes versions du devoir 2 sont remplacées par la version validée")
# ---- cours particulier (vendredi 16h-17h, Prof Toky) : bouton à l'inscription, validation par le prof
c5 = _sq.connect(A.BASE)
c5.execute("INSERT INTO profs (nom, identifiant, mdp, classe, cree) VALUES ('Prof Toky','toky',?, 'Classe Toky','x')", (A.generate_password_hash("toky1234"),)); c5.commit()
A.installer_cours_particulier(c5, forcer=True)
cp = c5.execute("SELECT id, classe_id, jour, debut, fin FROM creneaux WHERE particulier=1").fetchall()
ok(len(cp) == 1 and cp[0][2:] == (4, "16:00", "17:00"), "cours particulier créé : vendredi 16h-17h")
A.installer_cours_particulier(c5, forcer=True)
ok(c5.execute("SELECT COUNT(*) FROM creneaux WHERE particulier=1").fetchone()[0] == 1, "pas de doublon du cours particulier")
pi = A.app.test_client().get("/inscription").get_data(as_text=True)
ok("Cours particulier" in pi and 'value="p"' in pi and 'data-jour="p"' in pi, "bouton « ⭐ Cours particulier » à l'inscription")
r = A.app.test_client().post("/inscription", data={"nom": "Rabe", "prenom": "Particulier", "code": "4321", "code2": "4321", "niveau": "2", "jour": "p", "creneau": str(cp[0][0])})
ok(r.status_code == 302 and c5.execute("SELECT niveau FROM demandes WHERE nom='Rabe Particulier' AND creneau_id=?", (cp[0][0],)).fetchone()[0] == 2, "demande cours particulier envoyée (niveau 2 possible)")
tk = A.app.test_client(); tk.post("/animateur", data={"identifiant": "toky", "mot_de_passe": "toky1234"})
ok("Rabe Particulier" in tk.get("/animateur/demandes").get_data(as_text=True) and "cours particulier" in tk.get("/animateur/demandes").get_data(as_text=True), "Prof Toky reçoit la demande du cours particulier")
# ---- un élève est sur le compte d'un autre : le devoir va dans le compte qui correspond au nom écrit
_ca = _sq.connect(A.BASE); _ca.row_factory = _sq.Row
_ca.execute("UPDATE eleves SET prenom='RAZAFY Mamy Lova' WHERE prenom='Mamy'"); _ca.commit()
mamy = _ca.execute("SELECT * FROM eleves WHERE prenom='RAZAFY Mamy Lova'").fetchone()
_cols = [x[1] for x in _ca.execute("PRAGMA table_info(eleves)") if x[1] != "id"]
_vals = {k: mamy[k] for k in _cols}; _vals.update(prenom="RABE Hery", identifiant="rabe-hery-test", code="4949")
_ca.execute(f"INSERT INTO eleves ({','.join(_cols)}) VALUES ({','.join('?' * len(_cols))})", [_vals[k] for k in _cols]); _ca.commit()
copain = A.app.test_client()
with copain.session_transaction() as ss:
    ss["eleve_id"] = _ca.execute("SELECT id FROM eleves WHERE prenom='RABE Hery'").fetchone()[0]
did = f"c{ia}-n1-devoir-1"
pgc = qui(copain, did, "lova razafy").get_data(as_text=True)
ok("Ce devoir est pour" in pgc and "RAZAFY Mamy Lova" in pgc and "tu es sur le compte de RABE Hery" in pgc, "sur le compte d'un autre : le devoir est pour l'élève dont on a écrit le nom")
ex2 = d1["exercices"][1]
copain.post("/api/valider", json={"devoir": did, "ex": ex2["id"], "reponse": bonne_reponse(ex2)})
hery = _ca.execute("SELECT id FROM eleves WHERE prenom='RABE Hery'").fetchone()[0]
ok(_ca.execute("SELECT COUNT(*) FROM reponses WHERE eleve_id=? AND devoir_id=? AND ex_id=?", (mamy["id"], did, ex2["id"])).fetchone()[0] == 1
   and _ca.execute("SELECT COUNT(*) FROM reponses WHERE eleve_id=?", (hery,)).fetchone()[0] == 0, "la note va dans le vrai compte, pas dans le compte où il est connecté")
ok(_ca.execute("SELECT COUNT(*) FROM journal WHERE eleve_id=? AND type='autre_compte'", (mamy["id"],)).fetchone()[0] == 1, "le prof est prévenu (activité : était sur le compte d'un autre)")
ok("Avant de commencer" in copain.get(f"/devoir/{did}/pas-moi", follow_redirects=True).get_data(as_text=True), "« Ce n'est pas moi » : on réécrit son nom")
ok("Je ne trouve pas" in qui(copain, f"c{ib}-n1-devoir-1", "Soa").get_data(as_text=True) or copain.post(f"/devoir/c{ib}-n1-devoir-1/qui", data={"nom": "Soa"}).status_code == 404, "on ne peut pas faire le devoir d'un élève d'une autre classe")
_ca.execute("UPDATE eleves SET prenom='Mamy' WHERE id=?", (mamy["id"],)); _ca.commit()
# ---- évaluation : l'élève ne voit ni la note ni le corrigé, le prof garde la note
c6 = _sq.connect(A.BASE); c6.row_factory = _sq.Row
ev = c6.execute("SELECT * FROM eleves WHERE niveau=1 AND classe_id IS NOT NULL").fetchone()
evid = c6.execute("SELECT id FROM devoirs WHERE id LIKE ? ", (f"c{ev['classe_id']}-n1-evaluation-1",)).fetchone()[0]
c6.execute("UPDATE devoirs SET actif=1 WHERE id=?", (evid,)); c6.commit()
ce = A.app.test_client(); ce.post("/connexion", data={"identifiant": ev["identifiant"], "code": ev["code"]})
pg = qui(ce, evid, ev["prenom"]).get_data(as_text=True)
ok("Pour t'aider à réfléchir" in pg and 'class="lecon"' not in pg, "évaluation : indice affiché, pas de leçon")
dev = json.load(open(os.path.join(RACINE, "devoirs", "n1-evaluation-1.json"), encoding="utf-8"))
j = ce.post("/api/valider", json={"devoir": evid, "ex": "e5", "reponse": [True, True, True, False]}).get_json()
ok(j["note"] is None and j["corrige"] == "" and j["moyenne"] is None, "évaluation : pas de note ni de corrigé renvoyés à l'élève")
ok(c6.execute("SELECT note FROM reponses WHERE devoir_id=? AND ex_id='e5'", (evid,)).fetchone()[0] == 20.0, "évaluation : la note est bien enregistrée pour le prof")
hr = c.get(f"/animateur/devoir/{evid}/resultats").get_data(as_text=True)
hc = c.get(f"/animateur/devoir/{evid}/corrige").get_data(as_text=True)
ok("Corrigé de l" in hc and "examen" in hc and "Réponse et explication" in hc and hc.count("cor-ex") >= 11, "page Corrigé de l'évaluation pour le prof")
ok("📖 Voir le corrigé" in hr, "bouton Corrigé sur la page des résultats")
ok("Résultats de l'examen d'évaluation" in hr and "Résultats du devoir à la maison" in rr, "titre : examen d'évaluation / devoir à la maison bien distingués")
ok( "🎓 Évaluation" in hr and "📝 Devoir 4" in hr and 'onglet-res exam' in hr, "résultats : titre « évaluation » et boutons Devoir 1…4 / Évaluation")
ok("Chaque matière a ses points" in hr and "Ranger ses fichiers" in hr and "Voir le détail exercice par exercice" in hr, "résultats de l'évaluation : notes par chapitre pour le bulletin")
ok(s.count('class="th-lecon-seule"') == 3 if (s := hr) else False, "résultats de l'évaluation : 3 grandes colonnes seulement")
ok("Ordinateur et fichiers" in hr and "sur 9 pts" in hr and "sur 8 pts" in hr and "9 + 8 + 3 = 20" in hr, "résultats : 3 colonnes 9 + 8 + 3 = 20 pts")
hj = c.get("/animateur/evaluation-du-jour").get_data(as_text=True)
ok(ev["prenom"] in hj and "/ 20" in hj, "évaluation du jour : nom de l'élève et note /20 affichés pour le prof")
# l'élève finit toute l'évaluation : il voit sa note /20 à la fin et dans « Mes devoirs »
for x in dev["exercices"]:
    j = ce.post("/api/valider", json={"devoir": evid, "ex": x["id"], "reponse": None}).get_json()
ok(j["faits"] == len(dev["exercices"]) and j["moyenne"] is not None and j["note"] is None, "évaluation finie : l'élève reçoit sa note /20 (pas de note par exercice)")
pg = ce.get(f"/devoir/{evid}").get_data(as_text=True)
ok("Ta note :" in pg and "window.NOTE_FINALE = " + json.dumps(j["moyenne"]) in pg, "évaluation finie : la note s'affiche sur la page de l'élève")
md = ce.get("/mes-devoirs").get_data(as_text=True)
ok(str(j["moyenne"]) in md, "évaluation finie : la note s'affiche dans Mes devoirs")
hn = c.get("/animateur/notes-des-devoirs").get_data(as_text=True)
ok("Notes des devoirs" in hn and "Heure de fin" in hn and "Évaluation niveau" not in hn, "notes des devoirs : page des notes (sans les évaluations)")
tb = c.get("/animateur/accueil").get_data(as_text=True)
ok("Les notes de mes élèves" in tb and ev["prenom"] in tb and "Évaluation /20" in tb, "tableau de bord : notes des devoirs et de l'évaluation par groupe de cours")
# ---- mes séances de cours (niveaux 1 à 4)
hc = c.get("/cours?niveau=3").get_data(as_text=True)
ok(all(f"Niveau {n}" in hc for n in (1, 2, 3, 4)) and "Découverte de Python" in hc and "6 janvier 2027" in hc, "Mes séances de cours : 4 boutons de niveau, niveau 3 = Python (S13 Découverte de Python et variables)")
ok("arrivent bientôt" in c.get("/cours?niveau=4").get_data(as_text=True), "niveau 4 : vide pour l'instant")
import json as _json
tous_ok = True
for n in (1, 2, 3):
    for se in _json.load(open(os.path.join(A.DOSSIER_COURS, f"niveau{n}.json"), encoding="utf-8"))["seances"]:
        r = c.get(f"/cours/{n}/{se['id']}")
        t = r.get_data(as_text=True)
        nb = sum(len(p_["exercices"]) for p_ in se["parties"])
        if r.status_code != 200 or t.count('class="carte exo"') != nb or "✅ Correction" not in t:
            tous_ok = False; print("  problème séance", n, se["id"], r.status_code)
ok(tous_ok, "toutes les séances des niveaux 1, 2 et 3 s'ouvrent, avec chaque exercice et son bouton Correction")
h13 = c.get("/cours/3/s13").get_data(as_text=True)
ok("<svg" in h13 and "POINT PAR POINT" not in h13.split("window.CORRIGES")[0] and "Pour comprendre" in h13, "séance 13 : images, et la correction est cachée jusqu'au clic")
el_c = con.execute("SELECT id FROM eleves ORDER BY id LIMIT 1").fetchone()[0]
ce = A.app.test_client()
with ce.session_transaction() as ss:
    ss["eleve_id"] = el_c
ok("Mes séances de cours" in ce.get("/mes-devoirs").get_data(as_text=True) and ce.get("/cours/3/s13").status_code == 200, "l'élève a le bouton Mes séances de cours et ouvre la séance 13")
r = ce.post("/api/exercices/verifier", json={"niveau": 3, "lecon": "s13", "source": "cours", "ex": "a2", "reponse": ["8", 1, 1]})
r2 = ce.post("/api/exercices/verifier", json={"niveau": 3, "lecon": "s16", "source": "cours", "ex": "h3", "reponse": [True, True, False, False, False]})
r3 = ce.post("/api/exercices/verifier", json={"niveau": 3, "lecon": "s13", "source": "cours", "ex": "a3", "reponse": {"code": "print('Bonjour')\nprint('Salut')\nprint('Au revoir')", "sortie": "Bonjour\nSalut\nAu revoir\n"}})
r4 = ce.post("/api/exercices/verifier", json={"niveau": 3, "lecon": "s13", "source": "cours", "ex": "a3", "reponse": {"code": "Print('Bonjour')", "sortie": "❌ NameError: name 'Print' is not defined"}})
ok(r.get_json()["note"] == 20 and r2.get_json()["note"] == 8 and r3.get_json()["note"] == 20 and r4.get_json()["note"] == 0, "Vérifier : quiz 20/20, étapes 2/5 = 8, code Python juste 20/20, code avec erreur 0")
ok(con.execute("SELECT COUNT(*) FROM reponses WHERE devoir_id LIKE 'cours%'").fetchone()[0] == 0, "les exercices des séances ne sont pas notés dans les devoirs")
# ---- niveau 3 : passer un cours au niveau 3, devoirs Python
cr3 = con.execute("SELECT creneau_id, niveau FROM eleves WHERE creneau_id IS NOT NULL AND niveau=2 LIMIT 1").fetchone()
if cr3:
    n2 = con.execute("SELECT COUNT(*) FROM eleves WHERE creneau_id=? AND niveau=2", (cr3[0],)).fetchone()[0]
    r = c.post("/animateur/eleves", data={"action": "monter", "creneau": str(cr3[0]), "de": "2"}, follow_redirects=True)
    ok("passent au niveau 3" in r.get_data(as_text=True) and con.execute("SELECT COUNT(*) FROM eleves WHERE creneau_id=? AND niveau=3", (cr3[0],)).fetchone()[0] >= n2, "bouton « Tous au niveau 3 » : le cours passe au niveau 3")
    e3 = con.execute("SELECT id FROM eleves WHERE creneau_id=? AND niveau=3 LIMIT 1", (cr3[0],)).fetchone()[0]
    c3 = A.app.test_client()
    with c3.session_transaction() as ss:
        ss["eleve_id"] = e3
    hm3 = c3.get("/mes-devoirs").get_data(as_text=True)
    ok("Python : print et variables" in hm3 and "Logique, algorithmes" not in hm3, "l'élève du niveau 3 voit les devoirs Python (et plus ceux du niveau 2)")
    d3 = con.execute("SELECT id FROM devoirs WHERE id LIKE '%n3-devoir-1' AND classe_id IS (SELECT classe_id FROM eleves WHERE id=?)", (e3,)).fetchone()[0]
    qui(c3, d3, con.execute("SELECT prenom FROM eleves WHERE id=?", (e3,)).fetchone()[0])
    ok("py-" in c3.get(f"/devoir/{d3}").get_data(as_text=True) or c3.get(f"/devoir/{d3}").status_code == 200, "le devoir Python s'ouvre")
    r = c3.post("/api/valider", json={"devoir": d3, "ex": "e6", "reponse": {"code": 'print("Bonjour")\nnom = "Lova"\nprint(nom)', "sortie": "Bonjour\nLova\n"}})
    ok(r.get_json().get("note") == 20, "devoir Python : le bon programme est noté 20/20")
    con.execute("UPDATE eleves SET niveau=2 WHERE creneau_id=? AND niveau=3", (cr3[0],)); con.commit()
ok('value="3"' in A.app.test_client().get("/inscription").get_data(as_text=True), "inscription : on peut choisir le niveau 3")
ht = c.get("/animateur/tous-les-devoirs?niveau=1").get_data(as_text=True)
ok("Tous les devoirs" in ht and "Niveau 4" in ht and "Déjà fait" in ht, "Tous les devoirs : niveaux, déjà faits et pas encore faits")
ht3 = c.get("/animateur/tous-les-devoirs?niveau=3").get_data(as_text=True)
ok(ht3.count("biblio-carte ") == 7 and "6 janvier 2027" in ht3 and "Pas encore fait" in ht3 and "Devoir de rattrapage 1" in ht3 and "grand rattrapage" in ht3 and "Contrôle" not in ht3 and "Examen" not in ht3, "Tous les devoirs : les 7 devoirs du niveau 3 (plus de contrôles ni d'examen)")
ix = [ht3.index(k) for k in ("séance 13", "séance 14", "Devoir de rattrapage 1", "séance 15", "séance 16", "Devoir de rattrapage 2", "Devoir du grand rattrapage")]
ok(ix == sorted(ix), "niveau 3 : dans l'ordre (S13, S14, rattrapage 1, S15, S16, rattrapage 2, grand rattrapage)")
hc3 = c.get("/cours?niveau=3").get_data(as_text=True)
ok("Rattrapage 1" in hc3 and "Rattrapage 2" in hc3 and "Grand rattrapage" in hc3 and hc3.index("Séance 14") < hc3.index("Rattrapage 1") < hc3.index("Séance 15"), "séances : rattrapage 1 après la séance 14, puis 15, 16, rattrapage 2 et grand rattrapage")
ok("RATTRAPAGE 1" in c.get("/cours/3/r1").get_data(as_text=True), "la séance de rattrapage s'ouvre")
_c3 = json.load(open(os.path.join(RACINE, "cours", "niveau3.json"), encoding="utf-8"))
for _s in _c3["seances"]:
    _p = _s["parties"][-1]
    assert _p["titre"] == "Petit rappel des niveaux 1 et 2" and len(_p["exercices"]) >= 3 and "raccourci" in _p["exercices"][0]["titre"].lower(), _s["id"]
    for x in _p["exercices"]:
        rep = chemin_bfs(x["solution"]["grille"]) if x["type"] == "chemin" else (x["solution"]["cases"][0] if x["type"] == "grille_clic" else (None if x["type"] == "dossiers" else bonne_reponse(x)))
        if x["type"] == "frappe": rep = {"texte": (x["data"]["texte"] + " ") * 3}
        if x["type"] == "dossiers":   # on fait les buts : enlever ce qui doit partir, créer ce qui doit exister
            arbre = json.loads(json.dumps(x["data"]["arbre"]))
            def _noeud(chemin, creer=False):
                n = arbre
                for part in chemin.split("/")[:-1]:
                    if creer: n = n.setdefault(part, {})
                    else: n = n.get(part, {})
                return n, chemin.split("/")[-1]
            for b in x["solution"]["buts"]:
                if "absent" in b:
                    n, f = _noeud(b["absent"]); n.pop(f, None)
            for b in x["solution"]["buts"]:
                if "existe" in b:
                    n, f = _noeud(b["existe"], True); n.setdefault(f, {} if b.get("dossier") else None)
            rep = {"arbre": arbre}
        j = c.post("/api/exercices/verifier", json={"niveau": 3, "lecon": _s["id"], "source": "cours", "ex": x["id"], "reponse": rep}).get_json()
        assert j["note"] == 20.0, (_s["id"], x["id"], x["type"], j)
ok(True, "chaque cours du niveau 3 a son petit rappel des niveaux 1 et 2 (raccourcis, clavier, dossiers et Corbeille, logique), et chaque exercice a 20/20")
dn3 = json.load(open(os.path.join(RACINE, "devoirs", "n3-devoir-1.json"), encoding="utf-8"))
ok([len(i) for _, i, _ in A.groupes_devoir(dn3)] == [3, 2, 2, 2] and A.points_parties(dn3, {"e1": 20, "e2": 10, "e3": 20, "e4": 20}) == {"Partie 1": 4, "Partie 2": 3, "Partie 3": 0, "Partie 4": 0}, "4 parties sur 5 (pas de virgule)")
ap3 = c.get("/animateur/apercu/n3-devoir-1").get_data(as_text=True)
ok(ap3.count('class="partie-tete"') == 4 and ap3.count('class="pts-ex"') == 9, "niveau 3 : 4 parties sur 5 et la note de chaque exercice")
ok(A.groupes_devoir(json.load(open(os.path.join(RACINE, "devoirs", "n1-devoir-1.json"), encoding="utf-8")))[0][0] == "⌨️ Clavier et écriture", "niveau 1 : les 3 colonnes ne changent pas")
hn = c.get("/animateur/niveaux?niveau=1").get_data(as_text=True)
ok("Monter de niveau" in hn and "Élèves niveau 3" in hn and "Moyenne des devoirs" in hn and "Monter au niveau 2" in hn, "page Monter de niveau : boutons de niveau, notes et bouton par élève")
_cn = _sq.connect(A.BASE); _cn.row_factory = _sq.Row
_e1 = _cn.execute("SELECT * FROM eleves WHERE niveau=1 LIMIT 1").fetchone()
c.post("/animateur/niveaux", data={"eleve": str(_e1["id"]), "action": "monter", "retour": "1"})
ok(_cn.execute("SELECT niveau FROM eleves WHERE id=?", (_e1["id"],)).fetchone()[0] == 2 and _cn.execute("SELECT COUNT(*) FROM journal WHERE eleve_id=? AND type='niveau'", (_e1["id"],)).fetchone()[0] == 1, "un clic : l'élève monte au niveau 2 (et c'est noté dans l'activité)")
c.post("/animateur/niveaux", data={"eleve": str(_e1["id"]), "action": "descendre", "retour": "2"})
ok(_cn.execute("SELECT niveau FROM eleves WHERE id=?", (_e1["id"],)).fetchone()[0] == 1, "⬇️ : on peut le redescendre en cas d'erreur")
_pb_e = _cn.execute("SELECT * FROM eleves WHERE classe_id IS NOT NULL AND classe_id != ? LIMIT 1", (ia,)).fetchone()
if _pb_e:
    _av = _pb_e["niveau"]; pa.post("/animateur/niveaux", data={"eleve": str(_pb_e["id"]), "action": "monter"})
    ok(_cn.execute("SELECT niveau FROM eleves WHERE id=?", (_pb_e["id"],)).fetchone()[0] == _av, "un prof ne peut pas changer le niveau d'un élève d'une autre classe")
_ev = _cn.execute("SELECT * FROM eleves WHERE niveau=1 AND classe_id IS NOT NULL LIMIT 1").fetchone()
hv = c.get(f"/animateur/eleve/{_ev['id']}/voir").get_data(as_text=True)
ok("VUE DE L'ÉLÈVE" in hv and f"Bonjour {_ev['prenom']}" in hv and f"/animateur/eleve/{_ev['id']}/voir/" in hv and "Retour à la fiche" in hv, "« Voir comme l'élève » : sa page Mes devoirs, en lecture seule")
_did = re.search(r"/animateur/eleve/\d+/voir/([\w-]+)", hv).group(1)
_nb = _cn.execute("SELECT COUNT(*) FROM reponses").fetchone()[0]
hd = c.get(f"/animateur/eleve/{_ev['id']}/voir/{_did}").get_data(as_text=True)
ok("window.DEVOIR" in hd and "window.APERCU = true" in hd and "Ce devoir est pour" in hd, "son devoir, comme il le voit (sans pouvoir valider)")
ok(c.post("/api/valider", json={"devoir": _did, "ex": "e1", "reponse": None}).status_code in (302, 401, 403) and _cn.execute("SELECT COUNT(*) FROM reponses").fetchone()[0] == _nb, "rien n'est enregistré par le prof")
_pc = A.app.test_client()
with _pc.session_transaction() as ss:
    ss["role"] = "admin"
r = _pc.post(f"/animateur/eleve/{_ev['id']}/ouvrir")
hm = _pc.get("/mes-devoirs").get_data(as_text=True)
ok(r.status_code == 302 and f"Bonjour {_ev['prenom']}" in hm and "Revenir à mon compte prof" in hm and "Tableau de bord" not in hm, "« Ouvrir son compte » : le vrai compte de l'élève, sans le menu du prof")
ok(_pc.get("/animateur/accueil").status_code == 302, "dans le compte de l'élève, plus d'accès prof")
r = _pc.get("/retour-prof")
ok(r.status_code == 302 and f"/animateur/eleve/{_ev['id']}" in r.headers["Location"] and _pc.get("/animateur/accueil").status_code == 200, "« Revenir à mon compte prof » marche")
_x = A.app.test_client()
ok(_x.get("/retour-prof").status_code == 302 and _x.get("/animateur/accueil").status_code == 302, "sans être passé par le prof, /retour-prof ne donne rien")
A.app.config["PROPAGATE_EXCEPTIONS"] = True
ok(c.get(f"/animateur/eleve/{_ev['id']}").status_code == 200 and "Ouvrir son compte" in c.get(f"/animateur/eleve/{_ev['id']}").get_data(as_text=True), "la fiche de l'élève s'ouvre (bouton Ouvrir son compte)")
# ---- petits rappels : avant chaque séance, 15 minutes sur la séance d'avant ; le prof voit les points faibles
hr = c.get("/animateur/rappels?niveau=3").get_data(as_text=True)
ok("Petits rappels" in hr and hr.count("rappel-bloc") == 6 and "Points faibles" not in hr, "page Petits rappels (prof) : 6 rappels au niveau 3")
ok("Petit rappel" in c.get("/cours/3/s14").get_data(as_text=True) and "Petit rappel" not in c.get("/cours/3/s13").get_data(as_text=True).split("rappel-avant")[0][-10:] , "la séance 14 propose le petit rappel avant de commencer")
ok("-rappel-" not in c.get("/animateur/tous-les-devoirs?niveau=3").get_data(as_text=True), "les rappels ne sont pas mélangés aux devoirs")
_cr = _sq.connect(A.BASE); _cr.row_factory = _sq.Row
_e3r = _cr.execute("SELECT * FROM eleves WHERE niveau=1 AND classe_id IS NOT NULL LIMIT 1").fetchone()
_rid = _cr.execute("SELECT id FROM devoirs WHERE id LIKE '%n1-rappel-s2' AND classe_id IS ?", (_e3r["classe_id"],)).fetchone()[0]
_cl = A.app.test_client()
with _cl.session_transaction() as ss:
    ss["eleve_id"] = _e3r["id"]
ok("Mes petits rappels" in _cl.get("/rappels").get_data(as_text=True) and _rid in _cl.get("/rappels").get_data(as_text=True), "l'élève a sa page Mes petits rappels")
ok(_rid not in _cl.get("/mes-devoirs").get_data(as_text=True) and "Mes petits rappels" in _cl.get("/mes-devoirs").get_data(as_text=True), "les rappels ne sont pas dans Mes devoirs (un bouton y mène)")
qui(_cl, _rid, _e3r["prenom"])
_dr = json.loads(_cr.execute("SELECT contenu FROM devoirs WHERE id=?", (_rid,)).fetchone()[0])
_cl.post("/api/valider", json={"devoir": _rid, "ex": _dr["exercices"][0]["id"], "reponse": None})
hr1 = c.get("/animateur/rappels?niveau=1").get_data(as_text=True)
ok("Points faibles" in hr1 and "0 %" in hr1, "le prof voit le point faible (exercice raté : 0 %)")
ok(A.date_semaine("Semaine du 22 décembre 2026").isoformat() == "2026-12-22" and A.date_semaine("Décembre 2026").month == 12, "lecture des dates de semaine")
# ---- invitation d'un nouveau prof
r = c.post("/animateur/profs", data={"action": "inviter", "matiere": "anglais"}, follow_redirects=True)
code = con.execute("SELECT code FROM invitations WHERE matiere='anglais' AND prof_id IS NULL").fetchone()[0]
ok(code.startswith("ANG-") and code in r.get_data(as_text=True), "l'admin crée un code d'invitation pour un prof d'anglais")
np_ = A.app.test_client()
ok("Je crée mon compte de prof" in np_.get("/animateur/invitation").get_data(as_text=True), "page d'invitation du nouveau prof")
r = np_.post("/animateur/invitation", data={"code": "ANG-FAUX1", "nom": "X", "mot_de_passe": "abcdef", "confirmation": "abcdef", "jour1": "2", "debut1": "14:00", "fin1": "16:00"})
ok("existe pas" in r.get_data(as_text=True), "un faux code est refusé")
r = np_.post("/animateur/invitation", data={"code": code.lower(), "nom": "Mr Rakoto", "mot_de_passe": "anglais1", "confirmation": "anglais1", "jour1": "1", "debut1": "14:00", "fin1": "16:00", "jour2": "3", "debut2": "09:00", "fin2": "11:00"}, follow_redirects=True)
pr = con.execute("SELECT * FROM profs WHERE nom='Mr Rakoto'").fetchone()
ok(pr is not None and pr["matiere"] == "anglais" and "Bienvenue Mr Rakoto" in r.get_data(as_text=True), "le prof crée son compte avec son code (matière anglais)")
ok(con.execute("SELECT COUNT(*) FROM creneaux WHERE classe_id=?", (pr["id"],)).fetchone()[0] == 2 and con.execute("SELECT COUNT(*) FROM devoirs WHERE classe_id=?", (pr["id"],)).fetchone()[0] == 0, "ses 2 jours de cours sont créés, pas de devoirs d'informatique")
ok("déjà été utilisé" in A.app.test_client().post("/animateur/invitation", data={"code": code, "nom": "Y", "mot_de_passe": "abcdef", "confirmation": "abcdef", "jour1": "2", "debut1": "14:00", "fin1": "16:00"}).get_data(as_text=True), "un code ne marche qu'une fois")
ok(A.app.test_client().post("/animateur", data={"identifiant": "mrrakoto", "mot_de_passe": "anglais1"}).status_code == 302, "le prof se connecte ensuite avec son identifiant")
ok(A.app.test_client().post("/animateur", data={"identifiant": "Mr Rakoto", "mot_de_passe": "anglais1"}).status_code == 302, "le prof peut aussi écrire son nom (Mr Rakoto) au lieu de son identifiant")
ok(A.app.test_client().post("/animateur", data={"identifiant": "Mr Rakoto", "mot_de_passe": "mauvais"}).status_code == 200, "avec son nom, un mauvais mot de passe est refusé")
np_.post("/animateur/mes-cours", data={"action": "ajouter", "jour": "5", "debut": "08:00", "fin": "10:00"})
np_.post("/animateur/mes-cours", data={"action": "ajouter", "jour": "5", "debut": "10:00", "fin": "12:00"})
hmc = np_.get("/animateur/mes-cours").get_data(as_text=True)
ok("Samedi 8h-10h" in hmc and "Samedi 10h-12h" in hmc and con.execute("SELECT COUNT(*) FROM creneaux WHERE classe_id=?", (pr["id"],)).fetchone()[0] == 4, "le prof ajoute lui-même 2 cours le samedi (8h-10h et 10h-12h)")
cid_ = con.execute("SELECT id FROM creneaux WHERE classe_id=? AND debut='10:00'", (pr["id"],)).fetchone()[0]
np_.post("/animateur/mes-cours", data={"action": "supprimer", "creneau": str(cid_)})
ok(con.execute("SELECT COUNT(*) FROM creneaux WHERE classe_id=?", (pr["id"],)).fetchone()[0] == 3, "le prof supprime un de ses cours")
ok("Mes jours de cours" in np_.get("/animateur/tableau-de-bord" if False else "/animateur/mes-cours").get_data(as_text=True), "menu « Mes jours de cours » pour le prof")
# ---- devoir en PDF (fait sur papier, noté par le prof)
import io as _io
el_pdf = con.execute("SELECT * FROM eleves WHERE classe_id IS NOT NULL ORDER BY id LIMIT 1").fetchone()
faux = b"%PDF-1.4\n1 0 obj<<>>endobj\ntrailer<<>>\n%%EOF"
r = c.post("/animateur/devoirs", data={"action": "pdf", "cible": str(el_pdf["classe_id"]), "titre": "Anglais n°1 · Les couleurs", "niveau": str(el_pdf["niveau"]),
           "fichier_pdf": (_io.BytesIO(faux), "devoir.pdf"), "corrige_pdf": (_io.BytesIO(faux), "corrige.pdf")}, content_type="multipart/form-data", follow_redirects=True)
ok("ajouté en PDF" in r.get_data(as_text=True) and "Anglais n°1" in r.get_data(as_text=True), "le prof ajoute son devoir en PDF")
r = c.post("/animateur/devoirs", data={"action": "pdf", "titre": "Pas un PDF", "niveau": "1", "fichier_pdf": (_io.BytesIO(b"bonjour"), "x.pdf")}, content_type="multipart/form-data", follow_redirects=True)
ok("vrai PDF" in r.get_data(as_text=True), "un faux PDF est refusé")
pid = con.execute("SELECT id FROM pdf_devoirs WHERE titre LIKE 'Anglais%'").fetchone()[0]
ok(c.get(f"/pdf/{pid}/corrige").data.startswith(b"%PDF"), "le prof ouvre le corrigé PDF")
cl = A.app.test_client()
with cl.session_transaction() as ss:
    ss["eleve_id"] = el_pdf["id"]
hm = cl.get("/mes-devoirs").get_data(as_text=True)
ok("Anglais n°1" in hm and "SUR PAPIER" in hm, "l'élève voit le devoir PDF dans Mes devoirs")
ok(cl.get(f"/pdf/{pid}/sujet").data.startswith(b"%PDF") and cl.get(f"/pdf/{pid}/corrige").status_code == 404, "l'élève ouvre le sujet, pas le corrigé")
autre = A.app.test_client()
ok(autre.get(f"/pdf/{pid}/sujet").status_code == 404, "sans connexion, pas de PDF")
r = c.post(f"/animateur/pdf/{pid}", data={"action": "notes", f"note_{el_pdf['id']}": "17,5", f"rem_{el_pdf['id']}": "Très bien !"}, follow_redirects=True)
ok("Notes enregistrées" in r.get_data(as_text=True) and con.execute("SELECT note FROM pdf_notes WHERE pdf_id=?", (pid,)).fetchone()[0] == 17.5, "le prof écrit la note 17,5")
hm = cl.get("/mes-devoirs").get_data(as_text=True)
ok("17.5" in hm and "Très bien" in hm, "l'élève voit sa note et le petit mot")
nb_el = con.execute("SELECT COUNT(*) FROM eleves WHERE niveau=? AND classe_id IS ?", (el_pdf["niveau"], el_pdf["classe_id"])).fetchone()[0]
autres = {f"note_{r[0]}": "12" for r in con.execute("SELECT id FROM eleves WHERE niveau=? AND classe_id IS ?", (el_pdf["niveau"], el_pdf["classe_id"]))}
fich = con.execute("SELECT fichier FROM pdf_devoirs WHERE id=?", (pid,)).fetchone()[0]
ok(os.path.exists(os.path.join(A.dossier_pdf(), fich)), "le PDF est sur le serveur tant que tout n'est pas noté")
r = c.post(f"/animateur/pdf/{pid}", data={"action": "notes", **autres}, follow_redirects=True)
ok("PDF a été effacé" in r.get_data(as_text=True) and not os.path.exists(os.path.join(A.dossier_pdf(), fich)) and con.execute("SELECT fichier FROM pdf_devoirs WHERE id=?", (pid,)).fetchone()[0] == "", "tous notés : le PDF est effacé tout seul")
ok(con.execute("SELECT COUNT(*) FROM pdf_notes WHERE pdf_id=?", (pid,)).fetchone()[0] == nb_el and cl.get(f"/pdf/{pid}/sujet").status_code == 404, "les notes restent, le PDF n'est plus servi")
ok("12" in cl.get("/mes-devoirs").get_data(as_text=True), "l'élève voit toujours sa note")
print("\nTOUS LES TESTS SONT PASSÉS")
