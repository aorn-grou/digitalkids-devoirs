"""Crée devoirs/n1-evaluation-1.json et devoirs/n2-evaluation-1.json : l'évaluation du trimestre.
Même style que les devoirs, mais : pas de leçon, pas de corrigé pour l'élève (le prof les voit),
et un petit indice avant chaque exercice pour faire réfléchir ou se souvenir."""
import itertools, json, os
from collections import deque
ICI = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEMAINE = "Décembre 2026"
INTRO = ("C'est ton évaluation : montre tout ce que tu as appris ! Lis bien le petit indice 💡 avant chaque exercice, "
         "réfléchis, puis clique sur <b>Valider</b>. Prends ton temps : tu ne peux pas changer ta réponse après « Valider ».")

def E(i, titre, indice, consigne, type_, data, solution, corrige, papier=None, **k):
    e = {"id": i, "titre": titre, "indice": indice, "lecon": "", "consigne": consigne, "type": type_, "data": data, "solution": solution, "corrige": corrige}
    if papier: e["papier"] = papier
    e.update(k)
    return e
choix = lambda q, o: {"kind": "choix", "q": q, "options": o}
champ = lambda q, **k: dict({"kind": "champ", "q": q}, **k)

N1 = [
 E("e1", "Les doigts sur le clavier", "Pose tes mains sur le clavier. Tu sens les petites bosses sous tes index ? Ce sont les maisons de tes index. Le majeur est juste à côté.",
   "Pour chaque touche, choisis le doigt qui la tape.", "relier",
   {"gauche": ["F", "K", "J", "D"], "droite": ["index gauche", "index droit", "majeur gauche", "majeur droit"]},
   {"F": "index gauche", "K": "majeur droit", "J": "index droit", "D": "majeur gauche"},
   "F → index gauche · K → majeur droit · J → index droit · D → majeur gauche."),
 E("e2", "Prénoms en majuscules", "Comment écris-tu ton prénom sur ton cahier ? La première lettre est plus grande. Au clavier, une touche t'aide à la faire grande.",
   "Écris ton prénom et les prénoms de 2 amis, un par ligne, avec une majuscule au début.", "texte",
   {"lignes": 4, "placeholder": "Ton prénom\nUn ami\nUne amie"}, {"regle": "majuscules", "min": 3},
   "3 prénoms qui commencent par une majuscule (Maj + première lettre), un par ligne.",
   papier="Écris ton prénom et ceux de 2 amis, un par ligne, avec une majuscule."),
 E("e3", "Les accents", "Les accents se cachent en haut du clavier, sur les touches des chiffres. Dis le mot à voix basse : entends-tu « é » ou « è » ?",
   "Complète les mots avec é, è ou ç, puis écris le bon chiffre.", "trous",
   {"texte": "l'[]cole · ma m[]re · un gar[]on<br>Pour taper é, j'appuie sur la touche []"},
   {"reponses": [["é"], ["è"], ["ç"], ["2"]], "strict": True},
   "l'école · ma mère · un garçon · é = touche 2."),
 E("e4", "Les boutons de la fenêtre", "Souviens-toi de ce que tu fais quand tu as fini de travailler, et quand tu veux cacher une fenêtre sans la fermer.",
   "Choisis le bon bouton.", "quiz",
   {"items": [choix("Pour FERMER la fenêtre, je clique sur…", ["—", "□", "✕"]),
              choix("Pour RÉDUIRE la fenêtre en bas de l'écran, je clique sur…", ["—", "□", "✕"]),
              choix("Pour AGRANDIR la fenêtre, je clique sur…", ["—", "□", "✕"])]},
   {"reponses": [2, 0, 1]}, "✕ fermer · — réduire · □ agrandir."),
 E("e5", "Vrai ou faux ?", "Lis chaque phrase doucement. Demande-toi : « Est-ce que je l'ai déjà fait en classe ? Qu'est-ce qui s'est passé ? »",
   "Vrai ou faux ?", "vraifaux",
   {"items": ["On ouvre un dossier avec un double-clic.", "Un fichier supprimé va dans la Corbeille.", "Ctrl + S sert à enregistrer.", "Le clavier sert à dessiner l'écran."]},
   [True, True, True, False], "Vrai · Vrai · Vrai · Faux (le clavier sert à écrire)."),
 E("e6", "Créer le dossier Jeux", "Avant de créer un dossier, il faut entrer dans le bon dossier. Comment entre-t-on dans un dossier ?",
   "Va dans <b>Mon dossier</b> et crée un dossier <b>Jeux</b>.", "dossiers",
   {"arbre": {"Bureau": {"Mon dossier": {"Images": {}, "Textes": {"lettre.txt": None}}}}, "corbeille": {}},
   {"buts": [{"existe": "Bureau/Mon dossier/Jeux", "dossier": True}]},
   "Bureau → double-clic sur Mon dossier → Nouveau dossier → Jeux.",
   papier="Dessine l'arbre : Bureau → Mon dossier → Jeux (un 📁 pour chaque dossier)."),
 E("e7", "Le bon nom de fichier", "Imagine que tu cherches ton fichier dans un mois. Quel nom t'aide à savoir tout de suite ce qu'il y a dedans ?",
   "Range chaque nom : bon nom ou mauvais nom ?", "classer",
   {"categories": ["Bon nom", "Mauvais nom"], "items": ["dessin-maison", "Document1", "poeme-ecole", "zzzz"]},
   {"dessin-maison": "Bon nom", "Document1": "Mauvais nom", "poeme-ecole": "Bon nom", "zzzz": "Mauvais nom"},
   "Bons noms : dessin-maison, poeme-ecole. Mauvais : Document1, zzzz (ils ne disent pas ce qu'il y a dedans)."),
 E("e8", "Je range et je répare", "Un fichier supprimé n'est pas encore perdu : où attend-il ? Et pour changer un fichier de place, quel bouton utilises-tu ?",
   "1. Le fichier <b>poeme.txt</b> a été supprimé par erreur : récupère-le. 2. Déplace <b>dessin.png</b> de <b>Textes</b> vers <b>Images</b>.", "dossiers",
   {"arbre": {"Bureau": {"Mon dossier": {"Images": {}, "Textes": {"dessin.png": None}}}}, "corbeille": {"poeme.txt": "Bureau/Mon dossier/Textes"}},
   {"buts": [{"existe": "Bureau/Mon dossier/Textes/poeme.txt"}, {"existe": "Bureau/Mon dossier/Images/dessin.png"}, {"absent": "Bureau/Mon dossier/Textes/dessin.png"}]},
   "Corbeille → poeme.txt → Restaurer · dessin.png → Déplacer vers → Images.",
   papier="Écris la bonne action : 1) poeme revient de la Corbeille → ………………… 2) dessin va dans Images → …………………"),
 E("e9", "Les raccourcis", "Pense au mot : <b>S</b> comme <b>S</b>auver, <b>C</b> comme <b>C</b>opier. Pour coller, c'est la lettre juste à côté de C.",
   "Écris la bonne lettre.", "trous",
   {"texte": "Ctrl + [] = enregistrer · Ctrl + [] = copier · Ctrl + [] = coller"},
   {"reponses": [["s"], ["c"], ["v"]], "strict": False}, "S enregistrer · C copier · V coller."),
 E("e10", "Mon affiche « MA FAMILLE »", "Une affiche se lit de loin, comme un panneau dans la rue. Qu'est-ce qui doit être en très grand ? Faut-il beaucoup de mots ?",
   "Fabrique ton affiche « MA FAMILLE » avec les boutons, puis valide.", "affiche",
   {"titre": "MA FAMILLE"}, {"regles": ["grand_titre", "image", "peu_de_mots", "centre"]},
   "Grand titre en gras (28 ou plus) · une image · 1 ou 2 phrases courtes · titre centré.",
   papier="Dessine ton affiche dans le cadre : grand titre au milieu, un dessin, une phrase courte."),
 E("e11", "Test de vitesse (2 minutes)", "D'abord les bons doigts et sans regarder le clavier. La vitesse viendra toute seule. Respire, ce n'est pas une course !",
   "Clique sur <b>Commencer</b>, puis recopie le texte le plus de fois possible pendant 2 minutes.", "frappe",
   {"texte": "Le zébu mange de l'herbe. Le chat dort au soleil.", "duree": 120}, {"mots_cible": 15},
   "15 mots justes ou plus en 2 minutes = 20/20.",
   papier="Recopie la phrase 2 fois, proprement : « Le zébu mange de l'herbe. Le chat dort au soleil. »"),
]

