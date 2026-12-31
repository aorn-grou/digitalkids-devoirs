"""Crée cours/niveau1.json … cours/niveau4.json : « Mes séances de cours ».
Chaque séance = des parties ; chaque partie = une petite leçon avec des images + des exercices pratiques
(faits directement sur le logiciel) + pour chaque exercice une correction expliquée point par point.
Niveau 1 et 2 : les leçons d'entraînement + les exercices de l'évaluation (avec leurs dessins) et du devoir n°1.
Niveau 3 : Python, les bases (Mois 4 · séances 13 à 16, janvier 2027). Niveau 4 : vide pour l'instant."""
import copy, html, json, os, re, sys

ICI = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ICI, "outils"))
import dessins_evaluation as DES  # noqa: E402
import images_python as IP  # noqa: E402
import subprocess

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
def editeur(code, sortie, titre="main.py"):
    """Dessin d'un éditeur Python : le code à gauche, le résultat à droite (comme Programiz)."""
    h = 54 + 22 * max(len(code), len(sortie))
    c = "".join(f'<text x="16" y="{62 + 22 * k}" font-family="DejaVu Sans Mono,Menlo,monospace" font-size="14" fill="#0b1f4d" xml:space="preserve">{html.escape(l)}</text>' for k, l in enumerate(code))
    o = "".join(f'<text x="350" y="{62 + 22 * k}" font-family="DejaVu Sans Mono,Menlo,monospace" font-size="14" fill="#e5f0ff" xml:space="preserve">{html.escape(l)}</text>' for k, l in enumerate(sortie))
    return (f'<svg viewBox="0 0 560 {h}" width="560" role="img" aria-label="Le code et son résultat">'
            f'<rect x="1" y="1" width="558" height="{h - 2}" rx="12" fill="#F7F9FF" stroke="#1d3a8a" stroke-width="2"/>'
            f'<rect x="1" y="1" width="558" height="30" rx="12" fill="#1d3a8a"/><rect x="1" y="18" width="558" height="13" fill="#1d3a8a"/>'
            f'<text x="16" y="21" font-family="Arial" font-size="13" font-weight="700" fill="#fff">🐍 {titre}</text>'
            f'<rect x="440" y="7" width="60" height="18" rx="5" fill="#22c55e"/><text x="470" y="20" font-family="Arial" font-size="12" font-weight="700" fill="#fff" text-anchor="middle">▶ Run</text>'
            f'<text x="350" y="21" font-family="Arial" font-size="13" font-weight="700" fill="#fff">Résultat</text>'
            f'<rect x="336" y="32" width="222" height="{h - 34}" fill="#0b1220"/>{c}{o}</svg>')


def boites(paires):
    """Des variables dessinées comme des boîtes avec une étiquette."""
    w = 150 * len(paires) + 10
    b = "".join(f'<g transform="translate({10 + 150 * k},10)"><rect width="135" height="70" rx="10" fill="#FFF3D6" stroke="#b7791f" stroke-width="2"/>'
                f'<rect x="20" y="-8" width="95" height="22" rx="6" fill="#1d3a8a"/><text x="67" y="8" font-family="DejaVu Sans Mono,monospace" font-size="13" fill="#fff" text-anchor="middle">{html.escape(n)}</text>'
                f'<text x="67" y="50" font-family="Arial" font-size="20" font-weight="700" fill="#0b1f4d" text-anchor="middle">{html.escape(v)}</text></g>' for k, (n, v) in enumerate(paires))
    return f'<svg viewBox="0 0 {w} 95" width="{w}" role="img" aria-label="Des variables comme des boîtes">{b}</svg>'


def ex(i, titre, type_, consigne, data, solution, correction, lecon=""):
    return {"id": i, "titre": titre, "type": type_, "consigne": consigne, "data": data, "solution": solution,
            "corrige": sans_balises(correction), "correction": correction, **({"lecon": lecon} if lecon else {})}


def pts(*l, pourquoi=""):
    return "<ol>" + "".join(f"<li>{x}</li>" for x in l) + "</ol>" + (f'<p class="corr-pourquoi">💡 <b>Pour comprendre :</b> {pourquoi}</p>' if pourquoi else "")


def essai(code, e):
    """Ajoute sous l'exercice un petit Python pour essayer le code de la question (pas noté)."""
    e["essai"] = code
    return e


def py(i, titre, consigne, depart, sol, correction, lignes=6):
    return ex(i, titre, "python", consigne + " Clique sur <b>▶ Exécuter</b> pour voir le résultat, puis sur <b>Vérifier</b>.",
              {"depart": depart, "lignes": lignes}, sol, correction)


C = lambda t: f"<code>{html.escape(t)}</code>"
CODE = lambda *l: "<pre class='code-cours'>" + html.escape("\n".join(l)) + "</pre>"
CH, CX = (lambda q: {"kind": "champ", "q": q}), (lambda q, o: {"kind": "choix", "q": q, "options": o})

