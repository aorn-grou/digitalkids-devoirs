"""Crée devoirs/n1-devoir-4.json et devoirs/n2-devoir-4.json (devoir n°4, semaine du 22 décembre 2026).
Mêmes leçons que les devoirs 1 et 2, exercices nouveaux. Le champ « papier » sert à la version imprimée (sans écran)."""
import itertools, json, os
from collections import deque
ICI = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEMAINE = "Semaine du 8 décembre 2026"
INTRO = "Lis la petite leçon, fais l'exercice, puis clique sur <b>Valider</b>. Attention : après « Valider », tu ne peux plus changer ta réponse."

def E(i, titre, lecon, consigne, type_, data, solution, corrige, papier=None, **k):
    e = {"id": i, "titre": titre, "lecon": f"<p>{lecon}</p>", "consigne": consigne, "type": type_, "data": data, "solution": solution, "corrige": corrige}
    if papier: e["papier"] = papier
    e.update(k)
    return e
choix = lambda q, o: {"kind": "choix", "q": q, "options": o}
champ = lambda q, **k: dict({"kind": "champ", "q": q}, **k)

# ---------------- vérifications automatiques
def verifier_cadenas():
    indices = [("184", 1, 0), ("426", 0, 0), ("539", 0, 2), ("903", 0, 1), ("310", 1, 0)]
    sols = []
    for c in itertools.permutations("0123456789", 3):
        c = "".join(c)
        if all(sum(a == b for a, b in zip(c, g)) == bp and sum(x in c for x in g) - sum(a == b for a, b in zip(c, g)) == mp for g, bp, mp in indices):
            sols.append(c)
    assert sols == ["385"], sols
def verifier_mastermind():
    cols = ["Rouge", "Bleu", "Vert", "Jaune"]
    essais = [(["Rouge", "Vert", "Bleu"], 1, 1), (["Rouge", "Jaune", "Bleu"], 1, 2), (["Bleu", "Rouge", "Vert"], 1, 1)]
    sols = [c for c in itertools.permutations(cols, 3) if all(sum(a == b for a, b in zip(c, g)) == bp and len(set(c) & set(g)) - sum(a == b for a, b in zip(c, g)) == mp for g, bp, mp in essais)]
    assert sols == [("Jaune", "Rouge", "Bleu")], sols
def verifier_chemin(g):
    R = [(i, j) for i, r in enumerate(g) for j, x in enumerate(r) if x == "R"][0]
    f, vu = deque([R]), {R}
    while f:
        i, j = f.popleft()
        if g[i][j] == "D": return True
        for a, b in ((i+1, j), (i-1, j), (i, j+1), (i, j-1)):
            if 0 <= a < len(g) and 0 <= b < len(g[0]) and g[a][b] != "#" and (a, b) not in vu: vu.add((a, b)); f.append((a, b))
    raise AssertionError("pas de chemin")

SEMAINE = "Semaine du 22 décembre 2026"

