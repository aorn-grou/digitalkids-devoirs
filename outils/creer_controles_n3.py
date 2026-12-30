"""Niveau 3 (Python) : les devoirs de contrôle et l'examen.
- Contrôle 1 (séances 13 et 14) : un contrôle d'entraînement (avec petite leçon, note et corrigé tout de suite)
  puis le vrai contrôle (comme l'évaluation : un petit indice, la note à la fin). Même chose pour le contrôle 2 (séances 15 et 16).
- L'examen (séances 13 à 16), après le grand rattrapage : comme l'évaluation des niveaux 1 et 2.
Chaque contrôle et l'examen sont notés en 4 parties sur 5 (4 × 5 = 20), sans virgule.
Lance : python3 outils/creer_controles_n3.py  (vérifie aussi que chaque exercice a 20/20 avec la bonne réponse)."""
import html, json, os, subprocess, sys

ICI = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ICI, "outils"))
sys.path.insert(0, ICI)
import images_python as IP  # noqa: E402
from images_python import cadre, t, code_pastille, fleche  # noqa: E402

C = lambda x: f"<code>{html.escape(x)}</code>"
CH = lambda q: {"kind": "champ", "q": q}
CX = lambda q, o: {"kind": "choix", "q": q, "options": o}
PAPIER_PY = "Écris ton programme sur les lignes, ligne par ligne, comme dans la fenêtre Python."
VERSION = 1


# ---------------------------------------------------------------- images en couleur (en plus de celles des leçons)
def sc(w, h, fond, *m, titre=""):
    return cadre(w, h, "".join(m), fond, titre)


IMG = {
 "fruit": IP.boites_c([("fruit", '"mangue"'), ("ville", '"Toamasina"')]),
 "zebus": sc(360, 150, "#FFFBEB", t(70, 100, 56, "🐂"), code_pastille(230, 55, "nombre = 3", "#b45309"), code_pastille(230, 105, 'animal = "zébus"', "#b45309"), titre="Mes variables"),
 "semaines": sc(360, 160, "#F0F9FF", t(60, 75, 44, "📅"), t(210, 72, 20, "4 semaines × 7 jours", "#0369a1"), t(60, 140, 44, "🚗"), t(210, 137, 20, "6 voitures × 4 roues", "#b45309"), titre="Les problèmes"),
 "bus": sc(360, 160, "#F0FDF4", t(60, 75, 44, "🚌"), t(210, 72, 20, "5 tickets × 600 Ar", "#15803d"), t(60, 140, 44, "⏰"), t(210, 137, 20, "3 heures × 60 min", "#0369a1"), titre="Les problèmes"),
 "grand15": sc(340, 150, "#F7FFF7", t(80, 95, 44, "15", "#0b1f4d"), t(160, 95, 34, ">", "#16a34a"), t(240, 95, 44, "10", "#0b1f4d"), t(170, 135, 18, "→ grand", "#16a34a"), titre="Grand ou petit"),
 "ecole": sc(340, 150, "#FEF3C7", t(70, 100, 54, "🏫"), t(220, 70, 18, "age >= 12 → collège", "#b45309"), t(220, 110, 18, "sinon → primaire", "#16a34a"), titre="Collège ou primaire"),
 "un_a_7": sc(380, 120, "#EEF2FF", *[f'<circle cx="{35 + 52 * k}" cy="60" r="22" fill="#4f46e5"/>' + t(35 + 52 * k, 68, 20, str(k + 1), "#fff") for k in range(7)], titre="De 1 à 7"),
 "partez": sc(300, 150, "#FFF7ED", *[t(50 + 55 * k, 65, 34, str(4 - k), "#ea580c") for k in range(4)], t(150, 125, 30, "🏁 Partez !", "#dc2626"), titre="Compte à rebours"),
 "go": sc(300, 150, "#FFF7ED", *[t(70 + 70 * k, 65, 36, str(3 - k), "#ea580c") for k in range(3)], t(150, 125, 30, "🚦 Go !", "#16a34a"), titre="Compte à rebours"),
 "table3": sc(240, 160, "#ECFDF5", *[t(120, 34 + 24 * k, 17, f"3 x {k + 1} = {3 * (k + 1)}", "#065f46", 700, "middle", IP.M) for k in range(5)], t(120, 152, 15, "…jusqu'à 3 x 10 = 30", "#047857"), titre="La table de 3"),
 "pairs10": sc(340, 130, "#F5F3FF", *[f'<circle cx="{45 + 62 * k}" cy="60" r="26" fill="#7c3aed"/>' + t(45 + 62 * k, 69, 22, str(10 - 2 * k), "#fff") for k in range(5)], t(170, 115, 14, "10, 8, 6, 4, 2… Fin", "#5b21b6"), titre="De 2 en 2"),
 "quiz": sc(340, 150, "#F0FDF4", t(60, 95, 50, "❓"), t(210, 65, 18, "2 + 2 ? → 4 ✔", "#16a34a"), t(210, 125, 22, "🏆 score : 2 / 2", "#b45309"), titre="Mon quiz"),
 "secret6": sc(340, 150, "#EFF6FF", t(60, 95, 50, "🎯"), t(215, 60, 17, "? 3 → Plus grand !", "#1d4ed8"), t(215, 90, 17, "? 8 → Plus petit !", "#dc2626"), t(215, 125, 20, "? 6 → Gagné ! 🎉", "#16a34a"), titre="Devine le nombre"),
 "vrai": sc(300, 130, "#FFFFFF", t(90, 85, 50, "✔️"), t(210, 85, 50, "❌"), titre="Vrai ou faux"),
 "lignes3": sc(380, 150, "#F7F9FF", code_pastille(120, 40, 'print("Digital Kids")'), code_pastille(120, 80, 'print("Niveau 3")'), code_pastille(120, 120, 'print("Python")'),
               fleche(235, 80, 270, 80), t(320, 50, 15, "Digital Kids", "#0b1f4d", 700, "middle", IP.M), t(320, 85, 15, "Niveau 3", "#0b1f4d", 700, "middle", IP.M), t(320, 120, 15, "Python", "#0b1f4d", 700, "middle", IP.M), titre="3 lignes"),
 "table2": sc(240, 160, "#ECFDF5", *[t(120, 34 + 24 * k, 17, f"2 x {k + 1} = {2 * (k + 1)}", "#065f46", 700, "middle", IP.M) for k in range(5)], t(120, 152, 15, "…jusqu'à 2 x 10 = 20", "#047857"), titre="La table de 2"),
 "rizieres": sc(360, 150, "#F0FDF4", t(60, 95, 50, "🌾"), t(215, 65, 20, "8 sacs × 50 kg", "#15803d"), t(215, 115, 20, "= ? kg de riz", "#b45309"), titre="Le riz"),
}

