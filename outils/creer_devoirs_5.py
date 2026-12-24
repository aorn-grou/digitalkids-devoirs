"""Crée devoirs/n1-devoir-5.json et devoirs/n2-devoir-5.json (devoir n°5, semaine du 29 décembre 2026).
Mêmes leçons que les devoirs 1 à 4, exercices nouveaux. Le champ « papier » sert à la version imprimée (sans écran)."""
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

SEMAINE = "Semaine du 29 décembre 2026"

N1 = [
 E("e1", "Index et petits doigts", "Sur la rangée de repos : les <b>index</b> sur F et J (les touches avec un petit trait), les <b>auriculaires</b> (petits doigts) sur Q et M.",
   "Pour chaque touche, choisis le doigt qui la tape.", "relier",
   {"gauche": ["J", "Q", "F", "M"], "droite": ["index gauche", "index droit", "auriculaire gauche", "auriculaire droit"]},
   {"J": "index droit", "Q": "auriculaire gauche", "F": "index gauche", "M": "auriculaire droit"},
   "J → index droit · Q → auriculaire gauche · F → index gauche · M → auriculaire droit."),
 E("e2", "Les villes de Madagascar", "Un nom de ville commence toujours par une <b>majuscule</b> : je garde <kbd>Maj</kbd> appuyée et je tape la première lettre. <kbd>Entrée</kbd> pour aller à la ligne.",
   "Écris le nom de 4 villes de Madagascar, une par ligne, chacune avec une majuscule au début.", "texte",
   {"lignes": 5, "placeholder": "Antananarivo\nToamasina\n…"}, {"regle": "majuscules", "min": 4},
   "4 villes qui commencent par une majuscule (Antananarivo, Toamasina, Mahajanga, Fianarantsoa, Antsirabe…) : 5 points par ville."),
 E("e3", "Les accents", "Sur le clavier AZERTY, sans Maj : <b>é</b> = touche 2 · <b>è</b> = touche 7 · <b>ç</b> = touche 9 · <b>à</b> = touche 0.",
   "Complète avec é, è, à ou ç, puis écris le bon chiffre.", "trous",
   {"texte": "un él[]ve · il est all[] · un gla[]on · voil[] · un caf[]<br>Pour taper è, j'appuie sur la touche [] · pour à, sur la touche []"},
   {"reponses": [["è"], ["é"], ["ç"], ["à"], ["é"], ["7"], ["0"]], "strict": True},
   "un élève · il est allé · un glaçon · voilà · un café · è = touche 7 · à = touche 0."),
 E("e4", "Les boutons de la fenêtre", "<b>—</b> réduit la fenêtre dans la barre du bas ; un clic sur son icône en bas la fait revenir. <b>□</b> l'agrandit, un 2e clic sur □ la remet en petit. <b>✕</b> la ferme.",
   "Fais les 5 actions dans l'ordre : 1. réduis · 2. fais-la revenir en cliquant en bas · 3. agrandis · 4. remets-la en petit (□ encore) · 5. ferme-la.", "fenetre",
   {"etapes": ["reduire", "restaurer", "agrandir", "retrecir", "fermer"]}, {"etapes": ["reduire", "restaurer", "agrandir", "retrecir", "fermer"]},
   "— réduire · clic dans la barre = revenir · □ agrandir · □ encore = remettre en petit · ✕ fermer : 4 points par étape.",
   papier="Relie chaque bouton à ce qu'il fait : —  □  ✕   →   fermer · réduire · agrandir"),
 E("e5", "Vrai ou faux ?", "<b>Ctrl + C</b> copie, <b>Ctrl + S</b> enregistre. Pour éteindre : <b>Démarrer → Arrêter</b> (jamais en débranchant). Le <b>clic droit</b> ouvre un petit menu.",
   "Vrai ou faux ?", "vraifaux",
   {"items": ["Ctrl + C sert à copier.", "On éteint l'ordinateur en débranchant la prise.", "Le clavier sert à écrire.", "Un clic droit ouvre un petit menu.", "Ctrl + S sert à supprimer."]},
   [True, False, True, True, False], "Vrai · Faux (Démarrer → Arrêter) · Vrai · Vrai · Faux (Ctrl + S enregistre)."),
 E("e6", "Le dossier Maths", "Pour créer un dossier : je vais dans le bon dossier (double-clic pour entrer), puis <b>Nouveau dossier</b>, j'écris son nom.",
   "Dans l'ordinateur ci-dessous, va dans <b>Mon dossier → Exercices</b> et crée un dossier <b>Maths</b>.", "dossiers",
   {"arbre": {"Bureau": {"Mon dossier": {"Images": {"zebu.png": None}, "Textes": {"lettre.txt": None}, "Exercices": {}}}}, "corbeille": {}},
   {"buts": [{"existe": "Bureau/Mon dossier/Exercices/Maths", "dossier": True}]},
   "Bureau → Mon dossier → Exercices → Nouveau dossier → Maths.",
   papier="Dessine l'arbre : Bureau → Mon dossier → Exercices → Maths (dessine un 📁 pour chaque dossier)."),
 E("e7", "Le bon nom de fichier", "Un bon nom est <b>court</b>, dit <b>ce qu'il y a dedans</b>, sans espace (on met un tiret) : <i>recette-gateau</i>.",
   "Range chaque nom : bon nom ou mauvais nom ?", "classer",
   {"categories": ["Bon nom", "Mauvais nom"], "items": ["recette-gateau", "aaaa", "carte-madagascar", "Nouveau document (3)", "photo-anniversaire", "truc final 2"]},
   {"recette-gateau": "Bon nom", "aaaa": "Mauvais nom", "carte-madagascar": "Bon nom", "Nouveau document (3)": "Mauvais nom", "photo-anniversaire": "Bon nom", "truc final 2": "Mauvais nom"},
   "Bons noms : recette-gateau, carte-madagascar, photo-anniversaire. Mauvais : aaaa, Nouveau document (3), truc final 2 (ne disent pas ce qu'il y a dedans)."),
 E("e8", "Je range et je répare", "<b>Renommer</b> : choisir le fichier puis Renommer. <b>Déplacer</b> : Déplacer vers… <b>Supprimer</b> : le fichier va dans la Corbeille. <b>Restaurer</b> : il revient à sa place.",
   "1. Déplace <b>baobab.png</b> de <b>Textes</b> vers <b>Images</b>. 2. Renomme <b>essai.txt</b> en <b>recette.txt</b>. 3. Le fichier <b>soleil.png</b> a été supprimé par erreur : récupère-le depuis la Corbeille.", "dossiers",
   {"arbre": {"Bureau": {"Mon dossier": {"Images": {}, "Textes": {"essai.txt": None, "baobab.png": None}, "Exercices": {}}}}, "corbeille": {"soleil.png": "Bureau/Mon dossier/Images"}},
   {"buts": [{"existe": "Bureau/Mon dossier/Images/baobab.png"}, {"absent": "Bureau/Mon dossier/Textes/baobab.png"}, {"existe": "Bureau/Mon dossier/Textes/recette.txt"}, {"existe": "Bureau/Mon dossier/Images/soleil.png"}]},
   "baobab.png → Déplacer vers → Images · essai.txt → Renommer → recette · Corbeille → soleil.png → Restaurer.",
   papier="Écris la bonne action : 1) baobab.png va dans Images → ………………… 2) essai devient recette → ………………… 3) soleil revient de la Corbeille → …………………"),
 E("e9", "Les raccourcis", "<kbd>Ctrl</kbd>+<kbd>A</kbd> tout sélectionner · <kbd>Ctrl</kbd>+<kbd>C</kbd> copier · <kbd>Ctrl</kbd>+<kbd>X</kbd> couper · <kbd>Ctrl</kbd>+<kbd>V</kbd> coller · <kbd>Ctrl</kbd>+<kbd>S</kbd> enregistrer · <kbd>Ctrl</kbd>+<kbd>Z</kbd> annuler.",
   "Écris la bonne lettre.", "trous",
   {"texte": "Pour enregistrer : Ctrl + [] · pour coller : Ctrl + [] · pour tout sélectionner : Ctrl + []<br>Pour annuler : Ctrl + [] · pour copier : Ctrl + []"},
   {"reponses": [["s"], ["v"], ["a"], ["z"], ["c"]], "strict": False}, "S enregistrer · V coller · A tout sélectionner · Z annuler · C copier."),
 E("e10", "Mon affiche « BONNE ANNÉE 2027 »", "Une bonne affiche se comprend en 3 secondes : un <b>grand titre</b> (taille 28 ou plus, en gras), une <b>image</b>, <b>peu de mots</b> et un titre <b>centré</b>.",
   "Fabrique ton affiche « BONNE ANNÉE 2027 » avec les boutons, puis valide. Regarde l'aperçu à droite.", "affiche",
   {"titre": "BONNE ANNÉE 2027"}, {"regles": ["grand_titre", "image", "peu_de_mots", "centre"]},
   "Grand titre en gras (28 ou plus) · une image · 1 ou 2 phrases courtes · titre centré : 5 points par règle.",
   papier="Dessine ton affiche dans le cadre : grand titre « BONNE ANNÉE 2027 » au milieu, un dessin, une phrase courte."),
 E("e11", "Test de vitesse (2 minutes)", "On tape avec les <b>bons doigts</b>, <b>sans regarder</b> le clavier. D'abord bien taper, ensuite taper vite.",
   "Clique sur <b>Commencer</b>, puis recopie le texte le plus de fois possible pendant 2 minutes, sans faute.", "frappe",
   {"texte": "Le baobab est un grand arbre. Je range mes cahiers dans mon sac.", "duree": 120}, {"mots_cible": 20},
   "La note compte les mots bien tapés : 20 mots justes ou plus en 2 minutes = 20/20.",
   papier="Recopie la phrase 2 fois, le plus proprement possible : « Le baobab est un grand arbre. Je range mes cahiers dans mon sac. »"),
]

