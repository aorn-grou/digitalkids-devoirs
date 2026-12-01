"""Crée devoirs/n1-devoir-2.json et devoirs/n2-devoir-2.json (devoir n°2, semaine du 1er décembre 2026).
Mêmes leçons que le devoir 1, exercices nouveaux. Le champ « papier » sert à la version imprimée (sans écran)."""
import itertools, json, os
from collections import deque
ICI = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEMAINE = "Semaine du 1er décembre 2026"
INTRO = "Lis la petite leçon, fais l'exercice, puis clique sur <b>Valider</b>. Attention : après « Valider », tu ne peux plus changer ta réponse."

def E(i, titre, lecon, consigne, type_, data, solution, corrige, papier=None, **k):
    e = {"id": i, "titre": titre, "lecon": f"<p>{lecon}</p>", "consigne": consigne, "type": type_, "data": data, "solution": solution, "corrige": corrige}
    if papier: e["papier"] = papier
    e.update(k)
    return e
choix = lambda q, o: {"kind": "choix", "q": q, "options": o}
champ = lambda q, **k: dict({"kind": "champ", "q": q}, **k)

N1 = [
 E("e1", "Les doigts du milieu", "Sur la rangée de repos : <b>auriculaires</b> sur Q et M, <b>annulaires</b> sur S et L, <b>majeurs</b> sur D et K, <b>index</b> sur F et J.",
   "Pour chaque touche, choisis le doigt qui la tape.", "relier",
   {"gauche": ["D", "K", "S", "L"], "droite": ["majeur gauche", "majeur droit", "annulaire gauche", "annulaire droit"]},
   {"D": "majeur gauche", "K": "majeur droit", "S": "annulaire gauche", "L": "annulaire droit"},
   "D → majeur gauche · K → majeur droit · S → annulaire gauche · L → annulaire droit."),
 E("e2", "Mes amis en majuscules", "Un prénom commence toujours par une <b>majuscule</b> : je garde <kbd>Maj</kbd> appuyée et je tape la première lettre. <kbd>Entrée</kbd> pour aller à la ligne.",
   "Écris les prénoms de 4 amis, un par ligne, chacun avec une majuscule au début.", "texte",
   {"lignes": 5, "placeholder": "Hery\nMialy\n…"}, {"regle": "majuscules", "min": 4},
   "4 prénoms qui commencent par une majuscule, un par ligne (Maj + première lettre) : 5 points par prénom.",
   papier="Écris 4 prénoms d'amis, un par ligne, avec une majuscule au début."),
 E("e3", "Les accents", "Sur le clavier AZERTY, sans Maj : <b>é</b> = touche 2 · <b>è</b> = touche 7 · <b>ç</b> = touche 9 · <b>à</b> = touche 0.",
   "Complète avec é, è, à ou ç, puis écris le bon chiffre.", "trous",
   {"texte": "une []toile · une r[]gle · un gla[]on · il va [] l'école · mon p[]re<br>Pour taper é, j'appuie sur la touche [] · pour ç, sur la touche []"},
   {"reponses": [["é"], ["è"], ["ç"], ["à"], ["è"], ["2"], ["9"]], "strict": True},
   "une étoile · une règle · un glaçon · il va à l'école · mon père · é = touche 2 · ç = touche 9."),
 E("e4", "Je joue avec la fenêtre", "<b>□</b> agrandit la fenêtre (plein écran) et, si je clique encore, la remet en petit. <b>—</b> la réduit dans la barre du bas. <b>✕</b> la ferme.",
   "Fais les 5 actions dans l'ordre : 1. agrandis · 2. remets-la en petit (□ encore) · 3. réduis-la · 4. fais-la revenir en cliquant en bas · 5. ferme-la.", "fenetre",
   {"etapes": ["agrandir", "retrecir", "reduire", "restaurer", "fermer"]}, {"etapes": ["agrandir", "retrecir", "reduire", "restaurer", "fermer"]},
   "□ agrandir · □ encore = remettre en petit · — réduire · clic dans la barre = revenir · ✕ fermer : 4 points par étape.",
   papier="Relie : □ → ………………… · — → ………………… · ✕ → ………………… (agrandir / réduire / fermer)"),
 E("e5", "Vrai ou faux ?", "<b>Ctrl + S</b> enregistre. La <b>Corbeille</b> garde les fichiers supprimés jusqu'à ce qu'on la vide. Un bon nom de fichier dit ce qu'il y a dedans.",
   "Vrai ou faux ?", "vraifaux",
   {"items": ["Le Bureau est l'écran de départ de l'ordinateur.", "Si je vide la Corbeille, je peux encore récupérer mes fichiers.", "Ctrl + Z annule ma dernière action.", "Un double-clic sert à ouvrir un dossier.", "« Document1 » est un très bon nom de fichier."]},
   [True, False, True, True, False], "Vrai · Faux (vidée = perdu) · Vrai · Vrai · Faux (le nom ne dit pas ce qu'il y a dedans)."),
 E("e6", "Le dossier Histoires", "Pour créer un dossier : je vais dans le bon dossier (double-clic pour entrer), puis <b>Nouveau dossier</b>, j'écris son nom.",
   "Dans l'ordinateur ci-dessous, va dans <b>Mon dossier → Textes</b> et crée un dossier <b>Histoires</b>.", "dossiers",
   {"arbre": {"Bureau": {"Mon dossier": {"Images": {"chat.png": None}, "Textes": {"poeme.txt": None}, "Exercices": {}}}}, "corbeille": {}},
   {"buts": [{"existe": "Bureau/Mon dossier/Textes/Histoires", "dossier": True}]},
   "Bureau → Mon dossier → Textes → Nouveau dossier → Histoires.",
   papier="Dessine l'arbre : Bureau → Mon dossier → Textes → Histoires (dessine un 📁 pour chaque dossier)."),
 E("e7", "Le bon nom de fichier", "Un bon nom est <b>court</b>, dit <b>ce qu'il y a dedans</b>, sans espace (on met un tiret) : <i>ma-recette</i>.",
   "Range chaque nom : bon nom ou mauvais nom ?", "classer",
   {"categories": ["Bon nom", "Mauvais nom"], "items": ["poeme-noel", "Sans titre 2", "photo-classe", "xxxxx", "devoir-francais", "mon fichier final ok"]},
   {"poeme-noel": "Bon nom", "Sans titre 2": "Mauvais nom", "photo-classe": "Bon nom", "xxxxx": "Mauvais nom", "devoir-francais": "Bon nom", "mon fichier final ok": "Mauvais nom"},
   "Bons noms : poeme-noel, photo-classe, devoir-francais. Mauvais : Sans titre 2, xxxxx, mon fichier final ok (trop long, avec des espaces)."),
 E("e8", "Je range et je répare", "<b>Renommer</b> : choisir le fichier puis Renommer. <b>Déplacer</b> : Déplacer vers… <b>Supprimer</b> : le fichier va dans la Corbeille. <b>Restaurer</b> : il revient à sa place.",
   "1. Déplace <b>chat.png</b> de <b>Textes</b> vers <b>Images</b>. 2. Renomme <b>doc1.txt</b> en <b>recette.txt</b>. 3. Le fichier <b>poeme.txt</b> a été supprimé par erreur : récupère-le depuis la Corbeille.", "dossiers",
   {"arbre": {"Bureau": {"Mon dossier": {"Images": {}, "Textes": {"chat.png": None, "doc1.txt": None}, "Exercices": {}}}}, "corbeille": {"poeme.txt": "Bureau/Mon dossier/Textes"}},
   {"buts": [{"existe": "Bureau/Mon dossier/Images/chat.png"}, {"absent": "Bureau/Mon dossier/Textes/chat.png"}, {"existe": "Bureau/Mon dossier/Textes/recette.txt"}, {"existe": "Bureau/Mon dossier/Textes/poeme.txt"}]},
   "chat.png → Déplacer vers → Images · doc1.txt → Renommer → recette · Corbeille → poeme.txt → Restaurer.",
   papier="Écris la bonne action : 1) chat.png va dans Images → ………………… 2) doc1 devient recette → ………………… 3) poeme revient de la Corbeille → …………………"),
 E("e9", "Les raccourcis", "<kbd>Ctrl</kbd>+<kbd>S</kbd> enregistrer · <kbd>Ctrl</kbd>+<kbd>O</kbd> ouvrir · <kbd>Ctrl</kbd>+<kbd>C</kbd> copier · <kbd>Ctrl</kbd>+<kbd>X</kbd> couper · <kbd>Ctrl</kbd>+<kbd>V</kbd> coller · <kbd>Ctrl</kbd>+<kbd>Z</kbd> annuler.",
   "Écris la bonne lettre.", "trous",
   {"texte": "Ctrl + [] = ouvrir · Ctrl + [] = couper · Ctrl + [] = enregistrer<br>Ctrl + [] = annuler · Ctrl + [] = coller"},
   {"reponses": [["o"], ["x"], ["s"], ["z"], ["v"]], "strict": False}, "O ouvrir · X couper · S enregistrer · Z annuler · V coller."),
 E("e10", "Mon affiche « MON ANIMAL PRÉFÉRÉ »", "Une bonne affiche se comprend en 3 secondes : un <b>grand titre</b> (taille 28 ou plus, en gras), une <b>image</b>, <b>peu de mots</b> et un titre <b>centré</b>.",
   "Fabrique ton affiche « MON ANIMAL PRÉFÉRÉ » avec les boutons, puis valide. Regarde l'aperçu à droite.", "affiche",
   {"titre": "MON ANIMAL PRÉFÉRÉ"}, {"regles": ["grand_titre", "image", "peu_de_mots", "centre"]},
   "Grand titre en gras (28 ou plus) · une image · 1 ou 2 phrases courtes · titre centré : 5 points par règle.",
   papier="Dessine ton affiche dans le cadre : grand titre au milieu, un dessin, une phrase courte."),
 E("e11", "Test de vitesse (2 minutes)", "On tape avec les <b>bons doigts</b>, <b>sans regarder</b> le clavier. D'abord bien taper, ensuite taper vite.",
   "Clique sur <b>Commencer</b>, puis recopie le texte le plus de fois possible pendant 2 minutes, sans faute.", "frappe",
   {"texte": "Le soleil se lève sur la colline. Les poules picorent le riz dans la cour.", "duree": 120}, {"mots_cible": 20},
   "La note compte les mots bien tapés : 20 mots justes ou plus en 2 minutes = 20/20.",
   papier="Recopie la phrase 2 fois, le plus proprement possible : « Le soleil se lève sur la colline. Les poules picorent le riz dans la cour. »"),
]