N3_SEANCES = [
 {"id": "s13", "num": 13, "titre": "Découverte de Python et variables", "icone": "🐍",
  "dates": "Mercredi 6 janvier 2027 · Samedi 9 janvier 2027",
  "parties": [
   {"titre": "Leçon 1 · Python et print()", "icone": "👋",
    "lecon": "<p>Avec Scratch, on emboîtait des blocs. En <b>Python</b>, on <b>écrit</b> ses ordres au clavier, ligne par ligne, de haut en bas.</p>"
             f"<p>{C('print(\"Bonjour !\")')} <b>affiche</b> un message (comme le bloc « dire »). Les règles : <b>print</b> en minuscules · le texte <b>entre guillemets</b> · des <b>parenthèses</b> autour. Un nombre sans guillemets est calculé : {C('print(5 + 3)')} affiche 8.</p>"
             "<p>Sur le clavier AZERTY : <kbd>(</kbd> = touche 5 · <kbd>)</kbd> = touche ° · <kbd>\"</kbd> = touche 3.</p>",
    "images": [editeur(['print("Bonjour !")', 'print("Je m\'appelle Rivo")', 'print(5 + 3)'], ["Bonjour !", "Je m'appelle Rivo", "8"])],
    "exercices": [
     py("a1", "Mes 3 premières lignes", "Écris 3 lignes avec <b>print</b> : <i>Bonjour !</i>, puis <i>Je m'appelle …</i> (ton prénom), puis <i>J'habite à …</i> (ta ville).",
        'print("Bonjour !")\n', {"lignes_min": 3, "code_contient": ["print("]},
        pts(f"{C('print(\"Bonjour !\")')}", f"{C('print(\"Je m’appelle Rivo\")')} avec ton prénom", f"{C('print(\"J’habite à Antananarivo\")')} avec ta ville",
            pourquoi="chaque print affiche une ligne ; Python lit les lignes de haut en bas.")),
     ex("a2", "print juste ou faux ?", "quiz", "Choisis ou écris la bonne réponse.",
        {"items": [CH("Que va afficher print(5 + 3) ?"), CX("Quelle ligne est juste ?", ['Print("Salut")', 'print("Salut")', 'print(Salut)']),
                   CX('Que va afficher print("5 + 3") ?', ["8", "5 + 3"])]},
        {"reponses": [["8"], 1, 1]},
        pts("<b>8</b> : sans guillemets, Python calcule.", f"{C('print(\"Salut\")')} : print en minuscules et le texte entre guillemets.",
            "<b>5 + 3</b> : avec des guillemets, c'est du texte, Python l'affiche tel quel.", pourquoi="guillemets = texte ; sans guillemets = calcul (ou variable).")),
     py("a3", "Chasse aux erreurs", "Ce programme a <b>3 erreurs</b>. Corrige-le pour qu'il affiche <i>Bonjour</i>, <i>Salut</i> et <i>Au revoir</i>.",
        'Print("Bonjour")\nprint("Salut)\nprint "Au revoir"\n', {"sortie": "Bonjour\nSalut\nAu revoir"},
        pts(f"Ligne 1 : {C('Print')} → {C('print')} en minuscules.", f"Ligne 2 : il manque le guillemet de fin : {C('print(\"Salut\")')}.",
            f"Ligne 3 : il manque les parenthèses : {C('print(\"Au revoir\")')}.", pourquoi="le message rouge dit où est l'erreur : on la corrige et on relance.")),
     py("a4", "Le dessin en étoiles", "Avec 4 print, dessine ce triangle :" + CODE("*", "**", "***", "****"),
        "", {"sortie": "*\n**\n***\n****"},
        pts(f"{C('print(\"*\")')}", f"{C('print(\"**\")')}", f"{C('print(\"***\")')}", f"{C('print(\"****\")')}", pourquoi="un print par ligne du dessin.")),
    ]},
   {"titre": "Leçon 2 · Les variables : ma carte d'identité", "icone": "🪪",
    "lecon": "<p>Une <b>variable</b> est une <b>boîte avec un nom</b> qui garde une information : {0} ou {1}.</p>"
             "<p>{2} affiche ce qu'il y a dans la boîte. Pour poser une question : {3}.</p>".format(C('prenom = "Hery"'), C("age = 10"), C('print("Je suis", prenom)'), C('prenom = input("Ton prénom ? ")')),
    "images": [boites([("prenom", '"Hery"'), ("age", "10"), ("ville", '"Tana"')]),
               editeur(['prenom = "Hery"', "age = 10", 'print("Je suis", prenom)', 'print("J\'ai", age, "ans")'], ["Je suis Hery", "J'ai 10 ans"])],
    "exercices": [
     ex("b1", "Dans la boîte", "quiz", "Que va afficher le programme ?",
        {"items": [CH('prenom = "Lova" puis print(prenom)'), CH("age = 9, puis age = 10, puis print(age)"), CX('print("prenom") affiche…', ["le mot prenom", "le prénom qui est dans la boîte"])]},
        {"reponses": [["Lova"], ["10"], 0]},
        pts("<b>Lova</b> : print(prenom) affiche ce qu'il y a dans la boîte.", "<b>10</b> : la boîte garde la dernière valeur donnée.",
            "<b>le mot prenom</b> : avec des guillemets, c'est du texte.", pourquoi="sans guillemets = le contenu de la variable ; avec guillemets = le texte écrit.")),
     py("b2", "Ma carte d'identité numérique", "Crée 3 variables <b>prenom</b>, <b>age</b> et <b>ville</b> avec tes informations, puis affiche une phrase pour chacune.",
        'prenom = "Rivo"\nage = 10\n', {"code_contient": ["prenom =", "age =", "ville ="], "lignes_min": 3},
        pts(f"{C('prenom = \"Rivo\"')} · {C('age = 10')} · {C('ville = \"Antananarivo\"')}", f"{C('print(\"Je m’appelle\", prenom)')}",
            f"{C('print(\"J’ai\", age, \"ans\")')}", f"{C('print(\"J’habite à\", ville)')}", pourquoi="la virgule dans print colle le texte et la variable avec un espace.")),
     py("b3", "Bonjour toi !", f"Le programme demande le prénom avec {C('input')} puis répond <i>Bonjour …, bienvenue !</i>",
        'prenom = input("Ton prénom ? ")\n', {"code_contient": ["input(", "print("], "contient": ["bonjour"]},
        pts(f"{C('prenom = input(\"Ton prénom ? \")')} : la réponse tapée va dans la boîte prenom.", f"{C('print(\"Bonjour\", prenom, \", bienvenue !\")')}",
            pourquoi="input pose la question et attend la réponse ; on tape dans le Résultat puis Entrée.")),
     ex("b4", "Remets le programme dans l'ordre", "ordre", "Le programme demande l'âge et l'affiche. Remets les lignes dans l'ordre (1 = en haut).",
        {"items": ['print("Tu as", age, "ans")', 'print("Bonjour !")', 'age = input("Ton âge ? ")']},
        {"ordre": ['print("Bonjour !")', 'age = input("Ton âge ? ")', 'print("Tu as", age, "ans")']},
        pts(f"{C('print(\"Bonjour !\")')}", f"{C('age = input(\"Ton âge ? \")')} : on remplit la boîte…", f"{C('print(\"Tu as\", age, \"ans\")')} : …avant de l'utiliser.",
            pourquoi="on ne peut pas afficher une boîte vide : d'abord on la remplit, ensuite on l'utilise.")),
    ]},
  ]},
 {"id": "s14", "num": 14, "titre": "Calculs et conditions", "icone": "🧮",
  "dates": "Mercredi 13 janvier 2027 · Samedi 16 janvier 2027",
  "parties": [
   {"titre": "Leçon 3 · Les calculs et le calcul magique", "icone": "✨",
    "lecon": f"<p>Python calcule : {C('+')} addition · {C('-')} soustraction · {C('*')} multiplication · {C('/')} division · {C('//')} division sans virgule · {C('%')} le reste.</p>"
             f"<p>Comme en maths, <b>* et / passent avant + et -</b>, sauf avec des parenthèses. Pour calculer avec un nombre tapé : {C('n = int(input(\"Un nombre ? \"))')} (int = « transforme en nombre »).</p>",
    "images": [editeur(["print(7 + 3)", "print(7 * 3)", "print(7 / 2)", "print(7 // 2)", "print(7 % 2)"], ["10", "21", "3.5", "3", "1"])],
    "exercices": [
     ex("c1", "Calcule comme Python", "quiz", "Que va afficher chaque ligne ?",
        {"items": [CH("print(3 + 4 * 2)"), CH("print((3 + 4) * 2)"), CH("print(20 - 5 * 3)")]}, {"reponses": [["11"], ["14"], ["5"]]},
        pts("3 + 4 × 2 = 3 + 8 = <b>11</b> (la multiplication d'abord).", "(3 + 4) × 2 = 7 × 2 = <b>14</b> (les parenthèses d'abord).", "20 − 5 × 3 = 20 − 15 = <b>5</b>.",
            pourquoi="* et / passent avant + et -, sauf s'il y a des parenthèses.")),
     py("c2", "La calculatrice", "Fais calculer à Python, une ligne chacun : <b>125 + 378</b>, <b>12 × 12</b> et <b>100 ÷ 4</b>.",
        "print(125 + 378)\n", {"sortie": "503\n144\n25.0"},
        pts(f"{C('print(125 + 378)')} → 503", f"{C('print(12 * 12)')} → 144 (× s'écrit *)", f"{C('print(100 / 4)')} → 25.0 (÷ s'écrit /)",
            pourquoi="la division / donne toujours un nombre à virgule : 25.0.")),
     py("c3", "Les problèmes", "Une ligne chacun : combien de <b>jours dans 3 semaines</b> ? combien de <b>minutes dans 2 heures</b> ?",
        "", {"sortie": "21\n120", "code_contient": ["*"]},
        pts(f"{C('print(3 * 7)')} → 21 jours", f"{C('print(2 * 60)')} → 120 minutes", pourquoi="on traduit le problème en calcul, Python fait le reste.")),
     py("c4", "Le calcul magique", "Le tour de magie : pense à un nombre, fais <b>× 2</b>, <b>+ 10</b>, <b>÷ 2</b>, puis <b>enlève le nombre de départ</b>… on trouve toujours <b>5</b> ! Programme-le avec un nombre tapé.",
        'n = int(input("Pense à un nombre : "))\nr = n * 2\n', {"code_contient": ["int(input(", "* 2", "+ 10", "/ 2"], "contient": ["5"]},
        pts(f"{C('n = int(input(\"Pense à un nombre : \"))')}", f"{C('r = n * 2')} puis {C('r = r + 10')} puis {C('r = r / 2')}", f"{C('r = r - n')} et {C('print(r)')} → 5.0",
            pourquoi="(n × 2 + 10) ÷ 2 − n = n + 5 − n = 5 : ça marche avec tous les nombres !")),
    ]},
   {"titre": "Leçon 4 · if / else : le mot de passe secret", "icone": "🔐",
    "lecon": f"<p>{C('if')} = <b>si</b>, {C('else')} = <b>sinon</b> (comme « si… alors… sinon » de Scratch). On compare avec {C('==')} (égal), {C('!=')} (différent), {C('>')} {C('<')}.</p>"
             "<p>Attention : les <b>deux-points</b> <kbd>:</kbd> à la fin de la ligne if et else, et les lignes en dessous <b>décalées de 4 espaces</b>.</p>",
    "images": [editeur(['mdp = input("Mot de passe ? ")', 'if mdp == "banane":', '    print("Bienvenue !")', "else:", '    print("Accès refusé")'], ["Mot de passe ? banane", "Bienvenue !"])],
    "exercices": [
     ex("d1", "Si… sinon…", "quiz", "Choisis ou écris la bonne réponse.",
        {"items": [CH('age = 12 ; if age >= 10: print("grand") else: print("petit"). Que s\'affiche-t-il ?'), CX("== veut dire…", ["est égal à (pour comparer)", "met une valeur dans la boîte"]),
                   CX("if age > 10 — qu'est-ce qui manque à la fin ?", ["les deux-points :", "des guillemets"])]},
        {"reponses": [["grand"], 0, 0]},
        pts("12 est plus grand ou égal à 10 : <b>grand</b>.", f"{C('==')} compare ; {C('=')} remplit la boîte.", f"Il faut <b>:</b> → {C('if age > 10:')}",
            pourquoi="= range une valeur, == pose une question « est-ce égal ? ».")),
     ex("d2", "Complète le mot de passe", "trous", "Écris les mots qui manquent.",
        {"texte": 'mdp = input("Mot de passe ? ")<br>[] mdp == "banane"[]<br>&nbsp;&nbsp;&nbsp;&nbsp;print("Bienvenue !")<br>[]:<br>&nbsp;&nbsp;&nbsp;&nbsp;print("Accès refusé")'},
        {"reponses": [["if"], [":"], ["else"]], "strict": False},
        pts(f"{C('if')} au début de la condition.", "<b>:</b> à la fin de la ligne if.", f"{C('else')} pour « sinon ».", pourquoi="if … : puis else : , avec les lignes décalées en dessous.")),
     py("d3", "Mon mot de passe secret", "Programme un mot de passe : si on tape le bon mot (choisis-le), le programme dit <i>Bienvenue !</i>, sinon <i>Accès refusé</i>. Essaie les deux !",
        'mdp = input("Mot de passe ? ")\n', {"code_contient": ["if", "else", "==", "input("], "lignes_min": 1},
        pts(f"{C('mdp = input(\"Mot de passe ? \")')}", f"{C('if mdp == \"banane\":')} puis, décalé : {C('print(\"Bienvenue !\")')}", f"{C('else:')} puis, décalé : {C('print(\"Accès refusé\")')}",
            pourquoi="le programme choisit une seule des deux lignes, selon la réponse.")),
     py("d4", "Pair ou impair ?", f"Le nombre est <b>7</b>. Avec {C('%')} (le reste), affiche <i>pair</i> ou <i>impair</i>.",
        "nombre = 7\n", {"sortie": "impair", "code_contient": ["%", "if"]},
        pts(f"{C('if nombre % 2 == 0:')} → print(\"pair\")", f"{C('else:')} → print(\"impair\")", "7 % 2 = 1 (le reste n'est pas 0) : <b>impair</b>.",
            pourquoi="un nombre pair divisé par 2 a un reste de 0.")),
    ]},
  ]},
 {"id": "s15", "num": 15, "titre": "Boucles et mini-jeu", "icone": "🔁",
  "dates": "Mercredi 27 janvier 2027 · Samedi 30 janvier 2027",
  "parties": [
   {"titre": "Leçon 5 · La boucle for : compter jusqu'à 10", "icone": "🔢",
    "lecon": f"<p>{C('for i in range(5):')} répète 5 fois (comme « répéter 5 fois » de Scratch). {C('range(1, 11)')} compte de <b>1 à 10</b> : la variable {C('i')} change à chaque tour.</p>"
             "<p>Les lignes à répéter sont <b>décalées de 4 espaces</b> sous le for.</p>",
    "images": [editeur(["for i in range(1, 6):", "    print(i)", 'print("Fini !")'], ["1", "2", "3", "4", "5", "Fini !"])],
    "exercices": [
     ex("e1", "Combien de fois ?", "quiz", "Écris la bonne réponse.",
        {"items": [CH('for i in range(4): print("Hip") — combien de « Hip » ?'), CH("range(1, 11) commence à…"), CH("…et s'arrête à…")]},
        {"reponses": [["4"], ["1"], ["10"]]},
        pts("range(4) = <b>4</b> tours.", "range(1, 11) commence à <b>1</b>…", "…et s'arrête <b>juste avant 11</b>, donc à <b>10</b>.", pourquoi="le 2e nombre de range n'est jamais atteint.")),
     py("e2", "Je compte jusqu'à 10", "Avec une boucle <b>for</b>, affiche les nombres de 1 à 10.", "for i in range(1, 11):\n", {"sortie": "\n".join(str(k) for k in range(1, 11)), "code_contient": ["for"]},
        pts(f"{C('for i in range(1, 11):')}", f"décalé de 4 espaces : {C('print(i)')}", pourquoi="i vaut 1, puis 2, puis 3… jusqu'à 10.")),
     py("e3", "La table de 7", f"Affiche la table de 7 : <i>7 x 1 = 7</i> jusqu'à <i>7 x 10 = 70</i>. Astuce : {C('print(7, \"x\", i, \"=\", 7 * i)')}",
        "for i in range(1, 11):\n", {"sortie": "\n".join(f"7 x {k} = {7 * k}" for k in range(1, 11)), "code_contient": ["for"]},
        pts(f"{C('for i in range(1, 11):')}", f"{C('    print(7, \"x\", i, \"=\", 7 * i)')}", pourquoi="Python calcule 7 * i à chaque tour : 7, 14, 21…")),
     py("e4", "Hip hip hourra !", "Avec une boucle, affiche 3 fois <i>Hip hip</i>, puis une fois <i>Hourra !</i>", "", {"sortie": "Hip hip\nHip hip\nHip hip\nHourra !", "code_contient": ["for"]},
        pts(f"{C('for i in range(3):')} → décalé : {C('print(\"Hip hip\")')}", f"pas décalé : {C('print(\"Hourra !\")')}", pourquoi="ce qui est décalé se répète ; ce qui n'est pas décalé se fait une fois, après.")),
    ]},
   {"titre": "Leçon 6 · La boucle while et « Devine le nombre »", "icone": "🎲",
    "lecon": f"<p>{C('while')} = <b>tant que</b> : la boucle recommence <b>tant que</b> la condition est vraie. {C('while essai != secret:')} = tant que ce n'est pas trouvé.</p>"
             f"<p>Le hasard : {C('import random')} puis {C('secret = random.randint(1, 10)')}.</p>",
    "images": [editeur(["secret = 7", "essai = 0", "while essai != secret:", '    essai = int(input("Ton nombre ? "))', 'print("Gagné !")'], ["Ton nombre ? 3", "Ton nombre ? 7", "Gagné !"])],
    "exercices": [
     ex("f1", "Tant que…", "quiz", "Choisis ou écris la bonne réponse.",
        {"items": [CX("while veut dire…", ["tant que", "toujours", "si"]), CH("n = 3 ; while n > 0: print(n) ; n = n - 1 — combien de nombres s'affichent ?"),
                   CX("Si on oublie n = n - 1, la boucle…", ["ne s'arrête jamais", "s'arrête tout de suite"])]},
        {"reponses": [0, ["3"], 0]},
        pts("while = <b>tant que</b>.", "3, 2, 1 : <b>3</b> nombres (à 0, la condition n > 0 est fausse).", "Sans n = n - 1, n reste 3 : la boucle <b>ne s'arrête jamais</b>.",
            pourquoi="dans un while, quelque chose doit changer pour que la boucle s'arrête un jour.")),
     py("f2", "Le compte à rebours", "Avec <b>while</b>, affiche 10, 9, 8 … 1, puis <i>Décollage !</i>", "n = 10\n",
        {"sortie": "\n".join(str(k) for k in range(10, 0, -1)) + "\nDécollage !", "code_contient": ["while"]},
        pts(f"{C('n = 10')}", f"{C('while n > 0:')} → décalé : {C('print(n)')} et {C('n = n - 1')}", f"après la boucle : {C('print(\"Décollage !\")')}", pourquoi="n diminue de 1 à chaque tour ; à 0 la boucle s'arrête.")),
     py("f3", "Devine le nombre", "Le nombre secret est tiré au hasard entre 1 et 10. Le joueur recommence <b>tant qu'il n'a pas trouvé</b>, puis le programme dit <i>Gagné !</i> Joue jusqu'à gagner !",
        "import random\nsecret = random.randint(1, 10)\nessai = 0\n", {"code_contient": ["while", "input("], "contient": ["gagné"]},
        pts(f"{C('while essai != secret:')}", f"décalé : {C('essai = int(input(\"Ton nombre ? \"))')}", f"après la boucle : {C('print(\"Gagné !\")')}",
            pourquoi="la boucle redemande tant que l'essai n'est pas le secret.")),
    ]},
  ]},
 {"id": "s16", "num": 16, "titre": "Quiz Python et mini-projet", "icone": "🏆",
  "dates": "Mercredi 3 février 2027 · Samedi 6 février 2027",
  "parties": [
   {"titre": "Leçon 7 · Le quiz avec score", "icone": "❓",
    "lecon": f"<p>Un quiz = des questions + un <b>score</b>. Au début {C('score = 0')} ; à chaque bonne réponse {C('score = score + 1')} ; à la fin {C('print(\"Score :\", score, \"/ 3\")')}.</p>",
    "images": [editeur(["score = 0", 'r = input("Capitale de Madagascar ? ")', 'if r == "Antananarivo":', "    score = score + 1", 'print("Score :", score, "/ 1")'],
                       ["Capitale de Madagascar ?", "Antananarivo", "Score : 1 / 1"])],
    "exercices": [
     ex("g1", "Le score", "quiz", "Écris la bonne réponse.",
        {"items": [CH("score = 0, puis 2 bonnes réponses (score = score + 1). Score ?"), CH("score = 5 ; score = score + 1 ; print(score)"),
                   CX("Où met-on score = 0 ?", ["au début, une seule fois", "après chaque question"])]},
        {"reponses": [["2"], ["6"], 0]},
        pts("0 + 1 + 1 = <b>2</b>.", "5 + 1 = <b>6</b>.", f"{C('score = 0')} <b>au début</b>, sinon le score revient à 0 à chaque question.", pourquoi="score = score + 1 veut dire : prends le score, ajoute 1, range-le.")),
     py("g2", "Mon quiz informatique", "Fais un quiz de <b>3 questions</b> sur l'informatique (ex. « Combien de touches pour copier ? »), avec un <b>score</b> affiché à la fin.",
        'score = 0\nr = input("Quel bloc fait parler le lutin dans Scratch ? ")\nif r == "dire":\n    score = score + 1\n',
        {"code_contient": ["score = 0", "score = score + 1", "input("], "contient": ["score"]},
        pts(f"{C('score = 0')} au début.", f"3 fois : {C('r = input(\"…\")')} puis {C('if r == \"…\":')} → {C('score = score + 1')}", f"à la fin : {C('print(\"Score :\", score, \"/ 3\")')}",
            pourquoi="chaque question = input + if ; le score compte les bonnes réponses."), lignes=10),
    ]},
   {"titre": "Leçon 8 · Mini-projet : le grand jeu de devinette", "icone": "🎮",
    "lecon": "<p>On assemble <b>tout</b> ce qu'on a appris : une <b>variable</b> (le secret, les essais), un <b>calcul</b> (essais + 1), une <b>condition</b> (plus grand / plus petit) et une <b>boucle</b> (tant que ce n'est pas trouvé).</p>"
             "<p>Ensuite : on fait tester son jeu par un camarade, on corrige, on présente. Puis le <b>cours de rattrapage 2</b> et son devoir.</p>",
    "images": [editeur(["while essai != secret:", '    essai = int(input("? "))', "    essais = essais + 1", "    if essai < secret:", '        print("Plus grand !")'], ["? 4", "Plus grand !", "? 8", "Gagné en 2 essais !"])],
    "exercices": [
     ex("h1", "Les 4 outils du programmeur", "relier", "Relie chaque outil à son exemple.",
        {"gauche": ["une variable", "un calcul", "une condition", "une boucle"],
         "droite": ["secret = 7", "essais = essais + 1", 'if essai < secret: print("Plus grand !")', "while essai != secret:"]},
        {"une variable": "secret = 7", "un calcul": "essais = essais + 1", "une condition": 'if essai < secret: print("Plus grand !")', "une boucle": "while essai != secret:"},
        pts(f"variable : {C('secret = 7')}", f"calcul : {C('essais = essais + 1')}", f"condition : {C('if essai < secret:')}", f"boucle : {C('while essai != secret:')}",
            pourquoi="avec ces 4 outils, on peut déjà faire de vrais jeux !")),
     py("h2", "Le grand jeu de devinette", "Le secret est entre 1 et 20. Le programme dit <i>Plus grand !</i> ou <i>Plus petit !</i>, compte les essais et dit à la fin <i>Gagné en … essais !</i>",
        "import random\nsecret = random.randint(1, 20)\nessai = 0\nessais = 0\n", {"code_contient": ["while", "if", "essais = essais + 1", "input("], "contient": ["gagné"]},
        pts(f"{C('while essai != secret:')}", f"décalé : {C('essai = int(input(\"Ton nombre ? \"))')} et {C('essais = essais + 1')}",
            f"décalé : {C('if essai < secret:')} → \"Plus grand !\" · {C('elif essai > secret:')} → \"Plus petit !\"", f"après la boucle : {C('print(\"Gagné en\", essais, \"essais !\")')}",
            pourquoi="elif = « sinon si » : pour avoir 2 messages différents."), lignes=12),
     ex("h3", "Je présente mon jeu", "etapes", "Coche chaque étape réussie.",
        {"etapes": ["Mon jeu marche : on peut gagner.", "Un camarade l'a testé.", "J'ai corrigé les erreurs.", "J'ai copié mon code dans Writer pour le garder.", "Je l'ai présenté à la classe en 1 minute."]},
        {}, pts("Tester, corriger, garder son code, présenter.", pourquoi="ce sont les étapes de tous les vrais programmeurs.")),
    ]},
  ]},
]