GRILLE4 = [["R", "", "", ""], ["#", "#", "", "#"], ["", "", "", ""], ["", "#", "#", "D"]]
N2 = [
 E("e1", "Trouve la suite", "Regarde deux nombres qui se suivent : de combien on avance à chaque fois ? Pour les formes, cherche le petit motif qui se répète.",
   "Trouve ce qui vient ensuite.", "quiz",
   {"items": [champ("2, 4, 6, 8, …"), champ("10, 20, 30, …"), choix("● ■ ● ■ ● … : qu'est-ce qui vient ensuite ?", ["●", "■", "▲"])]},
   {"reponses": [["10"], ["40"], 1]}, "10 (+2) · 40 (+10) · ■ (● et ■ alternent)."),
 E("e2", "L'intrus", "Trouve d'abord ce que les autres ont en commun. Celui qui ne va pas avec le groupe, c'est l'intrus.",
   "Trouve l'intrus.", "quiz",
   {"items": [choix("a) chat · chien · vache · table", ["chat", "chien", "vache", "table"]),
              choix("b) 2 · 4 · 6 · 7", ["2", "4", "6", "7"])]},
   {"reponses": [3, 3]}, "table (pas un animal) · 7 (pas un nombre pair)."),
 E("e3", "Matériel ou logiciel ?", "Le matériel, tu peux le toucher avec ta main. Le logiciel est un programme qui vit dans l'ordinateur : tu le vois sur l'écran.",
   "Range chaque mot.", "classer",
   {"categories": ["Matériel", "Logiciel"], "items": ["souris", "Scratch", "écran", "Paint", "clavier", "Writer"]},
   {"souris": "Matériel", "Scratch": "Logiciel", "écran": "Matériel", "Paint": "Logiciel", "clavier": "Matériel", "Writer": "Logiciel"},
   "Matériel : souris, écran, clavier. Logiciel : Scratch, Paint, Writer."),
 E("e4", "Le labyrinthe", "Suis le chemin avec ton doigt avant de cliquer, et compte les cases. Le robot ne traverse jamais les murs noirs.",
   "Clique sur les flèches pour amener le robot R jusqu'au drapeau D, puis lance.", "chemin",
   {"grille": GRILLE4}, {"grille": GRILLE4},
   "Un chemin juste : → → ↓ ↓ → ↓.",
   papier="Dessine le chemin du robot R jusqu'au drapeau D avec des flèches, sans passer par les cases noires."),
 E("e5", "Le cadenas", "Commence par la ligne « rien n'est bon » : ces chiffres ne sont PAS dans le code, barre-les dans ta tête. Ensuite, cherche les chiffres bien placés.",
   "Trouve le code du cadenas grâce aux indices.", "quiz",
   {"html": "<table class='mini'><tr><th>Code</th><th>Indice</th></tr><tr><td>1 3 7</td><td>rien n'est bon</td></tr><tr><td>2 4 6</td><td>1 chiffre bien placé</td></tr><tr><td>9 5 0</td><td>1 chiffre bien placé</td></tr><tr><td>8 2 5</td><td>3 chiffres bons mais tous mal placés</td></tr></table>",
    "items": [champ("Le code est :", placeholder="3 chiffres")]},
   {"reponses": [["258"]]}, "2 5 8. Le code contient 8, 2 et 5 (dernière ligne). 2 est au début (2 4 6), 5 au milieu (9 5 0), donc 8 à la fin."),
 E("e6", "Morpion : bloque !", "Avant de jouer, regarde où l'adversaire a déjà 2 pions sur la même ligne. Où mettrait-il son 3e pion pour gagner ?",
   "C'est à X de jouer. Les O vont gagner : clique sur la case qui les bloque.", "grille_clic",
   {"plateau": [["O", "", "X"], ["O", "X", ""], ["", "", ""]], "cols": "ABC", "rows": "123", "pion": "X"}, {"cases": ["A3"]},
   "A3 : sinon les O gagnent avec la colonne A1 – A2 – A3. (Et X gagne aussi avec la diagonale C1 – B2 – A3 !)"),
 E("e7", "Les coordonnées", "D'abord la lettre (la colonne, en haut), ensuite le chiffre (la ligne, à gauche). Comme une adresse : la rue, puis le numéro.",
   "Écris la case de chaque étoile.", "quiz",
   {"html": "<table class='gridtab'><tr><th></th><th>A</th><th>B</th><th>C</th><th>D</th></tr><tr><th>1</th><td></td><td></td><td>★</td><td></td></tr><tr><th>2</th><td></td><td></td><td></td><td></td></tr><tr><th>3</th><td>★</td><td></td><td></td><td></td></tr></table>",
    "items": [champ("Étoile de la ligne 1"), champ("Étoile de la ligne 3")]},
   {"reponses": [["c1"], ["a3"]]}, "C1 · A3."),
 E("e8", "Remets dans l'ordre", "Ferme les yeux et imagine-toi devant le lavabo. Que fais-tu en premier ? Et à la fin ?",
   "Remets les étapes pour se laver les mains (1 = la première).", "ordre",
   {"items": ["frotter les mains", "rincer les mains", "mouiller les mains", "mettre du savon"]},
   {"ordre": ["mouiller les mains", "mettre du savon", "frotter les mains", "rincer les mains"]}, "1 mouiller · 2 savon · 3 frotter · 4 rincer."),
 E("e9", "Calcule la boucle", "Une boucle fait plusieurs fois la même chose. Si on avance 3 fois de 10 pas, c'est 10 + 10 + 10.",
   "Calcule.", "quiz",
   {"items": [champ("répéter 3 fois · avancer de 10 pas → combien de pas ?"),
              choix("répéter 4 fois · avancer de 100 pas · tourner de 90 degrés → le chat dessine…", ["un carré", "un triangle", "un rond"])]},
   {"reponses": [["30"], 0]}, "30 pas · un carré (4 côtés, 4 coins)."),
 E("e10", "Si… alors… sinon", "Pose-toi la question : est-ce que c'est vrai ? Si OUI, on fait ce qui est après ALORS. Si NON, on fait ce qui est après SINON.",
   "Réponds à la question.", "quiz",
   {"items": [choix("SI il fait froid ALORS je mets un pull SINON je mets un tee-shirt. Il fait chaud, je mets…", ["un pull", "un tee-shirt", "un manteau"])]},
   {"reponses": [1]}, "un tee-shirt (il ne fait pas froid : c'est le « sinon »)."),
 E("e11", "Le chat qui avance", "Le bloc jaune « quand 🏁 est cliqué » commence toujours le programme. Pour répéter « avancer », glisse-le À L'INTÉRIEUR du bloc « répéter ».",
   "Programme le chat : <b>quand 🏁 est cliqué</b> → <b>répéter 4 fois</b> et, dedans : <b>avancer de 20 pas</b> → après la boucle : <b>dire J'ai fini !</b>. Puis clique sur 🏁.", "scratch",
   {"cible": "Chat", "sprites": [{"nom": "Chat", "emoji": "🐱", "emoji2": "😺", "x": -150, "y": 0, "taille": 100}],
    "palette": ["drapeau", "repeter", "avancer", "dire", "tourner_d"],
    "aide": "Clique dans la case blanche d'un bloc pour changer le nombre ou le mot. Glisse un bloc à l'intérieur de « répéter »."},
   {"programme": [["drapeau", 0], ["repeter", 0, ["4"]], ["avancer", 1, ["20"]], ["dire", 0, ["J'ai fini !"]]]},
   "quand 🏁 est cliqué → répéter 4 fois { avancer de 20 pas } → dire J'ai fini !",
   papier="Numérote les blocs dans le bon ordre : ( ) avancer de 20 pas · ( ) quand 🏁 est cliqué · ( ) dire J'ai fini ! · ( ) répéter 4 fois"),
 E("e12", "La famille des blocs", "Regarde bien la couleur de chaque bloc : chaque famille a sa couleur, comme dans Scratch.",
   "Pour chaque bloc, choisis sa famille.", "relier",
   {"gauche": ["dire Bonjour !", "quand 🏁 est cliqué", "avancer de 10 pas", "répéter 10 fois"],
    "droite": ["Mouvement", "Apparence", "Événements", "Contrôle"], "couleurs": ["lk", "ev", "mv", "ct"]},
   {"dire Bonjour !": "Apparence", "quand 🏁 est cliqué": "Événements", "avancer de 10 pas": "Mouvement", "répéter 10 fois": "Contrôle"},
   "dire → Apparence (violet) · quand 🏁 → Événements (jaune) · avancer → Mouvement (bleu) · répéter → Contrôle (orange)."),
]