INTRO_ENTR = ("C'est ton <b>contrôle d'entraînement</b> : il prépare le vrai contrôle. Lis la petite leçon, fais l'exercice, puis clique sur <b>Valider</b> : "
              "tu vois ta note et la correction tout de suite. Attention : après « Valider », tu ne peux plus changer ta réponse.")
INTRO_CTRL = ("C'est ton <b>vrai contrôle</b> : montre ce que tu as appris ! Lis bien le petit indice 💡, réfléchis, puis clique sur <b>Valider</b>. "
              "Ta note sur 20 s'affiche à la fin. Tu ne peux pas changer ta réponse après « Valider ».")
INTRO_EXAM = ("C'est ton <b>examen du niveau 3</b> : les séances 13, 14, 15 et 16. Lis bien le petit indice 💡 avant chaque exercice, réfléchis, "
              "puis clique sur <b>Valider</b>. Ta note sur 20 s'affiche à la fin. Prends ton temps : tu ne peux pas changer ta réponse après « Valider ».")


def E(i, titre, aide, consigne, type_, data, solution, corrige, dessin, papier=None, ligne=None, examen=False):
    """Un exercice. Entraînement : « aide » = la petite leçon. Vrai contrôle / examen : « aide » = l'indice 💡, « ligne » = la partie notée sur 5."""
    e = {"id": i, "titre": titre, "consigne": consigne, "type": type_, "data": data, "solution": solution, "corrige": corrige, "dessin": dessin}
    if ligne:
        e["chapitre"] = ligne
    if examen:
        e.update({"indice": aide, "lecon": "", "bulletin": ligne, "bareme": 5})
    else:
        e["lecon"] = f"<p>{aide}</p>"
    if papier:
        e["papier"] = papier
    if type_ == "python":
        e.setdefault("papier", PAPIER_PY)
        e["ordinateur"] = "Sur le site Digital Kids : écris ton code dans la fenêtre Python, puis ▶ Exécuter."
        e["tablette"] = "Sur la tablette aussi : ouvre le site Digital Kids et écris ton code avec le clavier de la tablette."
    return e


def PY(i, titre, aide, consigne, sol, corrige, dessin, depart="", lignes=6, **k):
    return E(i, titre, aide, consigne + " Clique sur <b>▶ Exécuter</b>, vérifie le résultat, puis <b>Valider</b>.", "python",
             {"depart": depart, "lignes": lignes}, sol, corrige, dessin, **k)


# Les bonnes solutions des exercices Python (pour vérifier qu'elles ont 20/20) : (code, ce qu'on tape)
SOL = {}


def S(cle, code, entrees=()):
    SOL[cle] = (code, list(entrees))


# ================================================================ CONTRÔLE 1 · séances 13 et 14
L1, L2, L3, L4 = "Leçon 1 · print", "Leçon 2 · Les variables", "Leçon 3 · Les calculs", "Leçon 4 · if / else"


