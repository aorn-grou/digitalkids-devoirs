"""Crée devoirs/n3-devoir-1.json … n3-devoir-4.json : un devoir par séance du niveau 3 (Python, les bases).
S13 print et variables · S14 calculs et conditions · S15 boucles · S16 quiz et mini-projet.
Les exercices « python » se font dans la fenêtre Python du site ; le champ « papier » sert à la version imprimée."""
import html, json, os, sys

ICI = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ICI, "outils"))
import images_python as IP  # noqa: E402
import revision_n12 as RV  # noqa: E402
from images_python import cadre, t  # noqa: E402


def scene(w, h, fond, *morceaux, titre=""):
    return cadre(w, h, "".join(morceaux), fond, titre)


IMG = {
 "animal": IP.boites_c([("animal", '"chat"'), ("couleur", '"gris"')]),
 "heures": scene(360, 170, "#F0F9FF", t(70, 80, 50, "⏰"), t(200, 75, 22, "3 jours × 24 h", "#0369a1"), t(70, 150, 40, "🐔"), t(200, 145, 22, "5 poules × 2 pattes", "#b45309"), titre="Les problèmes"),
 "cahiers": scene(360, 150, "#FFFBEB", t(60, 95, 50, "📒"), t(130, 95, 30, "× 3", "#b45309"), t(250, 95, 30, "= 4500 Ar", "#16a34a"), titre="Le prix des cahiers"),
 "grand": scene(340, 150, "#F7FFF7", t(80, 95, 44, "42", "#0b1f4d"), t(160, 95, 34, "<", "#dc2626"), t(240, 95, 44, "50", "#0b1f4d"), t(170, 135, 18, "→ petit", "#16a34a"), titre="Grand ou petit"),
 "table5": scene(240, 160, "#ECFDF5", *[t(120, 34 + 24 * k, 17, f"5 x {k + 1} = {5 * (k + 1)}", "#065f46", 700, "middle", IP.M) for k in range(5)], t(120, 152, 15, "…jusqu'à 5 x 10 = 50", "#047857"), titre="La table de 5"),
 "annee": scene(340, 150, "#FFF7ED", *[t(40 + 45 * k, 60, 30, str(5 - k), "#ea580c") for k in range(5)], t(170, 125, 30, "🎆 Bonne année !", "#dc2626"), titre="Bonne année"),
 "pairs": scene(340, 130, "#F5F3FF", *[f'<circle cx="{45 + 62 * k}" cy="65" r="26" fill="#7c3aed"/>' + t(45 + 62 * k, 74, 22, str(2 * (k + 1)), "#fff") for k in range(5)], t(170, 118, 14, "de 2 en 2", "#5b21b6"), titre="Les nombres pairs"),
 "quiz": scene(340, 150, "#F0FDF4", t(60, 95, 50, "🇲🇬"), t(210, 65, 18, "Capitale ? Antananarivo ✔", "#16a34a"), t(210, 125, 22, "🏆 score : 2 / 2", "#b45309"), titre="Mon mini-quiz"),
 "vrai": scene(300, 130, "#FFFFFF", t(90, 85, 50, "✔️"), t(210, 85, 50, "❌"), titre="Vrai ou faux"),
}
DESSINS = {
 1: {"e1": IP.GUILLEMETS, "e2": IP.VARIABLES, "e3": IP.PRINT, "e4": IMG["animal"], "e5": IP.INPUT, "e6": IP.BUG},
 2: {"e1": IP.CALCULS, "e2": IMG["heures"], "e3": IP.SI_SINON, "e4": IP.DECALAGE, "e5": IMG["cahiers"], "e6": IMG["grand"]},
 3: {"e1": IP.FOR, "e2": IP.FOR, "e3": IMG["table5"], "e4": IP.FUSEE, "e5": IMG["annee"], "e6": IMG["pairs"]},
 4: {"e1": IP.SCORE, "e2": IP.OUTILS4, "e3": IMG["quiz"], "e4": IP.DEVINETTE, "e5": IMG["vrai"]},
}
INTRO = ("Lis la petite leçon, écris ton code dans la fenêtre Python, clique sur <b>▶ Exécuter</b> pour voir le résultat, "
         "puis sur <b>Valider</b>. Attention : après « Valider », tu ne peux plus changer ta réponse.")
