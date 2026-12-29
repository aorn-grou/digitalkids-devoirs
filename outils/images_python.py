"""Images en couleur pour le niveau 3 (Python) : une idée = une image, pour que les enfants comprennent vite."""
import html

F = "Arial,Helvetica,sans-serif"
M = "DejaVu Sans Mono,Menlo,Consolas,monospace"


def t(x, y, s, txt, c="#0b1f4d", w=700, a="middle", f=F):
    return f'<text x="{x}" y="{y}" font-family="{f}" font-size="{s}" font-weight="{w}" fill="{c}" text-anchor="{a}">{html.escape(txt)}</text>'


def cadre(w, h, contenu, fond="#FFFFFF", titre=""):
    return (f'<svg viewBox="0 0 {w} {h}" width="{w}" role="img" aria-label="{html.escape(titre)}">'
            f'<rect x="2" y="2" width="{w - 4}" height="{h - 4}" rx="18" fill="{fond}" stroke="#1d3a8a" stroke-width="3"/>{contenu}</svg>')


def bulle(x, y, w, h, txt, c="#fff"):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="{c}" stroke="#1d3a8a" stroke-width="2.5"/>'
            f'<path d="M{x + 22} {y + h} l-10 16 l26 -16z" fill="{c}" stroke="#1d3a8a" stroke-width="2.5"/>'
            f'<rect x="{x + 12}" y="{y + h - 3}" width="30" height="6" fill="{c}"/>' + t(x + w / 2, y + h / 2 + 7, 19, txt))


def code_pastille(x, y, txt, fond="#1d3a8a"):
    w = 16 + len(txt) * 10
    return f'<rect x="{x - w / 2}" y="{y - 22}" width="{w}" height="32" rx="10" fill="{fond}"/>' + t(x, y, 17, txt, "#fff", 700, "middle", M)


def fleche(x1, y1, x2, y2, c="#ff7a00"):
    return (f'<defs><marker id="pf{x1}{y1}" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="5" markerHeight="5" orient="auto"><path d="M0 0L10 5L0 10z" fill="{c}"/></marker></defs>'
            f'<path d="M{x1} {y1} L{x2} {y2}" stroke="{c}" stroke-width="5" stroke-linecap="round" marker-end="url(#pf{x1}{y1})"/>')


# 1 · print = Python parle
PRINT = cadre(440, 190, code_pastille(120, 105, 'print("Bonjour !")') + fleche(215, 98, 262, 98)
              + t(345, 150, 62, "🐍") + bulle(282, 22, 150, 52, "Bonjour !", "#FFF3B0")
              + t(120, 165, 15, "j'écris l'ordre…", "#475569", 600) + t(345, 182, 15, "…Python l'affiche", "#475569", 600), "#F0F7FF", "print affiche un message")

# 2 · guillemets = texte, sans = calcul
GUILLEMETS = cadre(440, 170, code_pastille(110, 60, 'print("5 + 3")', "#7c3aed") + fleche(200, 54, 250, 54, "#7c3aed") + t(330, 62, 28, "5 + 3", "#7c3aed")
                   + code_pastille(110, 130, "print(5 + 3)", "#059669") + fleche(200, 124, 250, 124, "#059669") + t(330, 134, 34, "8", "#059669")
                   + t(395, 62, 13, "texte", "#7c3aed") + t(395, 134, 13, "calcul", "#059669"), "#FAFAFF", "Avec ou sans guillemets")


# 3 · variables = boîtes colorées
def boites_c(paires):
    coul = ["#FFB703", "#8ECAE6", "#90BE6D", "#F28482"]
    w = 160 * len(paires) + 20
    b = ""
    for k, (n, v) in enumerate(paires):
        x = 20 + 160 * k
        c = coul[k % 4]
        b += (f'<path d="M{x} 70 l20 -20 h100 l20 20z" fill="{c}" opacity=".7"/><rect x="{x}" y="70" width="140" height="80" rx="8" fill="{c}" stroke="#1d3a8a" stroke-width="2.5"/>'
              f'<rect x="{x + 18}" y="38" width="104" height="28" rx="8" fill="#1d3a8a"/>' + t(x + 70, 58, 16, n, "#fff", 700, "middle", M) + t(x + 70, 120, 24, v))
    return cadre(w, 175, b, "#FFFDF5", "Des variables comme des boîtes")