# ---- petits rappels du niveau 1 dans l'évaluation du niveau 2
N2 += [
 E("e13", "🔁 Rappel niveau 1 · Les raccourcis", "Tu les as appris au niveau 1 ! <b>S</b> comme <b>S</b>auver, <b>C</b> comme <b>C</b>opier. Pour annuler une bêtise, c'est la lettre tout en bas à gauche du clavier.",
   "Écris la bonne lettre.", "trous",
   {"texte": "Ctrl + [] = enregistrer · Ctrl + [] = copier · Ctrl + [] = coller · Ctrl + [] = annuler"},
   {"reponses": [["s"], ["c"], ["v"], ["z"]], "strict": False}, "S enregistrer · C copier · V coller · Z annuler."),
 E("e14", "🔁 Rappel niveau 1 · Vrai ou faux ?", "Repense à tes premières séances : comment ouvrais-tu tes dossiers ? Où partaient les fichiers effacés ? Comment faisais-tu une grande lettre ?",
   "Vrai ou faux ?", "vraifaux",
   {"items": ["Pour ouvrir un dossier, on fait un double-clic.", "Un fichier supprimé est perdu tout de suite, pour toujours.", "Pour écrire une majuscule, on garde la touche Maj appuyée.", "La touche 2 du clavier donne la lettre é."]},
   [True, False, True, True], "Vrai · Faux (il attend dans la Corbeille) · Vrai · Vrai."),
 E("e15", "🔁 Rappel niveau 1 · Ranger ses fichiers", "Imagine ton dossier comme une boîte bien rangée. Si tu cherches ton dessin dans un mois, quel nom t'aide à le retrouver tout de suite ?",
   "Range chaque nom : bon nom ou mauvais nom ?", "classer",
   {"categories": ["Bon nom", "Mauvais nom"], "items": ["jeu-scratch-chat", "Sans titre 5", "affiche-sport", "aaaa bbbb"]},
   {"jeu-scratch-chat": "Bon nom", "Sans titre 5": "Mauvais nom", "affiche-sport": "Bon nom", "aaaa bbbb": "Mauvais nom"},
   "Bons noms : jeu-scratch-chat, affiche-sport. Mauvais : Sans titre 5, aaaa bbbb."),
]