ESSAIS = {
    "a2": 'print(5 + 3)\nprint("Salut")\nprint("5 + 3")\n',
    "b1": 'prenom = "Lova"\nprint(prenom)\nage = 9\nage = 10\nprint(age)\nprint("prenom")\n',
    "c1": 'print(3 + 4 * 2)\nprint((3 + 4) * 2)\nprint(20 - 5 * 3)\n',
    "d1": 'age = 12\nif age >= 10:\n    print("grand")\nelse:\n    print("petit")\n',
    "e1": 'for i in range(4):\n    print("Hip")\nfor i in range(1, 11):\n    print(i)\n',
    "f1": 'n = 3\nwhile n > 0:\n    print(n)\n    n = n - 1\n',
    "g1": 'score = 0\nscore = score + 1\nscore = score + 1\nprint(score)\n',
}
for _s in N3_SEANCES:
    for _p in _s["parties"]:
        for _x in _p["exercices"]:
            if _x["id"] in ESSAIS:
                _x["essai"] = ESSAIS[_x["id"]]



# ---- niveau 3 : l'élève écrit lui-même (pas de code déjà écrit, sauf la chasse aux erreurs) + des images en couleur
IMAGES_LECON = {0: [IP.PRINT, IP.GUILLEMETS], 1: [IP.VARIABLES, IP.INPUT], 2: [IP.CALCULS, IP.MAGIE], 3: [IP.SI_SINON, IP.DECALAGE],
                4: [IP.FOR], 5: [IP.WHILE], 6: [IP.SCORE], 7: [IP.DEVINETTE, IP.OUTILS4]}
