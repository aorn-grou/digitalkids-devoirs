"""Crée cours/niveau1.json … cours/niveau4.json : « Mes séances de cours ».
Chaque séance = des parties ; chaque partie = une petite leçon avec des images + des exercices pratiques
(faits directement sur le logiciel) + pour chaque exercice une correction expliquée point par point.
Niveau 1 et 2 : les leçons d'entraînement + les exercices de l'évaluation (avec leurs dessins) et du devoir n°1.
Niveau 3 : Scratch, créer ses propres jeux (4 séances, janvier 2027). Niveau 4 : vide pour l'instant."""
import copy, html, json, os, re, sys

ICI = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ICI, "outils"))
import dessins_evaluation as DES  # noqa: E402

charge = lambda p: json.load(open(os.path.join(ICI, p), encoding="utf-8"))
TYPES_INTERACTIFS = {"fenetre", "dossiers", "affiche", "chemin", "scratch", "grille_clic", "texte"}


def sans_balises(t):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", t or "")).strip()


def correction_html(ex):
    """La correction point par point : chaque morceau du corrigé devient un point, puis « Pour comprendre »."""
    if ex.get("correction"):
        return ex["correction"]
    morceaux = [m.strip() for m in re.split(r" · |\. (?=[A-ZÀ-Ý0-9«])", ex.get("corrige", "")) if m.strip()]
    pts = "".join(f"<li>{html.escape(m.rstrip('.'))}.</li>" for m in morceaux) or "<li>—</li>"
    aide = ex.get("indice") or sans_balises(ex.get("lecon", ""))
    return f"<ol>{pts}</ol>" + (f'<p class="corr-pourquoi">💡 <b>Pour comprendre :</b> {html.escape(aide)}</p>' if aide else "")


def prep(ex, prefixe):
    e = copy.deepcopy(ex)
    e["id"] = f"{prefixe}-{ex['id']}"
    e["correction"] = correction_html(ex)
    e.pop("papier", None); e.pop("pratique", None); e.pop("bareme", None); e.pop("bulletin", None); e.pop("groupe", None)
    if e.get("indice"):   # dans une séance, l'indice de l'examen devient une aide visible
        e["lecon"] = (e.get("lecon") or "") + f'<p class="indice-cours">💡 {html.escape(e.pop("indice"))}</p>'
    return e


def num_lecon(chap):
    m = re.search(r"Leçon (\d+)", chap or "")
    return int(m.group(1)) if m else None


def niveau_12(n, groupes, titre, carte_devoir):
    ent = charge(f"exercices/niveau{n}.json")["lecons"]
    ev = charge(f"devoirs/n{n}-evaluation-1.json")["exercices"]
    dv = charge(f"devoirs/n{n}-devoir-1.json")["exercices"]
    dessins = DES.N1 if n == 1 else DES.N2
    seances = []
    for k, (stitre, icone, lecons) in enumerate(groupes, 1):
        parties = []
        for L in lecons:
            l = ent[L - 1]
            exos = [prep(x, f"l{L}") for x in l["exercices"]]
            evs = [x for x in ev if num_lecon(x.get("chapitre")) == L and not x.get("chapitre", "").startswith("Rappel")]
            exos += [prep(dict(x, titre=f"{x['titre']} (comme à l'examen)"), f"ev{L}") for x in evs]
            exos += [prep(x, f"dv{L}") for x in dv if carte_devoir.get(x["id"]) == L and x["type"] in TYPES_INTERACTIFS]
            images = [dessins[x["id"]] for x in evs if x["id"] in dessins][:2]
            parties.append({"titre": f"Leçon {L} · {l['titre']}", "icone": l["icone"], "lecon": l["lecon"], "images": images, "exercices": exos})
        seances.append({"id": f"s{k}", "num": k, "titre": stitre, "icone": icone, "parties": parties})
    return {"niveau": n, "titre": titre, "seances": seances}


# ------------------------------------------------------------------ dessins Scratch du niveau 3 (blocs et scènes)
COUL = {"ev": ("#FFBF00", "#CC9900"), "mv": ("#4C97FF", "#3373CC"), "lk": ("#9966FF", "#774DCB"), "ct": ("#FFAB19", "#CF8B17"),
        "vr": ("#FF8C1A", "#DB6E00"), "sd": ("#CF63CF", "#BD42BD"), "cp": ("#5CB1D6", "#2E8EB8")}