GRILLE5 = [["R", "", "#", "", ""], ["#", "", "#", "", "#"], ["", "", "", "", ""], ["", "#", "#", "#", ""], ["", "", "", "#", "D"]]
N2 = [
 E("e1", "Trouve la suite", "Une <b>suite</b> suit une règle. Je regarde ce qui change d'un nombre à l'autre : +4, ×2, −5…",
   "Trouve ce qui vient ensuite.", "quiz",
   {"items": [champ("4, 8, 12, 16, …"), champ("3, 6, 12, 24, …"), champ("50, 45, 40, …"), choix("■ ■ ● ■ ■ ● ■ … : qu'est-ce qui vient ensuite ?", ["■", "●", "▲"])]},
   {"reponses": [["20"], ["48"], ["35"], 0]}, "20 (+4) · 48 (×2) · 35 (−5) · ■ (après ■ vient encore ■, puis ●)."),
 E("e2", "L'intrus", "Un <b>intrus</b> n'a pas le même point commun que les autres. Je cherche d'abord la règle du groupe.",
   "Trouve l'intrus.", "quiz",
   {"items": [choix("a) carotte · marteau · tomate · chou", ["carotte", "marteau", "tomate", "chou"]),
              choix("b) 7 · 14 · 20 · 21", ["7", "14", "20", "21"]),
              choix("c) clavier · souris · écran · cahier", ["clavier", "souris", "écran", "cahier"])]},
   {"reponses": [1, 2, 3]}, "marteau (pas un légume) · 20 (pas dans la table de 7) · cahier (pas une partie de l'ordinateur)."),
 E("e3", "Multiple de 5 ?", "Un nombre est un <b>multiple de 5</b> s'il se termine par <b>0</b> ou par <b>5</b> : 10, 15, 20…",
   "Range chaque nombre.", "classer",
   {"categories": ["Multiple de 5", "Pas multiple de 5"], "items": ["15", "22", "40", "33", "10", "8"]},
   {"15": "Multiple de 5", "22": "Pas multiple de 5", "40": "Multiple de 5", "33": "Pas multiple de 5", "10": "Multiple de 5", "8": "Pas multiple de 5"},
   "Multiples de 5 : 15, 40, 10 (ils finissent par 0 ou 5). Pas multiples : 22, 33, 8."),
 E("e4", "Mon affiche « MA FÊTE PRÉFÉRÉE »", "Une bonne affiche : un <b>grand titre</b> (28 ou plus, en gras), une <b>image</b>, <b>peu de mots</b>, un titre <b>centré</b>.",
   "Fabrique ton affiche « MA FÊTE PRÉFÉRÉE », puis valide.", "affiche",
   {"titre": "MA FÊTE PRÉFÉRÉE"}, {"regles": ["grand_titre", "image", "peu_de_mots", "centre"]},
   "Grand titre en gras (28 ou plus) · une image · 1 ou 2 phrases courtes · titre centré : 5 points par règle.",
   papier="Dessine ton affiche dans le cadre : grand titre au milieu, un dessin, une phrase courte."),
 E("e5", "Le grand labyrinthe", "Le robot fait <b>exactement</b> ce qu'on lui dit, une flèche après l'autre. Je prépare tout le chemin avant de lancer.",
   "Clique sur les flèches pour amener le robot R jusqu'au drapeau D sans toucher les murs, puis lance.", "chemin",
   {"grille": GRILLE5}, {"grille": GRILLE5},
   "Un chemin juste : → ↓ ↓ → → → ↓ ↓ (droite, bas, bas, droite ×3, bas, bas).",
   papier="Dessine le chemin du robot R jusqu'au drapeau D avec des flèches (→ ↓ ← ↑), sans passer par les cases noires."),
 E("e6", "Le cadenas", "« <b>bien placé</b> » = bon chiffre à la bonne place · « <b>mal placé</b> » = le chiffre est dans le code, mais ailleurs · « <b>rien</b> » = ces chiffres ne sont pas dans le code.",
   "Trouve le code du cadenas grâce aux indices.", "quiz",
   {"html": "<table class='mini'><tr><th>Code</th><th>Indice</th></tr><tr><td>4 9 1</td><td>1 chiffre bien placé</td></tr><tr><td>5 3 8</td><td>rien n'est bon</td></tr><tr><td>7 4 6</td><td>2 chiffres bons mais mal placés</td></tr><tr><td>2 6 0</td><td>1 chiffre bon mais mal placé</td></tr><tr><td>1 2 9</td><td>1 chiffre bien placé</td></tr></table>",
    "items": [champ("Le code est :", placeholder="3 chiffres")]},
   {"reponses": [["427"]]}, "4 2 7. 5, 3, 8 ne sont pas dans le code ; 4 est bien placé (4 9 1) ; 2 est bien placé au milieu (1 2 9) ; 7 et 4 sont mal placés dans 7 4 6, donc 7 est à la fin."),
 E("e7", "Le Mastermind", "● = bonne couleur <b>bien placée</b> · ○ = bonne couleur <b>mal placée</b>. On compare les essais pour éliminer des couleurs.",
   "Code de 3 couleurs parmi Rouge, Bleu, Vert, Jaune (pas deux fois la même). Essai 1 : Vert – Jaune – Bleu → ● ○. Essai 2 : Vert – Bleu – Rouge → ● ● ○ … non : → ● ●. Choisis les 3 couleurs du code.", "quiz",
   {"items": [choix("1re couleur", ["Rouge", "Bleu", "Vert", "Jaune"]), choix("2e couleur", ["Rouge", "Bleu", "Vert", "Jaune"]), choix("3e couleur", ["Rouge", "Bleu", "Vert", "Jaune"])]},
   {"reponses": [2, 3, 0]}, "Vert – Jaune – Rouge."),
 E("e8", "Le Tangram", "Le <b>Tangram</b> a <b>7 pièces</b> : 2 grands triangles, 1 moyen, 2 petits, 1 carré et 1 parallélogramme.",
   "Réponds aux 3 questions.", "quiz",
   {"items": [choix("Combien de pièces en tout ?", ["5", "6", "7", "8"]), choix("Combien de petits triangles ?", ["1", "2", "3"]), choix("Combien de carrés ?", ["0", "1", "2"])]},
   {"reponses": [2, 1, 1]}, "7 pièces · 2 petits triangles · 1 carré.", pratique={"texte": "S'entraîner au Tangram", "url": "https://www.logicieleducatif.fr/jeu/tangram-en-ligne"}),
 E("e9", "Morpion : bloque !", "Avant de jouer : <b>1) puis-je gagner ?</b> <b>2) dois-je bloquer ?</b> Si l'adversaire a déjà 2 pions alignés, je bloque la 3e case.",
   "C'est à X de jouer. Les O vont gagner : clique sur la case qui les bloque.", "grille_clic",
   {"plateau": [["O", "X", ""], ["", "O", ""], ["X", "", ""]], "cols": "ABC", "rows": "123", "pion": "X"}, {"cases": ["C3"]},
   "C3 : sinon les O gagnent avec la diagonale A1 – B2 – C3."),
 E("e10", "Les coordonnées", "Pour lire une case, on donne <b>la lettre de la colonne</b>, puis <b>le chiffre de la ligne</b> : B3, E1…",
   "Écris la case de chaque étoile.", "quiz",
   {"html": "<table class='gridtab'><tr><th></th><th>A</th><th>B</th><th>C</th><th>D</th><th>E</th></tr><tr><th>1</th><td></td><td>★</td><td></td><td></td><td></td></tr><tr><th>2</th><td></td><td></td><td></td><td>★</td><td></td></tr><tr><th>3</th><td>★</td><td></td><td></td><td></td><td></td></tr></table>",
    "items": [champ("Étoile de la ligne 1"), champ("Étoile de la ligne 2"), champ("Étoile de la ligne 3")]},
   {"reponses": [["b1"], ["d2"], ["a3"]]}, "B1 · D2 · A3."),
 E("e11", "Remets dans l'ordre", "Un <b>algorithme</b> est une suite d'instructions dans le <b>bon ordre</b>, comme une recette.",
   "Remets les étapes pour planter une graine (1 = la première).", "ordre",
   {"items": ["arroser", "creuser un petit trou", "reboucher le trou", "mettre la graine"]},
   {"ordre": ["creuser un petit trou", "mettre la graine", "reboucher le trou", "arroser"]}, "1 creuser · 2 mettre la graine · 3 reboucher · 4 arroser."),
 E("e12", "Calcule la boucle", "Une <b>boucle</b> répète les blocs qui sont dedans : <span class=\"blk ct\">répéter 4 fois</span> <span class=\"blk mv\">avancer de 10 pas</span> = 4 × 10 = 40 pas.",
   "Calcule.", "quiz",
   {"items": [champ("répéter 5 fois · avancer de 20 pas → combien de pas ?"), champ("répéter 3 fois · jouer le son Miaou → combien de « miaou » ?"),
              choix("répéter 4 fois · avancer de 100 pas · tourner de 90 degrés → le chat dessine…", ["un carré", "un triangle", "un cercle"])]},
   {"reponses": [["100"], ["3"], 0]}, "100 pas · 3 miaou · un carré."),
 E("e13", "Si… alors… sinon", "Un programme peut <b>choisir</b> : <b>SI</b> c'est vrai, <b>ALORS</b> il fait ceci, <b>SINON</b> il fait cela.",
   "Réponds aux 2 questions.", "quiz",
   {"items": [choix("SI il fait nuit ALORS j'allume la lampe SINON je l'éteins. Il fait jour, je…", ["allume la lampe", "éteins la lampe", "vais dormir"]),
              choix("si touche Pomme ? alors ajouter 1 à score. Le score est 5 et le chat touche la pomme. Le score devient :", ["5", "6", "4"])]},
   {"reponses": [1, 1]}, "éteins la lampe (il fait jour : c'est le « sinon ») · 6 (5 + 1)."),
 E("e14", "Le chat qui rebondit", "<span class=\"blk ct\">répéter indéfiniment</span> répète sans s'arrêter. <span class=\"blk mv\">rebondir si le bord est atteint</span> fait repartir le chat dans l'autre sens quand il touche le bord.",
   "Programme le chat : <b>quand 🏁 est cliqué</b> → <b>s'orienter à 45</b> → <b>répéter indéfiniment</b> et, dedans : <b>avancer de 10 pas</b> puis <b>rebondir si le bord est atteint</b>. Change les nombres dans les blocs, puis clique sur 🏁 !", "scratch",
   {"cible": "Chat", "sprites": [{"nom": "Chat", "emoji": "🐱", "emoji2": "😺", "x": 0, "y": 0, "taille": 100}],
    "palette": ["drapeau", "orienter", "toujours", "avancer", "rebondir", "tourner_d"],
    "aide": "Pour changer un nombre, clique dans la case blanche du bloc et écris. ■ pour arrêter."},
   {"programme": [["drapeau", 0], ["orienter", 0, ["45"]], ["toujours", 0], ["avancer", 1, ["10"]], ["rebondir", 1]]},
   "quand 🏁 est cliqué → s'orienter à 45 → répéter indéfiniment { avancer de 10 pas → rebondir si le bord est atteint }.",
   papier="Numérote les blocs dans le bon ordre : ( ) avancer de 10 pas · ( ) quand 🏁 est cliqué · ( ) rebondir si le bord est atteint · ( ) s'orienter à 45 · ( ) répéter indéfiniment",
   pratique={"texte": "Faire le vrai jeu dans Scratch", "url": "https://scratch.mit.edu/projects/editor"}),
 E("e15", "La famille des blocs", "Chaque couleur est une famille : <b>jaune</b> = Événements · <b>orange</b> = Contrôle · <b>bleu</b> = Mouvement · <b>violet</b> = Apparence · <b>orange foncé</b> = Variables.",
   "Pour chaque bloc, choisis sa famille.", "relier",
   {"gauche": ["aller à x: 0 y: 0", "dire Bonjour !", "quand 🏁 est cliqué", "si touche le bord ? alors", "ajouter 1 à score"],
    "droite": ["Mouvement", "Apparence", "Événements", "Contrôle", "Variables"], "couleurs": ["mv", "lk", "ev", "ct", "vr"]},
   {"aller à x: 0 y: 0": "Mouvement", "dire Bonjour !": "Apparence", "quand 🏁 est cliqué": "Événements", "si touche le bord ? alors": "Contrôle", "ajouter 1 à score": "Variables"},
   "aller à → Mouvement · dire → Apparence · quand 🏁 → Événements · si … alors → Contrôle · ajouter à score → Variables."),
]
# Mastermind : consigne propre (sans hésitation) et vérifiée plus bas
N2[6]["consigne"] = "Code de 3 couleurs parmi Rouge, Bleu, Vert, Jaune (pas deux fois la même). Essai 1 : Vert – Rouge – Bleu → ● ○. Essai 2 : Vert – Jaune – Bleu → ● ●. Essai 3 : Jaune – Bleu – Rouge → ● ○. Choisis les 3 couleurs du code."
N2[6]["corrige"] = "Vert – Jaune – Rouge. Essai 3 : Rouge est bien placé à la fin, Jaune est dans le code mais pas au début. Essai 2 : Vert et Jaune sont bien placés (Bleu n'est pas dans le code)."

