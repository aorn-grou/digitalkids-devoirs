"""Compare la note /20 des devoirs à la maison : ancien calcul (moyenne arrondie) et nouveau (somme des points de chaque exercice)."""
import json, math, os, sqlite3, sys
ICI = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ICI)
os.environ.setdefault("DK_SANS_CLASSES", "1")
import app as A

def demi(v): return math.floor(v * 2 + 0.5 + 1e-9) / 2
def ancien(d, n):   # calcul d'avant (devoirs sans 3 colonnes : moyenne à 0,1 près)
    if A.points_colonnes(d, n) is not None:
        return A.points_colonnes.__wrapped__(d, n) if hasattr(A.points_colonnes, "__wrapped__") else round(sum(A.points_colonnes(d, n).values()), 1)
    return round(sum(v or 0 for v in n.values()) / len(d["exercices"]), 1)
def nouveau(d, n):   # le logiciel maintenant : somme des points de chaque exercice
    return round(sum(A.points_exercices(d, n).values()), 1)

c = sqlite3.connect(os.path.join(ICI, "donnees", "ecole.db")); c.row_factory = sqlite3.Row
tot = ch = 0
for r in c.execute("SELECT * FROM devoirs ORDER BY id"):
    d = json.loads(r["contenu"])
    if d.get("examen"): continue
    reps = {}
    for x in c.execute("SELECT eleve_id, ex_id, note FROM reponses WHERE devoir_id=?", (r["id"],)):
        reps.setdefault(x["eleve_id"], {})[x["ex_id"]] = x["note"]
    for e, n in reps.items():
        tot += 1; o = ancien(d, n); w = nouveau(d, n)
        if abs(o - w) > 1e-9:
            ch += 1; nom = c.execute("SELECT prenom FROM eleves WHERE id=?", (e,)).fetchone()
            print(f"{r['id']:28} {nom[0] if nom else e:30} {o} -> {w}")
print(f"RESULTAT : {ch} note(s) changent sur {tot}")
