"""Les « petits rappels » : avant chaque séance (sauf la première d'un niveau), 5 petits exercices rapides
(15 minutes au maximum) sur ce qu'on a fait à la séance d'avant. Notés, avec la correction après « Valider »,
pour que le prof voie ce que les élèves ont retenu et leurs points faibles.
Les exercices viennent de la séance d'avant (Mes séances de cours), en choisissant les types rapides.
Lance : python3 outils/creer_rappels.py   (après outils/creer_cours.py)"""
import json, os, re

ICI = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAPIDES = ("quiz", "trous", "relier", "vraifaux", "classer", "ordre", "grille_clic")   # quelques minutes chacun
AUSSI = ("chemin", "dossiers", "fenetre")   # un peu plus longs : seulement s'il n'y a pas assez d'exercices rapides
NB = 5
VERSION = 2
INTRO = ("⏱️ <b>15 minutes maximum</b>, avant de commencer le cours. C'est un <b>petit rappel</b> de ce qu'on a fait à la dernière séance : "
         "réponds de mémoire, sans regarder la leçon, puis clique sur <b>Valider</b>. Tu vois ta note et la correction tout de suite. "
         "Ce n'est pas grave si tu te trompes : ça aide ton professeur à savoir ce qu'il faut revoir.")


def nom_seance(s):
    return s.get("etiquette") or f"Séance {s['num']}"


def le(s):
    """« la séance 14 », « le rattrapage 1 », « le grand rattrapage »."""
    return ("le " if s.get("etiquette") else "la ") + nom_seance(s).lower()


def au(s):
    """« à la séance 13 », « au rattrapage 1 »."""
    return ("au " if s.get("etiquette") else "à la ") + nom_seance(s).lower()


def choisir(seance):
    """5 exercices rapides, pris dans toutes les parties de la séance (un peu de chaque leçon)."""
    def tour(types, choix, nb):
        parties = [[x for x in p["exercices"] if x["type"] in types and x not in choix] for p in seance["parties"]]
        k = 0
        while len(choix) < nb and any(parties):
            p = parties[k % len(parties)]
            if p:
                choix.append(p.pop(0))
            k += 1
        return choix
    choix = tour(RAPIDES, [], NB)
    if len(choix) < 4:
        choix = tour(AUSSI, choix, 4)
    ordre = [x["id"] for p in seance["parties"] for x in p["exercices"]]
    return sorted(choix, key=lambda x: ordre.index(x["id"]))


def convertir(x, i, partie):
    """Un exercice de séance → un exercice de devoir (sans la leçon : on répond de mémoire)."""
    y = {k: v for k, v in x.items() if k not in ("correction", "essai")}
    y["id"] = f"e{i}"
    y["chapitre"] = partie
    y["lecon"] = ""
    if not y.get("corrige"):
        y["corrige"] = re.sub(r"<[^>]+>", " ", x.get("correction", "")).strip()
    return y


def main():
    faits = []
    for niveau in (1, 2, 3, 4):
        chemin = os.path.join(ICI, "cours", f"niveau{niveau}.json")
        if not os.path.exists(chemin):
            continue
        with open(chemin, encoding="utf-8") as f:
            seances = json.load(f)["seances"]
        for avant, cible in zip(seances, seances[1:]):
            partie_de = {x["id"]: p["titre"] for p in avant["parties"] for x in p["exercices"]}
            exos = [convertir(x, k + 1, partie_de[x["id"]]) for k, x in enumerate(choisir(avant))]
            if len(exos) < 3:
                continue
            did = f"n{niveau}-rappel-{cible['id']}"
            d = {"id": did, "niveau": niveau, "rappel": True, "seance": cible["id"], "seance_avant": avant["id"],
                 "semaine": cible.get("dates", ""), "titre": f"Petit rappel avant {le(cible)} · {avant['titre']}",
                 "court": f"🔁 Rappel · {nom_seance(cible)}", "badge": "🔁", "intro": INTRO, "duree_minutes": 15,
                 "sujet": f"ce qu'on a fait {au(avant)} : {avant['titre']}", "version": VERSION, "exercices": exos}
            with open(os.path.join(ICI, "devoirs", f"{did}.json"), "w", encoding="utf-8") as f:
                json.dump(d, f, ensure_ascii=False, indent=1)
            faits.append((did, len(exos)))
    for did, n in faits:
        print(f"{did:20} {n} exercices")
    print(f"{len(faits)} petits rappels")


if __name__ == "__main__":
    main()