def controle1(examen):
    K = dict(examen=examen)
    if not examen:   # entraînement
        ex = [
         E("e1", "print juste ou faux ?", f"Avec {C('print( )')}, Python affiche. Avec des guillemets, c'est du <b>texte</b> ; sans guillemets, Python <b>calcule</b>.",
           "Choisis ou écris la bonne réponse.", "quiz",
           {"items": [CH("Que va afficher print(7 + 2) ?"), CX('Que va afficher print("7 + 2") ?', ["9", "7 + 2"]), CX("Quelle ligne est juste ?", ['print("Salut")', 'Print("Salut")', "print(Salut)"])]},
           {"reponses": [["9"], 1, 0]}, '9 (sans guillemets, Python calcule) · « 7 + 2 » (avec guillemets, c\'est du texte) · print("Salut") : print en minuscules, le texte entre guillemets.',
           IP.GUILLEMETS, ligne=L1, **K),
         PY("e2", "Mes 3 lignes", "Un <b>print</b> = une ligne affichée. Python lit les lignes de haut en bas.",
            "Écris un programme qui affiche ces 3 lignes : <i>Digital Kids</i>, puis <i>Niveau 3</i>, puis <i>Python</i>.",
            {"sortie": "Digital Kids\nNiveau 3\nPython", "code_contient": ["print("]}, 'print("Digital Kids") · print("Niveau 3") · print("Python").', IMG["lignes3"], ligne=L1, **K),
         E("e3", "Complète le programme", f"Une <b>variable</b> est une boîte avec un nom : {C('ville = \"Toamasina\"')}. On l'affiche <b>sans</b> guillemets : {C('print(ville)')}.",
           "Écris les mots ou signes qui manquent.", "trous",
           {"texte": 'ville = "Toamasina"<br>print("J\'habite à", [])<br>age [] 12<br>[]("J\'ai", age, "ans")'},
           {"reponses": [["ville"], ["="], ["print"]], "strict": False}, 'print("J\'habite à", ville) · age = 12 (le signe = remplit la boîte) · print("J\'ai", age, "ans").', IP.VARIABLES, ligne=L2, **K),
         PY("e4", "Mon fruit préféré", f"On crée la boîte, puis on l'utilise : {C('fruit = \"mangue\"')} puis {C('print(\"Mon fruit :\", fruit)')}.",
            "Crée une variable <b>fruit</b> qui contient <i>mangue</i>, puis affiche <i>Mon fruit : mangue</i> avec cette variable.",
            {"sortie": "Mon fruit : mangue", "code_contient": ["fruit =", "print("]}, 'fruit = "mangue" · print("Mon fruit :", fruit).', IMG["fruit"], ligne=L2, **K),
         E("e5", "Calcule comme Python", f"{C('*')} = fois. Comme en maths, <b>* et / passent avant + et -</b>, sauf avec des parenthèses.",
           "Que va afficher chaque ligne ?", "quiz", {"items": [CH("print(2 + 3 * 4)"), CH("print((2 + 3) * 4)"), CH("print(15 - 2 * 5)")]},
           {"reponses": [["14"], ["20"], ["5"]]}, "2 + 12 = 14 (la multiplication d'abord) · 5 × 4 = 20 (les parenthèses d'abord) · 15 − 10 = 5.", IP.CALCULS, ligne=L3, **K),
         PY("e6", "Les problèmes", "On traduit le problème en calcul : « 4 semaines de 7 jours » = 4 * 7.",
            "Une ligne chacun : combien de <b>jours dans 4 semaines</b> ? combien de <b>roues pour 6 voitures</b> ?",
            {"sortie": "28\n24", "code_contient": ["*"]}, "print(4 * 7) → 28 · print(6 * 4) → 24.", IMG["semaines"], ligne=L3, **K),
         E("e7", "Si… sinon…", f"{C('if')} = si, {C('else')} = sinon : le programme fait <b>une seule</b> des deux lignes. On compare avec {C('==')}.",
           "Choisis la bonne réponse.", "quiz",
           {"items": [CX('note = 8 ; if note >= 10: print("Bravo") else: print("Courage")', ["Bravo", "Courage"]), CX("Pour comparer deux nombres, on écrit…", ["=", "=="])]},
           {"reponses": [1, 1]}, "8 n'est pas plus grand que 10 : « Courage » · == compare ; = remplit une boîte.", IP.SI_SINON, ligne=L4, **K),
         PY("e8", "Grand ou petit ?", "Ne pas oublier les <b>deux-points</b> à la fin de la ligne if et else, et le <b>décalage</b> de 4 espaces.",
            "Le nombre est <b>15</b>. S'il est plus grand que 10, affiche <i>grand</i>, sinon <i>petit</i>.",
            {"sortie": "grand", "code_contient": ["if", "else"]}, 'nombre = 15 · if nombre > 10: print("grand") · else: print("petit") → grand.', IMG["grand15"], ligne=L4, **K),
        ]
        S((1, 0, "e2"), 'print("Digital Kids")\nprint("Niveau 3")\nprint("Python")')
        S((1, 0, "e4"), 'fruit = "mangue"\nprint("Mon fruit :", fruit)')
        S((1, 0, "e6"), "print(4 * 7)\nprint(6 * 4)")
        S((1, 0, "e8"), 'nombre = 15\nif nombre > 10:\n    print("grand")\nelse:\n    print("petit")')
        return ex
    ex = [   # vrai contrôle : les mêmes leçons, d'autres exercices
     E("e1", "print juste ou faux ?", "Avec des guillemets, Python affiche le texte tel quel ; sans guillemets, il calcule. print s'écrit en minuscules.",
       "Choisis ou écris la bonne réponse.", "quiz",
       {"items": [CH("Que va afficher print(8 + 4) ?"), CX('Que va afficher print("8 + 4") ?', ["12", "8 + 4"]), CX("Quelle ligne est juste ?", ['PRINT("Oui")', 'print("Oui")', "print(Oui)"])]},
       {"reponses": [["12"], 1, 1]}, '12 · « 8 + 4 » (c\'est du texte) · print("Oui").', IP.GUILLEMETS, ligne=L1, **K),
     PY("e2", "Mon message", "Un print par ligne, le texte entre guillemets.",
        "Écris un programme qui affiche ces 3 lignes : <i>Bonjour</i>, puis <i>Je programme en Python</i>, puis <i>Bravo !</i>",
        {"sortie": "Bonjour\nJe programme en Python\nBravo !", "code_contient": ["print("]}, 'print("Bonjour") · print("Je programme en Python") · print("Bravo !").', IP.PRINT, ligne=L1, **K),
     E("e3", "Remets dans l'ordre", "On remplit la boîte (avec input) avant de l'utiliser.",
       "Le programme demande le prénom, dit bonjour, puis au revoir. Remets les lignes dans l'ordre (1 = en haut).", "ordre",
       {"items": ['print("Bonjour", prenom)', 'print("À bientôt !")', 'prenom = input("Ton prénom ? ")']},
       {"ordre": ['prenom = input("Ton prénom ? ")', 'print("Bonjour", prenom)', 'print("À bientôt !")']},
       '1. prenom = input("Ton prénom ? ") · 2. print("Bonjour", prenom) · 3. print("À bientôt !").', IP.INPUT, ligne=L2, **K),
     PY("e4", "Mes zébus", "Une variable garde un texte (entre guillemets) ou un nombre. print(a, b) affiche les deux avec un espace.",
        "Crée deux variables : <b>nombre</b> qui vaut <b>3</b> et <b>animal</b> qui contient <i>zébus</i>. Puis affiche <i>3 zébus</i> avec ces 2 variables.",
        {"sortie": "3 zébus", "code_contient": ["nombre =", "animal =", "print("]}, 'nombre = 3 · animal = "zébus" · print(nombre, animal).', IMG["zebus"], ligne=L2, **K),
     E("e5", "Calcule comme Python", "* et / passent avant + et -. Les parenthèses passent avant tout.",
       "Que va afficher chaque ligne ?", "quiz", {"items": [CH("print(4 + 2 * 3)"), CH("print((4 + 2) * 3)"), CH("print(20 - 4 * 2)")]},
       {"reponses": [["10"], ["18"], ["12"]]}, "4 + 6 = 10 · 6 × 3 = 18 · 20 − 8 = 12.", IP.CALCULS, ligne=L3, **K),
     PY("e6", "Les problèmes", "Traduis chaque problème en calcul avec * (fois).",
        "Une ligne chacun : un ticket de bus coûte <b>600 Ar</b> : combien pour <b>5 tickets</b> ? Combien de <b>minutes dans 3 heures</b> ?",
        {"sortie": "3000\n180", "code_contient": ["*"]}, "print(5 * 600) → 3000 · print(3 * 60) → 180.", IMG["bus"], ligne=L3, **K),
     E("e7", "Complète la condition", "if … : puis else : , avec les deux-points, et les lignes en dessous décalées.",
       "Écris les mots ou signes qui manquent.", "trous",
       {"texte": 'n = 20<br>[] n > 10[]<br>&nbsp;&nbsp;&nbsp;&nbsp;print("grand")<br>[]:<br>&nbsp;&nbsp;&nbsp;&nbsp;print("petit")'},
       {"reponses": [["if"], [":"], ["else"]], "strict": False}, "if n > 10: · else:", IP.DECALAGE, ligne=L4, **K),
     PY("e8", "Collège ou primaire ?", "if compare, else fait l'autre cas. >= veut dire « plus grand ou égal ».",
        "L'âge est <b>9</b>. Si l'âge est 12 ou plus, affiche <i>collège</i>, sinon <i>primaire</i>.",
        {"sortie": "primaire", "code_contient": ["if", "else"]}, 'age = 9 · if age >= 12: print("collège") · else: print("primaire") → primaire.', IMG["ecole"], ligne=L4, **K),
    ]
    S((1, 1, "e2"), 'print("Bonjour")\nprint("Je programme en Python")\nprint("Bravo !")')
    S((1, 1, "e4"), 'nombre = 3\nanimal = "zébus"\nprint(nombre, animal)')
    S((1, 1, "e6"), "print(5 * 600)\nprint(3 * 60)")
    S((1, 1, "e8"), 'age = 9\nif age >= 12:\n    print("collège")\nelse:\n    print("primaire")')
    return ex