# ---- chapitre (leçon) de chaque exercice : sert pour le bulletin
L1 = {1: "Les doigts et la souris", 2: "Majuscules, espace, effacer", 3: "Accents et ponctuation", 4: "Mon dossier sur le Bureau",
      5: "Enregistrer et rouvrir", 6: "Renommer, déplacer, supprimer", 7: "Copier-coller et mise en forme", 8: "Image, vitesse et bilan",
      9: "Les parties de l'ordinateur", 12: "Grande révision du niveau 1"}
L2 = {1: "Affiche créative et suites logiques", 2: "L'algorithme du robot", 3: "Code secret et Tangram", 4: "Morpion et coordonnées",
      5: "Programme et bug", 6: "Scratch et les boucles", 7: "Si… alors… sinon", 8: "Labyrinthe et présentation"}
ch1 = lambda n: f"Leçon {n} · {L1[n]}"
ch2 = lambda n: f"Leçon {n} · {L2[n]}"
CHAP = {
 "N1": {"e1": ch1(1), "e2": ch1(2), "e3": ch1(3), "e4": ch1(1), "e5": ch1(12), "e6": ch1(4), "e7": ch1(5), "e8": ch1(6), "e9": ch1(7), "e10": ch1(8), "e11": ch1(8)},
 "N2": {"e1": ch2(1), "e2": ch2(1), "e3": ch2(1), "e4": ch2(2), "e5": ch2(3), "e6": ch2(4), "e7": ch2(4), "e8": ch2(5), "e9": ch2(6), "e10": ch2(7),
        "e11": ch2(6), "e12": ch2(6), "e13": "Rappel niveau 1 · " + ch1(7), "e14": "Rappel niveau 1 · " + ch1(12), "e15": "Rappel niveau 1 · " + ch1(5)},
}
# ---- nom court pour le bulletin des parents (domaine · ce qui est noté) ; même nom = une seule note
BUL = {
 "N1": {"e1": "⌨️ Clavier et souris · Les bons doigts, la souris, les fenêtres", "e4": "⌨️ Clavier et souris · Les bons doigts, la souris, les fenêtres",
        "e2": "✍️ Écrire · Majuscules et accents", "e3": "✍️ Écrire · Majuscules et accents",
        "e5": "💻 Bases de l'ordinateur · Vrai ou faux",
        "e6": "📁 Ranger ses fichiers · Dossiers, noms, Corbeille", "e7": "📁 Ranger ses fichiers · Dossiers, noms, Corbeille", "e8": "📁 Ranger ses fichiers · Dossiers, noms, Corbeille",
        "e9": "⌨️ Raccourcis clavier · Copier, coller, enregistrer",
        "e10": "🖼️ Writer · Faire une affiche", "e11": "⌨️ Vitesse de frappe · Taper sans regarder"},
 "N2": {"e1": "🧩 Logique · Observer et trouver la règle", "e2": "🧩 Logique · Observer et trouver la règle", "e3": "🧩 Logique · Observer et trouver la règle",
        "e4": "🤖 Algorithmes · Guider un robot pas à pas",
        "e5": "🔐 Logique · Résoudre une énigme avec des indices",
        "e6": "♟️ Stratégie · Réfléchir avant de jouer, lire une grille", "e7": "♟️ Stratégie · Réfléchir avant de jouer, lire une grille",
        "e8": "🐞 Algorithmes · Mettre les étapes dans le bon ordre",
        "e9": "🐱 Programmation Scratch · Les boucles (répéter)", "e11": "🐱 Programmation Scratch · Les boucles (répéter)", "e12": "🐱 Programmation Scratch · Les boucles (répéter)",
        "e10": "🐱 Programmation Scratch · Les conditions (si… alors… sinon)",
        "e13": "💻 Révision du niveau 1 · Raccourcis, fichiers, bases", "e14": "💻 Révision du niveau 1 · Raccourcis, fichiers, bases", "e15": "💻 Révision du niveau 1 · Raccourcis, fichiers, bases"},
}