N1 = [
 E("e1", "Majeurs et annulaires", "Sur la rangée de repos : les <b>majeurs</b> (grands doigts du milieu) sur D et K, les <b>annulaires</b> (doigts de la bague) sur S et L.",
   "Pour chaque touche, choisis le doigt qui la tape.", "relier",
   {"gauche": ["K", "S", "D", "L"], "droite": ["majeur gauche", "majeur droit", "annulaire gauche", "annulaire droit"]},
   {"K": "majeur droit", "S": "annulaire gauche", "D": "majeur gauche", "L": "annulaire droit"},
   "K → majeur droit · S → annulaire gauche · D → majeur gauche · L → annulaire droit."),
 E("e2", "Les prénoms de ma famille", "Un prénom commence toujours par une <b>majuscule</b> : je garde <kbd>Maj</kbd> appuyée et je tape la première lettre. <kbd>Entrée</kbd> pour aller à la ligne.",
   "Écris le prénom de 4 personnes de ta famille, un par ligne, chacun avec une majuscule au début.", "texte",
   {"lignes": 5, "placeholder": "Hery\nFara\n…"}, {"regle": "majuscules", "min": 4},
   "4 prénoms qui commencent par une majuscule, un par ligne (Maj + première lettre) : 5 points par prénom."),
 E("e3", "Les accents", "Sur le clavier AZERTY, sans Maj : <b>é</b> = touche 2 · <b>è</b> = touche 7 · <b>ç</b> = touche 9 · <b>à</b> = touche 0.",
   "Complète avec é, è, à ou ç, puis écris le bon chiffre.", "trous",
   {"texte": "une r[]gle · je vais [] l'école · un ma[]on · du th[] · mon p[]re<br>Pour taper é, j'appuie sur la touche [] · pour ç, sur la touche []"},
   {"reponses": [["è"], ["à"], ["ç"], ["é"], ["è"], ["2"], ["9"]], "strict": True},
   "une règle · je vais à l'école · un maçon · du thé · mon père · é = touche 2 · ç = touche 9."),
 E("e4", "Les boutons de la fenêtre", "<b>□</b> agrandit la fenêtre, et un 2e clic sur □ la remet en petit. <b>—</b> la réduit dans la barre du bas ; un clic sur son icône en bas la fait revenir. <b>✕</b> la ferme.",
   "Fais les 5 actions dans l'ordre : 1. agrandis · 2. remets-la en petit (□ encore) · 3. réduis · 4. fais-la revenir en cliquant en bas · 5. ferme-la.", "fenetre",
   {"etapes": ["agrandir", "retrecir", "reduire", "restaurer", "fermer"]}, {"etapes": ["agrandir", "retrecir", "reduire", "restaurer", "fermer"]},
   "□ agrandir · □ encore = remettre en petit · — réduire · clic dans la barre = revenir · ✕ fermer : 4 points par étape.",
   papier="Dessine les 3 boutons en haut à droite d'une fenêtre (— □ ✕) et écris sous chacun : réduire, agrandir ou fermer."),
 E("e5", "Vrai ou faux ?", "<b>Ctrl + V</b> colle. <b>Ctrl + Z</b> annule la dernière action. On ouvre un dossier avec un <b>double-clic</b>. Un dossier sert à <b>ranger</b> des fichiers.",
   "Vrai ou faux ?", "vraifaux",
   {"items": ["Ctrl + V sert à coller.", "La souris sert à écrire des lettres.", "Un double-clic ouvre un dossier.", "Ctrl + Z sert à éteindre l'ordinateur.", "On peut ranger un fichier dans un dossier."]},
   [True, False, True, False, True], "Vrai · Faux (on écrit avec le clavier) · Vrai · Faux (Ctrl + Z annule) · Vrai."),
 E("e6", "Le dossier Histoires", "Pour créer un dossier : je vais dans le bon dossier (double-clic pour entrer), puis <b>Nouveau dossier</b>, j'écris son nom.",
   "Dans l'ordinateur ci-dessous, va dans <b>Mon dossier → Textes</b> et crée un dossier <b>Histoires</b>.", "dossiers",
   {"arbre": {"Bureau": {"Mon dossier": {"Images": {"plage.png": None}, "Textes": {"poeme.txt": None}, "Exercices": {}}}}, "corbeille": {}},
   {"buts": [{"existe": "Bureau/Mon dossier/Textes/Histoires", "dossier": True}]},
   "Bureau → Mon dossier → Textes → Nouveau dossier → Histoires.",
   papier="Dessine l'arbre : Bureau → Mon dossier → Textes → Histoires (dessine un 📁 pour chaque dossier)."),
 E("e7", "Le bon nom de fichier", "Un bon nom est <b>court</b>, dit <b>ce qu'il y a dedans</b>, sans espace (on met un tiret) : <i>photo-classe</i>.",
   "Range chaque nom : bon nom ou mauvais nom ?", "classer",
   {"categories": ["Bon nom", "Mauvais nom"], "items": ["devoir-maths", "zzz", "anniversaire-maman", "Sans titre 2", "dessin-maison", "mon fichier final final"]},
   {"devoir-maths": "Bon nom", "zzz": "Mauvais nom", "anniversaire-maman": "Bon nom", "Sans titre 2": "Mauvais nom", "dessin-maison": "Bon nom", "mon fichier final final": "Mauvais nom"},
   "Bons noms : devoir-maths, anniversaire-maman, dessin-maison. Mauvais : zzz, Sans titre 2, mon fichier final final (ne disent pas ce qu'il y a dedans, avec des espaces)."),
 E("e8", "Je range et je répare", "<b>Renommer</b> : choisir le fichier puis Renommer. <b>Déplacer</b> : Déplacer vers… <b>Supprimer</b> : le fichier va dans la Corbeille. <b>Restaurer</b> : il revient à sa place.",
   "1. Déplace <b>chat.png</b> de <b>Exercices</b> vers <b>Images</b>. 2. Renomme <b>brouillon.txt</b> en <b>conte.txt</b>. 3. Le fichier <b>fleur.png</b> a été supprimé par erreur : récupère-le depuis la Corbeille.", "dossiers",
   {"arbre": {"Bureau": {"Mon dossier": {"Images": {}, "Textes": {"brouillon.txt": None}, "Exercices": {"chat.png": None}}}}, "corbeille": {"fleur.png": "Bureau/Mon dossier/Images"}},
   {"buts": [{"existe": "Bureau/Mon dossier/Images/chat.png"}, {"absent": "Bureau/Mon dossier/Exercices/chat.png"}, {"existe": "Bureau/Mon dossier/Textes/conte.txt"}, {"existe": "Bureau/Mon dossier/Images/fleur.png"}]},
   "chat.png → Déplacer vers → Images · brouillon.txt → Renommer → conte · Corbeille → fleur.png → Restaurer.",
   papier="Écris la bonne action : 1) chat.png va dans Images → ………………… 2) brouillon devient conte → ………………… 3) fleur revient de la Corbeille → …………………"),
 E("e9", "Les raccourcis", "<kbd>Ctrl</kbd>+<kbd>A</kbd> tout sélectionner · <kbd>Ctrl</kbd>+<kbd>C</kbd> copier · <kbd>Ctrl</kbd>+<kbd>X</kbd> couper · <kbd>Ctrl</kbd>+<kbd>V</kbd> coller · <kbd>Ctrl</kbd>+<kbd>S</kbd> enregistrer · <kbd>Ctrl</kbd>+<kbd>Z</kbd> annuler.",
   "Écris la bonne lettre.", "trous",
   {"texte": "Pour annuler : Ctrl + [] · pour couper : Ctrl + [] · pour enregistrer : Ctrl + []<br>Pour copier : Ctrl + [] · pour tout sélectionner : Ctrl + []"},
   {"reponses": [["z"], ["x"], ["s"], ["c"], ["a"]], "strict": False}, "Z annuler · X couper · S enregistrer · C copier · A tout sélectionner."),
 E("e10", "Mon affiche « JOYEUX NOËL »", "Une bonne affiche se comprend en 3 secondes : un <b>grand titre</b> (taille 28 ou plus, en gras), une <b>image</b>, <b>peu de mots</b> et un titre <b>centré</b>.",
   "Fabrique ton affiche « JOYEUX NOËL » avec les boutons, puis valide. Regarde l'aperçu à droite.", "affiche",
   {"titre": "JOYEUX NOËL"}, {"regles": ["grand_titre", "image", "peu_de_mots", "centre"]},
   "Grand titre en gras (28 ou plus) · une image · 1 ou 2 phrases courtes · titre centré : 5 points par règle.",
   papier="Dessine ton affiche dans le cadre : grand titre « JOYEUX NOËL » au milieu, un dessin, une phrase courte."),
 E("e11", "Test de vitesse (2 minutes)", "On tape avec les <b>bons doigts</b>, <b>sans regarder</b> le clavier. D'abord bien taper, ensuite taper vite.",
   "Clique sur <b>Commencer</b>, puis recopie le texte le plus de fois possible pendant 2 minutes, sans faute.", "frappe",
   {"texte": "Le zébu tire la charrette. Les enfants jouent au ballon dans la cour.", "duree": 120}, {"mots_cible": 20},
   "La note compte les mots bien tapés : 20 mots justes ou plus en 2 minutes = 20/20.",
   papier="Recopie la phrase 2 fois, le plus proprement possible : « Le zébu tire la charrette. Les enfants jouent au ballon dans la cour. »"),
]