# ================================================================ CONTRÔLE 2 · séances 15 et 16
L5, L6, L7, L8 = "Leçon 5 · La boucle for", "Leçon 6 · La boucle while", "Leçon 7 · Le score", "Leçon 8 · Le mini-projet"


def controle2(examen):
    K = dict(examen=examen)
    if not examen:
        ex = [
         E("e1", "Combien de fois ?", f"{C('for i in range(5):')} répète 5 fois. {C('range(1, 8)')} compte de 1 à 7 (jamais le 8).",
           "Écris la bonne réponse.", "quiz",
           {"items": [CH('for i in range(5): print("Ok") — combien de « Ok » ?'), CH("range(1, 8) : quel est le dernier nombre ?"), CH("range(2, 6) : quel est le premier nombre ?")]},
           {"reponses": [["5"], ["7"], ["2"]]}, "5 tours · 7 (range s'arrête juste avant 8) · 2.", IP.FOR, ligne=L5, **K),
         PY("e2", "Je compte jusqu'à 7", "Les lignes à répéter sont <b>décalées de 4 espaces</b> sous le for.", "Avec une boucle <b>for</b>, affiche les nombres de 1 à 7.",
            {"sortie": "\n".join(str(k) for k in range(1, 8)), "code_contient": ["for"]}, "for i in range(1, 8): puis, décalé : print(i).", IMG["un_a_7"], ligne=L5, **K),
         E("e3", "Remets le compte à rebours dans l'ordre", f"{C('while')} = tant que. Dans la boucle, n diminue de 1 : {C('n = n - 1')}.",
           "Remets les lignes dans l'ordre (1 = en haut). Les espaces devant montrent le décalage.", "ordre",
           {"items": ['print("Go !")', "    print(n)", "n = 3", "    n = n - 1", "while n > 0:"]},
           {"ordre": ["n = 3", "while n > 0:", "    print(n)", "    n = n - 1", 'print("Go !")']},
           '1. n = 3 · 2. while n > 0: · 3. print(n) (décalé) · 4. n = n - 1 (décalé) · 5. print("Go !").', IMG["go"], ligne=L6, **K),
         PY("e4", "Partez !", "Dans un while, quelque chose doit changer (n = n - 1) pour que la boucle s'arrête.",
            "Avec <b>while</b>, affiche 4, 3, 2, 1, puis <i>Partez !</i>",
            {"sortie": "4\n3\n2\n1\nPartez !", "code_contient": ["while"]}, 'n = 4 · while n > 0: print(n) puis n = n - 1 · après la boucle : print("Partez !").', IMG["partez"], ligne=L6, **K),
         E("e5", "Le score", f"Au début {C('score = 0')} ; à chaque bonne réponse {C('score = score + 1')}.",
           "Écris la bonne réponse.", "quiz",
           {"items": [CH("score = 0, puis 4 bonnes réponses (score = score + 1). Score ?"), CH("score = 7 ; score = score + 2 ; print(score)")]},
           {"reponses": [["4"], ["9"]]}, "0 + 1 + 1 + 1 + 1 = 4 · 7 + 2 = 9.", IP.SCORE, ligne=L7, **K),
         PY("e6", "Mon quiz de calcul", "Chaque question = input + if ; le score compte les bonnes réponses.",
            "Fais un quiz de <b>2 questions</b> de calcul (par exemple « 2 + 2 ? ») avec un <b>score</b> affiché à la fin.",
            {"code_contient": ["score = 0", "score = score + 1", "input("], "contient": ["score"]},
            'score = 0 · r = input("2 + 2 ? ") · if r == "4": score = score + 1 · (2e question pareil) · print("Score :", score, "/ 2").', IMG["quiz"], lignes=10, ligne=L7, **K),
         E("e7", "Les 4 outils du programmeur", "Une <b>variable</b> garde, un <b>calcul</b> change, une <b>condition</b> choisit, une <b>boucle</b> répète.",
           "Relie chaque outil à son exemple.", "relier",
           {"gauche": ["une variable", "un calcul", "une condition", "une boucle"], "droite": ['ville = "Tana"', "total = total + 5", "if age > 10:", "while n > 0:"]},
           {"une variable": 'ville = "Tana"', "un calcul": "total = total + 5", "une condition": "if age > 10:", "une boucle": "while n > 0:"},
           'variable : ville = "Tana" · calcul : total = total + 5 · condition : if age > 10: · boucle : while n > 0:', IP.OUTILS4, ligne=L8, **K),
         E("e8", "Vrai ou faux ?", "Ce qu'on a appris aux séances 15 et 16.", "Vrai ou faux ?", "vraifaux",
           {"items": ["for i in range(3): répète 3 fois.", "while veut dire « tant que ».", "Dans un quiz, on met score = 0 après chaque question.", "elif veut dire « sinon si ».", "Les lignes à répéter ne sont pas décalées."]},
           [True, True, False, True, False], "Vrai · Vrai · Faux (score = 0 une seule fois, au début) · Vrai · Faux (elles sont décalées de 4 espaces).", IMG["vrai"], ligne=L8, **K),
        ]
        S((2, 0, "e2"), "for i in range(1, 8):\n    print(i)")
        S((2, 0, "e4"), 'n = 4\nwhile n > 0:\n    print(n)\n    n = n - 1\nprint("Partez !")')
        S((2, 0, "e6"), 'score = 0\nr = input("2 + 2 ? ")\nif r == "4":\n    score = score + 1\nr = input("3 x 3 ? ")\nif r == "9":\n    score = score + 1\nprint("Score :", score, "/ 2")', ["4", "9"])
        return ex
    ex = [
     E("e1", "Combien de fois ?", "range(n) répète n fois. range(a, b) commence à a et s'arrête juste avant b.",
       "Écris la bonne réponse.", "quiz",
       {"items": [CH('for i in range(6): print("Hop") — combien de « Hop » ?'), CH("range(1, 4) : quel est le dernier nombre ?"), CH("range(5, 9) : quel est le premier nombre ?")]},
       {"reponses": [["6"], ["3"], ["5"]]}, "6 tours · 3 · 5.", IP.FOR, ligne=L5, **K),
     PY("e2", "La table de 3", "Dans la boucle, Python calcule 3 * i à chaque tour.",
        "Affiche la table de 3 : <i>3 x 1 = 3</i> jusqu'à <i>3 x 10 = 30</i>.",
        {"sortie": "\n".join(f"3 x {k} = {3 * k}" for k in range(1, 11)), "code_contient": ["for"]}, 'for i in range(1, 11): puis, décalé : print(3, "x", i, "=", 3 * i).', IMG["table3"], ligne=L5, **K),
     E("e3", "Tant que…", "while recommence tant que la condition est vraie ; il faut que quelque chose change.",
       "Choisis ou écris la bonne réponse.", "quiz",
       {"items": [CX("while veut dire…", ["tant que", "pour", "si"]), CH("n = 2 ; while n > 0: print(n) ; n = n - 1 — combien de nombres s'affichent ?")]},
       {"reponses": [0, ["2"]]}, "while = tant que · 2 nombres : 2 puis 1.", IP.WHILE, ligne=L6, **K),
     PY("e4", "De 2 en 2", "n = n - 2 fait diminuer n de 2 à chaque tour.",
        "Avec <b>while</b>, affiche 10, 8, 6, 4, 2, puis <i>Fin</i>.",
        {"sortie": "10\n8\n6\n4\n2\nFin", "code_contient": ["while"]}, 'n = 10 · while n > 0: print(n) puis n = n - 2 · après la boucle : print("Fin").', IMG["pairs10"], ligne=L6, **K),
     E("e5", "Complète le quiz", "score = 0 au début ; if pour tester la réponse ; score = score + 1 si c'est juste.",
       "Écris les mots ou signes qui manquent.", "trous",
       {"texte": 'score [] 0<br>r = input("2 + 2 ? ")<br>[] r == "4":<br>&nbsp;&nbsp;&nbsp;&nbsp;score = score [] 1<br>print("Score :", score)'},
       {"reponses": [["="], ["if"], ["+"]], "strict": False}, 'score = 0 · if r == "4": · score = score + 1.', IP.SCORE, ligne=L7, **K),
     PY("e6", "Mon quiz sur Madagascar", "Chaque question = input + if ; à la fin, on affiche le score.",
        "Fais un quiz de <b>2 questions</b> sur Madagascar avec un <b>score</b> affiché à la fin.",
        {"code_contient": ["score = 0", "score = score + 1", "input("], "contient": ["score"]},
        'score = 0 · r = input("Capitale ? ") · if r == "Antananarivo": score = score + 1 · (2e question pareil) · print("Score :", score, "/ 2").', IMG["quiz"], lignes=10, ligne=L7, **K),
     E("e7", "Les 4 outils du programmeur", "variable = garder · calcul = changer · condition = choisir · boucle = répéter.",
       "Relie chaque outil à son exemple.", "relier",
       {"gauche": ["une variable", "un calcul", "une condition", "une boucle"], "droite": ["points = 0", "points = points + 10", 'if r == "oui":', "for i in range(3):"]},
       {"une variable": "points = 0", "un calcul": "points = points + 10", "une condition": 'if r == "oui":', "une boucle": "for i in range(3):"},
       'variable : points = 0 · calcul : points = points + 10 · condition : if r == "oui": · boucle : for i in range(3):', IP.OUTILS4, ligne=L8, **K),
     PY("e8", "Devine le nombre", "while = tant que ce n'est pas trouvé ; if / elif pour dire plus grand ou plus petit.",
        "Le nombre secret est <b>6</b>. Le joueur recommence tant qu'il n'a pas trouvé ; le programme dit <i>Plus grand !</i> ou <i>Plus petit !</i>, puis <i>Gagné !</i>",
        {"code_contient": ["while", "if", "input("], "contient": ["gagné"]},
        'secret = 6 · essai = 0 · while essai != secret: essai = int(input("? ")) puis if essai < secret: print("Plus grand !") · elif essai > secret: print("Plus petit !") · print("Gagné !").',
        IMG["secret6"], lignes=10, ligne=L8, **K),
    ]
    S((2, 1, "e2"), 'for i in range(1, 11):\n    print(3, "x", i, "=", 3 * i)')
    S((2, 1, "e4"), 'n = 10\nwhile n > 0:\n    print(n)\n    n = n - 2\nprint("Fin")')
    S((2, 1, "e6"), 'score = 0\nr = input("Capitale ? ")\nif r == "Antananarivo":\n    score = score + 1\nr = input("Plus long fleuve ? ")\nif r == "Mangoky":\n    score = score + 1\nprint("Score :", score, "/ 2")', ["Antananarivo", "Mangoky"])
    S((2, 1, "e8"), 'secret = 6\nessai = 0\nwhile essai != secret:\n    essai = int(input("? "))\n    if essai < secret:\n        print("Plus grand !")\n    elif essai > secret:\n        print("Plus petit !")\nprint("Gagné !")', ["3", "8", "6"])
    return ex