DESSIN_EX = {"a1": IP.PRINT, "a3": IP.BUG, "a4": IP.ETOILES, "b2": IP.CARTE, "b3": IP.INPUT, "c2": IP.CALCULS, "c4": IP.MAGIE, "d3": IP.CADENAS,
             "d4": IP.SI_SINON, "e2": IP.FOR, "e3": IP.TABLE, "f2": IP.FUSEE, "f3": IP.WHILE, "g2": IP.SCORE, "h1": IP.OUTILS4, "h2": IP.DEVINETTE}
# la bonne solution (et ce qu'on tape quand le programme pose une question) : dessinée dans la correction avec son résultat
SOLUTIONS = {
 "a1": ('print("Bonjour !")\nprint("Je m’appelle Rivo")\nprint("J’habite à Antananarivo")', []),
 "a3": ('print("Bonjour")\nprint("Salut")\nprint("Au revoir")', []),
 "a4": ('print("*")\nprint("**")\nprint("***")\nprint("****")', []),
 "b2": ('prenom = "Rivo"\nage = 10\nville = "Antananarivo"\nprint("Je m’appelle", prenom)\nprint("J’ai", age, "ans")\nprint("J’habite à", ville)', []),
 "b3": ('prenom = input("Ton prénom ? ")\nprint("Bonjour", prenom, ", bienvenue !")', ["Hery"]),
 "c2": ("print(125 + 378)\nprint(12 * 12)\nprint(100 / 4)", []),
 "c3": ("print(3 * 7)\nprint(2 * 60)", []),
 "c4": ('n = int(input("Pense à un nombre : "))\nr = n * 2\nr = r + 10\nr = r / 2\nr = r - n\nprint(r)', ["8"]),
 "d3": ('mdp = input("Mot de passe ? ")\nif mdp == "banane":\n    print("Bienvenue !")\nelse:\n    print("Accès refusé")', ["banane"]),
 "d4": ('nombre = 7\nif nombre % 2 == 0:\n    print("pair")\nelse:\n    print("impair")', []),
 "e2": ("for i in range(1, 11):\n    print(i)", []),
 "e3": ('for i in range(1, 11):\n    print(7, "x", i, "=", 7 * i)', []),
 "e4": ('for i in range(3):\n    print("Hip hip")\nprint("Hourra !")', []),
 "f2": ('n = 10\nwhile n > 0:\n    print(n)\n    n = n - 1\nprint("Décollage !")', []),
 "f3": ('import random\nsecret = random.randint(1, 10)\nessai = 0\nwhile essai != secret:\n    essai = int(input("Ton nombre ? "))\nprint("Gagné !")', None),
 "g2": ('score = 0\nr = input("Le bloc qui fait parler ? ")\nif r == "dire":\n    score = score + 1\nr = input("Copier = Ctrl + ? ")\nif r == "C":\n    score = score + 1\nr = input("Coller = Ctrl + ? ")\nif r == "V":\n    score = score + 1\nprint("Score :", score, "/ 3")', ["dire", "C", "V"]),
 "h2": ('import random\nsecret = random.randint(1, 20)\nessai = 0\nessais = 0\nwhile essai != secret:\n    essai = int(input("Ton nombre ? "))\n    essais = essais + 1\n    if essai < secret:\n        print("Plus grand !")\n    elif essai > secret:\n        print("Plus petit !")\nprint("Gagné en", essais, "essais !")', None),
}
SORTIES_FIXES = {"f3": ["Ton nombre ? 3", "Ton nombre ? 7", "Gagné !"], "h2": ["Ton nombre ? 10", "Plus petit !", "Ton nombre ? 5", "Plus grand !", "Ton nombre ? 7", "Gagné en 3 essais !"]}


