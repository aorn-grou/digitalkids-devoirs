"""Retire des devoirs du logiciel (toutes les classes), seulement s'ils n'ont aucune réponse d'élève.
Fait d'abord une sauvegarde de la base. Sans --oui : montre seulement ce qui sera retiré.
Exemple : python3 outils/retirer_devoirs.py n3-controle-1 n3-examen-1 --oui"""
import os, re, shutil, sqlite3, sys
from datetime import datetime
ICI = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = os.path.join(ICI, "donnees", "ecole.db")
ids = [a for a in sys.argv[1:] if not a.startswith("--")]
c = sqlite3.connect(BASE)
lignes = [r for r in c.execute("SELECT id, titre FROM devoirs") if re.sub(r"^c\d+-", "", r[0]) in ids]
a_retirer = []
for did, titre in lignes:
    n = c.execute("SELECT COUNT(*) FROM reponses WHERE devoir_id=?", (did,)).fetchone()[0]
    print(f"   {did:34} {titre[:50]:50} réponses : {n}" + ("  → GARDÉ (des élèves l'ont commencé)" if n else ""))
    if not n:
        a_retirer.append(did)
if "--oui" in sys.argv and a_retirer:
    c.close()
    sauv = os.path.join(ICI, "donnees", "sauvegarde-avant-retrait-" + datetime.now().strftime("%Y-%m-%d-%H%M") + ".db")
    shutil.copy2(BASE, sauv)
    c = sqlite3.connect(BASE)
    c.executemany("DELETE FROM devoirs WHERE id=?", [(d,) for d in a_retirer])
    c.commit()
    print(f"FAIT : {len(a_retirer)} devoir(s) retiré(s). Sauvegarde : {os.path.basename(sauv)}")
else:
    print(f"{len(a_retirer)} devoir(s) à retirer" + ("" if "--oui" in sys.argv else " (ajouter --oui pour le faire)"))