# ================================================================ EXAMEN · séances 13 à 16 (comme l'évaluation)
X13, X14, X15, X16 = ("🐍 Séance 13 · print et variables", "🧮 Séance 14 · Calculs et conditions", "🔁 Séance 15 · Les boucles", "🏆 Séance 16 · Quiz et mini-projet")


def examen():
    K = dict(examen=True)
    ex = [
     E("e1", "print et les guillemets", "Avec des guillemets : du texte. Sans guillemets : un calcul ou une variable.",
       "Choisis ou écris la bonne réponse.", "quiz",
       {"items": [CH("Que va afficher print(6 + 6) ?"), CX('Que va afficher print("6 + 6") ?', ["12", "6 + 6"]), CX("Quelle ligne est juste ?", ["print(Bravo)", 'print("Bravo")', 'Print("Bravo")'])]},
       {"reponses": [["12"], 1, 1]}, '12 · « 6 + 6 » · print("Bravo").', IP.GUILLEMETS, ligne=X13, **K),
     PY("e2", "Ma présentation", "Une variable garde l'information ; print(\"texte\", variable) l'affiche avec un espace.",
        "Crée une variable <b>prenom</b> qui contient <i>Lova</i> et une variable <b>age</b> qui vaut <b>10</b>. Affiche <i>Lova 10</i> avec ces 2 variables.",
        {"sortie": "Lova 10", "code_contient": ["prenom =", "age =", "print("]}, 'prenom = "Lova" · age = 10 · print(prenom, age).', IP.CARTE, ligne=X13, **K),
     E("e3", "Complète le programme", "input pose une question ; la réponse va dans la boîte. On affiche la boîte sans guillemets.",
       "Écris les mots ou signes qui manquent.", "trous",
       {"texte": 'ville [] input("Ta ville ? ")<br>[]("Tu habites à", [])'},
       {"reponses": [["="], ["print"], ["ville"]], "strict": False}, 'ville = input("Ta ville ? ") · print("Tu habites à", ville).', IP.INPUT, ligne=X13, **K),
     E("e4", "Calcule comme Python", "* avant + et - ; les parenthèses d'abord.",
       "Que va afficher chaque ligne ?", "quiz", {"items": [CH("print(5 + 5 * 2)"), CH("print((5 + 5) * 2)"), CH("print(30 - 3 * 5)")]},
       {"reponses": [["15"], ["20"], ["15"]]}, "5 + 10 = 15 · 10 × 2 = 20 · 30 − 15 = 15.", IP.CALCULS, ligne=X14, **K),
     PY("e5", "Les sacs de riz", "On traduit le problème en calcul avec *.",
        "Un sac de riz pèse <b>50 kg</b>. Une ligne : combien de kg pour <b>8 sacs</b> ?",
        {"sortie": "400", "code_contient": ["*"]}, "print(8 * 50) → 400.", IMG["rizieres"], ligne=X14, **K),
     PY("e6", "Le mot de passe", "if … == … : puis else : , avec les deux-points et le décalage.",
        "Le mot de passe tapé est <b>soleil</b> : écris <i>mdp = \"soleil\"</i>. Si mdp est égal à <i>soleil</i>, affiche <i>Bienvenue</i>, sinon <i>Refusé</i>.",
        {"sortie": "Bienvenue", "code_contient": ["if", "else", "=="]}, 'mdp = "soleil" · if mdp == "soleil": print("Bienvenue") · else: print("Refusé").', IP.CADENAS, ligne=X14, **K),
     E("e7", "Combien de fois ?", "range(n) = n tours ; range(a, b) s'arrête juste avant b.",
       "Écris la bonne réponse.", "quiz",
       {"items": [CH('for i in range(7): print("Ok") — combien de « Ok » ?'), CH("range(1, 10) : quel est le dernier nombre ?")]},
       {"reponses": [["7"], ["9"]]}, "7 tours · 9.", IP.FOR, ligne=X15, **K),
     PY("e8", "La table de 2", "for i in range(1, 11): puis, décalé, le print.",
        "Affiche la table de 2 : <i>2 x 1 = 2</i> jusqu'à <i>2 x 10 = 20</i>.",
        {"sortie": "\n".join(f"2 x {k} = {2 * k}" for k in range(1, 11)), "code_contient": ["for"]}, 'for i in range(1, 11): puis print(2, "x", i, "=", 2 * i).', IMG["table2"], ligne=X15, **K),
     PY("e9", "Le compte à rebours", "while n > 0: puis, décalé, print(n) et n = n - 1.",
        "Avec <b>while</b>, affiche 5, 4, 3, 2, 1, puis <i>Décollage !</i>",
        {"sortie": "5\n4\n3\n2\n1\nDécollage !", "code_contient": ["while"]}, 'n = 5 · while n > 0: print(n) puis n = n - 1 · print("Décollage !").', IP.FUSEE, ligne=X15, **K),
     E("e10", "Le score", "score = score + 1 ajoute 1 au score.",
       "Écris la bonne réponse.", "quiz", {"items": [CH("score = 0, puis 5 bonnes réponses. Score ?"), CH("score = 3 ; score = score + 1 ; score = score + 1 ; print(score)")]},
       {"reponses": [["5"], ["5"]]}, "5 · 3 + 1 + 1 = 5.", IP.SCORE, ligne=X16, **K),
     E("e11", "Vrai ou faux ?", "Tout ce qu'on a appris au niveau 3.", "Vrai ou faux ?", "vraifaux",
       {"items": ["print sert à afficher un message.", "= compare deux nombres.", "Après if et else, on met les deux-points.", "while veut dire « tant que ».", "score = 0 se met au début du quiz."]},
       [True, False, True, True, True], "Vrai · Faux (== compare ; = remplit une boîte) · Vrai · Vrai · Vrai.", IMG["vrai"], ligne=X16, **K),
     PY("e12", "Mon mini-quiz", "score = 0 au début ; pour chaque question : input puis if ; à la fin : print du score.",
        "Fais un quiz de <b>2 questions</b> (sujet libre) avec un <b>score</b> affiché à la fin.",
        {"code_contient": ["score = 0", "score = score + 1", "input("], "contient": ["score"]},
        'score = 0 · r = input("…") · if r == "…": score = score + 1 · (2e question pareil) · print("Score :", score, "/ 2").', IMG["quiz"], lignes=10, ligne=X16, **K),
    ]
    S((3, 1, "e2"), 'prenom = "Lova"\nage = 10\nprint(prenom, age)')
    S((3, 1, "e5"), "print(8 * 50)")
    S((3, 1, "e6"), 'mdp = "soleil"\nif mdp == "soleil":\n    print("Bienvenue")\nelse:\n    print("Refusé")')
    S((3, 1, "e8"), 'for i in range(1, 11):\n    print(2, "x", i, "=", 2 * i)')
    S((3, 1, "e9"), 'n = 5\nwhile n > 0:\n    print(n)\n    n = n - 1\nprint("Décollage !")')
    S((3, 1, "e12"), 'score = 0\nr = input("2 + 3 ? ")\nif r == "5":\n    score = score + 1\nr = input("10 - 4 ? ")\nif r == "6":\n    score = score + 1\nprint("Score :", score, "/ 2")', ["5", "6"])
    return ex