def executer(code, entrees):
    """Lance la solution pour dessiner son vrai résultat (les réponses tapées sont montrées comme à l'écran)."""
    r = subprocess.run([sys.executable, "-c", "import builtins\n_e=" + repr(list(entrees)) + "\n_i=builtins.input\n"
                        "def _inp(q=''):\n    v=_e.pop(0); print(q + v); return v\nbuiltins.input=_inp\n" + code],
                       capture_output=True, text=True, timeout=10)
    assert r.returncode == 0, (code, r.stderr)
    return r.stdout.rstrip("\n").split("\n")


for _k, _s in enumerate(N3_SEANCES):
    for _j, _p in enumerate(_s["parties"]):
        _p["images"] = IMAGES_LECON[2 * _k + _j] + _p["images"]
        for _x in _p["exercices"]:
            if _x["type"] == "python" and _x["id"] != "a3":
                _x["data"]["depart"] = ""
            if _x["id"] in DESSIN_EX:
                _x["dessin"] = DESSIN_EX[_x["id"]]
            if _x["id"] in SOLUTIONS:
                code, ent = SOLUTIONS[_x["id"]]
                sortie = SORTIES_FIXES[_x["id"]] if ent is None else executer(code, ent)
                if _x["type"] == "python" and _x["solution"].get("sortie") is not None:
                    attendu = _x["solution"]["sortie"].split("\n")
                    assert sortie == attendu, (_x["id"], sortie, attendu)
                _x["correction"] = ('<div class="corr-image"><b class="corr-sous">👀 La bonne solution et son résultat :</b>'
                                    + editeur(code.split("\n"), sortie, "la bonne solution") + "</div>" + _x["correction"])
            if _x.get("essai"):
                _x["essai"] = True


# ---- niveau 3 : les cours de rattrapage (2 heures) : on récapitule 2 séances (ou les 4) avec des exercices nouveaux
def recap(*points):
    return "<ul class='recap'>" + "".join(f"<li>{x}</li>" for x in points) + "</ul>"