def pile(lignes, largeur=360):
    """Dessine un programme Scratch : lignes = [(famille, texte, retrait, 'c'|'fin'|''), …]."""
    y, h, out = 8, 34, []
    for fam, txt, r, genre in lignes:
        f, b = COUL[fam]
        x = 10 + r * 22
        w = min(largeur - x - 6, 18 + len(txt) * 8.3)
        if genre == "fin":   # le bas d'un bloc en C : une barre sous le bloc qui l'ouvre
            out.append(f'<rect x="{x}" y="{y - 4}" width="150" height="16" rx="5" fill="{f}" stroke="{b}" stroke-width="1.5"/>'); y += 16; continue
        rx = 14 if fam == "ev" else 5
        out.append(f'<rect x="{x}" y="{y}" width="{w:.0f}" height="{h - 4}" rx="{rx}" fill="{f}" stroke="{b}" stroke-width="1.5"/>'
                   f'<text x="{x + 10}" y="{y + 20}" font-family="Arial,Helvetica,sans-serif" font-size="14" font-weight="700" fill="#fff">{html.escape(txt)}</text>')
        y += h
    return f'<svg viewBox="0 0 {largeur} {y + 6}" width="{largeur}" role="img" aria-label="Programme Scratch">{"".join(out)}</svg>'


def scene(contenu, titre=""):
    return (f'<svg viewBox="0 0 320 200" width="320" role="img" aria-label="{html.escape(titre)}"><rect x="2" y="2" width="316" height="196" rx="12" fill="#F4F8FF" stroke="#1d3a8a" stroke-width="2"/>'
            f'{contenu}</svg>')


T = lambda x, y, s, t, w=700: f'<text x="{x}" y="{y}" font-family="Arial,Helvetica,sans-serif" font-size="{s}" font-weight="{w}" text-anchor="middle">{t}</text>'
IMG_FRUITS = scene(T(70, 85, 40, "🍎") + T(190, 110, 40, "🍌") + T(160, 182, 46, "🧺") + T(250, 30, 15, "score : 3") + T(60, 30, 15, "temps : 25")
                   + '<path d="M70 97v30M190 122v30" stroke="#1d3a8a" stroke-width="2" stroke-dasharray="4 4"/>', "Le jeu Attrape les fruits")
IMG_DIALOGUE = scene(T(80, 150, 60, "🐱") + T(240, 150, 60, "🐶")
                     + '<rect x="20" y="20" width="130" height="44" rx="12" fill="#fff" stroke="#333"/><rect x="170" y="70" width="130" height="44" rx="12" fill="#fff" stroke="#333"/>'
                     + T(85, 48, 15, "Bonjour !") + T(235, 98, 15, "Salut !"), "Deux lutins qui se parlent")
IMG_MESSAGE = scene(T(60, 110, 54, "🐱") + T(260, 110, 54, "🐶") + '<path d="M100 95h110" stroke="#FFBF00" stroke-width="5" marker-end="url(#f)"/>'
                    + '<defs><marker id="f" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" orient="auto"><path d="M0 0L10 5L0 10z" fill="#FFBF00"/></marker></defs>'
                    + T(155, 80, 14, "message « à toi »") + T(160, 175, 14, "le chat envoie, le chien reçoit et répond", 400), "Un message entre lutins")
IMG_CLONES = scene(T(160, 182, 40, "🚀") + T(60, 40, 30, "☄️") + T(150, 75, 30, "☄️") + T(250, 50, 30, "☄️") + T(110, 130, 30, "☄️")
                   + T(60, 22, 14, "vies : ❤️❤️❤️", 700) + T(255, 22, 14, "niveau 2", 700), "La fusée et les météorites")
IMG_JEU = scene(T(160, 60, 22, "MON JEU") + T(160, 95, 15, "✔ 2 lutins   ✔ un score", 400) + T(160, 120, 15, "✔ un chrono ou des vies", 400)
                + T(160, 145, 15, "✔ 2 niveaux   ✔ un écran de fin", 400) + T(160, 180, 26, "🎮"), "Le cahier des charges de mon jeu")


def ex(i, titre, type_, consigne, data, solution, correction, lecon=""):
    return {"id": i, "titre": titre, "type": type_, "consigne": consigne, "data": data, "solution": solution,
            "corrige": sans_balises(correction), "correction": correction, **({"lecon": lecon} if lecon else {})}


def pts(*l, pourquoi=""):
    return "<ol>" + "".join(f"<li>{x}</li>" for x in l) + "</ol>" + (f'<p class="corr-pourquoi">💡 <b>Pour comprendre :</b> {pourquoi}</p>' if pourquoi else "")


LIEN = "https://scratch.mit.edu/projects/editor/"
SPR_FRUIT = [{"nom": "Pomme", "emoji": "🍎", "x": 0, "y": 150, "taille": 50}, {"nom": "Panier", "emoji": "🧺", "x": 0, "y": -140, "taille": 60}]

