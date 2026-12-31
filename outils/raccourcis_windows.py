"""Les raccourcis clavier de Windows pour le niveau 3 : un exercice dans chaque séance et chaque devoir,
groupe par groupe, puis des révisions. Avec une « fiche » en image (les touches en couleur)."""
import html

GROUPES = {
 "copier": ("✂️ Copier, couper, coller", [("Ctrl", "C", "copier"), ("Ctrl", "X", "couper"), ("Ctrl", "V", "coller"), ("Ctrl", "Z", "annuler"), ("Ctrl", "Y", "rétablir"), ("Ctrl", "A", "tout sélectionner")]),
 "fichiers": ("💾 Les fichiers", [("Ctrl", "S", "enregistrer"), ("Ctrl", "N", "nouveau document"), ("Ctrl", "O", "ouvrir un fichier"), ("Ctrl", "P", "imprimer"), ("Ctrl", "F", "rechercher un mot")]),
 "fenetres": ("🪟 Les fenêtres", [("Alt", "Tab", "passer d'une fenêtre à l'autre"), ("Alt", "F4", "fermer la fenêtre"), ("Win", "D", "afficher le Bureau"), ("Win", "E", "ouvrir l'Explorateur de fichiers"), ("Win", "L", "verrouiller l'ordinateur")]),
 "explorateur": ("📁 Explorateur et navigateur", [("", "F2", "renommer un fichier"), ("", "Suppr", "mettre à la Corbeille"), ("Maj", "Suppr", "supprimer pour toujours (sans Corbeille)"), ("", "F5", "actualiser la page"), ("Ctrl", "T", "nouvel onglet"), ("Ctrl", "W", "fermer l'onglet")]),
 "systeme": ("⚙️ Windows", [("Ctrl + Maj", "Échap", "ouvrir le Gestionnaire des tâches"), ("Win + Maj", "S", "faire une capture d'écran"), ("Win", "Tab", "voir toutes les fenêtres"), ("Win", "I", "ouvrir les Paramètres"), ("Win", "←", "coller la fenêtre à gauche"), ("Ctrl + Alt", "Suppr", "écran de sécurité (quand l'ordinateur bloque)")]),
}


def nom(r):
    return f"{r[0]} + {r[1]}" if r[0] else r[1]


def fiche(*cles):
    """Image en couleur : les touches à gauche, ce qu'elles font à droite."""
    lignes = [r for c in cles for r in GROUPES[c][1]]
    h = 46 + 34 * len(lignes)
    out = [f'<svg viewBox="0 0 470 {h}" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Les raccourcis clavier de Windows" font-family="system-ui,sans-serif">',
           f'<rect width="470" height="{h}" rx="18" fill="#F5F8FF" stroke="#C7D5F5" stroke-width="2"/>',
           '<text x="235" y="28" text-anchor="middle" font-size="16" font-weight="800" fill="#0b1f4d">⌨️ Les raccourcis de Windows</text>']
    couleurs = {"Ctrl": "#2563eb", "Alt": "#7c3aed", "Win": "#0891b2", "Maj": "#ea580c"}
    for k, r in enumerate(lignes):
        y = 44 + 34 * k
        x = 14
        for part in ([p.strip() for p in r[0].split("+")] if r[0] else []) + [r[1]]:
            w = max(40, 12 + 10 * len(part))
            fond = couleurs.get(part, "#0b1f4d")
            out.append(f'<rect x="{x}" y="{y}" width="{w}" height="26" rx="7" fill="{fond}"/><rect x="{x}" y="{y + 20}" width="{w}" height="6" rx="3" fill="#000" opacity=".18"/>')
            out.append(f'<text x="{x + w / 2}" y="{y + 18}" text-anchor="middle" font-size="13" font-weight="800" fill="#fff">{html.escape(part)}</text>')
            x += w + 6
        out.append(f'<text x="200" y="{y + 18}" font-size="14" fill="#0b1f4d">→ {html.escape(r[2])}</text>')
    out.append("</svg>")
    return "".join(out)


def lecon(*cles):
    items = [f"<kbd>{html.escape(nom(r))}</kbd> {html.escape(r[2])}" for c in cles for r in GROUPES[c][1]]
    return "<p><b>Les raccourcis de Windows</b> font gagner du temps : " + " · ".join(items) + ".</p>"


def _relier(i, cles, n=None):
    rs = [r for c in cles for r in GROUPES[c][1]][: n or 99]
    return {"id": i, "titre": "⌨️ Les raccourcis de Windows", "type": "relier", "lecon": lecon(*cles), "dessin": fiche(*cles),
            "consigne": "Relie chaque raccourci à ce qu'il fait.",
            "data": {"gauche": [nom(r) for r in rs], "droite": [r[2] for r in reversed(rs)]},
            "solution": {nom(r): r[2] for r in rs},
            "corrige": " · ".join(f"{nom(r)} = {r[2]}" for r in rs) + ".",
            "chapitre": "🔁 Révision niveau 1 · " + " et ".join(GROUPES[c][0].split(" ", 1)[1] for c in cles)}