# ---------------- 3 façons pour les exercices qui demandent un écran (version papier)
FACONS = {
 ("N1", "e4"): ("Ouvre une fenêtre (par exemple Documents). Clique □ pour l'agrandir, □ encore pour la remettre en petit, — pour la réduire, clique dans la barre du bas pour la faire revenir, puis ✕ pour la fermer. Coche quand c'est fait : ☐",
                "Ouvre une application, reviens à l'écran d'accueil, puis rouvre-la avec le bouton des applications ouvertes et ferme-la. Coche quand c'est fait : ☐"),
 ("N1", "e6"): ("Sur le Bureau : clic droit → Nouveau → Dossier → « Mon dossier ». Dedans, crée « Textes », puis dans Textes crée « Histoires ». Coche : ☐",
                "Dans l'application Fichiers (ou Mes fichiers), crée un dossier « Textes », puis dedans un dossier « Histoires ». Coche : ☐"),
 ("N1", "e8"): ("Dans Mon dossier : crée un fichier texte « doc1 », renomme-le « recette » (clic droit → Renommer), supprime-le, puis récupère-le dans la Corbeille (Restaurer). Coche : ☐",
                "Dans Fichiers : renomme une photo en « chat », déplace-la dans un dossier « Images », supprime-la puis récupère-la (Corbeille ou « Supprimés récemment »). Coche : ☐"),
 ("N1", "e10"): ("Dans Writer : titre « MON ANIMAL PRÉFÉRÉ » taille 28, en gras, centré ; une image (Insertion → Image) ; une phrase courte. Enregistre-la sous le nom « affiche-animal ».",
                 "Dans Google Docs (ou une application de notes) : même affiche, l'image avec le bouton + → Image."),
 ("N1", "e11"): ("Ouvre Writer, mets un minuteur de 2 minutes et recopie le texte le plus de fois possible, sans regarder le clavier. Nombre de mots : ……",
                 "Dans une application de notes, recopie le texte pendant 2 minutes. Nombre de mots : ……"),
 ("N2", "e4"): ("Dans Writer : titre « MA FÊTE PRÉFÉRÉE » taille 28, en gras, centré ; une image (Insertion → Image) ; une phrase courte. Enregistre-la sous le nom « affiche-fete ».",
                "Dans Google Docs (ou une application de notes) : même affiche, l'image avec le bouton + → Image."),
 ("N2", "e14"): ("Va sur scratch.mit.edu → Créer. Construis le programme du chat qui rebondit, puis clique sur le drapeau vert. Coche quand le chat rebondit : ☐",
                 "Sur scratch.mit.edu (ou l'application ScratchJr) : fais avancer le chat dans une boucle qui se répète. Coche : ☐"),
}
for nom, liste in (("N1", N1), ("N2", N2)):
    for e in liste:
        if (nom, e["id"]) in FACONS:
            e["ordinateur"], e["tablette"] = FACONS[(nom, e["id"])]