VARIABLES = boites_c([("prenom", '"Hery"'), ("age", "10"), ("ville", '"Tana"')])
INPUT = cadre(440, 190, t(70, 120, 60, "🐍") + bulle(110, 24, 210, 52, "Ton prénom ?", "#E0F2FE") + t(380, 120, 60, "🧒") + bulle(250, 110, 150, 46, "Hery", "#FFF3B0")
              + code_pastille(220, 182, 'prenom = input("Ton prénom ? ")', "#0369a1"), "#F0F9FF", "input pose une question")

# 4 · calculs
SIGNES = [("+", "+", "#ef4444"), ("−", "-", "#f59e0b"), ("×", "*", "#10b981"), ("÷", "/", "#3b82f6")]
CALCULS = cadre(440, 190, "".join(f'<rect x="{20 + 104 * k}" y="22" width="90" height="70" rx="14" fill="{c}"/>' + t(65 + 104 * k, 70, 38, m, "#fff")
                                  + t(65 + 104 * k, 128, 30, p, c, 700, "middle", M) + t(65 + 104 * k, 160, 13, ["plus", "moins", "fois", "divisé"][k], "#475569", 600)
                                  for k, (m, p, c) in enumerate(SIGNES)) + t(220, 182, 13, "en maths  ↓  en Python", "#475569", 600), "#FFFFFF", "Les signes de calcul")
MAGIE = cadre(440, 170, t(60, 110, 60, "🎩") + "".join(code_pastille(150 + 72 * k, 60, op, "#9333ea") for k, op in enumerate(["× 2", "+ 10", "÷ 2", "− n"]))
              + t(250, 130, 20, "on trouve toujours…", "#6b21a8") + t(395, 140, 44, "5 ✨", "#9333ea"), "#FAF5FF", "Le calcul magique")

# 5 · if / else = la route qui se sépare
SI_SINON = cadre(460, 240, t(60, 120, 54, "🧒") + '<path d="M100 110 h60" stroke="#64748b" stroke-width="10" stroke-linecap="round"/>'
                 + f'<rect x="150" y="80" width="140" height="60" rx="12" fill="#FDE68A" stroke="#b45309" stroke-width="2.5"/>' + t(220, 106, 15, "mot de passe") + t(220, 128, 15, "juste ?")
                 + '<path d="M290 100 L360 50" stroke="#16a34a" stroke-width="8" stroke-linecap="round"/><path d="M290 120 L360 175" stroke="#dc2626" stroke-width="8" stroke-linecap="round"/>'
                 + t(305, 62, 15, "if : OUI", "#16a34a", 700, "end") + t(305, 182, 15, "else : NON", "#dc2626", 700, "end") + t(410, 64, 42, "🔓") + t(410, 196, 42, "🔒")
                 + t(410, 92, 13, "Bienvenue !", "#16a34a") + t(410, 224, 13, "Accès refusé", "#dc2626"), "#F7FFF7", "if et else : deux chemins")
DECALAGE = cadre(440, 150, f'<text x="20" y="45" font-family="{M}" font-size="18" fill="#0b1f4d">if mdp == "banane"<tspan fill="#dc2626" font-weight="700">:</tspan></text>'
                 + f'<rect x="20" y="62" width="48" height="26" rx="6" fill="#FDE68A"/><text x="72" y="82" font-family="{M}" font-size="18" fill="#0b1f4d">print("Bienvenue !")</text>'
                 + t(44, 110, 12, "4 espaces", "#b45309") + t(255, 42, 13, "← les deux-points !", "#dc2626", 700, "start") + t(220, 138, 14, "les lignes « dedans » sont décalées", "#475569", 600), "#FFFFFF", "Les deux-points et le décalage")

# 6 · boucles
def piste(n=5):
    import math
    out = '<circle cx="105" cy="105" r="62" fill="none" stroke="#c7d2fe" stroke-width="22"/>'
    for k in range(n):
        a = -math.pi / 2 + 2 * math.pi * k / n
        x, y = 105 + 62 * math.cos(a), 105 + 62 * math.sin(a)
        out += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="18" fill="#4f46e5"/>' + t(f"{x:.0f}", f"{y + 7:.0f}", 18, str(k + 1), "#fff")
    return out


FOR = cadre(440, 210, piste() + t(105, 113, 30, "🔁") + code_pastille(318, 80, "for i in range(1, 6):", "#4f46e5")
            + t(320, 130, 15, "i vaut 1, puis 2, 3, 4, 5", "#3730a3", 600) + t(320, 160, 15, "→ 5 tours de piste", "#3730a3", 600), "#F5F7FF", "La boucle for fait des tours")
