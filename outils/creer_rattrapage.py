# -*- coding: utf-8 -*-
"""Cours de rattrapage complet (niveau 1 et niveau 2), version 2 : nouveaux exercices.
Noir et blanc, A4 portrait.  Usage : python3 outils/creer_rattrapage.py DOSSIER_SORTIE
"""
import sys, os, asyncio

# ---------- petites aides de mise en page ----------
def k(x): return f'<span class="k">{x}</span>'
def famille(x):
    t = x.lower()
    if t.startswith('quand'): return 'ev'
    if t.startswith(('si ', 'sinon', 'répéter', 'attendre', 'stop')): return 'ct'
    if 'score' in t: return 'va'
    if 'stylo' in t or 'effacer' in t: return 'pe'
    if 'son' in t.split(): return 'so'
    if t.startswith(('dire', 'penser', 'changer la taille', 'mettre la taille', 'costume')): return 'ap'
    return 'mo'
def b(x): return f'<span class="bl {famille(x)}">{x}</span>'
def rec(*lignes): return '<div class="rec">' + ''.join(f'<div>{l}</div>' for l in lignes) + '</div>'
def corr(t): return f'<p class="corr"><b>Corrigé :</b> {t}</p>'
def etapes(*e): return '<ol class="et">' + ''.join(f'<li>{x}</li>' for x in e) + '</ol>'
def puces(*e): return '<ul class="pu">' + ''.join(f'<li>{x}</li>' for x in e) + '</ul>'
def tab(entete, lignes, cls=''):
    h = ''.join(f'<th>{c}</th>' for c in entete) if entete else ''
    r = ''.join('<tr>' + ''.join(f'<td>{c}</td>' for c in l) + '</tr>' for l in lignes)
    return f'<table class="t {cls}">' + (f'<thead><tr>{h}</tr></thead>' if h else '') + f'<tbody>{r}</tbody></table>'
def grille(lignes, entete_col=None, entete_lig=None):
    """lignes : liste de chaînes, '#' = case noire, '.' = vide, autre = texte."""
    out = '<table class="g">'
    if entete_col:
        out += '<tr><th></th>' + ''.join(f'<th>{c}</th>' for c in entete_col) + '</tr>'
    for i, l in enumerate(lignes):
        out += '<tr>' + (f'<th>{entete_lig[i]}</th>' if entete_lig else '')
        for c in l:
            if c == '#': out += '<td class="n"></td>'
            elif c == '.': out += '<td></td>'
            elif c == 'D': out += f'<td>{DRAP}</td>'
            else: out += f'<td>{c}</td>'
        out += '</tr>'
    return out + '</table>'
def ex(st, titre, tag, corps): return dict(st=st, titre=titre, tag=tag, corps=corps)
def p(t): return f'<p>{t}</p>'

DRAP = '<span class="drap">⚑</span>'