GRILLE5 = [["", "", "#", "", "D"], ["", "#", "#", "", "#"], ["", "", "", "", "#"], ["", "#", "#", "#", "#"], ["R", "", "", "", ""]]
N2 = [
 E("e1", "Trouve la suite", "Une <b>suite</b> suit une règle. Je regarde ce qui change d'un nombre à l'autre : +5, ×2, −3…",
   "Trouve ce qui vient ensuite.", "quiz",
   {"items": [champ("5, 10, 15, 20, …"), champ("2, 4, 8, 16, …"), champ("30, 27, 24, …"), choix("▲ ● ● ▲ ● ● ▲ … : qu'est-ce qui vient ensuite ?", ["▲", "●", "■"])]},
   {"reponses": [["25"], ["32"], ["21"], 1]}, "25 (+5) · 32 (×2) · 21 (−3) · ● (le motif ▲ ● ● recommence)."),
 E("e2", "L'intrus", "Un <b>intrus</b> n'a pas le même point commun que les autres. Je cherche d'abord la règle du groupe.",
   "Trouve l'intrus.", "quiz",
   {"items": [choix("a) lion · zèbre · requin · girafe", ["lion", "zèbre", "requin", "girafe"]),
              choix("b) 12 · 7 · 20 · 18", ["12", "7", "20", "18"]),
              choix("c) Word · Paint · Scratch · imprimante", ["Word", "Paint", "Scratch", "imprimante"])]},
   {"reponses": [2, 1, 3]}, "requin (il vit dans la mer) · 7 (impair, les autres sont pairs) · imprimante (un matériel, les autres sont des logiciels)."),
 E("e3", "Pair ou impair ?", "Un nombre est <b>pair</b> s'il se termine par <b>0, 2, 4, 6 ou 8</b>. Sinon il est <b>impair</b>.",
   "Range chaque nombre.", "classer",
   {"categories": ["Pair", "Impair"], "items": ["34", "19", "70", "45", "88", "53"]},
   {"34": "Pair", "19": "Impair", "70": "Pair", "45": "Impair", "88": "Pair", "53": "Impair"},
   "Pairs : 34, 70, 88. Impairs : 19, 45, 53."),
 E("e4", "Mon affiche « BONNE ANNÉE 2027 »", "Une bonne affiche : un <b>grand titre</b> (28 ou plus, en gras), une <b>image</b>, <b>peu de mots</b>, un titre <b>centré</b>.",
   "Fabrique ton affiche « BONNE ANNÉE 2027 », puis valide.", "affiche",
   {"titre": "BONNE ANNÉE 2027"}, {"regles": ["grand_titre", "image", "peu_de_mots", "centre"]},
   "Grand titre en gras (28 ou plus) · une image · 1 ou 2 phrases courtes · titre centré : 5 points par règle.",
   papier="Dessine ton affiche dans le cadre : grand titre au milieu, un dessin, une phrase courte."),
 E("e5", "Le grand labyrinthe", "Le robot fait <b>exactement</b> ce qu'on lui dit, une flèche après l'autre. Je prépare tout le chemin avant de lancer.",
   "Clique sur les flèches pour amener le robot R jusqu'au drapeau D sans toucher les murs, puis lance.", "chemin",
   {"grille": GRILLE5}, {"grille": GRILLE5},
   "Un chemin juste : ↑ ↑ → → → ↑ ↑ → (haut ×2, droite ×3, haut ×2, droite ×1).",
   papier="Dessine le chemin du robot R jusqu'au drapeau D avec des flèches (→ ↓ ← ↑), sans passer par les cases noires."),
 E("e6", "Le cadenas", "« <b>bien placé</b> » = bon chiffre à la bonne place · « <b>mal placé</b> » = le chiffre est dans le code, mais ailleurs · « <b>rien</b> » = ces chiffres ne sont pas dans le code.",
   "Trouve le code du cadenas grâce aux indices.", "quiz",
   {"html": "<table class='mini'><tr><th>Code</th><th>Indice</th></tr><tr><td>4 1 2</td><td>rien n'est bon</td></tr><tr><td>5 7 2</td><td>1 chiffre bien placé</td></tr><tr><td>5 4 3</td><td>2 chiffres bien placés</td></tr><tr><td>8 0 1</td><td>1 chiffre bon mais mal placé</td></tr><tr><td>1 5 8</td><td>2 chiffres bons mais mal placés</td></tr></table>",
    "items": [champ("Le code est :", placeholder="3 chiffres")]},
   {"reponses": [["583"]]}, "5 8 3. 4, 1, 2 ne sont pas dans le code. 5 4 3 : 4 n'y est pas, donc 5 est au début et 3 à la fin. 1 5 8 : 5 et 8 sont mal placés, donc 8 n'est pas à la fin : il est au milieu."),
 E("e7", "Le Mastermind", "● = bonne couleur <b>bien placée</b> · ○ = bonne couleur <b>mal placée</b>. On compare les essais pour éliminer des couleurs.",
   "Code de 3 couleurs parmi Rouge, Bleu, Vert, Jaune (pas deux fois la même). Essai 1 : Rouge – Bleu – Vert → ○ ○. Essai 2 : Rouge – Bleu – Jaune → ○ ○ ○. Essai 3 : Rouge – Vert – Bleu → ● ○. Choisis les 3 couleurs du code.", "quiz",
   {"items": [choix("1re couleur", ["Rouge", "Bleu", "Vert", "Jaune"]), choix("2e couleur", ["Rouge", "Bleu", "Vert", "Jaune"]), choix("3e couleur", ["Rouge", "Bleu", "Vert", "Jaune"])]},
   {"reponses": [3, 0, 1]}, "Jaune – Rouge – Bleu. Essai 2 : Rouge, Bleu et Jaune sont les 3 couleurs du code, mais aucune à sa place ; donc Vert n'y est pas. Essai 3 : Bleu est bien placé à la fin. Rouge n'est pas 1er (essai 2), donc Rouge est 2e et Jaune 1er."),
 E("e8", "Le Tangram", "Le <b>Tangram</b> a <b>7 pièces</b> : 2 grands triangles, 1 moyen, 2 petits, 1 carré et 1 parallélogramme.",
   "Réponds aux 3 questions.", "quiz",
   {"items": [choix("Combien de grands triangles ?", ["1", "2", "3"]), choix("Combien de parallélogrammes ?", ["1", "2", "3"]), choix("Combien de triangles en tout ?", ["3", "5", "7"])]},
   {"reponses": [1, 0, 1]}, "2 grands triangles · 1 parallélogramme · 5 triangles (2 grands + 1 moyen + 2 petits).", pratique={"texte": "S'entraîner au Tangram", "url": "https://www.logicieleducatif.fr/jeu/tangram-en-ligne"}),
 E("e9", "Morpion : bloque !", "Avant de jouer : <b>1) puis-je gagner ?</b> <b>2) dois-je bloquer ?</b> Si l'adversaire a déjà 2 pions alignés, je bloque la 3e case.",
   "C'est à X de jouer. Les O vont gagner : clique sur la case qui les bloque.", "grille_clic",
   {"plateau": [["X", "", "O"], ["", "O", ""], ["", "", "X"]], "cols": "ABC", "rows": "123", "pion": "X"}, {"cases": ["A3"]},
   "A3 : sinon les O gagnent avec la diagonale C1 – B2 – A3."),
 E("e10", "Les coordonnées", "Pour lire une case, on donne <b>la lettre de la colonne</b>, puis <b>le chiffre de la ligne</b> : B3, E1…",
   "Écris la case de chaque étoile.", "quiz",
   {"html": "<table class='gridtab'><tr><th></th><th>A</th><th>B</th><th>C</th><th>D</th><th>E</th></tr><tr><th>1</th><td></td><td></td><td></td><td></td><td>★</td></tr><tr><th>2</th><td></td><td></td><td>★</td><td></td><td></td></tr><tr><th>3</th><td></td><td>★</td><td></td><td></td><td></td></tr></table>",
    "items": [champ("Étoile de la ligne 1"), champ("Étoile de la ligne 2"), champ("Étoile de la ligne 3")]},
   {"reponses": [["e1"], ["c2"], ["b3"]]}, "E1 · C2 · B3."),
 E("e11", "Remets dans l'ordre", "Un <b>algorithme</b> est une suite d'instructions dans le <b>bon ordre</b>, comme une recette.",
   "Remets les étapes pour se brosser les dents (1 = la première).", "ordre",
   {"items": ["rincer la bouche", "mettre le dentifrice sur la brosse", "prendre la brosse à dents", "brosser les dents"]},
   {"ordre": ["prendre la brosse à dents", "mettre le dentifrice sur la brosse", "brosser les dents", "rincer la bouche"]}, "1 prendre la brosse · 2 mettre le dentifrice · 3 brosser · 4 rincer."),
 E("e12", "Calcule la boucle", "Une <b>boucle</b> répète les blocs qui sont dedans : <span class=\"blk ct\">répéter 3 fois</span> <span class=\"blk mv\">avancer de 10 pas</span> = 3 × 10 = 30 pas.",
   "Calcule.", "quiz",
   {"items": [champ("répéter 6 fois · avancer de 10 pas → combien de pas ?"), champ("le score part de 0 · répéter 4 fois · ajouter 5 à score → le score devient ?"),
              choix("répéter 3 fois · avancer de 100 pas · tourner de 120 degrés → le chat dessine…", ["un carré", "un triangle", "un cercle"])]},
   {"reponses": [["60"], ["20"], 1]}, "60 pas · score 20 (4 × 5) · un triangle (3 côtés)."),
 E("e13", "Si… alors… sinon", "Un programme peut <b>choisir</b> : <b>SI</b> c'est vrai, <b>ALORS</b> il fait ceci, <b>SINON</b> il fait cela.",
   "Réponds aux 2 questions.", "quiz",
   {"items": [choix("SI il pleut ALORS je prends un parapluie SINON je prends une casquette. Il ne pleut pas, je prends…", ["un parapluie", "une casquette", "rien"]),
              choix("si score < 10 alors dire Courage ! sinon dire Champion ! Le score est 4. Le chat dit :", ["Courage !", "Champion !", "rien"])]},
   {"reponses": [1, 0]}, "une casquette (il ne pleut pas : c'est le « sinon ») · « Courage ! » (4 est plus petit que 10)."),
 E("e14", "Le chat qui tourne", "<span class=\"blk ct\">répéter 8 fois</span> répète les blocs qui sont <b>dedans</b>. <span class=\"blk mv\">tourner ↻ de 45 degrés</span> fait tourner le chat. <span class=\"blk ct\">attendre</span> laisse le temps de voir.",
   "Programme le chat : <b>quand 🏁 est cliqué</b> → <b>répéter 8 fois</b> et, dedans : <b>tourner ↻ de 45 degrés</b> puis <b>attendre 0.5 secondes</b> → après la boucle : <b>dire Bravo !</b>. Glisse les blocs dans le bloc répéter, change les nombres, puis clique sur 🏁 !", "scratch",
   {"cible": "Chat", "sprites": [{"nom": "Chat", "emoji": "🐱", "emoji2": "😺", "x": 0, "y": 0, "taille": 60}],
    "palette": ["drapeau", "repeter", "tourner_d", "attendre", "dire", "avancer"],
    "aide": "Pour changer un nombre ou un mot, clique dans la case blanche du bloc et écris. Glisse un bloc à l'intérieur de « répéter »."},
   {"programme": [["drapeau", 0], ["repeter", 0, ["8"]], ["tourner_d", 1, ["45"]], ["attendre", 1, ["0.5"]], ["dire", 0, ["Bravo !"]]]},
   "quand 🏁 est cliqué → répéter 8 fois { tourner ↻ de 45 degrés → attendre 0.5 secondes } → dire Bravo ! (8 × 45 = 360 : le chat fait un tour complet).",
   papier="Numérote les blocs dans le bon ordre : ( ) attendre 0.5 secondes · ( ) quand 🏁 est cliqué · ( ) dire Bravo ! · ( ) répéter 8 fois · ( ) tourner ↻ de 45 degrés",
   pratique={"texte": "Faire le vrai jeu dans Scratch", "url": "https://scratch.mit.edu/projects/editor"}),
 E("e15", "La famille des blocs", "Chaque couleur est une famille : <b>jaune</b> = Événements · <b>orange</b> = Contrôle · <b>bleu</b> = Mouvement · <b>violet</b> = Apparence · <b>orange foncé</b> = Variables.",
   "Pour chaque bloc, choisis sa famille.", "relier",
   {"gauche": ["si … alors", "aller à x: 0 y: 0", "mettre score à 0", "montrer", "quand la touche espace est pressée"],
    "droite": ["Mouvement", "Apparence", "Événements", "Contrôle", "Variables"], "couleurs": ["ct", "mv", "vr", "lk", "ev"]},
   {"si … alors": "Contrôle", "aller à x: 0 y: 0": "Mouvement", "mettre score à 0": "Variables", "montrer": "Apparence", "quand la touche espace est pressée": "Événements"},
   "si … alors → Contrôle · aller à x/y → Mouvement · mettre score → Variables · montrer → Apparence · quand la touche espace est pressée → Événements."),
]

