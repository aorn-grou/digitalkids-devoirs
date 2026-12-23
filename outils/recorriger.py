"""Recorrige les réponses déjà enregistrées d'un exercice (après une correction d'erreur dans correction.py).
Fait d'abord une sauvegarde de la base. Une note ne peut que monter (jamais baisser).
Usage : python3 outils/recorriger.py <id du devoir> <id de l'exercice> [--ecrire]"""
import json, os, shutil, sqlite3, sys
from datetime import datetime
ICI = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ICI)
from correction import corriger

devoir_id, ex_id = sys.argv[1], sys.argv[2]
ecrire = "--ecrire" in sys.argv
base = os.path.join(ICI, "donnees", "ecole.db")
con = sqlite3.connect(base)
d = json.loads(con.execute("SELECT contenu FROM devoirs WHERE id=?", (devoir_id,)).fetchone()[0])
ex = next(x for x in d["exercices"] if x["id"] == ex_id)
lignes = con.execute("""SELECT r.eleve_id, e.prenom, r.reponse, r.note FROM reponses r JOIN eleves e ON e.id=r.eleve_id
                        WHERE r.devoir_id=? AND r.ex_id=? ORDER BY e.prenom""", (devoir_id, ex_id)).fetchall()
changes = []
for eid, nom, rep, note in lignes:
    nouv = corriger(ex, json.loads(rep))
    if nouv > note:
        changes.append((eid, nom, note, nouv))
    print(f"{nom[:28]:28} {note:5g} -> {max(nouv, note):5g}{'  ✔ corrigé' if nouv > note else ''}")
print(f"{len(changes)} note(s) à monter sur {len(lignes)} réponse(s).")
if ecrire and changes:
    copie = os.path.join(ICI, "donnees", f"sauvegarde-avant-recorrection-{devoir_id}-{ex_id}-{datetime.now():%Y-%m-%d-%H%M}.db")
    shutil.copyfile(base, copie)
    print("Sauvegarde :", copie)
    for eid, nom, note, nouv in changes:
        con.execute("UPDATE reponses SET note=? WHERE eleve_id=? AND devoir_id=? AND ex_id=?", (nouv, eid, devoir_id, ex_id))
    con.commit()
    print("✓ Notes mises à jour.")