DEVOIRS = [   # (clé, id, titre, court, semaine, intro, examen, exercices)
 ((1, 0), "n3-controle-entrainement-1", "Contrôle d'entraînement 1 · Python : séances 13 et 14", "🏋️ Contrôle 1 · entraînement", "Semaine du 20 janvier 2027", INTRO_ENTR, False, lambda: controle1(False)),
 ((1, 1), "n3-controle-1", "Contrôle 1 · Python : séances 13 et 14", "✅ Contrôle 1", "Semaine du 20 janvier 2027", INTRO_CTRL, True, lambda: controle1(True)),
 ((2, 0), "n3-controle-entrainement-2", "Contrôle d'entraînement 2 · Python : séances 15 et 16", "🏋️ Contrôle 2 · entraînement", "Semaine du 10 février 2027", INTRO_ENTR, False, lambda: controle2(False)),
 ((2, 1), "n3-controle-2", "Contrôle 2 · Python : séances 15 et 16", "✅ Contrôle 2", "Semaine du 10 février 2027", INTRO_CTRL, True, lambda: controle2(True)),
 ((3, 1), "n3-examen-1", "Examen niveau 3 · Python : séances 13 à 16", "🎓 Examen", "Semaine du 24 février 2027", INTRO_EXAM, True, examen),
]