# ---------------- vérifications automatiques
def verifier_cadenas():
    indices = [("491", 1, 0), ("538", 0, 0), ("746", 0, 2), ("260", 0, 1), ("129", 1, 0)]
    sols = []
    for c in itertools.permutations("0123456789", 3):
        c = "".join(c)
        if all(sum(a == b for a, b in zip(c, g)) == bp and sum(x in c for x in g) - sum(a == b for a, b in zip(c, g)) == mp for g, bp, mp in indices):
            sols.append(c)
    assert sols == ["427"], sols
def verifier_mastermind():
    cols = ["Rouge", "Bleu", "Vert", "Jaune"]
    essais = [(["Vert", "Rouge", "Bleu"], 1, 1), (["Vert", "Jaune", "Bleu"], 2, 0), (["Jaune", "Bleu", "Rouge"], 1, 1)]
    sols = [c for c in itertools.permutations(cols, 3) if all(sum(a == b for a, b in zip(c, g)) == bp and len(set(c) & set(g)) - sum(a == b for a, b in zip(c, g)) == mp for g, bp, mp in essais)]
    assert sols == [("Vert", "Jaune", "Rouge")], sols
def verifier_chemin(g):
    R = [(i, j) for i, r in enumerate(g) for j, x in enumerate(r) if x == "R"][0]
    f, vu = deque([R]), {R}
    while f:
        i, j = f.popleft()
        if g[i][j] == "D": return True
        for a, b in ((i+1, j), (i-1, j), (i, j+1), (i, j-1)):
            if 0 <= a < len(g) and 0 <= b < len(g[0]) and g[a][b] != "#" and (a, b) not in vu: vu.add((a, b)); f.append((a, b))
    raise AssertionError("pas de chemin")
verifier_cadenas(); verifier_mastermind(); verifier_chemin(GRILLE5)

for n, titre, ex in ((1, "Devoir niveau 1 · Clavier, souris, dossiers et Writer (n°2)", N1), (2, "Devoir niveau 2 · Logique, algorithmes et Scratch (n°2)", N2)):
    d = {"id": f"n{n}-devoir-2", "niveau": n, "semaine": SEMAINE, "titre": titre, "intro": INTRO, "version": 1, "exercices": ex}
    with open(os.path.join(ICI, "devoirs", f"n{n}-devoir-2.json"), "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
print("ok : devoir 2 niveau 1 (", len(N1), "exercices ) et niveau 2 (", len(N2), "exercices ) · cadenas, mastermind et labyrinthe vérifiés")