RATTRAPAGES = [
 {"id": "r1", "num": "R1", "etiquette": "Rattrapage 1", "titre": "Rattrapage : séances 13 et 14", "icone": "🔄",
  "dates": "Mercredi 20 janvier 2027 · Samedi 23 janvier 2027",
  "intro": "Le résumé des séances 13 et 14 : on revoit les leçons, on refait des exercices, et un petit rappel des niveaux 1 et 2. Ensuite : le <b>devoir de rattrapage 1</b> (dans Mes devoirs).",
  "parties": [
   {"titre": "Récap séance 13 · print et variables", "icone": "🐍", "images_ip": ["PRINT", "VARIABLES"],
    "lecon": recap(f"{C('print(\"Bonjour\")')} affiche un message ; le texte entre <b>guillemets</b>, print en <b>minuscules</b>.",
                   f"Sans guillemets, Python <b>calcule</b> : {C('print(2 + 3)')} affiche 5.",
                   f"Une <b>variable</b> = une boîte avec un nom : {C('age = 10')} ; on l'affiche sans guillemets : {C('print(age)')}.",
                   f"{C('input(\"Question ? \")')} pose une question ; la réponse va dans une boîte."),
    "exercices": [
     ex("ra1", "Texte ou calcul ?", "quiz", "Choisis ou écris la bonne réponse.",
        {"items": [CH("Que va afficher print(9 + 1) ?"), CX('Que va afficher print("9 + 1") ?', ["10", "9 + 1"]), CX("Quelle ligne est juste ?", ['print("Merci")', 'print(Merci)', 'Print "Merci"'])]},
        {"reponses": [["10"], 1, 0]},
        pts("<b>10</b> : sans guillemets, Python calcule.", "<b>9 + 1</b> : avec guillemets, c'est du texte.", f"{C('print(\"Merci\")')} : minuscules, parenthèses, guillemets.",
            pourquoi="guillemets = texte ; sans guillemets = calcul ou variable.")),
     py("ra2", "Ma fiche", "Crée 2 variables <b>prenom</b> et <b>ville</b> avec tes informations, puis affiche une phrase pour chacune.",
        "", {"code_contient": ["prenom =", "ville =", "print("], "lignes_min": 2},
        pts(f"{C('prenom = \"Tiana\"')} · {C('ville = \"Mahajanga\"')}", f"{C('print(\"Je m’appelle\", prenom)')}", f"{C('print(\"J’habite à\", ville)')}",
            pourquoi="on remplit la boîte, puis on l'utilise dans print.")),
     ex("ra3", "Remets dans l'ordre", "ordre", "Le programme demande l'âge, le répète, puis dit au revoir. Remets les lignes dans l'ordre (1 = en haut).",
        {"items": ['print("Au revoir")', 'print("Tu as", age, "ans")', 'age = input("Ton âge ? ")']},
        {"ordre": ['age = input("Ton âge ? ")', 'print("Tu as", age, "ans")', 'print("Au revoir")']},
        pts(f"{C('age = input(\"Ton âge ? \")')} : on remplit la boîte…", f"{C('print(\"Tu as\", age, \"ans\")')} : …puis on l'utilise.", f"{C('print(\"Au revoir\")')} à la fin.",
            pourquoi="on ne peut pas afficher une boîte vide.")),
     dict(py("ra4", "Chasse aux erreurs", "Ce programme a <b>3 erreurs</b>. Corrige-le pour qu'il affiche <i>Salut</i>, puis <i>Rivo</i>, puis <i>10</i>.",
        'print("Salut)\nnom = "Rivo"\nprint(Nom)\nPrint(5 + 5)\n', {"sortie": "Salut\nRivo\n10"},
        pts(f"Ligne 1 : le guillemet de fin manque → {C('print(\"Salut\")')}.", f"Ligne 3 : la variable s'appelle {C('nom')}, pas {C('Nom')}.",
            f"Ligne 4 : {C('Print')} → {C('print')} en minuscules.", pourquoi="Python fait attention aux majuscules et aux guillemets.")), garder=True),
    ]},
   {"titre": "Récap séance 14 · calculs et conditions", "icone": "🧮", "images_ip": ["CALCULS", "SI_SINON"],
    "lecon": recap(f"{C('+')} {C('-')} {C('*')} (fois) {C('/')} (divisé) ; <b>* et / avant + et -</b>, sauf avec des parenthèses.",
                   f"Un nombre tapé : {C('n = int(input(\"Un nombre ? \"))')}.",
                   f"{C('if')} = si, {C('else')} = sinon ; on compare avec {C('==')} {C('>')} {C('<')} ; les <b>deux-points</b> et le <b>décalage</b> de 4 espaces."),
    "exercices": [
     ex("ra5", "Calcule comme Python", "quiz", "Que va afficher chaque ligne ?",
        {"items": [CH("print(1 + 2 * 3)"), CH("print((1 + 2) * 3)"), CH("print(12 - 2 * 4)")]}, {"reponses": [["7"], ["9"], ["4"]]},
        pts("1 + 6 = <b>7</b>.", "3 × 3 = <b>9</b>.", "12 − 8 = <b>4</b>.", pourquoi="la multiplication passe avant, sauf avec des parenthèses.")),
     py("ra6", "Les problèmes", "Une ligne chacun : combien d'<b>œufs dans 4 boîtes de 6</b> ? combien de <b>secondes dans 5 minutes</b> ?",
        "", {"sortie": "24\n300", "code_contient": ["*"]},
        pts(f"{C('print(4 * 6)')} → 24 œufs", f"{C('print(5 * 60)')} → 300 secondes", pourquoi="on traduit le problème en calcul.")),
     ex("ra7", "Complète la condition", "trous", "Écris les mots ou signes qui manquent.",
        {"texte": 'note = 15<br>[] note >= 10[]<br>&nbsp;&nbsp;&nbsp;&nbsp;print("Réussi")<br>[]:<br>&nbsp;&nbsp;&nbsp;&nbsp;print("À revoir")'},
        {"reponses": [["if"], [":"], ["else"]], "strict": False},
        pts(f"{C('if')} au début.", "<b>:</b> à la fin de la ligne if.", f"{C('else')} pour « sinon ».", pourquoi="if … : puis else : , avec les lignes décalées.")),
     py("ra8", "Pair ou impair ?", f"Le nombre est <b>10</b>. Avec {C('%')} (le reste), affiche <i>pair</i> ou <i>impair</i>.",
        "", {"sortie": "pair", "code_contient": ["%", "if"]},
        pts(f"{C('nombre = 10')}", f"{C('if nombre % 2 == 0:')} → print(\"pair\")", f"{C('else:')} → print(\"impair\")", pourquoi="10 % 2 = 0 : le reste est 0, donc pair.")),
    ]},
  ]},
 {"id": "r2", "num": "R2", "etiquette": "Rattrapage 2", "titre": "Rattrapage : séances 15 et 16", "icone": "🔄",
  "dates": "Mercredi 10 février 2027 · Samedi 13 février 2027",
  "intro": "Le résumé des séances 15 et 16 : on revoit les leçons, on refait des exercices, et un petit rappel des niveaux 1 et 2. Ensuite : le <b>devoir de rattrapage 2</b> (dans Mes devoirs).",
  "parties": [
   {"titre": "Récap séance 15 · les boucles", "icone": "🔁", "images_ip": ["FOR", "WHILE"],
    "lecon": recap(f"{C('for i in range(5):')} répète 5 fois ; {C('range(1, 6)')} compte de 1 à 5 (jamais le 6).",
                   "Les lignes à répéter sont <b>décalées de 4 espaces</b>.",
                   f"{C('while n > 0:')} = <b>tant que</b> ; dans la boucle, quelque chose doit changer : {C('n = n - 1')}."),
    "exercices": [
     ex("rb1", "Combien de fois ?", "quiz", "Écris la bonne réponse.",
        {"items": [CH('for i in range(8): print("Ok") — combien de « Ok » ?'), CH("range(1, 5) : quel est le dernier nombre ?"), CH("n = 4 ; while n > 0: print(n) ; n = n - 1 — combien de nombres ?")]},
        {"reponses": [["8"], ["4"], ["4"]]},
        pts("range(8) = <b>8</b> tours.", "range(1, 5) s'arrête juste avant 5 : <b>4</b>.", "4, 3, 2, 1 : <b>4</b> nombres.", pourquoi="le 2e nombre de range n'est jamais atteint.")),
     py("rb2", "Je compte jusqu'à 8", "Avec une boucle <b>for</b>, affiche les nombres de 1 à 8.", "", {"sortie": "\n".join(str(k) for k in range(1, 9)), "code_contient": ["for"]},
        pts(f"{C('for i in range(1, 9):')}", f"décalé : {C('print(i)')}", pourquoi="i vaut 1, 2, 3… jusqu'à 8.")),
     py("rb3", "La table de 9", "Affiche la table de 9 : <i>9 x 1 = 9</i> jusqu'à <i>9 x 10 = 90</i>.", "",
        {"sortie": "\n".join(f"9 x {k} = {9 * k}" for k in range(1, 11)), "code_contient": ["for"]},
        pts(f"{C('for i in range(1, 11):')}", f"{C('    print(9, \"x\", i, \"=\", 9 * i)')}", pourquoi="Python calcule 9 * i à chaque tour.")),
     py("rb4", "Prêts, partez !", "Avec <b>while</b>, affiche 6, 5, 4, 3, 2, 1, puis <i>Go !</i>", "",
        {"sortie": "6\n5\n4\n3\n2\n1\nGo !", "code_contient": ["while"]},
        pts(f"{C('n = 6')}", f"{C('while n > 0:')} → décalé : {C('print(n)')} et {C('n = n - 1')}", f"après la boucle : {C('print(\"Go !\")')}", pourquoi="à 0, la condition n > 0 est fausse : la boucle s'arrête.")),
    ]},
   {"titre": "Récap séance 16 · quiz et mini-projet", "icone": "🏆", "images_ip": ["SCORE", "OUTILS4"],
    "lecon": recap(f"Un quiz : {C('score = 0')} au début ; à chaque bonne réponse {C('score = score + 1')} ; à la fin on affiche le score.",
                   "Les 4 outils : une <b>variable</b> garde, un <b>calcul</b> change, une <b>condition</b> choisit, une <b>boucle</b> répète.",
                   f"{C('elif')} = « sinon si » : pour un 3e cas (plus grand / plus petit / gagné)."),
    "exercices": [
     ex("rb5", "Le score", "quiz", "Écris la bonne réponse.",
        {"items": [CH("score = 0, puis 2 bonnes réponses. Score ?"), CH("score = 4 ; score = score + 3 ; print(score)"), CX("Où met-on score = 0 ?", ["au début, une seule fois", "après chaque question"])]},
        {"reponses": [["2"], ["7"], 0]},
        pts("0 + 1 + 1 = <b>2</b>.", "4 + 3 = <b>7</b>.", "<b>au début</b>, sinon le score revient à 0.", pourquoi="score = score + 1 : on prend le score, on ajoute 1, on le range.")),
     ex("rb6", "Les 4 outils", "relier", "Relie chaque outil à son exemple.",
        {"gauche": ["une variable", "un calcul", "une condition", "une boucle"], "droite": ["vies = 3", "vies = vies - 1", "if vies == 0:", "while vies > 0:"]},
        {"une variable": "vies = 3", "un calcul": "vies = vies - 1", "une condition": "if vies == 0:", "une boucle": "while vies > 0:"},
        pts(f"variable : {C('vies = 3')}", f"calcul : {C('vies = vies - 1')}", f"condition : {C('if vies == 0:')}", f"boucle : {C('while vies > 0:')}", pourquoi="un vrai jeu utilise les 4 outils ensemble.")),
     py("rb7", "Mon quiz de 2 questions", "Fais un quiz de <b>2 questions</b> (sujet libre) avec un <b>score</b> affiché à la fin.", "",
        {"code_contient": ["score = 0", "score = score + 1", "input("], "contient": ["score"]},
        pts(f"{C('score = 0')} au début.", f"2 fois : {C('r = input(\"…\")')} puis {C('if r == \"…\":')} → {C('score = score + 1')}", f"à la fin : {C('print(\"Score :\", score, \"/ 2\")')}",
            pourquoi="chaque question = input + if."), lignes=10),
    ]},
  ]},
 {"id": "r3", "num": "R3", "etiquette": "Grand rattrapage", "titre": "Grand rattrapage : séances 13 à 16", "icone": "🎓",
  "dates": "Mercredi 17 février 2027 · Samedi 20 février 2027",
  "intro": "Le résumé des <b>4 séances</b> du niveau 3, avec des exercices et un petit rappel des niveaux 1 et 2. Ensuite : le <b>devoir du grand rattrapage</b> (dans Mes devoirs).",
  "parties": [
   {"titre": "Séance 13 · print et variables", "icone": "🐍", "images_ip": ["GUILLEMETS", "VARIABLES"],
    "lecon": recap(f"{C('print(\"…\")')} affiche ; guillemets = texte.", f"{C('nom = \"Lova\"')} range dans une boîte ; {C('print(nom)')} affiche ce qu'il y a dedans."),
    "exercices": [
     ex("rc1", "Dans la boîte", "quiz", "Que va afficher le programme ?",
        {"items": [CH('ville = "Fianarantsoa" puis print(ville)'), CH("n = 5, puis n = 8, puis print(n)"), CX('print("ville") affiche…', ["le mot ville", "Fianarantsoa"])]},
        {"reponses": [["Fianarantsoa"], ["8"], 0]},
        pts("<b>Fianarantsoa</b> : le contenu de la boîte.", "<b>8</b> : la boîte garde la dernière valeur.", "<b>le mot ville</b> : avec guillemets, c'est du texte.", pourquoi="sans guillemets = la boîte ; avec guillemets = le texte.")),
     py("rc2", "Bonjour toi !", f"Le programme demande le prénom avec {C('input')} puis répond <i>Bonjour …</i>", "",
        {"code_contient": ["input(", "print("], "contient": ["bonjour"]},
        pts(f"{C('prenom = input(\"Ton prénom ? \")')}", f"{C('print(\"Bonjour\", prenom)')}", pourquoi="la réponse tapée va dans la boîte prenom.")),
    ]},
   {"titre": "Séance 14 · calculs et conditions", "icone": "🧮", "images_ip": ["CALCULS", "SI_SINON"],
    "lecon": recap("* et / avant + et - ; les parenthèses d'abord.", f"{C('if … :')} puis {C('else:')}, avec le décalage."),
    "exercices": [
     ex("rc3", "Calcule et choisis", "quiz", "Choisis ou écris la bonne réponse.",
        {"items": [CH("print(3 + 3 * 3)"), CX('x = 7 ; if x > 5: print("oui") else: print("non")', ["oui", "non"])]}, {"reponses": [["12"], 0]},
        pts("3 + 9 = <b>12</b>.", "7 est plus grand que 5 : <b>oui</b>.", pourquoi="la multiplication d'abord ; if choisit une seule ligne.")),
     py("rc4", "Le prix des mangues", "Une mangue coûte <b>500 Ar</b>. Le programme demande combien de mangues, puis affiche le prix total.", "",
        {"code_contient": ["int(input(", "500", "*"], "lignes_min": 1},
        pts(f"{C('n = int(input(\"Combien de mangues ? \"))')}", f"{C('print(\"Prix :\", n * 500, \"Ar\")')}", pourquoi="int transforme la réponse tapée en nombre pour pouvoir calculer.")),
    ]},
   {"titre": "Séance 15 · les boucles", "icone": "🔁", "images_ip": ["FOR", "WHILE"],
    "lecon": recap(f"{C('for i in range(1, 6):')} compte de 1 à 5.", f"{C('while n > 0:')} recommence tant que c'est vrai ; {C('n = n - 1')} pour s'arrêter."),
    "exercices": [
     py("rc5", "La table de 4", "Affiche la table de 4 : <i>4 x 1 = 4</i> jusqu'à <i>4 x 10 = 40</i>.", "",
        {"sortie": "\n".join(f"4 x {k} = {4 * k}" for k in range(1, 11)), "code_contient": ["for"]},
        pts(f"{C('for i in range(1, 11):')}", f"{C('    print(4, \"x\", i, \"=\", 4 * i)')}", pourquoi="4 * i est calculé à chaque tour.")),
     py("rc6", "Le compte à rebours", "Avec <b>while</b>, affiche 3, 2, 1, puis <i>Bonne année !</i>", "",
        {"sortie": "3\n2\n1\nBonne année !", "code_contient": ["while"]},
        pts(f"{C('n = 3')}", f"{C('while n > 0:')} → {C('print(n)')} et {C('n = n - 1')}", f"{C('print(\"Bonne année !\")')} après la boucle.", pourquoi="ce qui n'est pas décalé se fait après la boucle.")),
    ]},
   {"titre": "Séance 16 · quiz et mini-projet", "icone": "🏆", "images_ip": ["SCORE", "DEVINETTE"],
    "lecon": recap(f"{C('score = 0')} puis {C('score = score + 1')} à chaque bonne réponse.", f"Devine le nombre : {C('while essai != secret:')} + {C('if / elif')} pour aider le joueur."),
    "exercices": [
     ex("rc7", "Vrai ou faux ?", "vraifaux", "Vrai ou faux ?",
        {"items": ["print affiche un message.", "== compare ; = remplit une boîte.", "for i in range(3): répète 4 fois.", "Après if, il faut les deux-points.", "elif veut dire « sinon si »."]},
        [True, True, False, True, True], pts("Vrai.", "Vrai.", "Faux : range(3) = <b>3</b> tours.", "Vrai.", "Vrai.", pourquoi="c'est tout le niveau 3 en 5 phrases !")),
     py("rc8", "Devine le nombre", "Le nombre secret est <b>5</b>. Le joueur recommence tant qu'il n'a pas trouvé ; le programme dit <i>Plus grand !</i> ou <i>Plus petit !</i>, puis <i>Gagné !</i>", "",
        {"code_contient": ["while", "if", "input("], "contient": ["gagné"]},
        pts(f"{C('secret = 5')} et {C('essai = 0')}", f"{C('while essai != secret:')} → {C('essai = int(input(\"? \"))')}", f"{C('if essai < secret:')} → \"Plus grand !\" · {C('elif essai > secret:')} → \"Plus petit !\"",
            f"après la boucle : {C('print(\"Gagné !\")')}", pourquoi="la boucle redemande tant que ce n'est pas le bon nombre."), lignes=10),
    ]},
  ]},
]
ESSAIS_R = {"ra1": 'print(9 + 1)\nprint("9 + 1")\n', "ra5": "print(1 + 2 * 3)\nprint((1 + 2) * 3)\nprint(12 - 2 * 4)\n",
            "rb1": 'for i in range(8):\n    print("Ok")\n', "rb5": "score = 4\nscore = score + 3\nprint(score)\n",
            "rc1": 'ville = "Fianarantsoa"\nprint(ville)\nn = 5\nn = 8\nprint(n)\n', "rc3": 'print(3 + 3 * 3)\nx = 7\nif x > 5:\n    print("oui")\nelse:\n    print("non")\n'}