# =====================================================================
#                              NIVEAU 1
# =====================================================================
N1 = dict(
  fichier='rattrapage-niveau-1-v2.pdf',
  titre='Rattrapage · Niveau 1',
  sous='Les petits génies du numérique · Clavier, souris, bureau, dossiers et Writer · 8 parties · une séance complète de 2 heures · <b>nouveaux exercices</b>',
  but="Ce niveau donne les bases sans lesquelles l'élève sera bloqué dans toutes les séances : taper au clavier, ranger et retrouver ses fichiers, écrire et mettre en forme dans Writer. Une fois le niveau 1 réussi, il peut suivre Scratch, Python et la robotique au même rythme que les autres.",
  sec=('Le clavier', "L'ordinateur"),
  regles=[
    "Chaque partie dure 12 minutes : je montre 3 min au grand écran, vous faites 8 min, je vérifie 1 min.",
    "Les exercices ★ sont pour tout le monde. Les exercices ★★ sont pour ceux qui ont fini avant les autres.",
    "Chaque partie a au moins 2 types d'exercices : recopier, jeu oral, corriger, dictée, pas à pas, mission seul, défi.",
    "Quand je dis « Stop ! », on lâche la souris et on regarde le grand écran.",
    "Un élève à l'aise aide son voisin, sans toucher sa souris.",
  ],
  sites=[('Ratatype', 'ratatype.com/fr/courses/french · 19 leçons pour le clavier AZERTY'),
         ('Tapotons', 'tapotons.fr · exercices simples de frappe'),
         ('ClaviHERO', 'dysclick.fr/clavihero · jeu de clavier pour les 6-10 ans')],
  sans_internet="Sans internet, la partie clavier se fait dans Writer en recopiant les lignes grises des parties.",
  accueil="Accueil. Chaque élève allume son PC, ouvre Writer et Paint. Explique les règles (encadré suivant).",
  pause="Pause (10 min)",
  parties=[
   dict(L='A', titre='Les doigts et la souris', obj='placer ses doigts sur le clavier et bien utiliser la souris',
     montre="je pose mes doigts sur Q S D F et J K L M, je montre les petites bosses sur F et J, puis je montre les 3 boutons d'une fenêtre : — (réduire), □ (agrandir), ✕ (fermer).",
     faire='1, 2, 4, 5', dire="« Chaque doigt a sa maison sur le clavier. Les petites bosses sur F et J t'aident à la retrouver sans regarder. »",
     e1=[
       ex(1, 'Les doigts en paires', 'Recopier', p(f"Doigts sur {k('Q')} {k('S')} {k('D')} {k('F')} et {k('J')} {k('K')} {k('L')} {k('M')}. Dans Writer, recopie 2 fois :") + rec('fjfj dkdk slsl qmqm', 'ffjj ddkk ssll qqmm', 'fds jkl fds jkl')),
       ex(1, 'Jacques a dit… avec les doigts', 'Jeu oral', p("L'animateur dit un doigt, les élèves tapent la bonne lettre sans regarder : « index gauche » → f · « auriculaire droit » → m · « majeur gauche » → d · « annulaire droit » → l · « index droit » → j · « auriculaire gauche » → q.") + corr("index gauche f, index droit j, majeur d / k, annulaire s / l, auriculaire q / m.")),
       ex(2, 'Leçon en ligne', 'Site', p("ratatype.com/fr/courses/french → leçon 1. Plus petits : dysclick.fr/clavihero.")),
     ],
     e2=[
       ex(1, 'Un soleil dans Paint', 'Pas à pas', etapes("Démarrer → tape « Paint » → Entrée.", f"Choisis la forme <b>Ellipse</b>. Garde {k('Maj ⇧')} appuyée et glisse : tu obtiens un rond parfait.", "Choisis le <b>Pot de peinture</b>, une couleur jaune, clique dans le rond.", "Avec l'outil <b>Ligne</b>, dessine 8 rayons autour du soleil.")),
       ex(1, 'Mission fenêtre', 'Mission seul', p("Réduis Paint (—), puis fais-le revenir en cliquant sur son icône dans la barre des tâches. Agrandis-le (□), remets-le en petit, puis ferme-le (✕ → Ne pas enregistrer). Recommence avec Writer.")),
       ex(2, 'Le drapeau de Madagascar', 'Défi', p("Dans Paint, avec l'outil <b>Rectangle</b> et le pot de peinture, dessine le drapeau : une bande blanche à gauche, une bande rouge en haut à droite, une bande verte en bas à droite.")),
     ],
     verif=["Mes doigts trouvent seuls Q S D F et J K L M.", "J'ai dessiné un soleil rond et colorié.", "Je sais réduire, agrandir et fermer une fenêtre."],
     reussi="l'élève tape les paires de lettres doigts en place et manipule une fenêtre sans aide."),

   dict(L='B', titre='Majuscules, espace, effacer', obj='écrire correctement des noms et des phrases simples',
     montre=f"j'écris une ville dans Writer avec {k('Maj ⇧')}, je mets un espace, je fais une faute et je l'efface avec {k('← Retour arrière')}, puis une autre avec {k('Suppr')}.",
     faire='1, 2, 4, 5', dire="« Les noms de personnes et de villes commencent par une majuscule. Une phrase aussi. »",
     e1=[
       ex(1, 'Prénoms et villes', 'Recopier', rec('Fara Tojo Nomena Andry', 'Fianarantsoa Mahajanga Toliara Antsirabe')),
       ex(1, 'La chasse aux erreurs', 'Corriger', p("L'animateur écrit au grand écran : « nous allons a l ecole le lundi avec mon frere ». Les élèves le recopient puis le corrigent : majuscule, apostrophe (touche 4), accents, point final.") + corr("Nous allons à l'école le lundi avec mon frère.")),
       ex(2, 'Leçon en ligne', 'Site', p("Ratatype → leçon 2.")),
     ],
     e2=[
       ex(1, "Ma fiche d'identité", 'Pas à pas', etapes("Démarrer → « Writer » → Entrée.", f"Écris ces 4 lignes, avec {k('Entrée')} à la fin de chacune, et complète :") + rec("Nom : …", "Prénom : …", "Ville : …", "Mon jour de cours : …")),
       ex(1, 'Villes et amis', 'Mission seul', p("Écris le nom de 3 villes de Madagascar et les prénoms de 3 amis. Chaque nom commence par une majuscule, un espace entre chaque mot.")),
       ex(2, 'Suppr ou Retour arrière ?', 'Défi', p(f"Écris <i>bonjour</i>. Clique au milieu du mot. Appuie une fois sur {k('Suppr')}, puis une fois sur {k('← Retour arrière')}. Quelle lettre part à chaque fois ?") + corr("Suppr efface la lettre à droite du curseur, Retour arrière celle de gauche.")),
     ],
     verif=["Mes noms commencent par une majuscule.", "J'ai corrigé la phrase de la chasse aux erreurs.", "Je sais effacer avec Suppr et avec Retour arrière."],
     reussi="la fiche d'identité est écrite sans aide, avec majuscules et espaces."),

   dict(L='C', titre='Accents et ponctuation', obj='taper é, è, à, ù, ç, ê et les signes . , ? ! sur un clavier AZERTY',
     montre="je montre é (2), è (7), ç (9), à (0), ù (à côté du M), puis l'accent ^ suivi de e pour faire ê.",
     faire='1, 2, 4, 5', dire="« Les accents sont cachés sur les touches des chiffres. Pour ê, on appuie d'abord sur ^, puis sur e. »",
     e1=[
       ex(1, 'Où se cachent les accents ?', 'Jeu oral', tab(['Je veux', 'Touche', 'Je veux', 'Touche'], [
           ['é', 'touche 2, sans Maj', '.', 'Maj + touche ; .'], ['è', 'touche 7, sans Maj', ',', 'touche , ?'],
           ['ç', 'touche 9, sans Maj', '?', 'Maj + touche , ?'], ['à', 'touche 0, sans Maj', '!', 'touche ! §'],
           ['ù', 'touche ù %', 'ê', 'touche ^ puis e']]) + p("L'animateur écrit un mot au tableau, les élèves le tapent : été · très · voilà · garçon · où · fête.")),
       ex(1, 'Recopie les phrases', 'Recopier', rec("Le caméléon change de couleur.", "Mon père va à la forêt.", "Ce garçon est très gentil !", "Où est la clé ?")),
       ex(2, 'Petite dictée', 'Dictée', p("L'animateur dicte : « Le bébé zébu a soif. Il boit l'eau de la rivière ! » Puis on compare avec le texte au grand écran.")),
     ],
     e2=[
       ex(1, 'Le mot souligné en rouge', 'Pas à pas', etapes("Écris exprès <i>foret</i> (sans accent).", "Il est souligné en rouge : fais un clic droit dessus.", "Clique sur le bon mot proposé : <b>forêt</b>.", "Fais pareil avec <i>tres</i> et <i>ecole</i>.")),
       ex(1, 'Mon animal en 3 phrases', 'Mission seul', p("Écris 3 phrases sur ton animal préféré : une qui finit par un point, une question (?) et une phrase joyeuse (!).") + p("<i>Exemple : Le lémurien vit dans la forêt. Est-ce qu'il mange des fruits ? Il saute très haut !</i>")),
       ex(2, 'Les mots chapeau', 'Défi', p("Écris 5 mots avec ê ou â, par exemple : fête, tête, forêt, gâteau, château.")),
     ],
     verif=["J'ai tapé é, è, à, ù, ç et ê.", "Mes phrases finissent par . ? ou !", "J'ai corrigé un mot souligné en rouge."],
     reussi="les 4 phrases de l'exercice 2 sont recopiées sans faute d'accent."),

   dict(L='D', titre='Mon dossier sur le Bureau', obj='créer son dossier personnel et ses sous-dossiers',
     montre="clic droit sur le Bureau → Nouveau → Dossier → j'écris mon prénom → Entrée → double-clic pour l'ouvrir.",
     faire='1, 2, 4, 5', dire="« Un dossier, c'est une boîte. Dans une boîte, on peut ranger des feuilles… et d'autres boîtes. »",
     e1=[
       ex(1, 'La rangée du haut', 'Recopier', rec('zeze ruru tyty iuiu opop', 'aze rty uio p aze rty uio p')),
       ex(1, 'Les mots de la rangée du haut', 'Recopier vite', p("Ces mots n'utilisent que la rangée du haut. Tape-les 2 fois :") + rec('patate papier toupie poutre route')),
       ex(2, 'Leçon en ligne', 'Site', p("Ratatype → leçon suivante.")),
     ],
     e2=[
       ex(1, 'Créer mes boîtes', 'Pas à pas', etapes("Réduis les fenêtres (—) pour voir le Bureau.", "Clic droit sur un espace vide → Nouveau → Dossier → écris ton prénom → Entrée.", "Double-clique dessus, puis crée dedans 3 dossiers : <b>Dessins</b>, <b>Écrits</b>, <b>Projets</b>.", "Ton dossier existe déjà ? Crée seulement ce qui manque.")),
       ex(1, 'Mission Projets', 'Mission seul', p("Dans <b>Projets</b>, crée seul deux dossiers : <b>Scratch</b> et <b>Robotique</b>.")),
       ex(2, 'Vrai ou faux ?', 'Questions', p("a) Un dossier peut contenir d'autres dossiers. b) On ouvre un dossier avec un seul clic. c) On ne peut jamais changer le nom d'un dossier.") + corr("a) vrai · b) faux, il faut un double-clic · c) faux, on peut le renommer.")),
     ],
     verif=["Mon dossier porte mon prénom.", "Il contient Dessins, Écrits et Projets.", "J'ai créé Scratch et Robotique seul."],
     reussi="Bureau → Prénom → Dessins / Écrits / Projets existe, créé sans aide."),

   dict(L='E', titre='Enregistrer et rouvrir', obj='enregistrer un texte au bon endroit et le retrouver',
     montre="Fichier → Enregistrer sous → Bureau → prénom → Écrits → nom du fichier → Enregistrer ; je ferme Writer et je rouvre le fichier.",
     faire='1, 2, 4, 5', dire="« Si on n'enregistre pas, le travail disparaît quand on ferme. Enregistrer, c'est ranger sa feuille dans la bonne boîte. »",
     e1=[
       ex(1, 'La rangée du bas', 'Recopier', rec('wxw cvc bnb wxcv bn', 'un beau voyage en bus')),
       ex(1, 'Course de 2 minutes', 'Vitesse', p("L'animateur lance le chronomètre : tape « J'aime mon école » le plus de fois possible en 2 minutes, sans faute, une fois par ligne. Compte tes lignes.")),
       ex(2, 'Leçon en ligne', 'Site', p("Ratatype → leçon suivante.")),
     ],
     e2=[
       ex(1, 'Enregistrer pas à pas', 'Pas à pas', etapes("Writer : écris <i>Mon animal préféré, c'est … parce que …</i>", "Fichier → Enregistrer sous… → Bureau → ton prénom → <b>Écrits</b>.", "Nom : <b>animal-prefere</b> → Enregistrer (garde le format ODF si on te demande).", "Ferme Writer, puis rouvre le fichier par un double-clic.")),
       ex(1, 'Ajouter et enregistrer vite', 'Mission seul', p(f"Ajoute une phrase dans animal-prefere, puis enregistre avec {k('Ctrl')} + {k('S')}. Ferme et rouvre pour vérifier.")),
       ex(2, 'Retrouver avec la recherche', 'Défi', p("Ferme tout. Clique sur Démarrer, tape <i>animal</i> : ton fichier apparaît. Ouvre-le directement depuis là.")),
     ],
     verif=["Mon fichier est dans Écrits et s'appelle animal-prefere.", "Je l'ai fermé puis rouvert seul.", "J'ai utilisé Ctrl + S."],
     reussi="le texte réapparaît après fermeture, avec la phrase ajoutée."),

   dict(L='F', titre='Renommer, déplacer, supprimer', obj='organiser ses fichiers et utiliser la Corbeille',
     montre="clic droit → Copier / Coller ; clic droit → Renommer ; glisser un fichier sur un dossier ; clic droit → Supprimer ; Corbeille → Restaurer.",
     faire='1, 2, 4, 5', dire="« Un fichier supprimé n'est pas perdu tout de suite : il attend dans la Corbeille. »",
     e1=[
       ex(1, 'Les chiffres', 'Recopier', p(f"Sur un clavier AZERTY, les chiffres se tapent avec {k('Maj ⇧')} :") + rec('0 9 8 7 6 5 4 3 2 1', 'Le 26 juin 1960.', 'Nous sommes 15 dans la classe.')),
       ex(1, 'Calculs tapés', 'Dictée de calculs', p("L'animateur dicte, les élèves tapent le calcul et le résultat :") + rec('6 + 3 = 9', '12 - 5 = 7', '4 + 8 = 12', '20 - 10 = 10') + p(f"( + : {k('Maj')} + touche = ; − : touche 6 ; = : touche = )")),
       ex(2, 'Leçon en ligne', 'Site', p("Ratatype → leçon des chiffres.")),
     ],
     e2=[
       ex(1, 'Les 5 gestes', 'Pas à pas', tab(['Action', 'Comment'], [
           ['Copier', 'Clic droit sur le fichier → Copier, puis clic droit dans le dossier → Coller'],
           ['Renommer', 'Clic droit → Renommer (ou F2) → nouveau nom → Entrée'],
           ['Déplacer', 'Glisser le fichier sur le dossier, lâcher'],
           ['Supprimer', 'Clic droit → Supprimer'],
           ['Récupérer', 'Corbeille → clic droit → Restaurer']])),
       ex(1, 'Mission brouillon', 'Mission seul', p("Fais une copie de <b>animal-prefere</b> dans Écrits. Renomme la copie <b>brouillon</b>, déplace-la dans Projets, supprime-la, puis restaure-la.")),
       ex(2, 'Trier ses fichiers', 'Défi', p("Dans Écrits : clic droit dans un espace vide → Trier par → Nom, puis Date de modification. Qu'est-ce qui change ?") + corr("l'ordre des fichiers : par ordre alphabétique, puis du plus récent au plus ancien (ou l'inverse).")),
     ],
     verif=["J'ai copié, renommé, déplacé, supprimé et restauré.", "J'ai tapé les chiffres avec Maj.", "Le fichier brouillon est dans Projets."],
     reussi="le fichier brouillon se trouve dans Projets à la fin, et animal-prefere est toujours dans Écrits."),

   dict(L='G', titre='Copier-coller et mise en forme', obj='copier du texte et le mettre en forme dans Writer',
     montre="je sélectionne une phrase, Ctrl + C, Ctrl + V, Ctrl + Z ; puis je mets un titre en grand, gras, souligné et centré.",
     faire='1, 2, 4, 5', dire="« La règle magique de Writer : d'abord je sélectionne, ensuite je choisis. »",
     e1=[
       ex(1, 'Les raccourcis', 'Associer', tab(['Raccourci', 'Action'], [
           [f"{k('Ctrl')} + {k('S')}", 'Enregistrer'], [f"{k('Ctrl')} + {k('A')}", 'Tout sélectionner'],
           [f"{k('Ctrl')} + {k('C')}", 'Copier'], [f"{k('Ctrl')} + {k('V')}", 'Coller'], [f"{k('Ctrl')} + {k('Z')}", 'Annuler']])
           + p("Jeu à l'envers : l'animateur montre 2 touches avec ses doigts, la classe dit l'action.")),
       ex(1, 'Coller, annuler, tout en gras', 'Pratiquer', p(f"Écris <i>Madagascar, l'île rouge.</i> Copie-colle la phrase 4 fois. Annule le dernier collage avec {k('Ctrl')} + {k('Z')}. Puis {k('Ctrl')} + {k('A')} et mets tout en gras.") + corr("il reste 4 lignes, toutes en gras.")),
       ex(2, 'Leçon en ligne', 'Site', p("Ratatype → leçon suivante.")),
     ],
     e2=[
       ex(1, 'Une invitation', 'Pas à pas', p("1. Écris <b>INVITATION</b>, puis 3 lignes :") + rec('Quoi : la fête de Digital Kids', 'Quand : samedi à 10 heures', 'Où : dans notre salle') + p("2. Sélectionne le titre → taille 26 → G (gras) → S (souligné) → Centrer.") + p("3. Sélectionne le mot <i>samedi</i> → couleur rouge.")),
       ex(1, 'Enregistrer mon invitation', 'Mission seul', p("Enregistre dans <b>Écrits</b> sous le nom <b>invitation</b>. Vérifie : grand titre, peu de mots, 2 ou 3 couleurs au maximum.")),
       ex(2, 'Une liste à puces', 'Défi', p("Sélectionne les 3 lignes Quoi / Quand / Où, puis clique sur le bouton <b>Puces</b> (•). Ajoute en bas <i>Par</i> + ton prénom, en italique, aligné à droite.")),
     ],
     verif=["J'ai annulé avec Ctrl + Z.", "Mon titre est grand, gras, souligné, centré.", "J'ai enregistré invitation."],
     reussi="l'élève utilise Ctrl + C / Ctrl + V / Ctrl + Z et met le titre en forme sans aide."),

   dict(L='H', titre='Image, vitesse et bilan', obj='insérer une image et mesurer ses progrès au clavier',
     montre="Insertion → Image → je choisis une image → je la réduis par un coin → je la centre ; puis je montre Format → Style de page → Paysage.",
     faire='1, 3, 4', dire="« Regarde tout ce que tu sais faire maintenant ! On mesure tes progrès. »",
     e1=[
       ex(1, 'Test de vitesse', 'Mesurer', p("Recopie ce texte pendant 2 minutes (chronomètre de l'animateur), puis compte les mots :") + rec("Le baobab est un très grand arbre.", "On le trouve près de Morondava.") + p("Résultat : ______ mots en 2 minutes.")),
       ex(2, 'Dictée finale', 'Dictée', p("L'animateur dicte : « Je sais ranger mes fichiers, écrire vite et décorer mes textes. Bravo à moi ! »")),
     ],
     e2=[
       ex(1, 'Une image dans mon invitation', 'Pas à pas', etapes("Rouvre <b>invitation</b>.", "Clique sous le texte → Insertion → Image… → choisis une image dans <b>Dessins</b> (ton soleil de la partie A).", "Réduis-la par un coin, puis centre-la.") + p("Pas d'image ? Dessine dans Paint, enregistre dans Dessins, puis insère.")),
       ex(1, 'Enregistrer la page finale', 'Mission seul', p(f"Enregistre avec {k('Ctrl')} + {k('S')}. Montre ta page à ton voisin : il dit ce qu'il préfère.")),
       ex(2, 'La page en paysage', 'Défi', p("Format → Style de page… → onglet Page → <b>Paysage</b> → OK. Ton invitation est maintenant couchée. Remets-la en Portrait si elle était plus jolie avant.")),
     ],
     verif=["Mon image est dans ma page, centrée.", "J'ai noté mon score de vitesse.", "J'ai enregistré."],
     reussi="la page contient titre + texte + image. L'élève peut suivre normalement le reste du programme."),
  ],
  bilan=[('Quelle touche donne é ?', 'La touche 2, sans Maj.'),
         ('Où va un fichier supprimé ?', 'Dans la Corbeille ; on peut le restaurer.'),
         ('Que faut-il faire avant de choisir une couleur ?', 'Sélectionner le texte.')],
  suivi_col='Vitesse',
  conseil="quand un élève a réussi les 8 parties, félicite-le devant la classe et donne-lui le badge « Maître du clavier · Niveau 1 ». S'il est encore lent au clavier, il continue Ratatype à la maison ou pendant les défis bonus.",
)

