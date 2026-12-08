"""Crée devoirs/n1-devoir-3.json et devoirs/n2-devoir-3.json (devoir n°3, semaine du 8 décembre 2026).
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

N1 = [
 E("e1", "Index et auriculaires", "Sur la rangée de repos : <b>index</b> sur F et J (les touches à petite bosse), <b>auriculaires</b> sur Q et M, tout au bout.",
   "Pour chaque touche, choisis le doigt qui la tape.", "relier",
   {"gauche": ["J", "Q", "F", "M"], "droite": ["index gauche", "index droit", "auriculaire gauche", "auriculaire droit"]},
   {"J": "index droit", "Q": "auriculaire gauche", "F": "index gauche", "M": "auriculaire droit"},
   "J → index droit · Q → auriculaire gauche · F → index gauche · M → auriculaire droit."),
 E("e2", "Les villes en majuscules", "Le nom d'une ville commence toujours par une <b>majuscule</b> : je garde <kbd>Maj</kbd> appuyée et je tape la première lettre. <kbd>Entrée</kbd> pour aller à la ligne.",
   "Écris le nom de 4 villes de Madagascar, une par ligne, chacune avec une majuscule au début.", "texte",
   {"lignes": 5, "placeholder": "Toamasina\nMorondava\n…"}, {"regle": "majuscules", "min": 4},
   "4 villes qui commencent par une majuscule, une par ligne (Maj + première lettre) : 5 points par ville.",
   papier="Écris 4 villes de Madagascar, une par ligne, avec une majuscule au début."),
 E("e3", "Les accents", "Sur le clavier AZERTY, sans Maj : <b>é</b> = touche 2 · <b>è</b> = touche 7 · <b>ç</b> = touche 9 · <b>à</b> = touche 0.",
   "Complète avec é, è, à ou ç, puis écris le bon chiffre.", "trous",
   {"texte": "un z[]bre · une fl[]che · un gar[]on · je vais [] la plage · une for[]t … non : un caf[]<br>Pour taper è, j'appuie sur la touche [] · pour à, sur la touche []"},
   {"reponses": [["é"], ["è"], ["ç"], ["à"], ["é"], ["7"], ["0"]], "strict": True},
   "un zèbre … non : un zébu ; voir corrigé."),
 E("e4", "Je joue avec la fenêtre", "<b>—</b> réduit la fenêtre dans la barre du bas ; un clic sur son icône en bas la fait revenir. <b>□</b> l'agrandit, et un 2e clic sur □ la remet en petit. <b>✕</b> la ferme.",
   "Fais les 5 actions dans l'ordre : 1. réduis · 2. fais-la revenir en cliquant en bas · 3. agrandis · 4. remets-la en petit (□ encore) · 5. ferme-la.", "fenetre",
   {"etapes": ["reduire", "restaurer", "agrandir", "retrecir", "fermer"]}, {"etapes": ["reduire", "restaurer", "agrandir", "retrecir", "fermer"]},
   "— réduire · clic dans la barre = revenir · □ agrandir · □ encore = remettre en petit · ✕ fermer : 4 points par étape.",
   papier="Relie : ✕ → ………………… · □ → ………………… · — → ………………… (agrandir / réduire / fermer)"),
 E("e5", "Vrai ou faux ?", "<b>Ctrl + C</b> copie. Un fichier supprimé va d'abord dans la <b>Corbeille</b>. On ouvre un dossier ou un fichier avec un <b>double-clic</b>.",
   "Vrai ou faux ?", "vraifaux",
   {"items": ["Ctrl + C sert à copier.", "Un fichier supprimé va d'abord dans la Corbeille.", "Pour ouvrir un fichier, un seul clic suffit.", "Un dossier peut contenir d'autres dossiers.", "Ctrl + S sert à imprimer."]},
   [True, True, False, True, False], "Vrai · Vrai · Faux (il faut un double-clic) · Vrai · Faux (Ctrl + S enregistre)."),
 E("e6", "Le dossier Animaux", "Pour créer un dossier : je vais dans le bon dossier (double-clic pour entrer), puis <b>Nouveau dossier</b>, j'écris son nom.",
   "Dans l'ordinateur ci-dessous, va dans <b>Mon dossier → Images</b> et crée un dossier <b>Animaux</b>.", "dossiers",
   {"arbre": {"Bureau": {"Mon dossier": {"Images": {"soleil.png": None}, "Textes": {"lettre.txt": None}, "Exercices": {}}}}, "corbeille": {}},
   {"buts": [{"existe": "Bureau/Mon dossier/Images/Animaux", "dossier": True}]},
   "Bureau → Mon dossier → Images → Nouveau dossier → Animaux.",
   papier="Dessine l'arbre : Bureau → Mon dossier → Images → Animaux (dessine un 📁 pour chaque dossier)."),
 E("e7", "Le bon nom de fichier", "Un bon nom est <b>court</b>, dit <b>ce qu'il y a dedans</b>, sans espace (on met un tiret) : <i>ma-recette</i>.",
   "Range chaque nom : bon nom ou mauvais nom ?", "classer",
   {"categories": ["Bon nom", "Mauvais nom"], "items": ["recette-gateau", "aaaa", "carte-madagascar", "Nouveau document 3", "liste-courses", "truc truc truc final"]},
   {"recette-gateau": "Bon nom", "aaaa": "Mauvais nom", "carte-madagascar": "Bon nom", "Nouveau document 3": "Mauvais nom", "liste-courses": "Bon nom", "truc truc truc final": "Mauvais nom"},
   "Bons noms : recette-gateau, carte-madagascar, liste-courses. Mauvais : aaaa, Nouveau document 3, truc truc truc final (ne disent pas ce qu'il y a dedans, avec des espaces)."),
 E("e8", "Je range et je répare", "<b>Renommer</b> : choisir le fichier puis Renommer. <b>Déplacer</b> : Déplacer vers… <b>Supprimer</b> : le fichier va dans la Corbeille. <b>Restaurer</b> : il revient à sa place.",
   "1. Déplace <b>lion.png</b> de <b>Textes</b> vers <b>Images</b>. 2. Renomme <b>notes.txt</b> en <b>courses.txt</b>. 3. Le fichier <b>calcul.txt</b> a été supprimé par erreur : récupère-le depuis la Corbeille.", "dossiers",
   {"arbre": {"Bureau": {"Mon dossier": {"Images": {}, "Textes": {"lion.png": None, "notes.txt": None}, "Exercices": {}}}}, "corbeille": {"calcul.txt": "Bureau/Mon dossier/Exercices"}},
   {"buts": [{"existe": "Bureau/Mon dossier/Images/lion.png"}, {"absent": "Bureau/Mon dossier/Textes/lion.png"}, {"existe": "Bureau/Mon dossier/Textes/courses.txt"}, {"existe": "Bureau/Mon dossier/Exercices/calcul.txt"}]},
   "lion.png → Déplacer vers → Images · notes.txt → Renommer → courses · Corbeille → calcul.txt → Restaurer.",
   papier="Écris la bonne action : 1) lion.png va dans Images → ………………… 2) notes devient courses → ………………… 3) calcul revient de la Corbeille → …………………"),
 E("e9", "Les raccourcis", "<kbd>Ctrl</kbd>+<kbd>A</kbd> tout sélectionner · <kbd>Ctrl</kbd>+<kbd>C</kbd> copier · <kbd>Ctrl</kbd>+<kbd>X</kbd> couper · <kbd>Ctrl</kbd>+<kbd>V</kbd> coller · <kbd>Ctrl</kbd>+<kbd>S</kbd> enregistrer · <kbd>Ctrl</kbd>+<kbd>Z</kbd> annuler.",
   "Écris la bonne lettre.", "trous",
   {"texte": "Ctrl + [] = copier · Ctrl + [] = tout sélectionner · Ctrl + [] = coller<br>Ctrl + [] = enregistrer · Ctrl + [] = couper"},
   {"reponses": [["c"], ["a"], ["v"], ["s"], ["x"]], "strict": False}, "C copier · A tout sélectionner · V coller · S enregistrer · X couper."),
 E("e10", "Mon affiche « MON ÉCOLE »", "Une bonne affiche se comprend en 3 secondes : un <b>grand titre</b> (taille 28 ou plus, en gras), une <b>image</b>, <b>peu de mots</b> et un titre <b>centré</b>.",
   "Fabrique ton affiche « MON ÉCOLE » avec les boutons, puis valide. Regarde l'aperçu à droite.", "affiche",
   {"titre": "MON ÉCOLE"}, {"regles": ["grand_titre", "image", "peu_de_mots", "centre"]},
   "Grand titre en gras (28 ou plus) · une image · 1 ou 2 phrases courtes · titre centré : 5 points par règle.",
   papier="Dessine ton affiche dans le cadre : grand titre au milieu, un dessin, une phrase courte."),
 E("e11", "Test de vitesse (2 minutes)", "On tape avec les <b>bons doigts</b>, <b>sans regarder</b> le clavier. D'abord bien taper, ensuite taper vite.",
   "Clique sur <b>Commencer</b>, puis recopie le texte le plus de fois possible pendant 2 minutes, sans faute.", "frappe",
   {"texte": "Le lémurien saute de branche en branche. Il mange des fruits dans la forêt.", "duree": 120}, {"mots_cible": 20},
   "La note compte les mots bien tapés : 20 mots justes ou plus en 2 minutes = 20/20.",
   papier="Recopie la phrase 2 fois, le plus proprement possible : « Le lémurien saute de branche en branche. Il mange des fruits dans la forêt. »"),
]
# accents : consigne et corrigé propres
N1[2]["data"]["texte"] = "un z[]bre · une fl[]che · un gar[]on · je vais [] la plage · un caf[]<br>Pour taper è, j'appuie sur la touche [] · pour à, sur la touche []"
N1[2]["solution"]["reponses"] = [["è"], ["è"], ["ç"], ["à"], ["é"], ["7"], ["0"]]
N1[2]["corrige"] = "un zèbre · une flèche · un garçon · je vais à la plage · un café · è = touche 7 · à = touche 0."

GRILLE5 = [["", "", "", "#", "D"], ["", "#", "", "#", ""], ["", "#", "", "", ""], ["", "#", "#", "#", ""], ["R", "", "", "", ""]]
N2 = [
 E("e1", "Trouve la suite", "Une <b>suite</b> suit une règle. Je regarde ce qui change d'un nombre à l'autre : +5, ×2, −3…",
   "Trouve ce qui vient ensuite.", "quiz",
   {"items": [champ("5, 10, 15, 20, …"), champ("2, 4, 8, 16, …"), champ("30, 27, 24, …"), choix("▲ ● ● ▲ ● ● ▲ … : qu'est-ce qui vient ensuite ?", ["▲", "●", "■"])]},
   {"reponses": [["25"], ["32"], ["21"], 1]}, "25 (+5) · 32 (×2) · 21 (−3) · ● (le motif ▲ ● ● recommence)."),
 E("e2", "L'intrus", "Un <b>intrus</b> n'a pas le même point commun que les autres. Je cherche d'abord la règle du groupe.",
   "Trouve l'intrus.", "quiz",
   {"items": [choix("a) lion · zébu · poule · vélo", ["lion", "zébu", "poule", "vélo"]),
              choix("b) 9 · 18 · 25 · 27", ["9", "18", "25", "27"]),
              choix("c) lundi · jeudi · avril · samedi", ["lundi", "jeudi", "avril", "samedi"])]},
   {"reponses": [3, 2, 2]}, "vélo (pas un animal) · 25 (pas dans la table de 9) · avril (un mois, pas un jour)."),
 E("e3", "Pair ou impair ?", "Un nombre est <b>pair</b> s'il se termine par <b>0, 2, 4, 6 ou 8</b>. Sinon il est <b>impair</b>.",
   "Range chaque nombre.", "classer",
   {"categories": ["Pair", "Impair"], "items": ["12", "7", "30", "15", "44", "9"]},
   {"12": "Pair", "7": "Impair", "30": "Pair", "15": "Impair", "44": "Pair", "9": "Impair"},
   "Pairs : 12, 30, 44. Impairs : 7, 15, 9."),
 E("e4", "Mon affiche « MON SPORT PRÉFÉRÉ »", "Une bonne affiche : un <b>grand titre</b> (28 ou plus, en gras), une <b>image</b>, <b>peu de mots</b>, un titre <b>centré</b>.",
   "Fabrique ton affiche « MON SPORT PRÉFÉRÉ », puis valide.", "affiche",
   {"titre": "MON SPORT PRÉFÉRÉ"}, {"regles": ["grand_titre", "image", "peu_de_mots", "centre"]},
   "Grand titre en gras (28 ou plus) · une image · 1 ou 2 phrases courtes · titre centré : 5 points par règle.",
   papier="Dessine ton affiche dans le cadre : grand titre au milieu, un dessin, une phrase courte."),
 E("e5", "Le grand labyrinthe", "Le robot fait <b>exactement</b> ce qu'on lui dit, une flèche après l'autre. Je prépare tout le chemin avant de lancer.",
   "Clique sur les flèches pour amener le robot R jusqu'au drapeau D sans toucher les murs, puis lance.", "chemin",
   {"grille": GRILLE5}, {"grille": GRILLE5},
   "Un chemin juste : → → → → ↑ ↑ ↑ ↑ (droite ×4, puis haut ×4).",
   papier="Dessine le chemin du robot R jusqu'au drapeau D avec des flèches (→ ↓ ← ↑), sans passer par les cases noires."),
 E("e6", "Le cadenas", "« <b>bien placé</b> » = bon chiffre à la bonne place · « <b>mal placé</b> » = le chiffre est dans le code, mais ailleurs · « <b>rien</b> » = ces chiffres ne sont pas dans le code.",
   "Trouve le code du cadenas grâce aux indices.", "quiz",
   {"html": "<table class='mini'><tr><th>Code</th><th>Indice</th></tr><tr><td>1 8 4</td><td>1 chiffre bien placé</td></tr><tr><td>4 2 6</td><td>rien n'est bon</td></tr><tr><td>5 3 9</td><td>2 chiffres bons mais mal placés</td></tr><tr><td>9 0 3</td><td>1 chiffre bon mais mal placé</td></tr><tr><td>3 1 0</td><td>1 chiffre bien placé</td></tr></table>",
    "items": [champ("Le code est :", placeholder="3 chiffres")]},
   {"reponses": [["385"]]}, "3 8 5. 4, 2, 6 ne sont pas dans le code, donc dans 1 8 4 c'est 8 qui est bien placé (au milieu) ; 3 est bien placé au début (3 1 0) ; 5 et 3 sont mal placés dans 5 3 9, donc 5 est à la fin."),
 E("e7", "Le Mastermind", "● = bonne couleur <b>bien placée</b> · ○ = bonne couleur <b>mal placée</b>. On compare les essais pour éliminer des couleurs.",
   "Code de 3 couleurs parmi Rouge, Bleu, Vert, Jaune (pas deux fois la même). Essai 1 : Rouge – Vert – Bleu → ● ○. Essai 2 : Rouge – Jaune – Bleu → ● ○ ○. Essai 3 : Bleu – Rouge – Vert → ● ○. Choisis les 3 couleurs du code.", "quiz",
   {"items": [choix("1re couleur", ["Rouge", "Bleu", "Vert", "Jaune"]), choix("2e couleur", ["Rouge", "Bleu", "Vert", "Jaune"]), choix("3e couleur", ["Rouge", "Bleu", "Vert", "Jaune"])]},
   {"reponses": [3, 0, 1]}, "Jaune – Rouge – Bleu. Essai 2 : les 3 couleurs sont bonnes (Rouge, Jaune, Bleu), donc pas de Vert. Essai 1 : Bleu est bien placé à la fin et Rouge n'est pas au début. Essai 3 : Rouge est bien placé au milieu, donc Jaune est au début."),
 E("e8", "Le Tangram", "Le <b>Tangram</b> a <b>7 pièces</b> : 2 grands triangles, 1 moyen, 2 petits, 1 carré et 1 parallélogramme.",
   "Réponds aux 3 questions.", "quiz",
   {"items": [choix("Combien de grands triangles ?", ["1", "2", "3"]), choix("Combien de pièces sont des triangles ?", ["3", "4", "5"]), choix("Combien de côtés a le parallélogramme ?", ["3", "4", "5"])]},
   {"reponses": [1, 2, 1]}, "2 grands triangles · 5 triangles (2 grands, 1 moyen, 2 petits) · 4 côtés.", pratique={"texte": "S'entraîner au Tangram", "url": "https://www.logicieleducatif.fr/jeu/tangram-en-ligne"}),
 E("e9", "Morpion : bloque !", "Avant de jouer : <b>1) puis-je gagner ?</b> <b>2) dois-je bloquer ?</b> Si l'adversaire a déjà 2 pions alignés, je bloque la 3e case.",
   "C'est à X de jouer. Les O vont gagner : clique sur la case qui les bloque.", "grille_clic",
   {"plateau": [["X", "", ""], ["O", "O", ""], ["", "", "X"]], "cols": "ABC", "rows": "123", "pion": "X"}, {"cases": ["C2"]},
   "C2 : sinon les O gagnent avec la ligne A2 – B2 – C2."),
 E("e10", "Les coordonnées", "Pour lire une case, on donne <b>la lettre de la colonne</b>, puis <b>le chiffre de la ligne</b> : B3, E1…",
   "Écris la case de chaque étoile.", "quiz",
   {"html": "<table class='gridtab'><tr><th></th><th>A</th><th>B</th><th>C</th><th>D</th><th>E</th></tr><tr><th>1</th><td></td><td></td><td></td><td></td><td>★</td></tr><tr><th>2</th><td>★</td><td></td><td></td><td></td><td></td></tr><tr><th>3</th><td></td><td></td><td>★</td><td></td><td></td></tr></table>",
    "items": [champ("Étoile de la ligne 1"), champ("Étoile de la ligne 2"), champ("Étoile de la ligne 3")]},
   {"reponses": [["e1"], ["a2"], ["c3"]]}, "E1 · A2 · C3."),
 E("e11", "Remets dans l'ordre", "Un <b>algorithme</b> est une suite d'instructions dans le <b>bon ordre</b>, comme une recette.",
   "Remets les étapes pour envoyer une lettre (1 = la première).", "ordre",
   {"items": ["coller le timbre", "écrire la lettre", "mettre la lettre à la poste", "mettre la lettre dans l'enveloppe"]},
   {"ordre": ["écrire la lettre", "mettre la lettre dans l'enveloppe", "coller le timbre", "mettre la lettre à la poste"]}, "1 écrire · 2 mettre dans l'enveloppe · 3 coller le timbre · 4 poster."),
 E("e12", "Calcule la boucle", "Une <b>boucle</b> répète les blocs qui sont dedans : <span class=\"blk ct\">répéter 4 fois</span> <span class=\"blk mv\">avancer de 10 pas</span> = 4 × 10 = 40 pas.",
   "Calcule.", "quiz",
   {"items": [champ("répéter 6 fois · avancer de 5 pas → combien de pas ?"), champ("le score part de 0 · répéter 10 fois · ajouter 2 à score → le score devient ?"),
              choix("répéter 3 fois · avancer de 100 pas · tourner de 120 degrés → le chat dessine…", ["un carré", "un triangle", "un cercle"])]},
   {"reponses": [["30"], ["20"], 1]}, "30 pas · score 20 · un triangle."),
 E("e13", "Si… alors… sinon", "Un programme peut <b>choisir</b> : <b>SI</b> c'est vrai, <b>ALORS</b> il fait ceci, <b>SINON</b> il fait cela.",
   "Réponds aux 2 questions.", "quiz",
   {"items": [choix("SI il pleut ALORS je prends un parapluie SINON je mets une casquette. Il pleut, je…", ["prends un parapluie", "mets une casquette", "reste au lit"]),
              choix("si score > 10 alors dire Gagné ! sinon dire Encore ! Le score est 10. Le chat dit :", ["Gagné !", "Encore !", "rien"])]},
   {"reponses": [0, 1]}, "je prends un parapluie · « Encore ! » (10 n'est pas plus grand que 10 : c'est le « sinon »)."),
 E("e14", "Le chat qui grandit", "<span class=\"blk ct\">répéter 5 fois</span> répète les blocs qui sont <b>dedans</b>. <span class=\"blk lk\">ajouter 10 à la taille</span> fait grandir le chat. <span class=\"blk ct\">attendre</span> laisse le temps de voir.",
   "Programme le chat : <b>quand 🏁 est cliqué</b> → <b>répéter 5 fois</b> et, dedans : <b>ajouter 20 à la taille</b> puis <b>attendre 0.5 secondes</b> → après la boucle : <b>dire Je suis grand !</b>. Glisse les blocs dans le bloc répéter, change les nombres, puis clique sur 🏁 !", "scratch",
   {"cible": "Chat", "sprites": [{"nom": "Chat", "emoji": "🐱", "emoji2": "😺", "x": 0, "y": -40, "taille": 60}],
    "palette": ["drapeau", "repeter", "taille", "attendre", "dire", "avancer"],
    "aide": "Pour changer un nombre ou un mot, clique dans la case blanche du bloc et écris. Glisse un bloc à l'intérieur de « répéter »."},
   {"programme": [["drapeau", 0], ["repeter", 0, ["5"]], ["taille", 1, ["20"]], ["attendre", 1, ["0.5"]], ["dire", 0, ["Je suis grand !"]]]},
   "quand 🏁 est cliqué → répéter 5 fois { ajouter 20 à la taille → attendre 0.5 secondes } → dire Je suis grand !",
   papier="Numérote les blocs dans le bon ordre : ( ) attendre 0.5 secondes · ( ) quand 🏁 est cliqué · ( ) dire Je suis grand ! · ( ) répéter 5 fois · ( ) ajouter 20 à la taille",
   pratique={"texte": "Faire le vrai jeu dans Scratch", "url": "https://scratch.mit.edu/projects/editor"}),
 E("e15", "La famille des blocs", "Chaque couleur est une famille : <b>jaune</b> = Événements · <b>orange</b> = Contrôle · <b>bleu</b> = Mouvement · <b>violet</b> = Apparence · <b>orange foncé</b> = Variables.",
   "Pour chaque bloc, choisis sa famille.", "relier",
   {"gauche": ["attendre 1 secondes", "tourner ↻ de 15 degrés", "mettre score à 0", "cacher", "quand 🏁 est cliqué"],
    "droite": ["Mouvement", "Apparence", "Événements", "Contrôle", "Variables"], "couleurs": ["ct", "mv", "vr", "lk", "ev"]},
   {"attendre 1 secondes": "Contrôle", "tourner ↻ de 15 degrés": "Mouvement", "mettre score à 0": "Variables", "cacher": "Apparence", "quand 🏁 est cliqué": "Événements"},
   "attendre → Contrôle · tourner → Mouvement · mettre score → Variables · cacher → Apparence · quand 🏁 → Événements."),
]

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
verifier_cadenas(); verifier_mastermind(); verifier_chemin(GRILLE5)

for n, titre, ex in ((1, "Devoir niveau 1 · Clavier, souris, dossiers et Writer (n°3)", N1), (2, "Devoir niveau 2 · Logique, algorithmes et Scratch (n°3)", N2)):
    d = {"id": f"n{n}-devoir-3", "niveau": n, "semaine": SEMAINE, "titre": titre, "intro": INTRO, "version": 1, "exercices": ex}
    with open(os.path.join(ICI, "devoirs", f"n{n}-devoir-3.json"), "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
print("ok : devoir 3 niveau 1 (", len(N1), "exercices ) et niveau 2 (", len(N2), "exercices ) · cadenas, mastermind et labyrinthe vérifiés")