C = lambda t: f"<code>{html.escape(t)}</code>"
CH = lambda q: {"kind": "champ", "q": q}
CX = lambda q, o: {"kind": "choix", "q": q, "options": o}
PAPIER_PY = "Écris ton programme sur les lignes, ligne par ligne, comme dans la fenêtre Python."


def E(i, titre, lecon, consigne, type_, data, solution, corrige, papier=None):
    e = {"id": i, "titre": titre, "lecon": f"<p>{lecon}</p>", "consigne": consigne, "type": type_, "data": data, "solution": solution, "corrige": corrige}
    if papier:
        e["papier"] = papier
    if type_ == "python":
        e.setdefault("papier", PAPIER_PY)
        e["ordinateur"] = "Sur le site Digital Kids : écris ton code dans la fenêtre Python, puis ▶ Exécuter."
        e["tablette"] = "Sur la tablette aussi : ouvre le site Digital Kids et écris ton code avec le clavier de la tablette."
    return e


def PY(i, titre, lecon, consigne, sol, corrige, depart="", lignes=6, papier=None):
    return E(i, titre, lecon, consigne + " Clique sur <b>▶ Exécuter</b>, vérifie le résultat, puis <b>Valider</b>.", "python",
             {"depart": depart, "lignes": lignes}, sol, corrige, papier)


D1 = [
 E("e1", "print juste ou faux ?", f"Avec {C('print( )')}, Python affiche. Avec des guillemets, c'est du <b>texte</b> ; sans guillemets, Python <b>calcule</b>.",
   "Choisis ou écris la bonne réponse.", "quiz",
   {"items": [CH("Que va afficher print(10 + 5) ?"), CX('Que va afficher print("10 + 5") ?', ["15", "10 + 5"]), CX("Quelle ligne est juste ?", ["print(Bonjour)", 'print("Bonjour")', 'PRINT("Bonjour")'])]},
   {"reponses": [["15"], 1, 1]}, '15 (sans guillemets, Python calcule) · « 10 + 5 » (avec guillemets, c\'est du texte) · print("Bonjour") : print en minuscules et le texte entre guillemets.'),
 E("e2", "Complète le programme", f"Une <b>variable</b> est une boîte avec un nom : {C('nom = \"Fara\"')}. On l'affiche sans guillemets : {C('print(nom)')}.",
   "Écris les mots ou signes qui manquent.", "trous",
   {"texte": 'nom = "Fara"<br>age [] 11<br>[]("Je m\'appelle", nom)<br>print("J\'ai", [], "ans")'},
   {"reponses": [["="], ["print"], ["age"]], "strict": False}, "age = 11 (le signe = remplit la boîte) · print(\"Je m'appelle\", nom) · print(\"J'ai\", age, \"ans\")."),
 PY("e3", "Mes 3 phrases", "Un <b>print</b> = une ligne affichée.", "Écris un programme qui affiche 3 lignes : ton prénom, ton plat préféré, puis ton animal préféré.",
    {"lignes_min": 3, "code_contient": ["print("]}, 'print("Je m\'appelle Fara") · print("Mon plat préféré : le romazava") · print("Mon animal préféré : le zébu").'),
 PY("e4", "Mon animal", f"On crée la boîte, puis on l'utilise : {C('animal = \"chat\"')} puis {C('print(\"Mon animal est\", animal)')}.",
    "Crée 2 variables <b>animal</b> et <b>couleur</b>, puis affiche <i>Mon animal est …</i> et <i>Il est …</i> avec ces variables.",
    {"lignes_min": 2, "code_contient": ["animal =", "couleur =", "print("]}, 'animal = "chat" · couleur = "gris" · print("Mon animal est", animal) · print("Il est", couleur).'),
 E("e5", "Remets dans l'ordre", f"{C('input( )')} pose une question ; la réponse va dans une boîte. On remplit la boîte <b>avant</b> de l'utiliser.",
   "Le programme demande la ville, puis la répète. Remets les lignes dans l'ordre (1 = en haut).", "ordre",
   {"items": ['print("Au revoir !")', 'ville = input("Ta ville ? ")', 'print("Tu habites à", ville)']},
   {"ordre": ['ville = input("Ta ville ? ")', 'print("Tu habites à", ville)', 'print("Au revoir !")']},
   "1. ville = input(\"Ta ville ? \") · 2. print(\"Tu habites à\", ville) · 3. print(\"Au revoir !\")."),
 PY("e6", "Chasse aux erreurs", "Le message rouge dit où est l'erreur : on la corrige, puis on relance.",
    "Ce programme a <b>2 erreurs</b>. Corrige-le pour qu'il affiche <i>Bonjour</i> puis <i>Lova</i>.",
    {"sortie": "Bonjour\nLova"}, 'Ligne 1 : il manque le guillemet de fin → print("Bonjour") · Ligne 3 : la variable s\'appelle nom, pas Nom → print(nom).',
    depart='print("Bonjour)\nnom = "Lova"\nprint(Nom)\n', papier="Trouve les 2 erreurs dans le programme ci-dessous, puis recopie-le corrigé sur les lignes."),
]