# =====================================================================
#                              NIVEAU 2
# =====================================================================
LAB_B = ['R#...', '..#.#', '#...#', '###..', '...#D']
LAB_H = ['...D', '.##.', '.#..', 'R..#']

N2 = dict(
  fichier='rattrapage-niveau-2-v2.pdf',
  titre='Rattrapage · Niveau 2',
  sous='Les petits génies du numérique · Créativité et logique (Mois 2) puis programmation par blocs (Mois 3) · 8 parties · une séance complète de 2 heures · <b>nouveaux exercices</b>',
  but="Le niveau 2 apprend à réfléchir comme un programmeur : observer, trouver une règle, déduire avec des indices, donner des ordres dans le bon ordre. Ensuite l'élève programme avec des blocs : Code.org, Scratch (boucle, si / sinon) et le labyrinthe. Avant de commencer : l'élève doit avoir réussi le niveau 1 (clavier, dossiers, Writer).",
  sec=('Je comprends', 'Je programme'),
  sec_ad={'A': 'Je pratique', 'B': 'Je pratique', 'C': 'Je pratique', 'D': 'Je pratique'},
  regles=[
    "Chaque partie dure 12 minutes : je montre 3 min au grand écran, vous faites 8 min, je vérifie 1 min.",
    "Les exercices ★ sont pour tout le monde. Les ★★ sont pour ceux qui ont fini avant.",
    "Chaque partie a deux moitiés : « Je comprends » (logique, prédire, jeu oral) et « Je pratique / Je programme » (sur l'ordinateur).",
    "Quand je dis « Stop ! », on lâche la souris et on regarde le grand écran.",
    "Dans les jeux en binôme, on parle doucement et on respecte le tour de l'autre.",
  ],
  sites=[('Code.org', 'studio.code.org/s/hourofcode/lessons/1/levels/1 · labyrinthe en blocs'),
         ('Tangram', 'logicieleducatif.fr/jeu/tangram-en-ligne · ou lutin-malin.fr/application/jeu-tangram'),
         ('Blockly Games', 'blockly.games/maze?lang=fr · labyrinthe, 10 niveaux'),
         ('Scratch', 'scratch.mit.edu/projects/editor · éditeur direct, sans compte')],
  sans_internet="Sans internet : les exercices « Je comprends » se font sur papier ou au tableau, et Scratch peut être installé hors ligne (Scratch Desktop).",
  accueil="Accueil. Chaque élève ouvre Writer et 2 onglets : Blockly Games et le Tangram. Explique les règles.",
  pause="Pause (10 min). Ouvrir les onglets Code.org et Scratch.",
  parties=[
   dict(L='A', titre='Affiche créative et jeux de logique', obj='créer une affiche claire et jolie ; observer, comparer, classer',
     montre="je montre une affiche ratée (petit titre, trop de texte, 6 couleurs) et je demande à la classe ce qui ne va pas. Puis je fais deviner : 3, 6, 9, 12, … ?",
     faire='1, 2, 4, 5', dire="« Une bonne affiche se comprend en 3 secondes. Et un bon programmeur sait observer : trouver la règle, trouver l'intrus. »",
     e1=[
       ex(1, 'Trouve la suite', 'Logique', rec('3  6  9  12  …', '20  18  16  14  …', '1  3  9  27  …', '■  ■  ●  ■  ■  ●  …') + corr("15 (on ajoute 3) · 12 (on enlève 2) · 81 (on multiplie par 3) · ■ (le motif ■ ■ ● recommence).")),
       ex(1, "Trouve l'intrus", 'Jeu oral', p("a) mangue · banane · ananas · carotte &nbsp; b) Paint · Writer · Scratch · imprimante &nbsp; c) 10 · 20 · 30 · 35 · 40 &nbsp; d) lundi · mardi · juillet · vendredi") + corr("carotte (un légume, pas un fruit) · imprimante (un appareil, pas un logiciel) · 35 (pas une dizaine) · juillet (un mois, pas un jour).")),
       ex(2, 'Matériel ou logiciel ?', 'Classer', p("clavier · Paint · écran · Scratch · souris · Writer → matériel (on peut le toucher) ou logiciel (un programme dans l'ordinateur) ?") + corr("matériel : clavier, écran, souris · logiciel : Paint, Scratch, Writer.")),
     ],
     e2=[
       ex(1, "L'affiche de la fête", 'Pas à pas', etapes("Writer : titre <b>GRANDE FÊTE</b>, taille 36, gras, centré.", "Dessous, 3 lignes courtes : quoi, quand, où.", "Ajoute une image (Insertion → Image).", "Enregistre dans ton dossier sous <b>affiche-fete</b>.")),
       ex(1, 'Note de 0 à 4', 'Vérifier', p("Échange de place avec ton voisin. Donne 1 point par règle respectée : ☐ grand titre ☐ une image ☐ peu de mots ☐ 3 couleurs au maximum. Dis-lui ce qu'il peut améliorer.")),
       ex(2, 'Une suite à deviner', 'Défi', p("Ajoute en bas de ton affiche une suite logique de ton invention (avec des nombres ou des formes). La classe doit trouver la suite.")),
     ],
     verif=["J'ai trouvé les 4 suites.", "Mon affiche a au moins 3 points sur 4.", "J'ai trouvé les 4 intrus."],
     reussi="l'affiche est lisible de loin et l'élève explique la règle d'une suite."),

   dict(L='B', titre='Algorithme et code ludique', obj="comprendre l'ordre des instructions avec avancer, tourner, répéter",
     montre="je dessine au tableau une grille de 4 × 4 avec un robot. La classe me dit les flèches pour aller à l'arrivée. Puis je montre qu'au lieu de dire 3 fois « avance », on dit « répète 3 fois : avance ».",
     faire='1, 2, 4, 5', dire="« Un robot ne comprend que quelques ordres : avancer, tourner, répéter. Avec eux, on peut le guider partout. »",
     e1=[
       ex(1, 'Le labyrinthe sur grille', 'Flèches', '<div class="cote">' + grille(LAB_B) + '<div>' + p(f"R est le robot, {DRAP} est l'arrivée. Les cases noires sont des murs.") + p("Écris les flèches (→ ← ↑ ↓) pour aller à l'arrivée, une case par flèche.") + '</div></div>' + corr("↓ → ↓ → → ↓ → ↓ (8 flèches).")),
       ex(1, 'Raccourcis avec répéter', 'Réécrire', p("Réécris en plus court : « avance, tourne à gauche, avance, tourne à gauche, avance, tourne à gauche, avance, tourne à gauche ». Quelle forme le robot dessine-t-il ?") + corr("répéter 4 fois : avance, tourne à gauche. Il dessine un carré.")),
       ex(2, 'Le robot dessinateur', 'Jeu en binôme', p("Par deux, dos à dos : l'un dessine une forme simple sur une grille de son cahier, puis la dicte avec avance / tourne. L'autre dessine. On compare : est-ce le même dessin ?")),
     ],
     e2=[
       ex(1, 'Blockly Games, niveaux 1 à 4', 'Site', p("blockly.games/maze?lang=fr → niveaux 1 à 4 : glisse les blocs avancer et tourner, puis clique sur « Exécuter le programme ».")),
       ex(1, 'Prédire puis vérifier', 'Mission seul', p("Avant chaque clic sur Exécuter, dis à ton voisin où le personnage va s'arrêter. Compte combien de fois tu avais raison.")),
       ex(2, 'Le moins de blocs', 'Défi', p("Au niveau 4, utilise le bloc répéter pour avoir le moins de blocs possible. Combien en as-tu utilisé ?")),
     ],
     verif=["J'ai écrit le chemin du labyrinthe.", "J'ai raccourci avec répéter.", "J'ai réussi les niveaux 1 à 4."],
     reussi="l'élève guide le robot avec avancer / tourner et sait raccourcir avec répéter."),

   dict(L='C', titre='Déduction : code secret et Tangram', obj='résoudre un problème avec des indices et assembler une figure',
     montre="je montre le cadenas au tableau et je résous la ligne « rien n'est bon » avec la classe : on barre ces chiffres. Puis j'ouvre le Tangram en ligne et je place les 2 grands triangles.",
     faire='1, 2, 4, 5', dire="« Un détective ne devine pas : il utilise les indices pour éliminer les mauvaises réponses. Les programmeurs font pareil pour trouver un bug. »",
     e1=[
       ex(1, 'Le cadenas à 3 chiffres', 'Déduction', p("Le code a 3 chiffres différents.") + tab(['Code essayé', 'Indice'], [
           ['5 2 3', "rien n'est bon"], ['1 4 7', '1 chiffre bon et bien placé'], ['1 8 9', '1 chiffre bon mais mal placé'],
           ['9 6 4', '2 chiffres bons mais mal placés'], ['8 0 6', '1 chiffre bon mais mal placé']])
           + corr("6 9 7. (5, 2, 3 sont faux. Dans 1 4 7, le bon chiffre bien placé est 7 en 3e place. 9 et 6 sont dans le code mais pas à la place essayée : 9 au milieu et 6 au début.)")),
       ex(1, 'Le Mastermind', 'Déduction', p("Code de 3 couleurs parmi Rouge, Bleu, Vert, Jaune (pas deux fois la même). ● = bonne couleur bien placée, ○ = bonne couleur mal placée.")
           + tab(['Essai', 'Réponse'], [['Rouge – Bleu – Vert', '○ ○'], ['Jaune – Rouge – Bleu', '○ ○ ○']])
           + corr("Bleu – Jaune – Rouge. (L'essai 2 a les 3 bonnes couleurs, toutes mal placées. L'essai 1 dit que Rouge n'est pas 1er et Bleu pas 2e.)")),
       ex(2, 'Les pièces du Tangram', 'Observer', p("Parmi les 7 pièces : combien de grands triangles ? de petits triangles ? de triangles moyens ?") + corr("2 grands, 2 petits, 1 moyen (+ 1 carré et 1 parallélogramme).")),
     ],
     e2=[
       ex(1, 'Le Tangram en ligne', 'Site', p("logicieleducatif.fr/jeu/tangram-en-ligne (ou lutin-malin.fr/application/jeu-tangram). Fais 2 figures : une maison et un animal. Astuce : commence par les 2 grands triangles.")),
       ex(1, 'Plus ou moins', 'Mission en binôme', p("L'un pense à un nombre entre 1 et 100 et l'écrit caché. L'autre propose un nombre ; on répond « plus grand » ou « plus petit ». Qui trouve en 7 essais ou moins ?")),
       ex(2, 'La bonne méthode', 'Défi', p("Explique pourquoi on trouve toujours en 7 essais si l'on commence par 50.") + corr("à chaque essai on garde seulement la moitié des nombres : 100 → 50 → 25 → 13 → 7 → 4 → 2 → 1.")),
     ],
     verif=["J'ai trouvé le code du cadenas.", "J'ai trouvé le code du Mastermind.", "J'ai réussi 2 figures de Tangram."],
     reussi="l'élève explique comment un indice élimine des possibilités."),

   dict(L='D', titre='Stratégie et coordonnées', obj='anticiper au Morpion, se repérer avec des coordonnées, résoudre en équipe',
     montre="je joue au Morpion contre la classe au tableau en disant tout haut mes 2 questions : 1) puis-je gagner ? 2) dois-je bloquer ? Puis je montre une grille avec des lettres et des chiffres.",
     faire='1, 2, 4, 5', dire="« Aux jeux de stratégie, on réfléchit avant de jouer : puis-je gagner ? dois-je bloquer ? C'est comme ça qu'un ordinateur joue. »",
     e1=[
       ex(1, 'Bloquer ou gagner ?', 'Stratégie', '<div class="cote">' + grille(['OO.', '.X.', 'X..'], ['A', 'B', 'C'], ['1', '2', '3']) + '<div>' + p("C'est à X de jouer. Dans quelle case doit-il jouer ? Pourquoi ?") + '</div></div>' + corr("C1. X bloque la ligne de O (A1 – B1 – C1) et gagne en même temps avec la diagonale A3 – B2 – C1.")),
       ex(1, 'Les coordonnées', 'Repérage', '<div class="cote">' + grille(['...B.', '.....', 'B....', '..B..'], ['A', 'B', 'C', 'D', 'E'], ['1', '2', '3', '4']) + '<div>' + p("Chaque B est un bateau. Écris la case de chaque bateau (lettre + chiffre). Puis dessine un rond dans la case E2.") + '</div></div>' + corr("D1 · A3 · C4.")),
       ex(2, 'Qui gagne ?', 'Réfléchir', p("Au Morpion, si les deux joueurs jouent sans jamais se tromper, qui gagne ?") + corr("personne : la partie finit toujours par un match nul.")),
     ],
     e2=[
       ex(1, 'Bataille navale dans Writer', 'Mission en binôme', p("Tableau → Insérer un tableau → 5 colonnes, 5 lignes. Chacun cache 3 bateaux (une case chacun) dans son tableau. À tour de rôle, on dit une case (« C4 ! ») ; réponse « touché » ou « dans l'eau ». Le premier qui coule les 3 bateaux gagne.")),
       ex(1, 'Morpion géant', "Jeu d'équipe", p("Au tableau, la classe en 2 équipes. Avant de jouer, l'équipe doit dire tout haut : « On peut gagner ? On doit bloquer ? »")),
       ex(2, 'Invente un jeu', 'Défi', p("Dessine une grille de 4 × 4 et invente une règle : il faut aligner 4 signes. Joue une partie avec ton voisin.")),
     ],
     verif=["J'ai trouvé la bonne case au Morpion.", "J'ai écrit les coordonnées des 3 bateaux.", "J'ai joué à la Bataille navale dans Writer."],
     reussi="l'élève explique sa stratégie (gagner ou bloquer) et lit des coordonnées sans erreur."),

   dict(L='E', titre="Donner des ordres : l'algorithme", obj="comprendre qu'un programme est une suite d'ordres, dans le bon ordre",
     montre="je demande à un élève de me dire comment me brosser les dents. S'il oublie une étape ou se trompe d'ordre, je fais exactement ce qu'il dit (et c'est drôle).",
     faire='1, 2, 4, 5', dire="« Un ordinateur ne devine rien. Il fait exactement ce qu'on lui dit, dans l'ordre. Une liste d'ordres, ça s'appelle un algorithme. »",
     e1=[
       ex(1, 'Remets dans le bon ordre', 'Ordonner', p("Dans Writer, recopie ces lignes, puis remets-les dans l'ordre avec couper / coller (Ctrl + X, Ctrl + V) :") + rec("Rincer la bouche.", "Prendre la brosse à dents.", "Brosser les dents 2 minutes.", "Mettre le dentifrice sur la brosse.") + corr("Prendre la brosse → Mettre le dentifrice → Brosser → Rincer.")),
       ex(1, 'Le robot dessinateur au tableau', 'Jeu oral', p("L'animateur dicte à toute la classe : « Départ en bas à gauche. Avance de 2. Tourne à droite. Avance de 2. Tourne à droite. Avance de 2. » Chacun dessine sur une grille. Quelle forme ? On compare.") + corr("3 côtés d'un carré (un carré pas fermé).")),
       ex(2, "Trouve l'ordre faux", 'Corriger', p("« Allumer l'ordinateur → Taper son texte → Ouvrir Writer. » Qu'est-ce qui ne va pas ?") + corr("il faut ouvrir Writer avant de taper son texte.")),
     ],
     e2=[
       ex(1, 'Code.org Labyrinthe', 'Site', p("Ouvre studio.code.org/s/hourofcode/lessons/1/levels/1. Fais les niveaux 1 à 9 : glisse les blocs avancer et tourner sous « quand exécuter », puis clique sur Exécuter.")),
       ex(1, 'Chasse au bug', 'Mission en binôme', p("Au niveau 9, chacun met exprès <b>un</b> mauvais bloc dans le programme et passe la souris au voisin. Le voisin clique sur Exécuter, trouve le bug et le corrige.")),
       ex(2, 'Moins de blocs', 'Défi', p("Refais un niveau en utilisant le nombre de blocs conseillé par le site.")),
     ],
     verif=["J'ai remis la liste dans l'ordre.", "J'ai réussi les niveaux 1 à 9 de Code.org.", "J'ai trouvé et corrigé un bug."],
     reussi="l'élève explique avec ses mots : « un programme, c'est des ordres dans le bon ordre »."),

   dict(L='F', titre='Scratch : parler, bouger, répéter', obj='faire parler, grandir et bouger un personnage, et répéter une action',
     montre=f"j'ouvre scratch.mit.edu/projects/editor, je mets {b('quand ⚑ est cliqué')} puis {b('dire Salut ! pendant 2 secondes')} puis {b('penser Hmm… pendant 2 secondes')} et je clique sur le drapeau vert.",
     faire='1, 2, 4, 5', dire="« Dans Scratch, on emboîte des blocs comme des Lego. La boucle « répéter » évite d'écrire 10 fois la même chose. »",
     e1=[
       ex(1, 'La famille des blocs', 'Associer', tab(['Bloc', 'Famille'], [
           [b('tourner de 15 degrés'), 'Mouvement (bleu)'], [b('changer la taille de 10'), 'Apparence (violet)'],
           [b('jouer le son Miaou'), 'Son (rose)'], [b('quand la touche espace est pressée'), 'Événements (jaune)'],
           [b('attendre 1 secondes'), 'Contrôle (orange)']]) + p("Jeu : je dis un bloc, les élèves cliquent sur la bonne famille à gauche dans Scratch.")),
       ex(1, 'Calcul de boucle', 'Prédire', p(f"{b('répéter 5 fois')} → {b('avancer de 20 pas')}. De combien de pas le chat avance-t-il ?") + corr("5 × 20 = 100 pas.")),
       ex(2, 'Quelle forme ?', 'Prédire', p(f"Avec le stylo baissé : {b('répéter 3 fois')} → {b('avancer de 100 pas')} {b('tourner de 120 degrés')}. Quelle forme le chat dessine-t-il ?") + corr("un triangle (3 côtés, 3 × 120 = 360 degrés : un tour complet).")),
     ],
     e2=[
       ex(1, 'Le chat se présente', 'Pas à pas', etapes("Ouvre scratch.mit.edu/projects/editor.", f"Glisse {b('quand ⚑ est cliqué')}, puis dessous {b('dire Salut ! pendant 2 secondes')}.", f"Ajoute {b('penser Hmm… pendant 2 secondes')} puis {b('dire J’ai … ans pendant 2 secondes')} avec ton âge.", "Clique sur le drapeau vert.")),
       ex(1, 'Le chat qui grandit', 'Mission seul', p(f"Ajoute dessous : {b('mettre la taille à 100 % de la taille initiale')} puis {b('répéter 10 fois')} avec dedans {b('changer la taille de 10')} {b('attendre 0.2 secondes')}. Quelle taille a le chat à la fin ?") + corr("100 + 10 × 10 = 200 %.")),
       ex(2, 'Le chat dessine un triangle', 'Défi', p(f"En bas à gauche : Ajouter une extension → <b>Stylo</b>. Programme : {b('effacer tout')} {b('stylo en position d’écriture')} {b('répéter 3 fois')} → {b('avancer de 100 pas')} {b('tourner de 120 degrés')}.")),
     ],
     verif=["Mon chat se présente avec mon âge.", "Mon chat grandit avec une boucle.", "Je sais calculer les pas d'une boucle."],
     reussi="le chat parle puis grandit grâce à la boucle, et l'élève prédit le résultat avant de cliquer."),

   dict(L='G', titre='Scratch : si… alors… sinon', obj='faire réagir un personnage et créer le jeu « Attrape la balle »',
     montre=f"je déplace le chat avec les flèches du clavier ({b('quand la touche flèche droite est pressée')}), puis j'ajoute la balle (« Choisir un sprite » → recherche « Ball ») et je montre le bloc {b('si … alors')}.",
     faire='1, 2, 4, 5', dire="« Un programme peut choisir : SI quelque chose est vrai, ALORS il fait ceci, SINON il fait cela. Comme nous tous les jours. »",
     e1=[
       ex(1, 'Si… alors… sinon dans la vie', 'Jeu oral', p("Je commence la phrase, la classe la termine :") + puces("SI j'ai faim, ALORS je … SINON je …", "SI la batterie du téléphone est faible, ALORS je … SINON je …", "SI c'est samedi, ALORS je viens à Digital Kids, SINON je …")),
       ex(1, 'Que va dire le chat ?', 'Prédire', p(f"{b('si score > 5 alors')} {b('dire Bravo !')} {b('sinon')} {b('dire Continue !')}") + p("a) score = 8 &nbsp; b) score = 5 &nbsp; c) score = 3") + corr("a) « Bravo ! » ; b) « Continue ! » (5 n'est pas plus grand que 5) ; c) « Continue ! ».")),
       ex(2, 'Écris tes règles', 'Écrire', p("Dans Writer, écris 2 règles « SI … ALORS … SINON … » pour le jeu de cache-cache.")),
     ],
     e2=[
       ex(1, 'Le chat obéit aux flèches', 'Pas à pas', etapes("Nouveau projet. Clique sur le chat.", f"{b('quand la touche flèche droite est pressée')} → {b('ajouter 10 à x')}.", f"{b('quand la touche flèche gauche est pressée')} → {b('ajouter -10 à x')}.", "Teste avec les flèches du clavier.")),
       ex(1, 'Attrape la balle', 'Mission guidée', etapes("Ajoute le sprite <b>Ball</b>. Dans Variables, crée la variable <b>score</b>.",
           f"Sur la balle : {b('quand ⚑ est cliqué')} {b('mettre score à 0')} {b('aller à x: 0 y: 170')} puis {b('répéter indéfiniment')} avec dedans : {b('ajouter -5 à y')}",
           f"… et toujours dans la boucle : {b('si touche Sprite1 ? alors')} → {b('ajouter 1 à score')} {b('aller à x: (nombre aléatoire entre -200 et 200) y: 170')}",
           f"… et : {b('si ordonnée y < -170 alors')} → {b('aller à x: (nombre aléatoire entre -200 et 200) y: 170')}",
           f"Sur le chat : {b('quand ⚑ est cliqué')} {b('aller à x: 0 y: -130')}. Il bouge avec les flèches (exercice 4).")),
       ex(2, 'Attention au sol', 'Défi', p(f"Quand la balle touche le sol (y < -170), ajoute aussi {b('ajouter -1 à score')}. Puis : {b('si score = 10 alors')} → {b('dire Champion !')} {b('stop tout')}.")),
     ],
     verif=["Mon chat bouge avec les flèches.", "Le score monte quand le chat attrape la balle.", "J'ai donné un exemple de si / sinon."],
     reussi="le jeu fonctionne : la balle tombe, repart en haut quand on l'attrape, et le score augmente."),

   dict(L='H', titre='Labyrinthe et présentation', obj='guider un personnage avec des boucles et présenter son travail',
     montre="j'ouvre Code.org au niveau 10 et je montre le bloc « répéter jusqu'à » ; puis je présente mon jeu de la balle en 30 secondes, comme modèle.",
     faire='1, 2, 4, 5', dire="« Les vrais programmeurs montrent leur travail et expliquent comment ils ont fait. Aujourd'hui, vous aussi. »",
     e1=[
       ex(1, 'Deux chemins', 'Flèches', '<div class="cote">' + grille(LAB_H) + '<div>' + p(f"Le robot (R) doit aller à l'arrivée ({DRAP}) sans passer par les murs noirs. Trouve <b>2 chemins</b> différents de 6 flèches.") + '</div></div>' + corr("↑ ↑ ↑ → → → &nbsp;et&nbsp; → → ↑ → ↑ ↑.")),
       ex(1, 'Ma présentation en 3 phrases', 'Oral', p("Prépare 3 phrases pour présenter ton jeu de la balle : 1. Mon jeu s'appelle … 2. Pour jouer, on … 3. Le bloc le plus important est … parce que …")),
       ex(2, 'Raccourcis en boucle', 'Défi', p("Écris « → ↑ → ↑ → ↑ » avec une boucle.") + corr("répéter 3 fois : → ↑ (un escalier).")),
     ],
     e2=[
       ex(1, 'Code.org, niveaux 10 à 14', 'Site', p("Reprends Code.org au niveau 10. Utilise " + b("répéter jusqu'à") + " puis, à partir du niveau 14, le bloc " + b("si chemin à gauche") + ".")),
       ex(1, 'Présenter à son voisin', 'Présenter', p("Par deux : chacun montre son jeu de la balle ou son labyrinthe pendant 30 secondes avec ses 3 phrases. Le voisin pose une question.")),
       ex(2, 'Blockly Games, niveaux 5 à 10', 'Défi', p("blockly.games/maze?lang=fr. Niveau 10 : la règle de la main gauche (si chemin à gauche → tourner à gauche ; sinon si chemin devant → avancer ; sinon → tourner à droite).")),
     ],
     verif=["J'ai trouvé les 2 chemins.", "J'ai présenté mon travail en 3 phrases.", "Je sais à quoi sert « répéter jusqu'à »."],
     reussi="l'élève réussit au moins le niveau 12 de Code.org et présente son projet sans lire."),
  ],
  bilan=[("Qu'est-ce qu'un algorithme ?", "Une suite d'ordres dans le bon ordre."),
         ('Comment trouve-t-on vite un nombre entre 1 et 100 ?', 'On coupe en deux à chaque essai (on commence par 50).'),
         ('Que fait « si … alors … sinon » ?', 'Le programme choisit : si c\'est vrai il fait ceci, sinon cela.')],
  suivi_col='Score balle',
  conseil="quand un élève a réussi les 8 parties, donne-lui le badge « Petit logicien · Niveau 2 ». Il peut ensuite passer au niveau 3.",
)

