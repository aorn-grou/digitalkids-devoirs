"""Un peu des niveaux 1 et 2 dans chaque devoir du niveau 3, pour que les élèves n'oublient pas :
niveau 1 = le clavier, les raccourcis, les fichiers, les dossiers et la corbeille ; niveau 2 = les petits jeux de logique.
Les exercices viennent des devoirs des niveaux 1 et 2 (déjà testés), avec l'image de l'évaluation sur le même thème."""
import copy, json, os, sys

ICI = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ICI, "outils"))
import dessins_evaluation as DES  # noqa: E402

_cache = {}


def _devoir(nom):
    if nom not in _cache:
        with open(os.path.join(ICI, "devoirs", f"{nom}.json"), encoding="utf-8") as f:
            _cache[nom] = json.load(f)
    return _cache[nom]


# image de l'évaluation sur le même thème (niveau 1 : même numéro ; niveau 2 : la correspondance)
IMAGE_N2 = {"e1": "e1", "e2": "e2", "e5": "e4", "e6": "e5", "e9": "e6", "e10": "e7", "e11": "e8"}
THEME = {("n1", "e1"): "⌨️ Le clavier : les bons doigts", ("n1", "e3"): "⌨️ Le clavier : les accents", ("n1", "e11"): "⌨️ Le clavier : la vitesse",
         ("n1", "e9"): "⌨️ Les raccourcis", ("n1", "e5"): "📁 Fichiers et corbeille", ("n1", "e6"): "📁 Créer un dossier", ("n1", "e7"): "📁 Le nom des fichiers",
         ("n1", "e8"): "📁 Ranger, renommer, la corbeille", ("n2", "e1"): "🧩 Logique : la suite", ("n2", "e2"): "🧩 Logique : l'intrus",
         ("n2", "e5"): "🧩 Logique : le labyrinthe", ("n2", "e6"): "🧩 Logique : le cadenas", ("n2", "e9"): "🧩 Logique : le morpion",
         ("n2", "e10"): "🧩 Logique : les coordonnées", ("n2", "e11"): "🧩 Logique : remettre dans l'ordre"}


def exercice(source, eid, nouvel_id):
    """Copie l'exercice eid du devoir source (ex. « n1-devoir-2 »), avec un nouvel id et l'étiquette « Révision niveau 1/2 »."""
    niv = source[:2]
    x = copy.deepcopy(next(e for e in _devoir(source)["exercices"] if e["id"] == eid))
    x["id"] = nouvel_id
    x["chapitre"] = f"🔁 Révision niveau {niv[1]} · {THEME[(niv, eid)].split(' ', 1)[1]}"
    x["titre"] = f"{THEME[(niv, eid)].split(' ', 1)[0]} {x['titre']}"
    img = (DES.N1.get(eid) if niv == "n1" else DES.N2.get(IMAGE_N2.get(eid, "")))
    if img and not x.get("dessin"):
        x["dessin"] = img
    return x


# Pour chaque devoir du niveau 3 : 1 exercice clavier/raccourcis, 1 exercice fichiers/dossiers/corbeille, 1 jeu de logique.
# (Pas les mêmes que dans « Mes séances de cours », qui ont leur propre petit rappel : voir RAPPELS dans creer_cours.py.)
DEVOIRS = {
 "n3-devoir-1": [("n1-devoir-2", "e9"), ("n1-devoir-1", "e8"), ("n2-devoir-2", "e1")],
 "n3-devoir-2": [("n1-devoir-2", "e11"), ("n1-devoir-2", "e8"), ("n2-devoir-2", "e6")],
 "n3-rattrapage-1": [("n1-devoir-3", "e9"), ("n1-devoir-2", "e5"), ("n2-devoir-3", "e2")],
 "n3-devoir-3": [("n1-devoir-4", "e9"), ("n1-devoir-3", "e6"), ("n2-devoir-3", "e10")],
 "n3-devoir-4": [("n1-devoir-4", "e11"), ("n1-devoir-4", "e6"), ("n2-devoir-3", "e9")],
 "n3-rattrapage-2": [("n1-devoir-5", "e9"), ("n1-devoir-3", "e7"), ("n2-devoir-4", "e11")],
 "n3-rattrapage-3": [("n1-devoir-3", "e11"), ("n1-devoir-5", "e5"), ("n2-devoir-4", "e5")],
}


def pour_devoir(did):
    """Les raccourcis de Windows (à la place de l'ancien exercice de clavier, trop facile), les dossiers / la Corbeille, la logique."""
    import raccourcis_windows as RW
    return [RW.pour(did, "r1")] + [exercice(src, eid, f"r{k + 2}") for k, (src, eid) in enumerate(DEVOIRS[did][1:])]


def verifier(xs):
    """Chaque exercice de révision doit avoir 20/20 avec la bonne réponse."""
    sys.path.insert(0, ICI)
    from correction import corriger
    for x in xs:
        rep = bonne_reponse(x)
        if rep is not None:
            assert corriger(x, rep) == 20, (x["id"], x["type"], corriger(x, rep))


def bonne_reponse(x):
    """La bonne réponse (pour vérifier que l'exercice a 20/20)."""
    s, d, t = x["solution"], x.get("data", {}), x["type"]
    if t in ("relier", "classer", "vraifaux"):
        return s
    if t == "quiz" and all(isinstance(a, int) for a in s["reponses"]):
        return s["reponses"]
    if t == "trous":
        return [a[0] for a in s["reponses"]]
    if t == "quiz":
        return [a[0] if isinstance(a, list) else a for a in s["reponses"]]
    if t == "ordre":
        return {it: i + 1 for i, it in enumerate(s["ordre"])}
    if t == "grille_clic":
        return s["cases"][0]
    if t == "frappe":
        return {"texte": (d["texte"] + " ") * 2}
    if t == "fenetre":
        return s["etapes"]
    if t == "dossiers":
        arbre = {}
        for b in s["buts"]:
            if "existe" in b:
                parts, n = b["existe"].split("/"), arbre
                for k, p in enumerate(parts):
                    n = n.setdefault(p, {} if (k < len(parts) - 1 or b.get("dossier") or "." not in p) else None)
                    if n is None:
                        break
        return {"arbre": arbre}
    return None   # chemin (labyrinthe) : déjà vérifié au niveau 2