# ---- barème : combien de points vaut chaque ligne du bulletin (le total fait 20)
BAREME = {
 "N1": {"⌨️ Clavier et souris · Les bons doigts, la souris, les fenêtres": 3, "✍️ Écrire · Majuscules et accents": 3,
        "💻 Bases de l'ordinateur · Vrai ou faux": 2, "📁 Ranger ses fichiers · Dossiers, noms, Corbeille": 4,
        "⌨️ Raccourcis clavier · Copier, coller, enregistrer": 2, "🖼️ Writer · Faire une affiche": 3, "⌨️ Vitesse de frappe · Taper sans regarder": 3},
 "N2": {"🧩 Logique · Observer et trouver la règle": 4, "🤖 Algorithmes · Guider un robot pas à pas": 2,
        "🔐 Logique · Résoudre une énigme avec des indices": 2, "♟️ Stratégie · Réfléchir avant de jouer, lire une grille": 3,
        "🐞 Algorithmes · Mettre les étapes dans le bon ordre": 2, "🐱 Programmation Scratch · Les boucles (répéter)": 3,
        "🐱 Programmation Scratch · Les conditions (si… alors… sinon)": 2, "💻 Révision du niveau 1 · Raccourcis, fichiers, bases": 2},
}
# ---- 3 grandes colonnes pour le tableau des notes (les points des lignes s'additionnent, le total reste 20)
GROUPE = {
 "N1": {"⌨️ Clavier et souris · Les bons doigts, la souris, les fenêtres": "⌨️ Clavier et écriture", "✍️ Écrire · Majuscules et accents": "⌨️ Clavier et écriture",
        "⌨️ Vitesse de frappe · Taper sans regarder": "⌨️ Clavier et écriture",
        "💻 Bases de l'ordinateur · Vrai ou faux": "📁 Ordinateur et fichiers", "📁 Ranger ses fichiers · Dossiers, noms, Corbeille": "📁 Ordinateur et fichiers",
        "⌨️ Raccourcis clavier · Copier, coller, enregistrer": "📁 Ordinateur et fichiers", "🖼️ Writer · Faire une affiche": "🖼️ Writer"},
 "N2": {"🧩 Logique · Observer et trouver la règle": "🧩 Logique et stratégie", "🔐 Logique · Résoudre une énigme avec des indices": "🧩 Logique et stratégie",
        "♟️ Stratégie · Réfléchir avant de jouer, lire une grille": "🧩 Logique et stratégie",
        "🤖 Algorithmes · Guider un robot pas à pas": "🐱 Algorithmes et Scratch", "🐞 Algorithmes · Mettre les étapes dans le bon ordre": "🐱 Algorithmes et Scratch",
        "🐱 Programmation Scratch · Les boucles (répéter)": "🐱 Algorithmes et Scratch", "🐱 Programmation Scratch · Les conditions (si… alors… sinon)": "🐱 Algorithmes et Scratch",
        "💻 Révision du niveau 1 · Raccourcis, fichiers, bases": "💻 Révision niveau 1"},
}
for _n in GROUPE:
    assert set(GROUPE[_n]) == set(BAREME[_n]) and len(set(GROUPE[_n].values())) == 3, _n