HEURES = ['0:08 – 0:20', '0:20 – 0:32', '0:32 – 0:44', '0:44 – 0:56', '1:06 – 1:18', '1:18 – 1:30', '1:30 – 1:42', '1:42 – 1:54']

COULEUR = """
h1 { color: #0B47C4; }
.ph { border-bottom-color: #0d7a6e; } .ph h2 { color: #0d6e63; }
.ph .hr { background: #e8501f; border-color: #e8501f; color: #fff; }
.obj { background: #e3f3f0; border-left-color: #0d7a6e; }
.boite { border-color: #9fb8d8; background: #fbfdff; } .boite h3 { color: #0d6e63; }
.partie > .boite { border-color: #e8501f; background: #fff6f2; }
.dire { background: #fff9db; border: 1px solid #f0c419; border-left: 5px solid #f0c419; }
.sec { background: #0d7a6e; }
.ex { border-color: #b9c6d6; }
.ex .eh b { color: #0B2E6F; }
.st { color: #e8501f; }
.tag { background: #ece6ff; border-color: #ece6ff; color: #4a2fa0; }
.t th { background: #dbe7f6; }
.corr { color: #333; } .corr b { color: #0d6e63; }
.rec { background: #eef3f8; }
.verif { border-color: #0d7a6e; background: #f1faf8; }
.g td.n { background: #1d2b3a; }
.bl { color: #fff; border: none; padding: 1px 8px; font-weight: bold; }
.bl.mo { background: #4C97FF; } .bl.ap { background: #9966FF; } .bl.so { background: #CF63CF; }
.bl.ev { background: #E6A800; } .bl.ct { background: #FFAB19; } .bl.va { background: #FF8C1A; } .bl.pe { background: #0FBD8C; }
"""