DESSIN_R = {"ra2": IP.CARTE, "ra4": IP.BUG, "ra6": IP.CALCULS, "ra8": IP.SI_SINON, "rb2": IP.FOR, "rb3": IP.TABLE, "rb4": IP.FUSEE, "rb6": IP.OUTILS4, "rb7": IP.SCORE,
            "rc2": IP.INPUT, "rc4": IP.CALCULS, "rc5": IP.TABLE, "rc6": IP.FUSEE, "rc8": IP.DEVINETTE, "ra3": IP.INPUT, "rc7": IP.OUTILS4}
SOLUTIONS_R = {
 "ra2": ('prenom = "Tiana"\nville = "Mahajanga"\nprint("Je m’appelle", prenom)\nprint("J’habite à", ville)', []),
 "ra4": ('print("Salut")\nnom = "Rivo"\nprint(nom)\nprint(5 + 5)', []),
 "ra6": ("print(4 * 6)\nprint(5 * 60)", []),
 "ra8": ('nombre = 10\nif nombre % 2 == 0:\n    print("pair")\nelse:\n    print("impair")', []),
 "rb2": ("for i in range(1, 9):\n    print(i)", []),
 "rb3": ('for i in range(1, 11):\n    print(9, "x", i, "=", 9 * i)', []),
 "rb4": ('n = 6\nwhile n > 0:\n    print(n)\n    n = n - 1\nprint("Go !")', []),
 "rb7": ('score = 0\nr = input("2 + 2 ? ")\nif r == "4":\n    score = score + 1\nr = input("Capitale ? ")\nif r == "Antananarivo":\n    score = score + 1\nprint("Score :", score, "/ 2")', ["4", "Antananarivo"]),
 "rc2": ('prenom = input("Ton prénom ? ")\nprint("Bonjour", prenom)', ["Fara"]),
 "rc4": ('n = int(input("Combien de mangues ? "))\nprint("Prix :", n * 500, "Ar")', ["4"]),
 "rc5": ('for i in range(1, 11):\n    print(4, "x", i, "=", 4 * i)', []),
 "rc6": ('n = 3\nwhile n > 0:\n    print(n)\n    n = n - 1\nprint("Bonne année !")', []),
 "rc8": ('secret = 5\nessai = 0\nwhile essai != secret:\n    essai = int(input("? "))\n    if essai < secret:\n        print("Plus grand !")\n    elif essai > secret:\n        print("Plus petit !")\nprint("Gagné !")', ["2", "9", "5"]),
}
for _s in RATTRAPAGES:
    for _p in _s["parties"]:
        _p["images"] = [getattr(IP, n) for n in _p.pop("images_ip")]
        for _x in _p["exercices"]:
            if _x["type"] == "python" and not _x.pop("garder", False):
                _x["data"]["depart"] = ""
            _x.pop("garder", None)
            if _x["id"] in DESSIN_R:
                _x["dessin"] = DESSIN_R[_x["id"]]
            if _x["id"] in ESSAIS_R:
                _x["essai"] = True
            if _x["id"] in SOLUTIONS_R:
                code, ent = SOLUTIONS_R[_x["id"]]
                sortie = executer(code, ent)
                if _x["type"] == "python" and _x["solution"].get("sortie") is not None:
                    assert sortie == _x["solution"]["sortie"].split("\n"), (_x["id"], sortie)
                _x["correction"] = ('<div class="corr-image"><b class="corr-sous">👀 La bonne solution et son résultat :</b>'
                                    + editeur(code.split("\n"), sortie, "la bonne solution") + "</div>" + _x["correction"])