for _n, _b in BAREME.items():
    assert sum(_b.values()) == 20, (_n, sum(_b.values()))
    assert set(_b) == set(BUL[_n].values()), _n

import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dessins_evaluation as DES
for nom, liste in (("N1", N1), ("N2", N2)):
    for e in liste:
        e["chapitre"] = CHAP[nom][e["id"]]
        e["dessin"] = getattr(DES, nom)[e["id"]]
        e["bulletin"] = BUL[nom][e["id"]]
        e["bareme"] = BAREME[nom][e["bulletin"]]
        e["groupe"] = GROUPE[nom][e["bulletin"]]

FACONS = {
 ("N1", "e6"): ("Sur le Bureau : ouvre « Mon dossier » (ou crée-le), puis clic droit → Nouveau → Dossier → « Jeux ». Coche : ☐",
                "Dans l'application Fichiers, crée un dossier « Jeux ». Coche : ☐"),
 ("N1", "e8"): ("Supprime un fichier, puis va dans la Corbeille → clic droit → Restaurer. Ensuite, glisse un fichier dans un autre dossier. Coche : ☐",
                "Dans Fichiers : supprime une photo puis récupère-la, et déplace-la dans un dossier. Coche : ☐"),
 ("N1", "e10"): ("Dans Writer : titre « MA FAMILLE » taille 28, en gras, centré ; une image ; une phrase courte. Enregistre-la « affiche-famille ».",
                 "Dans Google Docs (ou une application de notes) : même affiche, l'image avec le bouton + → Image."),
 ("N1", "e11"): ("Ouvre Writer, mets un minuteur de 2 minutes et recopie le texte. Nombre de mots : ……",
                 "Dans une application de notes, recopie le texte pendant 2 minutes. Nombre de mots : ……"),
 ("N2", "e11"): ("Sur scratch.mit.edu → Créer : construis le programme, puis clique sur le drapeau vert. Coche quand le chat avance puis parle : ☐",
                 "Sur scratch.mit.edu (ou ScratchJr) : fais avancer le chat 4 fois avec une boucle. Coche : ☐"),
}
for nom, liste in (("N1", N1), ("N2", N2)):
    for e in liste:
        if (nom, e["id"]) in FACONS:
            e["ordinateur"], e["tablette"] = FACONS[(nom, e["id"])]

