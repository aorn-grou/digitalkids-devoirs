"""Fait monter d'un niveau les élèves (option --classe="Classe Toky" pour une seule classe) (niveau 1 → 2, niveau 2 → 3), SAUF ceux du cours particulier.
Sans --oui : montre seulement ce qui va changer. Avec --oui : sauvegarde la base, puis fait le changement."""
import os, shutil, sqlite3, sys
from datetime import datetime
ICI = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = os.path.join(ICI, "donnees", "ecole.db")
c = sqlite3.connect(BASE); c.row_factory = sqlite3.Row
lignes = c.execute("""SELECT e.id, e.prenom, e.niveau, e.creneau_id, cr.particulier, cr.jour, p.classe
                      FROM eleves e LEFT JOIN creneaux cr ON cr.id = e.creneau_id LEFT JOIN profs p ON p.id = e.classe_id
                      ORDER BY p.classe, e.niveau, lower(e.prenom)""").fetchall()
classe = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--classe=")), None)   # ex. --classe="Classe Toky"
if classe:
    lignes = [l for l in lignes if l["classe"] == classe]
    print(f"Seulement : {classe}")
monte = [l for l in lignes if l["niveau"] in (1, 2) and not l["particulier"]]
reste = [l for l in lignes if l not in monte]
print(f"MONTENT ({len(monte)}) :")
for l in monte:
    print(f"   {l['classe'] or '-':18} {l['prenom'][:34]:34} niveau {l['niveau']} -> {l['niveau'] + 1}")
print(f"NE BOUGENT PAS ({len(reste)}) :")
for l in reste:
    print(f"   {l['classe'] or '-':18} {l['prenom'][:34]:34} niveau {l['niveau']}" + ("  (cours particulier)" if l["particulier"] else ""))
if "--oui" in sys.argv:
    sauv = os.path.join(ICI, "donnees", "sauvegarde-avant-montee-niveau-" + datetime.now().strftime("%Y-%m-%d-%H%M") + ".db")
    c.close(); shutil.copy2(BASE, sauv); c = sqlite3.connect(BASE)
    ids = [l["id"] for l in monte]
    c.executemany("UPDATE eleves SET niveau = niveau + 1 WHERE id=?", [(i,) for i in ids])
    c.commit()
    print(f"FAIT : {len(ids)} élève(s) montent d'un niveau. Sauvegarde : {os.path.basename(sauv)}")
else:
    print("(rien n'est changé : ajouter --oui pour le faire)")