D2 = [
 E("e1", "Calcule comme Python", f"{C('*')} = fois, {C('/')} = divisé. Comme en maths, <b>* et / passent avant + et -</b>, sauf avec des parenthèses.",
   "Que va afficher chaque ligne ?", "quiz", {"items": [CH("print(6 + 4 * 2)"), CH("print((6 + 4) * 2)"), CH("print(9 - 3 * 2)")]},
   {"reponses": [["14"], ["20"], ["3"]]}, "6 + 8 = 14 (la multiplication d'abord) · 10 × 2 = 20 (les parenthèses d'abord) · 9 − 6 = 3."),
 PY("e2", "Les problèmes", "On traduit le problème en calcul : « 3 jours de 24 heures » = 3 * 24.",
    "Une ligne chacun : combien d'<b>heures dans 3 jours</b> ? combien de <b>pattes pour 5 poules</b> ?",
    {"sortie": "72\n10", "code_contient": ["*"]}, "print(3 * 24) → 72 · print(5 * 2) → 10."),
 E("e3", "Si… sinon…", f"{C('if')} = si, {C('else')} = sinon. Le programme fait <b>une seule</b> des deux lignes.",
   "Que va afficher le programme ?", "quiz",
   {"items": [CX('note = 14 ; if note >= 10: print("Réussi") else: print("À revoir")', ["Réussi", "À revoir"]),
              CX('x = 3 ; if x == 5: print("oui") else: print("non")', ["oui", "non"])]},
   {"reponses": [0, 1]}, "14 est plus grand que 10 : « Réussi » · 3 n'est pas égal à 5 : « non »."),
 E("e4", "Complète la condition", "Ne pas oublier les <b>deux-points</b> à la fin de la ligne if et else, et le <b>décalage</b> de 4 espaces.",
   "Écris les mots ou signes qui manquent.", "trous",
   {"texte": 'age = int(input("Ton âge ? "))<br>[] age >= 12[]<br>&nbsp;&nbsp;&nbsp;&nbsp;print("Tu es au collège")<br>[]:<br>&nbsp;&nbsp;&nbsp;&nbsp;print("Tu es à l\'école primaire")'},
   {"reponses": [["if"], [":"], ["else"]], "strict": False}, "if age >= 12: · else:"),
 PY("e5", "Le prix des cahiers", f"Pour calculer avec un nombre tapé : {C('n = int(input(\"Combien ? \"))')}.",
    "Un cahier coûte <b>1500 Ar</b>. Le programme demande combien de cahiers, puis affiche le prix total.",
    {"code_contient": ["int(input(", "1500", "*"], "lignes_min": 1}, 'n = int(input("Combien de cahiers ? ")) · print("Prix :", n * 1500, "Ar").'),
 PY("e6", "Grand ou petit ?", f"On compare avec {C('>')} (plus grand) et {C('<')} (plus petit).",
    "Le nombre est <b>42</b>. S'il est plus grand que 50, affiche <i>grand</i>, sinon <i>petit</i>.",
    {"sortie": "petit", "code_contient": ["if", "else"]}, 'nombre = 42 · if nombre > 50: print("grand") · else: print("petit") → petit.', depart=""),
]