# ---------------- vérifications
def fb(c, g):
    b = sum(x == y for x, y in zip(c, g)); return b, len(set(c) & set(g)) - b
sols = ["".join(c) for c in itertools.permutations("0123456789", 3)
        if all(fb(c, g) == r for g, r in [("137", (0, 0)), ("246", (1, 0)), ("950", (1, 0)), ("825", (0, 3))])]
assert sols == ["258"], sols
def chemin_ok(g):
    R = [(i, j) for i, r in enumerate(g) for j, x in enumerate(r) if x == "R"][0]
    f, vu = deque([R]), {R}
    while f:
        i, j = f.popleft()
        if g[i][j] == "D": return True
        for a, b in ((i+1, j), (i-1, j), (i, j+1), (i, j-1)):
            if 0 <= a < len(g) and 0 <= b < len(g[0]) and g[a][b] != "#" and (a, b) not in vu: vu.add((a, b)); f.append((a, b))
    raise AssertionError("pas de chemin")
chemin_ok(GRILLE4)
assert all(e.get("indice") and e.get("chapitre") for e in N1 + N2)

for n, titre, ex in ((1, "Évaluation niveau 1 · Clavier, souris, dossiers et Writer", N1), (2, "Évaluation niveau 2 · Logique, algorithmes et Scratch", N2)):
    d = {"id": f"n{n}-evaluation-1", "niveau": n, "semaine": SEMAINE, "titre": titre, "intro": INTRO, "examen": True, "version": 6, "exercices": ex}
    with open(os.path.join(ICI, "devoirs", f"n{n}-evaluation-1.json"), "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
print("ok : évaluation niveau 1 (", len(N1), "exercices ) et niveau 2 (", len(N2), "exercices )")