GRILLE5 = [["D", "", "", "#", ""], ["#", "#", "", "#", ""], ["", "", "", "", ""], ["", "#", "#", "#", ""], ["", "", "", "", "R"]]
N2 = [
 E("e1", "Trouve la suite", "Une <b>suite</b> suit une règle. Je regarde ce qui change d'un nombre à l'autre : +3, ×3, −5…",
   "Trouve ce qui vient ensuite.", "quiz",
   {"items": [champ("3, 6, 9, 12, …"), champ("1, 3, 9, 27, …"), champ("50, 45, 40, …"), choix("■ ■ ● ■ ■ ● ■ ■ … : qu'est-ce qui vient ensuite ?", ["■", "●", "▲"])]},
   {"reponses": [["15"], ["81"], ["35"], 1]}, "15 (+3) · 81 (×3) · 35 (−5) · ● (le motif ■ ■ ● recommence)."),
 E("e2", "L'intrus", "Un <b>intrus</b> n'a pas le même point commun que les autres. Je cherche d'abord la règle du groupe.",
   "Trouve l'intrus.", "quiz",
   {"items": [choix("a) carotte · mangue · banane · ananas", ["carotte", "mangue", "banane", "ananas"]),
              choix("b) 4 · 10 · 15 · 22", ["4", "10", "15", "22"]),
              choix("c) clavier · souris · écran · cahier", ["clavier", "souris", "écran", "cahier"])]},
   {"reponses": [0, 2, 3]}, "carotte (un légume, pas un fruit) · 15 (impair, les autres sont pairs) · cahier (pas une partie de l'ordinateur)."),
 E("e3", "Pair ou impair ?", "Un nombre est <b>pair</b> s'il se termine par <b>0, 2, 4, 6 ou 8</b>. Sinon il est <b>impair</b>.",
   "Range chaque nombre.", "classer",
   {"categories": ["Pair", "Impair"], "items": ["21", "48", "13", "50", "66", "37"]},
   {"21": "Impair", "48": "Pair", "13": "Impair", "50": "Pair", "66": "Pair", "37": "Impair"},
   "Pairs : 48, 50, 66. Impairs : 21, 13, 37."),
 E("e4", "Mon affiche « MON ANIMAL PRÉFÉRÉ »", "Une bonne affiche : un <b>grand titre</b> (28 ou plus, en gras), une <b>image</b>, <b>peu de mots</b>, un titre <b>centré</b>.",
   "Fabrique ton affiche « MON ANIMAL PRÉFÉRÉ », puis valide.", "affiche",
   {"titre": "MON ANIMAL PRÉFÉRÉ"}, {"regles": ["grand_titre", "image", "peu_de_mots", "centre"]},
   "Grand titre en gras (28 ou plus) · une image · 1 ou 2 phrases courtes · titre centré : 5 points par règle.",
   papier="Dessine ton affiche dans le cadre : grand titre au milieu, un dessin de ton animal, une phrase courte."),
 E("e5", "Le grand labyrinthe", "Le robot fait <b>exactement</b> ce qu'on lui dit, une flèche après l'autre. Je prépare tout le chemin avant de lancer.",
   "Clique sur les flèches pour amener le robot R jusqu'au drapeau D sans toucher les murs, puis lance.", "chemin",
   {"grille": GRILLE5}, {"grille": GRILLE5},
   "Un chemin juste : ↑ ↑ ← ← ↑ ↑ ← ← (haut ×2, gauche ×2, haut ×2, gauche ×2).",
   papier="Dessine le chemin du robot R jusqu'au drapeau D avec des flèches (→ ↓ ← ↑), sans passer par les cases noires."),
 E("e6", "Le cadenas", "« <b>bien placé</b> » = bon chiffre à la bonne place · « <b>mal placé</b> » = le chiffre est dans le code, mais ailleurs · « <b>rien</b> » = ces chiffres ne sont pas dans le code.",
   "Trouve le code du cadenas grâce aux indices.", "quiz",
   {"html": "<table class='mini'><tr><th>Code</th><th>Indice</th></tr><tr><td>3 4 1</td><td>rien n'est bon</td></tr><tr><td>4 2 8</td><td>1 chiffre bien placé</td></tr><tr><td>1 5 2</td><td>1 chiffre bon mais mal placé</td></tr><tr><td>5 6 7</td><td>2 chiffres bons mais mal placés</td></tr><tr><td>6 8 2</td><td>2 chiffres bons mais mal placés</td></tr></table>",
    "items": [champ("Le code est :", placeholder="3 chiffres")]},
   {"reponses": [["726"]]}, "7 2 6. 3, 4, 1 ne sont pas dans le code. 1 5 2 : 5 n'est pas dans le code (sinon 5 6 7 aurait 5 mal placé et 6 ou 7 en trop), donc 2 est dans le code, pas à la fin ; 4 2 8 : 2 est bien placé au milieu, 8 n'y est pas. 6 8 2 : 6 est dans le code, pas au début ; 5 6 7 : 6 et 7 mal placés, donc 6 à la fin et 7 au début."),
 E("e7", "Le Mastermind", "● = bonne couleur <b>bien placée</b> · ○ = bonne couleur <b>mal placée</b>. On compare les essais pour éliminer des couleurs.",
   "Code de 3 couleurs parmi Rouge, Bleu, Vert, Jaune (pas deux fois la même). Essai 1 : Rouge – Bleu – Vert → ● ○. Essai 2 : Rouge – Bleu – Jaune → ● ●. Essai 3 : Rouge – Vert – Jaune → ● ○. Choisis les 3 couleurs du code.", "quiz",
   {"items": [choix("1re couleur", ["Rouge", "Bleu", "Vert", "Jaune"]), choix("2e couleur", ["Rouge", "Bleu", "Vert", "Jaune"]), choix("3e couleur", ["Rouge", "Bleu", "Vert", "Jaune"])]},
   {"reponses": [2, 1, 3]}, "Vert – Bleu – Jaune. Essai 2 : 2 couleurs bien placées. Si Rouge était au début, l'essai 3 aurait Rouge bien placé + Jaune ou Vert en plus : ça ne marche pas, donc Bleu (au milieu) et Jaune (à la fin) sont bien placés, et Rouge n'est pas dans le code. Essais 1 et 3 : Vert est mal placé, donc Vert est au début."),
 E("e8", "Le Tangram", "Le <b>Tangram</b> a <b>7 pièces</b> : 2 grands triangles, 1 moyen, 2 petits, 1 carré et 1 parallélogramme.",
   "Réponds aux 3 questions.", "quiz",
   {"items": [choix("Combien de pièces en tout ?", ["5", "7", "9"]), choix("Combien de carrés ?", ["1", "2", "3"]), choix("Combien de petits triangles ?", ["1", "2", "3"])]},
   {"reponses": [1, 0, 1]}, "7 pièces · 1 carré · 2 petits triangles.", pratique={"texte": "S'entraîner au Tangram", "url": "https://www.logicieleducatif.fr/jeu/tangram-en-ligne"}),
 E("e9", "Morpion : bloque !", "Avant de jouer : <b>1) puis-je gagner ?</b> <b>2) dois-je bloquer ?</b> Si l'adversaire a déjà 2 pions alignés, je bloque la 3e case.",
   "C'est à X de jouer. Les O vont gagner : clique sur la case qui les bloque.", "grille_clic",
   {"plateau": [["O", "X", ""], ["O", "", ""], ["", "", "X"]], "cols": "ABC", "rows": "123", "pion": "X"}, {"cases": ["A3"]},
   "A3 : sinon les O gagnent avec la colonne A1 – A2 – A3."),
 E("e10", "Les coordonnées", "Pour lire une case, on donne <b>la lettre de la colonne</b>, puis <b>le chiffre de la ligne</b> : B3, E1…",
   "Écris la case de chaque étoile.", "quiz",
   {"html": "<table class='gridtab'><tr><th></th><th>A</th><th>B</th><th>C</th><th>D</th><th>E</th></tr><tr><th>1</th><td></td><td>★</td><td></td><td></td><td></td></tr><tr><th>2</th><td></td><td></td><td></td><td>★</td><td></td></tr><tr><th>3</th><td>★</td><td></td><td></td><td></td><td></td></tr></table>",
    "items": [champ("Étoile de la ligne 1"), champ("Étoile de la ligne 2"), champ("Étoile de la ligne 3")]},
   {"reponses": [["b1"], ["d2"], ["a3"]]}, "B1 · D2 · A3."),
 E("e11", "Remets dans l'ordre", "Un <b>algorithme</b> est une suite d'instructions dans le <b>bon ordre</b>, comme une recette.",
   "Remets les étapes pour planter un arbre (1 = la première).", "ordre",
   {"items": ["arroser", "creuser un trou", "reboucher le trou avec la terre", "mettre la graine dans le trou"]},
   {"ordre": ["creuser un trou", "mettre la graine dans le trou", "reboucher le trou avec la terre", "arroser"]}, "1 creuser · 2 mettre la graine · 3 reboucher · 4 arroser."),
 E("e12", "Calcule la boucle", "Une <b>boucle</b> répète les blocs qui sont dedans : <span class=\"blk ct\">répéter 3 fois</span> <span class=\"blk mv\">avancer de 10 pas</span> = 3 × 10 = 30 pas.",
   "Calcule.", "quiz",
   {"items": [champ("répéter 8 fois · avancer de 5 pas → combien de pas ?"), champ("le score part de 10 · répéter 5 fois · ajouter 3 à score → le score devient ?"),
              choix("répéter 4 fois · avancer de 100 pas · tourner de 90 degrés → le chat dessine…", ["un carré", "un triangle", "un cercle"])]},
   {"reponses": [["40"], ["25"], 0]}, "40 pas · score 25 (10 + 5 × 3) · un carré."),
 E("e13", "Si… alors… sinon", "Un programme peut <b>choisir</b> : <b>SI</b> c'est vrai, <b>ALORS</b> il fait ceci, <b>SINON</b> il fait cela.",
   "Réponds aux 2 questions.", "quiz",
   {"items": [choix("SI il fait nuit ALORS j'allume la lampe SINON j'ouvre les rideaux. Il fait jour, je…", ["allume la lampe", "ouvre les rideaux", "vais dormir"]),
              choix("si score > 5 alors dire Bravo ! sinon dire Encore ! Le score est 8. Le chat dit :", ["Bravo !", "Encore !", "rien"])]},
   {"reponses": [1, 0]}, "j'ouvre les rideaux (il ne fait pas nuit : c'est le « sinon ») · « Bravo ! » (8 est plus grand que 5)."),
 E("e14", "Le chat qui marche", "<span class=\"blk ct\">répéter 10 fois</span> répète les blocs qui sont <b>dedans</b>. <span class=\"blk mv\">avancer de 10 pas</span> fait marcher le chat. <span class=\"blk ct\">attendre</span> laisse le temps de voir.",
   "Programme le chat : <b>quand 🏁 est cliqué</b> → <b>répéter 10 fois</b> et, dedans : <b>avancer de 10 pas</b> puis <b>attendre 0.2 secondes</b> → après la boucle : <b>dire J'ai fini !</b>. Glisse les blocs dans le bloc répéter, change les nombres, puis clique sur 🏁 !", "scratch",
   {"cible": "Chat", "sprites": [{"nom": "Chat", "emoji": "🐱", "emoji2": "😺", "x": -120, "y": 0, "taille": 60}],
    "palette": ["drapeau", "repeter", "avancer", "attendre", "dire", "taille"],
    "aide": "Pour changer un nombre ou un mot, clique dans la case blanche du bloc et écris. Glisse un bloc à l'intérieur de « répéter »."},
   {"programme": [["drapeau", 0], ["repeter", 0, ["10"]], ["avancer", 1, ["10"]], ["attendre", 1, ["0.2"]], ["dire", 0, ["J'ai fini !"]]]},
   "quand 🏁 est cliqué → répéter 10 fois { avancer de 10 pas → attendre 0.2 secondes } → dire J'ai fini !",
   papier="Numérote les blocs dans le bon ordre : ( ) dire J'ai fini ! · ( ) avancer de 10 pas · ( ) quand 🏁 est cliqué · ( ) attendre 0.2 secondes · ( ) répéter 10 fois",
   pratique={"texte": "Faire le vrai jeu dans Scratch", "url": "https://scratch.mit.edu/projects/editor"}),
 E("e15", "La famille des blocs", "Chaque couleur est une famille : <b>jaune</b> = Événements · <b>orange</b> = Contrôle · <b>bleu</b> = Mouvement · <b>violet</b> = Apparence · <b>orange foncé</b> = Variables.",
   "Pour chaque bloc, choisis sa famille.", "relier",
   {"gauche": ["répéter 10 fois", "avancer de 10 pas", "ajouter 1 à score", "dire Bonjour !", "quand ce sprite est cliqué"],
    "droite": ["Mouvement", "Apparence", "Événements", "Contrôle", "Variables"], "couleurs": ["ct", "mv", "vr", "lk", "ev"]},
   {"répéter 10 fois": "Contrôle", "avancer de 10 pas": "Mouvement", "ajouter 1 à score": "Variables", "dire Bonjour !": "Apparence", "quand ce sprite est cliqué": "Événements"},
   "répéter → Contrôle · avancer → Mouvement · ajouter à score → Variables · dire → Apparence · quand ce sprite est cliqué → Événements."),
]