D3 = [
 E("e1", "Combien de fois ?", f"{C('for i in range(3):')} répète 3 fois. {C('range(1, 6)')} compte de 1 à 5 (jamais le 6).",
   "Écris la bonne réponse.", "quiz",
   {"items": [CH('for i in range(3): print("Bravo") — combien de « Bravo » ?'), CH("range(1, 6) : quel est le dernier nombre ?"),
              CH("n = 0 ; while n < 3: n = n + 1 ; print(n) — combien de nombres s'affichent ?")]},
   {"reponses": [["3"], ["5"], ["3"]]}, "3 tours · 5 (range s'arrête juste avant 6) · 3 nombres : 1, 2, 3."),
 PY("e2", "Je compte jusqu'à 5", "Les lignes à répéter sont <b>décalées de 4 espaces</b> sous le for.", "Avec une boucle <b>for</b>, affiche les nombres de 1 à 5.",
    {"sortie": "1\n2\n3\n4\n5", "code_contient": ["for"]}, "for i in range(1, 6): puis, décalé : print(i)."),
 PY("e3", "La table de 5", f"Astuce : {C('print(5, \"x\", i, \"=\", 5 * i)')}.", "Affiche la table de 5 : <i>5 x 1 = 5</i> jusqu'à <i>5 x 10 = 50</i>.",
    {"sortie": "\n".join(f"5 x {k} = {5 * k}" for k in range(1, 11)), "code_contient": ["for"]}, 'for i in range(1, 11): puis, décalé : print(5, "x", i, "=", 5 * i).'),
 E("e4", "Remets le compte à rebours dans l'ordre", f"{C('while')} = tant que : on recommence tant que la condition est vraie.",
   "Remets les lignes dans l'ordre (1 = en haut). Les espaces devant montrent le décalage.", "ordre",
   {"items": ['print("Partez !")', "n = 3", "    n = n - 1", "while n > 0:", "    print(n)"]},
   {"ordre": ["n = 3", "while n > 0:", "    print(n)", "    n = n - 1", 'print("Partez !")']},
   "1. n = 3 · 2. while n > 0: · 3. print(n) (décalé) · 4. n = n - 1 (décalé) · 5. print(\"Partez !\")."),
 PY("e5", "Bonne année !", "Dans un while, quelque chose doit changer (n = n - 1) pour que la boucle s'arrête.",
    "Avec <b>while</b>, affiche 5, 4, 3, 2, 1, puis <i>Bonne année !</i>",
    {"sortie": "5\n4\n3\n2\n1\nBonne année !", "code_contient": ["while"]}, 'n = 5 · while n > 0: print(n) puis n = n - 1 · après la boucle : print("Bonne année !").'),
 PY("e6", "Les nombres pairs", f"{C('range(2, 11, 2)')} compte de 2 en 2 : 2, 4, 6, 8, 10.", "Avec une boucle <b>for</b>, affiche les nombres pairs de 2 à 10.",
    {"sortie": "2\n4\n6\n8\n10", "code_contient": ["for"]}, "for i in range(2, 11, 2): puis, décalé : print(i)."),
]

