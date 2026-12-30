"""Compare la note /20 des devoirs à la maison : calcul du logiciel en ligne et calcul en points entiers.
À lancer AVANT la mise à jour."""
import json, math, os, sqlite3, sys
ICI = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ICI)
os.environ.setdefault("DK_SANS_CLASSES", "1")
import app as A

def partage(exacts, total, bars=None):
    out = {c: math.floor(v + 1e-9) for c, v in exacts.items()}; manque = total - sum(out.values())
    for c in sorted(exacts, key=lambda c: -(exacts[c] - out[c])):
        if manque <= 0: break
        if exacts[c] - out[c] > 1e-9 and (bars is None or out[c] + 1 <= bars[c]): out[c] += 1; manque -= 1
    return out
def nouveau(d, n):
    exos = d["exercices"]; bars = partage({x["id"]: 20 / len(exos) for x in exos}, 20)
    ex = {i: (n[i] or 0) / 20 * bars[i] for i in bars if i in n}
    return math.floor(sum(ex.values()) + 0.5 + 1e-9)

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
            print(f"{r['id']:20} {(nom[0] if nom else str(e))[:30]:30} {o} -> {w}")
print(f"RESULTAT : {ch} note(s) changent sur {tot}")