R = {x["id"]: x for x in RATTRAPAGES}
N3_ORDRE = [N3_SEANCES[0], N3_SEANCES[1], R["r1"], N3_SEANCES[2], N3_SEANCES[3], R["r2"], R["r3"]]


# ---- dans chaque cours du niveau 3 : un petit rappel des niveaux 1 et 2 (clavier, raccourcis, fichiers et Corbeille, jeux de logique)
def _ex_niveau(n, lecon, eid):
    d = json.load(open(os.path.join(ICI, "exercices", f"niveau{n}.json"), encoding="utf-8"))
    return next(x for l in d["lecons"] if l["id"] == lecon for x in l["exercices"] if x["id"] == eid)


def _ex_devoir(fichier, eid):
    d = json.load(open(os.path.join(ICI, "devoirs", fichier), encoding="utf-8"))
    return next(x for x in d["exercices"] if x["id"] == eid)


RAPPEL_LECON = ("<p>Un petit rappel pour ne pas oublier : les <b>raccourcis clavier de Windows</b>, "
                "les <b>dossiers, fichiers et la Corbeille</b> (niveau 1), et un <b>jeu de logique</b> (niveau 2).</p>")
RAPPELS = {   # cours : [(source, …), …]  — 2 exercices du niveau 1 + 1 jeu de logique du niveau 2
 "s13": [("d", "n1-evaluation-1.json", "e8"), ("n", 1, "l1", "e4"), ("d", "n2-devoir-1.json", "e1")],
 "s14": [("d", "n1-devoir-1.json", "e6"), ("n", 1, "l7", "e1"), ("d", "n2-devoir-1.json", "e6")],
 "r1":  [("d", "n1-devoir-5.json", "e8"), ("d", "n1-devoir-1.json", "e9"), ("d", "n2-devoir-1.json", "e2")],
 "s15": [("n", 1, "l3", "e6"), ("d", "n1-devoir-2.json", "e6"), ("d", "n2-devoir-2.json", "e7")],
 "s16": [("d", "n1-devoir-3.json", "e8"), ("n", 1, "l6", "e6"), ("d", "n2-devoir-1.json", "e9")],
 "r2":  [("n", 1, "l8", "e2"), ("d", "n1-devoir-4.json", "e8"), ("d", "n2-devoir-1.json", "e10")],
 "r3":  [("n", 1, "l12", "e3"), ("d", "n1-devoir-5.json", "e6"), ("d", "n2-devoir-1.json", "e5")],
}
import raccourcis_windows as RW  # noqa: E402
FICHES = {"s13": ["copier"], "s14": ["fichiers"], "r1": ["copier", "fichiers"], "s15": ["fenetres"], "s16": ["explorateur"], "r2": ["fenetres", "explorateur"], "r3": ["systeme"]}
for _s in N3_ORDRE:
    # les raccourcis de Windows (à la place des exercices de clavier trop faciles), puis les dossiers / la Corbeille et la logique
    _xs = [prep(RW.pour(_s["id"], "e1"), "rap0")]
    _xs[0]["titre"] = "⌨️ Niveau 1 · " + _xs[0]["titre"].replace("⌨️ ", "")
    _xs[0].pop("dessin", None)   # la fiche des raccourcis est déjà en image juste au-dessus
    for k, src in enumerate(RAPPELS[_s["id"]], 1):
        brut = _ex_niveau(*src[1:]) if src[0] == "n" else _ex_devoir(*src[1:])
        x = prep(brut, f"rap{k}")
        if k < 3 and x["type"] not in ("dossiers",) and "Corbeille" not in x.get("titre", ""):
            continue   # l'ancien exercice de clavier (trop facile) : remplacé par les raccourcis de Windows
        x["titre"] = ("🧩 Niveau 2 · " if k == 3 else "📁 Niveau 1 · ") + x["titre"]
        _xs.append(x)
    _s["parties"].append({"titre": "Petit rappel des niveaux 1 et 2", "icone": "🔁", "lecon": RAPPEL_LECON + RW.lecon(*FICHES[_s["id"]]),
                          "images": [RW.fiche(*FICHES[_s["id"]])], "exercices": _xs})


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
    n3 = {"niveau": 3, "titre": "Python (bases)", "seances": N3_ORDRE}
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
