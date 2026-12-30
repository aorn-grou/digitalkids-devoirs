"""Compare la note /20 des devoirs à la maison : ancien calcul (moyenne arrondie) et nouveau (somme des points de chaque exercice)."""
import json, math, os, sqlite3, sys
ICI = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ICI)
os.environ.setdefault("DK_SANS_CLASSES", "1")
import app as A

def demi(v): return math.floor(v * 2 + 0.5 + 1e-9) / 2
def nouveau(d, n):
    exos = d["exercices"]; bars = A.repartir({x["id"]: 20 / len(exos) for x in exos}, {x["id"]: 20 for x in exos}, 20)
    return round(sum(min(bars[i], demi((n[i] or 0) / 20 * bars[i])) for i in bars if i in n), 1)

c = sqlite3.connect(os.path.join(ICI, "donnees", "ecole.db")); c.row_factory = sqlite3.Row
tot = ch = 0
for r in c.execute("SELECT * FROM devoirs ORDER BY id"):
    d = json.loads(r["contenu"])
    if d.get("examen"): continue
    reps = {}
    for x in c.execute("SELECT eleve_id, ex_id, note FROM reponses WHERE devoir_id=?", (r["id"],)):
        reps.setdefault(x["eleve_id"], {})[x["ex_id"]] = x["note"]
    for e, n in reps.items():
        tot += 1; o = A.note_eval(d, n); w = nouveau(d, n)
        if abs(o - w) > 1e-9:
            ch += 1; nom = c.execute("SELECT prenom FROM eleves WHERE id=?", (e,)).fetchone()
            print(f"{r['id']:28} {nom[0] if nom else e:30} {o} -> {w}")
print(f"RESULTAT : {ch} note(s) changent sur {tot}")