N3_SEANCES = [
 {"id": "s13", "num": 13, "titre": "Le score : le jeu « Attrape les fruits »", "icone": "🍎",
  "dates": "Mercredi 6 janvier 2027 · Samedi 9 janvier 2027",
  "parties": [
   {"titre": "Leçon 1 · Une variable pour compter les points", "icone": "🔢",
    "lecon": "<p>Une <b>variable</b>, c'est une <b>boîte avec un nom</b> qui garde un nombre : le <b>score</b>, le <b>temps</b>, les <b>vies</b>.</p>"
             "<p>Au début du jeu on la met à 0, et à chaque point gagné on ajoute 1.</p>",
    "images": [pile([("ev", "quand 🏁 est cliqué", 0, ""), ("vr", "mettre score à 0", 0, ""), ("ct", "répéter indéfiniment", 0, "c"),
                     ("ct", "si touche Panier ? alors", 1, "c"), ("vr", "ajouter 1 à score", 2, ""), ("mv", "aller à position aléatoire", 2, ""),
                     ("ct", "", 1, "fin"), ("ct", "", 0, "fin")]), IMG_FRUITS],
    "exercices": [
     ex("a1", "À quoi sert une variable ?", "quiz", "Choisis la bonne réponse.",
        {"items": [{"kind": "choix", "q": "Une variable « score », c'est…", "options": ["une boîte qui garde un nombre", "un nouveau lutin", "un décor"]},
                   {"kind": "choix", "q": "Au début du jeu, le score doit être à…", "options": ["10", "0", "100"]}]},
        {"reponses": [0, 1]},
        pts("Une variable est <b>une boîte avec un nom</b> qui garde un nombre.", "Au début, on met le score à <b>0</b> avec <span class='blk vr'>mettre score à 0</span>.",
            pourquoi="sinon le joueur commence avec les points de la partie d'avant !")),
     ex("a2", "Calcule le score", "quiz", "Le score part de 0. Calcule.",
        {"items": [{"kind": "champ", "q": "Le panier attrape 4 pommes (+1 chaque fois). Score ?"},
                   {"kind": "champ", "q": "Puis il attrape encore 3 pommes. Score ?"},
                   {"kind": "champ", "q": "Une pomme pourrie enlève 2 points. Score après la pomme pourrie ?"}]},
        {"reponses": [["4"], ["7"], ["5"]]},
        pts("0 + 4 = <b>4</b>.", "4 + 3 = <b>7</b>.", "7 − 2 = <b>5</b> (on ajoute -2 au score).",
            pourquoi="« ajouter 1 à score » fait +1 ; « ajouter -2 à score » fait −2.")),
     ex("a3", "Remets le programme dans l'ordre", "ordre", "Remets les blocs de la pomme dans l'ordre (1 = en haut).",
        {"items": ["ajouter 1 à score", "quand 🏁 est cliqué", "si touche Panier ? alors", "mettre score à 0"]},
        {"ordre": ["quand 🏁 est cliqué", "mettre score à 0", "si touche Panier ? alors", "ajouter 1 à score"]},
        pts("<span class='blk ev'>quand 🏁 est cliqué</span> : le programme commence.", "<span class='blk vr'>mettre score à 0</span> : on remet le score à zéro.",
            "<span class='blk ct'>si touche Panier ? alors</span> : on regarde si la pomme touche le panier.", "<span class='blk vr'>ajouter 1 à score</span> : un point de plus.",
            pourquoi="le score est mis à 0 une seule fois, au départ, puis on ajoute des points pendant le jeu.")),
     ex("a4", "Programme la pomme", "scratch",
        "Programme la <b>pomme</b> : <b>quand 🏁 est cliqué</b> → <b>mettre score à 0</b> → <b>répéter indéfiniment</b> et dedans : <b>ajouter -5 à y</b> (elle tombe), puis <b>si touche Panier ? alors</b> → dedans : <b>ajouter 1 à score</b> et <b>aller à position aléatoire</b>. Clique sur 🏁 !",
        {"cible": "Pomme", "sprites": SPR_FRUIT, "palette": ["drapeau", "score_mettre", "toujours", "ajouter_y", "si_touche", "score_ajouter", "aller_hasard"],
         "aide": "Glisse les blocs dans « répéter indéfiniment ». Dans « ajouter … à y », écris -5. Dans « si touche … », écris Panier."},
        {"programme": [["drapeau", 0], ["score_mettre", 0, ["0"]], ["toujours", 0], ["ajouter_y", 1, ["-5"]], ["si_touche", 1, ["Panier"]], ["score_ajouter", 2, ["1"]], ["aller_hasard", 2]]},
        pts("<span class='blk ev'>quand 🏁 est cliqué</span> puis <span class='blk vr'>mettre score à 0</span>.",
            "<span class='blk ct'>répéter indéfiniment</span> : la pomme tombe tout le temps.",
            "Dedans : <span class='blk mv'>ajouter -5 à y</span> : -5 fait <b>descendre</b> la pomme.",
            "Dedans aussi : <span class='blk ct'>si touche Panier ? alors</span> → <span class='blk vr'>ajouter 1 à score</span> et <span class='blk mv'>aller à position aléatoire</span>.",
            pourquoi="y négatif = vers le bas. Quand la pomme est attrapée, elle repart ailleurs pour retomber.")),
    ]},
   {"titre": "Leçon 2 · Le chronomètre et le vrai jeu", "icone": "⏱️",
    "lecon": "<p>Le <b>chronomètre</b> est une autre variable, « temps », qui commence à 30.</p>"
             "<p>Chaque seconde, on enlève 1 : <span class='blk ct'>répéter jusqu'à temps = 0</span> { <span class='blk ct'>attendre 1 seconde</span> + <span class='blk vr'>ajouter -1 à temps</span> }. À 0 : <b>fin du jeu</b>.</p>",
    "images": [pile([("ev", "quand 🏁 est cliqué", 0, ""), ("vr", "mettre temps à 30", 0, ""), ("ct", "répéter jusqu'à temps = 0", 0, "c"),
                     ("ct", "attendre 1 secondes", 1, ""), ("vr", "ajouter -1 à temps", 1, ""), ("ct", "", 0, "fin"), ("lk", "dire Fin du jeu !", 0, ""), ("ct", "stop tout", 0, "")])],
    "exercices": [
     ex("b1", "Le chrono", "quiz", "Le temps commence à 30 et on enlève 1 chaque seconde.",
        {"items": [{"kind": "champ", "q": "Après 10 secondes, il reste combien de secondes ?"},
                   {"kind": "choix", "q": "Quel bloc enlève 1 au temps ?", "options": ["ajouter 1 à temps", "ajouter -1 à temps", "mettre temps à 0"]},
                   {"kind": "choix", "q": "Le jeu s'arrête quand…", "options": ["temps = 0", "score = 0", "on clique sur le chat"]}]},
        {"reponses": [["20"], 1, 0]},
        pts("30 − 10 = <b>20</b> secondes.", "<span class='blk vr'>ajouter -1 à temps</span> : -1 enlève une seconde.", "À <b>temps = 0</b>, la boucle s'arrête : fin du jeu.",
            pourquoi="le chrono compte à l'envers : 30, 29, 28 … 0.")),
     ex("b2", "Dans le vrai Scratch : mon jeu « Attrape les fruits »", "etapes", "Ouvre Scratch et fabrique le jeu complet. Coche chaque étape réussie.",
        {"lien": LIEN, "lien_texte": "🐱 Ouvrir Scratch",
         "etapes": ["Choisis le lutin <b>Pomme</b> (Apple) et le lutin <b>Panier</b> (Bowl).", "Crée la variable <b>score</b> (Variables → Créer une variable).",
                    "Le panier bouge avec les flèches : <b>quand flèche droite est pressée → ajouter 10 à x</b> (et -10 pour la gauche).",
                    "La pomme tombe et donne +1 point quand elle touche le panier.", "Crée la variable <b>temps</b> et le chronomètre de 30 secondes.",
                    "À 0 : le panier dit « Fin du jeu ! » et tout s'arrête. Joue 1 partie et note ton score !"]},
        {},
        pts("Lutins : Pomme + Panier ; 2 variables : <b>score</b> et <b>temps</b>.", "Panier : <span class='blk ev'>quand flèche droite est pressée</span> → <span class='blk mv'>ajouter 10 à x</span> ; gauche : -10.",
            "Pomme : comme l'exercice « Programme la pomme ».", "Chrono : <span class='blk vr'>mettre temps à 30</span> → <span class='blk ct'>répéter jusqu'à temps = 0</span> { attendre 1, ajouter -1 à temps } → <span class='blk ct'>stop tout</span>.",
            pourquoi="chaque lutin a son programme ; les 2 variables se voient en haut de la scène.")),
    ]},
  ]},
 {"id": "s14", "num": 14, "titre": "Les personnages qui se parlent", "icone": "💬",
  "dates": "Mercredi 13 janvier 2027 · Samedi 16 janvier 2027",
  "parties": [
   {"titre": "Leçon 1 · Le dialogue", "icone": "🗨️",
    "lecon": "<p>Pour un dialogue, chaque lutin parle <b>à son tour</b>. Le plus simple : le 2e lutin <b>attend</b> que le 1er ait fini.</p>"
             "<p><span class='blk lk'>dire Bonjour ! pendant 2 secondes</span> → l'autre lutin : <span class='blk ct'>attendre 2 secondes</span> puis répond.</p>",
    "images": [IMG_DIALOGUE, pile([("ev", "quand 🏁 est cliqué", 0, ""), ("ct", "attendre 2 secondes", 0, ""), ("lk", "dire Salut ! pendant 2 secondes", 0, "")])],
    "exercices": [
     ex("c1", "Qui parle quand ?", "ordre", "Remets la conversation du chat et du chien dans l'ordre.",
        {"items": ["Chien : Oui, allons au parc !", "Chat : Bonjour !", "Chat : On va jouer ?", "Chien : Salut le chat !"]},
        {"ordre": ["Chat : Bonjour !", "Chien : Salut le chat !", "Chat : On va jouer ?", "Chien : Oui, allons au parc !"]},
        pts("Le chat dit <b>Bonjour !</b>", "Le chien répond <b>Salut le chat !</b>", "Le chat demande <b>On va jouer ?</b>", "Le chien répond <b>Oui, allons au parc !</b>",
            pourquoi="dans un dialogue, on parle chacun son tour : question → réponse.")),
     ex("c2", "Programme le chat qui dit bonjour", "scratch",
        "Le chat dit <b>Bonjour !</b> pendant 2 secondes, puis <b>On va jouer ?</b> pendant 2 secondes. Programme-le et clique sur 🏁.",
        {"cible": "Chat", "sprites": [{"nom": "Chat", "emoji": "🐱", "emoji2": "😺", "x": -80, "y": 0, "taille": 70}], "palette": ["drapeau", "dire_temps", "attendre", "dire"]},
        {"programme": [["drapeau", 0], ["dire_temps", 0, ["Bonjour !", "2"]], ["dire_temps", 0, ["On va jouer ?", "2"]]]},
        pts("<span class='blk ev'>quand 🏁 est cliqué</span>.", "<span class='blk lk'>dire Bonjour ! pendant 2 secondes</span>.", "<span class='blk lk'>dire On va jouer ? pendant 2 secondes</span>.",
            pourquoi="« pendant 2 secondes » laisse le temps de lire, puis la bulle suivante arrive.")),
    ]},
   {"titre": "Leçon 2 · Les messages et les décors", "icone": "📨",
    "lecon": "<p>Un <b>message</b>, c'est comme dire « à toi ! » à un autre lutin : <span class='blk ev'>envoyer à tous à toi</span>.</p>"
             "<p>L'autre lutin commence quand il le reçoit : <span class='blk ev'>quand je reçois à toi</span>. Pour changer de scène : <span class='blk lk'>basculer sur l'arrière-plan Plage</span>.</p>",
    "images": [IMG_MESSAGE, pile([("ev", "quand je reçois à toi", 0, ""), ("lk", "dire Salut ! pendant 2 secondes", 0, ""), ("ev", "envoyer à tous à toi chat", 0, "")])],
    "exercices": [
     ex("d1", "Envoyer ou recevoir ?", "relier", "Relie chaque bloc à ce qu'il fait.",
        {"gauche": ["envoyer à tous à toi", "quand je reçois à toi", "basculer sur l'arrière-plan Plage", "demander Ton prénom ? et attendre"],
         "droite": ["dire « à toi ! » aux autres lutins", "commencer quand le message arrive", "changer de décor", "poser une question au joueur"]},
        {"envoyer à tous à toi": "dire « à toi ! » aux autres lutins", "quand je reçois à toi": "commencer quand le message arrive",
         "basculer sur l'arrière-plan Plage": "changer de décor", "demander Ton prénom ? et attendre": "poser une question au joueur"},
        pts("<span class='blk ev'>envoyer à tous</span> = « à toi ! ».", "<span class='blk ev'>quand je reçois</span> = le lutin commence quand le message arrive.",
            "<span class='blk lk'>basculer sur l'arrière-plan</span> = changer de décor.", "<span class='blk cp'>demander … et attendre</span> = poser une question ; la réponse est dans « réponse ».",
            pourquoi="avec les messages, plus besoin de compter les secondes : chaque lutin attend son tour.")),
     ex("d2", "Dans le vrai Scratch : mon histoire en 3 scènes", "etapes", "Fabrique une petite histoire. Coche chaque étape réussie.",
        {"lien": LIEN, "lien_texte": "🐱 Ouvrir Scratch",
         "etapes": ["Choisis 2 personnages et 3 arrière-plans (ex. forêt, rivière, maison).", "Scène 1 : les 2 personnages se disent bonjour (avec un message).",
                    "Scène 2 : un problème arrive (ex. « J'ai perdu mon ballon ! »).", "Le décor change avec <b>basculer sur l'arrière-plan</b>.",
                    "Scène 3 : la fin heureuse. Montre ton histoire à ton voisin !"]},
        {},
        pts("2 lutins + 3 décors.", "Lutin 1 : dire … puis <span class='blk ev'>envoyer à tous à toi</span>.", "Lutin 2 : <span class='blk ev'>quand je reçois à toi</span> → répond.",
            "Pour changer de scène : <span class='blk lk'>basculer sur l'arrière-plan …</span>.", pourquoi="une histoire = un début, un problème, une fin.")),
    ]},
  ]},
 {"id": "s15", "num": 15, "titre": "Les vies, les clones et le niveau 2", "icone": "🚀",
  "dates": "Mercredi 20 janvier 2027 · Samedi 23 janvier 2027",
  "parties": [
   {"titre": "Leçon 1 · Les clones : plein d'objets", "icone": "☄️",
    "lecon": "<p>Un <b>clone</b> est une <b>copie</b> d'un lutin. Avec un seul lutin météorite, on fait tomber <b>plein</b> de météorites.</p>"
             "<p><span class='blk ct'>créer un clone de moi-même</span> → le clone fait <span class='blk ct'>quand je commence comme un clone</span> → à la fin <span class='blk ct'>supprimer ce clone</span>.</p>",
    "images": [IMG_CLONES, pile([("ct", "quand je commence comme un clone", 0, ""), ("mv", "aller à x: (nombre aléatoire) y: 180", 0, ""),
                                  ("ct", "répéter jusqu'à y < -170", 0, "c"), ("mv", "ajouter -5 à y", 1, ""), ("ct", "", 0, "fin"), ("ct", "supprimer ce clone", 0, "")])],
    "exercices": [
     ex("e1", "Les clones", "quiz", "Choisis la bonne réponse.",
        {"items": [{"kind": "choix", "q": "Un clone, c'est…", "options": ["une copie du lutin", "un nouveau décor", "une variable"]},
                   {"kind": "choix", "q": "Pourquoi « supprimer ce clone » à la fin ?", "options": ["pour que le jeu ne ralentisse pas", "pour gagner un point", "pour changer de décor"]},
                   {"kind": "champ", "q": "On crée 1 clone par seconde pendant 10 secondes. Combien de clones ?"}]},
        {"reponses": [0, 0, ["10"]]},
        pts("Un clone = <b>une copie</b> du lutin, avec le même costume.", "On le supprime en bas de l'écran, sinon il y en aurait des centaines et le jeu <b>ralentirait</b>.",
            "1 clone × 10 secondes = <b>10</b> clones.", pourquoi="1 lutin + des clones = plein d'objets avec un seul programme.")),
     ex("e2", "Range les blocs", "classer", "Ce bloc sert à fabriquer le clone, ou c'est le programme du clone ?",
        {"categories": ["Le lutin fabrique le clone", "Le clone fait"], "items": ["créer un clone de moi-même", "quand je commence comme un clone", "ajouter -5 à y", "supprimer ce clone"]},
        {"créer un clone de moi-même": "Le lutin fabrique le clone", "quand je commence comme un clone": "Le clone fait", "ajouter -5 à y": "Le clone fait", "supprimer ce clone": "Le clone fait"},
        pts("<span class='blk ct'>créer un clone de moi-même</span> : c'est le lutin de départ qui fabrique la copie.",
            "<span class='blk ct'>quand je commence comme un clone</span>, <span class='blk mv'>ajouter -5 à y</span> et <span class='blk ct'>supprimer ce clone</span> : c'est le programme du clone.",
            pourquoi="le lutin est l'usine, le clone est l'objet qui tombe.")),
    ]},
   {"titre": "Leçon 2 · Les vies et le niveau 2", "icone": "❤️",
    "lecon": "<p>Les <b>vies</b> : une variable « vies » à 3. Touché → <span class='blk vr'>ajouter -1 à vies</span>. À 0 : <b>Perdu !</b></p>"
             "<p>Le <b>niveau 2</b> : <span class='blk ct'>si score = 10 alors</span> → nouveau décor, et les météorites tombent <b>plus vite</b>.</p>",
    "images": [pile([("ct", "si touche Météorite ? alors", 0, "c"), ("vr", "ajouter -1 à vies", 1, ""), ("ct", "", 0, "fin"),
                     ("ct", "si score = 10 alors", 0, "c"), ("lk", "basculer sur l'arrière-plan Espace", 1, ""), ("vr", "mettre vitesse à -8", 1, ""), ("ct", "", 0, "fin")])],
    "exercices": [
     ex("f1", "Combien de vies ?", "quiz", "La fusée commence avec 3 vies.",
        {"items": [{"kind": "champ", "q": "Elle est touchée 2 fois. Combien de vies restent ?"},
                   {"kind": "choix", "q": "Avec 0 vie, le jeu…", "options": ["continue", "dit « Perdu ! » et s'arrête", "passe au niveau 2"]},
                   {"kind": "choix", "q": "Au niveau 2, les météorites tombent…", "options": ["plus lentement", "plus vite", "vers le haut"]}]},
        {"reponses": [["1"], 1, 1]},
        pts("3 − 2 = <b>1</b> vie.", "À <b>0</b> vie : « Perdu ! » et <span class='blk ct'>stop tout</span>.", "Niveau 2 = <b>plus vite</b> (par ex. -8 au lieu de -5) : c'est plus difficile.",
            pourquoi="les vies et les niveaux rendent le jeu plus amusant.")),
     ex("f2", "Dans le vrai Scratch : la fusée et les météorites", "etapes", "Fabrique le jeu. Coche chaque étape réussie.",
        {"lien": LIEN, "lien_texte": "🐱 Ouvrir Scratch",
         "etapes": ["Lutin <b>Fusée</b> (Rocketship) qui bouge avec les flèches.", "Lutin <b>Météorite</b> caché, qui crée 1 clone par seconde.",
                    "Les clones tombent puis sont supprimés en bas.", "Variable <b>vies</b> à 3 : -1 quand une météorite touche la fusée ; à 0 : « Perdu ! ».",
                    "Variable <b>score</b> : +1 par seconde de survie ; à 10 : décor « Espace » et météorites plus rapides (niveau 2).",
                    "Bonus : à 20 points, un écran « Gagné ! »."]},
        {},
        pts("Fusée : flèches → <span class='blk mv'>ajouter 10 à x</span>.", "Météorite : <span class='blk lk'>cacher</span> + <span class='blk ct'>répéter indéfiniment</span> { créer un clone, attendre 1 }.",
            "Clone : montrer, tomber, <span class='blk ct'>supprimer ce clone</span>.", "Fusée : si touche Météorite → <span class='blk vr'>ajouter -1 à vies</span>.",
            "Si score = 10 → <span class='blk lk'>basculer sur l'arrière-plan Espace</span> + plus vite.", pourquoi="c'est un vrai jeu vidéo : score, vies, niveaux !")),
    ]},
  ]},
 {"id": "s16", "num": 16, "titre": "Mon jeu à moi + évaluation du niveau 3", "icone": "🎮",
  "dates": "Mercredi 27 janvier 2027 · Samedi 30 janvier 2027",
  "parties": [
   {"titre": "Leçon 1 · Mon cahier des charges", "icone": "📋",
    "lecon": "<p>Avant de fabriquer, je <b>prépare</b> : quel jeu ? quels lutins ? comment on gagne ? comment on perd ?</p>"
             "<p>Mon jeu doit avoir : <b>2 lutins</b>, <b>un score</b>, <b>un chrono ou des vies</b>, <b>2 niveaux</b> et <b>un écran de fin</b>.</p>",
    "images": [IMG_JEU],
    "exercices": [
     ex("g1", "Un bon jeu ?", "vraifaux", "Vrai ou faux ?",
        {"items": ["Un jeu doit avoir un but (gagner des points, éviter, arriver…).", "Le score doit être remis à 0 au début de chaque partie.",
                   "Un bug, c'est quand le jeu ne fait pas ce qu'on veut.", "On présente son jeu sans l'avoir testé."]},
        [True, True, True, False],
        pts("Vrai : un jeu a toujours un <b>but</b>.", "Vrai : <span class='blk vr'>mettre score à 0</span> au départ.", "Vrai : un <b>bug</b> = une erreur dans le programme.",
            "Faux : on <b>teste</b> toujours avant de présenter.", pourquoi="un bon programmeur teste et corrige ses bugs.")),
     ex("g2", "Les étapes d'un projet", "ordre", "Remets les étapes de ton projet dans l'ordre.",
        {"items": ["Je présente mon jeu", "Je choisis mon idée", "Je fais tester mon jeu", "Je programme mon jeu", "Je corrige les bugs"]},
        {"ordre": ["Je choisis mon idée", "Je programme mon jeu", "Je fais tester mon jeu", "Je corrige les bugs", "Je présente mon jeu"]},
        pts("1. L'<b>idée</b>.", "2. Je <b>programme</b>.", "3. Je fais <b>tester</b>.", "4. Je <b>corrige</b> les bugs.", "5. Je <b>présente</b>.",
            pourquoi="ce sont les étapes de tous les vrais créateurs de jeux.")),
    ]},
   {"titre": "Leçon 2 · Je fabrique, je teste, je présente", "icone": "🏆",
    "lecon": "<p>Je fabrique mon jeu avec ce que j'ai appris aux séances 13, 14 et 15. Puis je le fais tester par un camarade.</p>"
             "<p>Je le présente en <b>1 minute</b> : le nom, le but, les touches, et ce dont je suis fier. Ensuite : <b>l'évaluation du niveau 3</b>.</p>",
    "images": [],
    "exercices": [
     ex("h1", "Dans le vrai Scratch : mon jeu complet", "etapes", "Fabrique ton propre jeu. Coche chaque point réussi.",
        {"lien": LIEN, "lien_texte": "🐱 Ouvrir Scratch",
         "etapes": ["Mon jeu a au moins <b>2 lutins</b>.", "Il a un <b>score</b> qui commence à 0.", "Il a un <b>chrono</b> ou des <b>vies</b>.",
                    "Il a <b>2 niveaux</b>.", "Il a un <b>écran de fin</b> (Gagné ! ou Perdu !).", "Un camarade l'a testé et j'ai corrigé les bugs.", "Je l'ai présenté à la classe."]},
        {},
        pts("2 lutins + un score à 0 au départ.", "Un chrono (temps à 30 → 0) ou des vies (3 → 0).", "Un niveau 2 quand le score atteint un nombre.",
            "Un écran de fin.", "Tester, corriger, présenter.", pourquoi="si tu as coché les 7 points, ton jeu est complet : bravo !")),
    ]},
  ]},
]