D4 = [
 E("e1", "Le score", f"Au début {C('score = 0')} ; à chaque bonne réponse {C('score = score + 1')}.",
   "Écris la bonne réponse.", "quiz",
   {"items": [CH("score = 0, puis 3 bonnes réponses (score = score + 1). Score ?"), CH("score = 10 ; score = score - 2 ; print(score)")]},
   {"reponses": [["3"], ["8"]]}, "0 + 1 + 1 + 1 = 3 · 10 − 2 = 8."),
 E("e2", "Les 4 outils du programmeur", "Une <b>variable</b> garde, un <b>calcul</b> change, une <b>condition</b> choisit, une <b>boucle</b> répète.",
   "Relie chaque outil à son exemple.", "relier",
   {"gauche": ["une variable", "un calcul", "une condition", "une boucle"],
    "droite": ["prenom = \"Lova\"", "score = score + 1", "if score == 3:", "for i in range(5):"]},
   {"une variable": "prenom = \"Lova\"", "un calcul": "score = score + 1", "une condition": "if score == 3:", "une boucle": "for i in range(5):"},
   "variable : prenom = \"Lova\" · calcul : score = score + 1 · condition : if score == 3: · boucle : for i in range(5):"),
 PY("e3", "Mon mini-quiz", "Chaque question = input + if ; le score compte les bonnes réponses.",
    "Fais un quiz de <b>2 questions</b> (par exemple sur Madagascar) avec un <b>score</b> affiché à la fin.",
    {"code_contient": ["score = 0", "score = score + 1", "input("], "contient": ["score"]},
    'score = 0 · r = input("Capitale de Madagascar ? ") · if r == "Antananarivo": score = score + 1 · (2e question pareil) · print("Score :", score, "/ 2").', lignes=10),
 PY("e4", "Devine le nombre", "while = tant que ce n'est pas trouvé ; if / elif pour dire plus grand ou plus petit.",
    "Le nombre secret est <b>4</b>. Le joueur recommence tant qu'il n'a pas trouvé ; le programme dit <i>Plus grand !</i> ou <i>Plus petit !</i>, puis <i>Gagné !</i>",
    {"code_contient": ["while", "if", "input("], "contient": ["gagné"]},
    'secret = 4 · essai = 0 · while essai != secret: essai = int(input("? ")) puis if essai < secret: print("Plus grand !") · elif essai > secret: print("Plus petit !") · print("Gagné !").',
    depart="", lignes=10),
 E("e5", "Vrai ou faux ?", "Ce qu'on a appris en Python au niveau 3.", "Vrai ou faux ?", "vraifaux",
   {"items": ["print sert à afficher un message.", "Le texte s'écrit entre guillemets.", "Après if, on oublie les deux-points.", "for i in range(4): répète 4 fois.", "= compare deux nombres."]},
   [True, True, False, True, False], "Vrai · Vrai · Faux (if … : avec les deux-points) · Vrai · Faux (= remplit une boîte ; == compare)."),
]

DEVOIRS = [
 (1, "Devoir niveau 3 · Python : print et variables (séance 13)", "Semaine du 6 janvier 2027", D1),
 (2, "Devoir niveau 3 · Python : calculs et conditions (séance 14)", "Semaine du 13 janvier 2027", D2),
 (3, "Devoir niveau 3 · Python : les boucles (séance 15)", "Semaine du 27 janvier 2027", D3),
 (4, "Devoir niveau 3 · Python : quiz et mini-projet (séance 16)", "Semaine du 3 février 2027", D4),
]

if __name__ == "__main__":
    for k, titre, semaine, ex in DEVOIRS:
        for x in ex:
            x["dessin"] = DESSINS[k][x["id"]]
        rv = RV.pour_devoir(f"n3-devoir-{k}")   # + un peu des niveaux 1 et 2 (clavier, raccourcis, dossiers, logique)
        RV.verifier(rv)
        d = {"id": f"n3-devoir-{k}", "niveau": 3, "semaine": semaine, "titre": titre, "intro": INTRO + " À la fin, un peu de révision des niveaux 1 et 2.", "version": 4, "exercices": ex + rv}
        with open(os.path.join(ICI, "devoirs", f"n3-devoir-{k}.json"), "w", encoding="utf-8") as f:
            json.dump(d, f, ensure_ascii=False, indent=1)
        print(d["id"], len(ex), "exercices Python +", len(rv), "de révision")