# vérifications des énigmes de ce devoir
def fb(c, g):
    b = sum(x == y for x, y in zip(c, g)); return b, len(set(c) & set(g)) - b
cad = [("412", (0, 0)), ("572", (1, 0)), ("543", (2, 0)), ("801", (0, 1)), ("158", (0, 2))]
assert ["".join(c) for c in itertools.permutations("0123456789", 3) if all(fb("".join(c), g) == r for g, r in cad)] == ["583"]
cols = ["Rouge", "Bleu", "Vert", "Jaune"]
mm = [(("Rouge", "Bleu", "Vert"), (0, 2)), (("Rouge", "Bleu", "Jaune"), (0, 3)), (("Rouge", "Vert", "Bleu"), (1, 1))]
assert [c for c in itertools.permutations(cols, 3) if all(fb(c, g) == r for g, r in mm)] == [("Jaune", "Rouge", "Bleu")]
verifier_chemin(GRILLE5)
i, j = 4, 0
for di, dj in [(-1, 0)] * 2 + [(0, 1)] * 3 + [(-1, 0)] * 2 + [(0, 1)]:
    i, j = i + di, j + dj; assert GRILLE5[i][j] != "#", (i, j)
assert GRILLE5[i][j] == "D"

for n, titre, ex in ((1, "Devoir niveau 1 · Clavier, souris, dossiers et Writer (n°5)", N1), (2, "Devoir niveau 2 · Logique, algorithmes et Scratch (n°5)", N2)):
    d = {"id": f"n{n}-devoir-5", "niveau": n, "semaine": SEMAINE, "titre": titre, "intro": INTRO, "version": 1, "exercices": ex}
    with open(os.path.join(ICI, "devoirs", f"n{n}-devoir-5.json"), "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
print("ok", len(N1), len(N2))