CSS = """
@page { size: A4; margin: 13mm 13mm 14mm 13mm; }
* { box-sizing: border-box; }
body { font-family: 'DejaVu Sans', sans-serif; font-size: 9.2pt; color: #000; line-height: 1.3; margin: 0; }
h1 { font-size: 21pt; margin: 0 0 3px; letter-spacing: .3px; }
.sous { font-size: 9.3pt; margin: 0 0 12px; color: #333; }
.boite { border: 1.4px solid #000; border-radius: 6px; padding: 6px 11px; margin: 0 0 8px; break-inside: avoid; }
.boite h3 { margin: 0 0 5px; font-size: 11pt; }
.boite p { margin: 3px 0; }
.t { border-collapse: collapse; width: 100%; margin: 5px 0; font-size: 9.4pt; }
.t th, .t td { border: 1px solid #000; padding: 2px 6px; text-align: left; vertical-align: top; }
.t th { background: #e6e6e6; } .t td:first-child { white-space: nowrap; }
.partie { break-before: page; }
.ph { display: flex; justify-content: space-between; align-items: center; border-bottom: 2.5px solid #000; padding-bottom: 3px; margin-bottom: 6px; }
.ph h2 { margin: 0; font-size: 15pt; }
.ph .hr { border: 1.6px solid #000; border-radius: 12px; padding: 1px 9px; font-weight: bold; font-size: 9.5pt; }
.obj { font-size: 9.3pt; border-left: 4px solid #000; padding: 2px 8px; margin: 0 0 8px; background: #f0f0f0; }
.dire { font-style: italic; border: 1px dashed #000; padding: 6px 10px; margin: 0 0 9px; border-radius: 5px; }
.sec { display: inline-block; background: #000; color: #fff; font-weight: bold; padding: 2px 10px; border-radius: 4px; margin: 6px 0 6px; font-size: 10pt; }
.ex { border: 1px solid #000; border-radius: 6px; padding: 4px 9px 3px; margin: 0 0 5px; break-inside: avoid; }
.ex .eh { display: flex; justify-content: space-between; align-items: baseline; margin-bottom: 2px; }
.ex .eh b { font-size: 10.3pt; }
.tag { border: 1px solid #000; border-radius: 9px; padding: 0 7px; font-size: 8.3pt; white-space: nowrap; margin-left: 8px; }
.ex p { margin: 3px 0; }
.rec { font-family: 'DejaVu Sans Mono', monospace; background: #ececec; border-radius: 4px; padding: 3px 9px; margin: 3px 0; font-size: 9.2pt; }
.corr { font-size: 9pt; border-top: 1px dotted #000; padding-top: 3px; margin-top: 4px !important; }
.et, .pu { margin: 3px 0; padding-left: 20px; } .et li, .pu li { margin: 1px 0; }
.k { display: inline-block; border: 1px solid #000; border-bottom-width: 2px; border-radius: 3px; padding: 0 4px; font-size: 8.6pt; line-height: 1.25; background: #fff; }
.bl { display: inline-block; border: 1.2px solid #000; border-radius: 9px; padding: 0 7px; font-size: 8.8pt; background: #f2f2f2; margin: 1px 0; line-height: 1.35; }
.g { border-collapse: collapse; margin: 3px 0; }
.g td, .g th { width: 22px; height: 22px; text-align: center; font-weight: bold; font-size: 10.5pt; }
.g td { border: 1.2px solid #000; }
.g td.n { background: #000; }
.g th { font-size: 9pt; }
.drap { font-size: 12pt; }
.cote { display: flex; gap: 14px; align-items: center; }
.verif { border: 1.6px solid #000; border-radius: 6px; padding: 6px 11px; margin: 8px 0 6px; break-inside: avoid; }
.verif p { margin: 2px 0; }
.reussi { font-size: 9.4pt; margin: 3px 0; }
.suivi td { height: 25px; white-space: normal !important; }
"""