def run(code, ent):
    r = subprocess.run([sys.executable, "-c", "import builtins\n_e=" + repr(list(ent)) + "\ndef _i(q=''):\n    v=_e.pop(0); print(q + v); return v\nbuiltins.input=_i\n" + code],
                       capture_output=True, text=True, timeout=10)
    assert r.returncode == 0, (code, r.stderr)
    return r.stdout


def verifier(cle, d):
    """Chaque exercice doit avoir 20/20 avec la bonne réponse."""
    from correction import corriger
    for x in d["exercices"]:
        t_, sol = x["type"], x["solution"]
        if t_ == "python":
            code, ent = SOL[(cle[0], cle[1], x["id"])]
            rep = {"code": code, "sortie": run(code, ent)}
        elif t_ == "quiz":
            rep = [a[0] if isinstance(a, list) else a for a in sol["reponses"]]
        elif t_ == "trous":
            rep = [a[0] for a in sol["reponses"]]
        elif t_ == "ordre":
            rep = {it: i + 1 for i, it in enumerate(sol["ordre"])}
        else:
            rep = sol
        n = corriger(x, rep)
        assert n == 20, (d["id"], x["id"], t_, n)


if __name__ == "__main__":
    for cle, did, titre, court, semaine, intro, exam, fabrique in DEVOIRS:
        ex = fabrique()
        badge = {"n3-controle-entrainement-1": "🏋️", "n3-controle-1": "C1", "n3-controle-entrainement-2": "🏋️", "n3-controle-2": "C2", "n3-examen-1": "🎓"}[did]
        d = {"id": did, "niveau": 3, "semaine": semaine, "titre": titre, "court": court, "badge": badge, "intro": intro, "version": VERSION, "exercices": ex}
        if exam:
            d["examen"] = True
        lignes = {}
        for x in ex:
            if exam:
                lignes.setdefault(x["bulletin"], 0)
                lignes[x["bulletin"]] += 1
        assert not exam or (len(lignes) == 4 and all(x["bareme"] == 5 for x in ex)), did
        verifier(cle, d)
        with open(os.path.join(ICI, "devoirs", f"{did}.json"), "w", encoding="utf-8") as f:
            json.dump(d, f, ensure_ascii=False, indent=1)
        print(f"{did:28} {len(ex):2} exercices · {'contrôle/examen (note à la fin)' if exam else 'entraînement (note tout de suite)'} · 20/20 ✔")