def _trous(i, cle):
    rs = GROUPES[cle][1]
    texte = "<br>".join(f"{(r[0] + ' + ') if r[0] else ''}[] = {html.escape(r[2])}" for r in rs)
    variantes = {"Tab": ["tab", "tabulation"], "Suppr": ["suppr", "supprimer", "del"], "Échap": ["échap", "echap", "esc"], "←": ["←", "flèche gauche", "fleche gauche"]}
    return {"id": i, "titre": "⌨️ Les raccourcis de Windows", "type": "trous", "lecon": lecon(cle), "dessin": fiche(cle),
            "consigne": "Écris la touche qui manque dans chaque raccourci.", "data": {"texte": texte},
            "solution": {"reponses": [[r[1]] + variantes.get(r[1], []) for r in rs], "strict": False},
            "corrige": " · ".join(f"{nom(r)} = {r[2]}" for r in rs) + ".",
            "chapitre": "🔁 Révision niveau 1 · " + GROUPES[cle][0].split(" ", 1)[1]}


def _quiz(i, cles, questions):
    """questions : [(action, bon raccourci, [faux, faux])]"""
    items, rep = [], []
    for k, (q, bon, faux) in enumerate(questions):
        opts = ([bon] + faux) if k % 3 == 0 else (faux[:1] + [bon] + faux[1:] if k % 3 == 1 else faux + [bon])
        items.append({"kind": "choix", "q": q, "options": opts})
        rep.append(opts.index(bon))
    return {"id": i, "titre": "⌨️ Quel raccourci ?", "type": "quiz", "lecon": lecon(*cles), "dessin": fiche(*cles),
            "consigne": "Choisis le bon raccourci.", "data": {"items": items}, "solution": {"reponses": rep},
            "corrige": " · ".join(f"{q} → {b}" for q, b, _ in questions) + ".",
            "chapitre": "🔁 Révision niveau 1 · Les raccourcis de Windows"}


def pour(contexte, i):
    """L'exercice de raccourcis d'une séance (s13…r3) ou d'un devoir (n3-devoir-1…n3-rattrapage-3)."""
    return {
     # séances (Mes séances de cours) : relier
     "s13": lambda: _relier(i, ["copier"]),
     "s14": lambda: _relier(i, ["fichiers"]),
     "r1": lambda: _quiz(i, ["copier", "fichiers"], [("Pour copier un texte sélectionné…", "Ctrl + C", ["Ctrl + V", "Ctrl + P"]),
                                                      ("Pour annuler une erreur…", "Ctrl + Z", ["Ctrl + Y", "Ctrl + A"]),
                                                      ("Pour enregistrer mon travail…", "Ctrl + S", ["Ctrl + O", "Ctrl + N"]),
                                                      ("Pour tout sélectionner…", "Ctrl + A", ["Ctrl + X", "Ctrl + F"]),
                                                      ("Pour imprimer…", "Ctrl + P", ["Ctrl + S", "Ctrl + C"])]),
     "s15": lambda: _relier(i, ["fenetres"]),
     "s16": lambda: _relier(i, ["explorateur"]),
     "r2": lambda: _quiz(i, ["fenetres", "explorateur"], [("Pour passer d'une fenêtre à l'autre…", "Alt + Tab", ["Alt + F4", "Win + D"]),
                                                          ("Pour fermer la fenêtre…", "Alt + F4", ["Ctrl + W", "Win + L"]),
                                                          ("Pour renommer un fichier choisi…", "F2", ["F5", "Suppr"]),
                                                          ("Pour voir le Bureau tout de suite…", "Win + D", ["Win + E", "Alt + Tab"]),
                                                          ("Pour supprimer sans passer par la Corbeille…", "Maj + Suppr", ["Suppr", "Ctrl + Z"])]),
     "r3": lambda: _relier(i, ["systeme"]),
     # devoirs : écrire la touche qui manque, puis des révisions
     "n3-devoir-1": lambda: _trous(i, "copier"),
     "n3-devoir-2": lambda: _trous(i, "fichiers"),
     "n3-rattrapage-1": lambda: _relier(i, ["copier", "fichiers"], 6),
     "n3-devoir-3": lambda: _trous(i, "fenetres"),
     "n3-devoir-4": lambda: _trous(i, "explorateur"),
     "n3-rattrapage-2": lambda: _relier(i, ["fenetres", "explorateur"], 6),
     "n3-rattrapage-3": lambda: _quiz(i, list(GROUPES), [("Pour passer d'une fenêtre à l'autre…", "Alt + Tab", ["Ctrl + Tab", "Win + L"]),
                                                         ("Pour faire une capture d'écran…", "Win + Maj + S", ["Ctrl + S", "Win + D"]),
                                                         ("Quand un programme ne répond plus…", "Ctrl + Maj + Échap", ["Alt + Tab", "Ctrl + Z"]),
                                                         ("Pour couper un texte…", "Ctrl + X", ["Ctrl + C", "Ctrl + V"]),
                                                         ("Pour verrouiller l'ordinateur…", "Win + L", ["Win + E", "Alt + F4"]),
                                                         ("Pour rechercher un mot…", "Ctrl + F", ["Ctrl + P", "F2"])]),
    }[contexte]()


def bonne_reponse(x):
    s = x["solution"]
    if x["type"] == "relier":
        return s
    if x["type"] == "trous":
        return [a[0] for a in s["reponses"]]
    return s["reponses"]