def html_niveau(N, couleur=False):
    star = lambda s: '<span class="st">' + ('★' if s == 1 else '★★') + '</span>'
    h = [f'<html><head><meta charset="utf-8"><style>{CSS}{COULEUR if couleur else ""}</style></head><body>']
    h.append(f'<h1>{N["titre"]}</h1><p class="sous">{N["sous"]}</p>')
    h.append(f'<div class="boite"><h3>À quoi sert ce niveau ?</h3><p>{N["but"]}</p></div>')
    h.append('<div class="boite"><h3>Deux façons de l\'utiliser</h3><p>1. <b>En une séance de 2 heures</b> (déroulé ci-dessous) : toute la classe des élèves en retard fait les 8 parties d\'affilée, 12 minutes par partie.</p><p>2. <b>En 8 morceaux de 15 minutes</b> : une partie au début de chaque séance, pendant l\'accueil.</p></div>')
    rows = [['0:00 – 0:08', N['accueil']]]
    for i, P in enumerate(N['parties']):
        if i == 4: rows.append(['0:56 – 1:06', N['pause']])
        rows.append([HEURES[i], f"Partie {P['L']} · {P['titre']}"])
    rows.append(['1:54 – 2:00', 'Bilan : 3 questions, tableau de suivi, félicitations.'])
    h.append('<div class="boite"><h3>Le déroulé de la séance de 2 heures</h3>' + tab(['Heure', "Ce qu'on fait"], rows) + '</div>')
    h.append('<div class="boite"><h3>Les règles à expliquer au début</h3>' + puces(*N['regles']) + '<p><b>Si le groupe est lent</b> : arrête-toi après la partie F et fais les parties G et H au début de la séance suivante.</p></div>')
    h.append('<div class="boite"><h3>Les sites gratuits</h3>' + tab(None, [[f'<b>{a}</b>', c] for a, c in N['sites']]) + f'<p>{N["sans_internet"]}</p></div>')
    for i, P in enumerate(N['parties']):
        h.append(f'<section class="partie"><div class="ph"><h2>Partie {P["L"]} · {P["titre"]}</h2><span class="hr">{HEURES[i]}</span></div>')
        h.append(f'<div class="obj">Objectif : {P["obj"]}</div>')
        h.append(f'<div class="boite"><h3>Comment je fais avec la classe (12 min) :</h3><p>1. <b>Je montre (3 min)</b> au grand écran : {P["montre"]}</p><p>2. <b>Ils font (8 min)</b> les exercices ★ : {P["faire"]}. Les rapides font les ★★.</p><p>3. <b>Je vérifie (1 min)</b> : je passe derrière chaque élève et je coche « Je vérifie ».</p></div>')
        h.append(f'<div class="dire"><b>À dire aux élèves :</b> {P["dire"]}</div>')
        n = 0
        s2 = N.get('sec_ad', {}).get(P['L'], N['sec'][1])
        for titre_sec, liste in ((N['sec'][0], P['e1']), (s2, P['e2'])):
            h.append(f'<div class="sec">{titre_sec}</div>')
            for e in liste:
                n += 1
                h.append(f'<div class="ex"><div class="eh"><b>{star(e["st"])} {n} · {e["titre"]}</b><span class="tag">{e["tag"]}</span></div>{e["corps"]}</div>')
        h.append('<div class="verif"><b>Je vérifie (l\'animateur coche) :</b>' + ''.join(f'<p>☐ {v}</p>' for v in P['verif']) + '</div>')
        h.append(f'<p class="reussi"><b>Réussi si :</b> {P["reussi"]}</p></section>')
    h.append('<section class="partie"><div class="ph"><h2>Bilan (1:54 – 2:00) et suivi</h2></div>')
    h.append('<div class="boite"><h3>3 questions à poser à la classe</h3>' + tab(['Question', 'Réponse attendue'], [list(x) for x in N['bilan']]) + '</div>')
    cols = ['Prénom'] + [P['L'] for P in N['parties']] + [N['suivi_col']]
    h.append('<p>Écris la date quand la partie est réussie.</p>' + tab(cols, [[''] * len(cols) for _ in range(14)], 'suivi'))
    h.append(f'<div class="boite" style="margin-top:12px"><p><b>Conseil :</b> {N["conseil"]}</p></div></section>')
    h.append('</body></html>')
    return ''.join(h)