def main():
    os.makedirs(os.path.join(ICI, "cours"), exist_ok=True)
    carte1 = {"e1": 1, "e2": 2, "e3": 3, "e4": 1, "e5": 9, "e6": 4, "e7": 5, "e8": 6, "e9": 7, "e10": 8, "e11": 8}
    carte2 = {"e1": 1, "e2": 1, "e3": 1, "e4": 1, "e5": 2, "e6": 3, "e7": 3, "e8": 3, "e9": 4, "e10": 4, "e11": 5, "e12": 6, "e13": 7, "e14": 6, "e15": 6}
    n1 = niveau_12(1, [("Les doigts, la souris et l'ordinateur", "🖐️", [1, 9, 11]), ("Écrire : majuscules, accents et touches", "✍️", [2, 3, 10]),
                       ("Mes dossiers et mes fichiers", "📁", [4, 5, 6]), ("Copier-coller, images et grande révision", "🖼️", [7, 8, 12])],
                   "Informatique de base", carte1)
    n2 = niveau_12(2, [("Affiche créative et suites logiques", "🎨", [1]), ("L'algorithme du robot", "🤖", [2]), ("Code secret et Tangram", "🔐", [3]),
                       ("Morpion et coordonnées", "♟️", [4]), ("Programme et bug", "🐞", [5]), ("Scratch et les boucles", "🐱", [6]),
                       ("Si… alors… sinon", "🔀", [7]), ("Labyrinthe et présentation", "🏁", [8])],
                   "Créativité, logique et programmation par blocs", carte2)
    for i, s in enumerate(n2["seances"]):
        s["num"] = 5 + i
    n3 = {"niveau": 3, "titre": "Scratch : créer ses propres jeux", "seances": N3_SEANCES}
    n4 = {"niveau": 4, "titre": "Python : écrire du vrai code", "seances": []}
    for n, d in ((1, n1), (2, n2), (3, n3), (4, n4)):
        ids = [x["id"] for s in d["seances"] for p in s["parties"] for x in p["exercices"]]
        for s in d["seances"]:
            sid = [x["id"] for p in s["parties"] for x in p["exercices"]]
            assert len(sid) == len(set(sid)), (n, s["id"])
        with open(os.path.join(ICI, "cours", f"niveau{n}.json"), "w", encoding="utf-8") as f:
            json.dump(d, f, ensure_ascii=False, indent=1)
        print(f"niveau {n} : {len(d['seances'])} séance(s), {len(ids)} exercice(s)")


if __name__ == "__main__":
    main()