WHILE = cadre(440, 200, t(70, 115, 56, "🎲") + code_pastille(270, 60, "while essai != secret:", "#ea580c")
              + t(270, 105, 16, "tant que ce n'est pas trouvé…", "#9a3412") + t(270, 132, 16, "…on recommence ! 🔄", "#9a3412")
              + f'<rect x="170" y="150" width="200" height="36" rx="12" fill="#22c55e"/>' + t(270, 175, 17, "trouvé → Gagné ! 🎉", "#fff"), "#FFF7ED", "La boucle while")
FUSEE = cadre(300, 160, "".join(t(40 + 40 * k, 60, 26, str(10 - k), "#ea580c") for k in range(6)) + t(150, 100, 16, "… 3, 2, 1", "#9a3412") + t(150, 145, 34, "🚀 Décollage !", "#dc2626"), "#FFF7ED", "Compte à rebours")

# 7 · quiz / score
SCORE = cadre(440, 190, "".join(f'<rect x="{30 + 130 * k}" y="30" width="110" height="70" rx="14" fill="{c}"/>' + t(85 + 130 * k, 60, 15, f"Question {k + 1}", "#fff") + t(85 + 130 * k, 90, 24, r, "#fff")
                                for k, (c, r) in enumerate([("#22c55e", "✔ +1"), ("#ef4444", "✘ 0"), ("#22c55e", "✔ +1")]))
              + f'<rect x="120" y="120" width="200" height="54" rx="14" fill="#FFB703" stroke="#b45309" stroke-width="2.5"/>' + t(220, 155, 24, "🏆 score : 2 / 3"), "#F0FDF4", "Le score du quiz")
DEVINETTE = cadre(440, 200, t(60, 110, 54, "🎯") + f'<rect x="140" y="30" width="270" height="40" rx="12" fill="#3b82f6"/>' + t(275, 57, 17, "? 4  →  Plus grand ! ⬆️", "#fff")
                  + f'<rect x="140" y="80" width="270" height="40" rx="12" fill="#f97316"/>' + t(275, 107, 17, "? 9  →  Plus petit ! ⬇️", "#fff")
                  + f'<rect x="140" y="130" width="270" height="40" rx="12" fill="#22c55e"/>' + t(275, 157, 17, "? 7  →  Gagné en 3 essais ! 🎉", "#fff"), "#F0F9FF", "Le jeu de devinette")
OUTILS4 = cadre(460, 150, "".join(f'<rect x="{15 + 112 * k}" y="25" width="100" height="100" rx="16" fill="{c}"/>' + t(65 + 112 * k, 72, 34, e) + t(65 + 112 * k, 108, 14, n, "#fff")
                                  for k, (c, e, n) in enumerate([("#FFB703", "📦", "variable"), ("#10b981", "🧮", "calcul"), ("#ef4444", "🔀", "condition"), ("#6366f1", "🔁", "boucle")])), "#FFFFFF", "Les 4 outils du programmeur")
BUG = cadre(300, 150, t(80, 100, 64, "🐞") + t(170, 70, 50, "🔍") + t(220, 120, 16, "je lis le message", "#dc2626", 700, "middle") + t(220, 140, 16, "et je corrige", "#dc2626"), "#FFF1F2", "Chasse aux erreurs")
ETOILES = cadre(240, 150, "".join(t(120, 40 + 28 * k, 26, "⭐" * (k + 1)) for k in range(4)), "#FFFBEB", "Le triangle d'étoiles")
CARTE = cadre(320, 170, '<rect x="25" y="25" width="270" height="120" rx="14" fill="#DBEAFE" stroke="#1d4ed8" stroke-width="2.5"/>' + t(85, 98, 54, "🧒")
              + t(150, 60, 15, "prenom : Rivo", "#1e3a8a", 700, "start") + t(150, 90, 15, "age : 10", "#1e3a8a", 700, "start") + t(150, 120, 15, "ville : Tana", "#1e3a8a", 700, "start"), "#FFFFFF", "Ma carte d'identité")
CADENAS = cadre(240, 150, t(80, 100, 60, "🔐") + t(165, 70, 16, '"banane" ?', "#b45309") + t(165, 100, 15, "✔ Bienvenue", "#16a34a") + t(165, 125, 15, "✘ refusé", "#dc2626"), "#FFFBEB", "Le mot de passe")
TABLE = cadre(240, 160, "".join(t(120, 34 + 24 * k, 17, f"7 x {k + 1} = {7 * (k + 1)}", "#065f46", 700, "middle", M) for k in range(5)) + t(120, 152, 15, "…jusqu'à 7 x 10 = 70", "#047857"), "#ECFDF5", "La table de 7")