async def main(sortie):
    from playwright.async_api import async_playwright
    os.makedirs(sortie, exist_ok=True)
    async with async_playwright() as pw:
        nav = await pw.chromium.launch()
        page = await nav.new_page()
        for N, couleur in ((N1, False), (N2, False), (N1, True), (N2, True)):
            html = html_niveau(N, couleur)
            nom = N['fichier'].replace('-v2.pdf', '-v2-couleur.pdf' if couleur else '-v2-noir-blanc.pdf')
            await page.set_viewport_size({'width': 698, 'height': 1000})
            await page.set_content(html)
            await page.evaluate('''() => { const H = 1000;
              document.querySelectorAll('section.partie').forEach(s => {
                const h = s.getBoundingClientRect().height; if (h > H) s.style.zoom = (H / h).toFixed(3); }); }''')
            await page.pdf(path=os.path.join(sortie, nom), format='A4', print_background=True,
                           display_header_footer=True, header_template='<span></span>',
                           footer_template='<div style="font-size:7.5pt;width:100%;text-align:center;font-family:DejaVu Sans">Digital Kids Anjanahary · ' + N['titre'] + ' · page <span class="pageNumber"></span> / <span class="totalPages"></span></div>',
                           margin=dict(top='13mm', bottom='15mm', left='13mm', right='13mm'))
        await nav.close()

if __name__ == '__main__':
    asyncio.run(main(sys.argv[1] if len(sys.argv) > 1 else 'rattrapage'))