# vérifications des énigmes de ce devoir
def fb(c, g):
    b = sum(x == y for x, y in zip(c, g)); return b, len(set(c) & set(g)) - b
cad = [("341", (0, 0)), ("428", (1, 0)), ("152", (0, 1)), ("567", (0, 2)), ("682", (0, 2))]
assert ["".join(c) for c in itertools.permutations("0123456789", 3) if all(fb("".join(c), g) == r for g, r in cad)] == ["726"]
cols = ["Rouge", "Bleu", "Vert", "Jaune"]
mm = [(("Rouge", "Bleu", "Vert"), (1, 1)), (("Rouge", "Bleu", "Jaune"), (2, 0)), (("Rouge", "Vert", "Jaune"), (1, 1))]
assert [c for c in itertools.permutations(cols, 3) if all(fb(c, g) == r for g, r in mm)] == [("Vert", "Bleu", "Jaune")]
verifier_chemin(GRILLE5)
# le chemin du corrigé : ↑ ↑ ← ← ↑ ↑ ← ←
i, j = 4, 4
for di, dj in [(-1, 0)] * 2 + [(0, -1)] * 2 + [(-1, 0)] * 2 + [(0, -1)] * 2:
    i, j = i + di, j + dj; assert GRILLE5[i][j] != "#"
assert GRILLE5[i][j] == "D"

for n, titre, ex in ((1, "Devoir niveau 1 · Clavier, souris, dossiers et Writer (n°4)", N1), (2, "Devoir niveau 2 · Logique, algorithmes et Scratch (n°4)", N2)):
    d = {"id": f"n{n}-devoir-4", "niveau": n, "semaine": SEMAINE, "titre": titre, "intro": INTRO, "version": 1, "exercices": ex}
    with open(os.path.join(ICI, "devoirs", f"n{n}-devoir-4.json"), "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
print("ok", len(N1), len(N2))
