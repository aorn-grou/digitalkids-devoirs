"""Petits dessins (noir et blanc, trait noir) pour chaque exercice de l'évaluation.
Chaque dessin est un SVG 160 x 100. Utilisé dans le logiciel et dans le PDF."""

N = "#111"      # trait
G = "#e6e6e6"   # gris clair
M = "#b5b5b5"   # gris moyen


def svg(corps):
    return (f'<svg viewBox="0 0 160 100" xmlns="http://www.w3.org/2000/svg" font-family="DejaVu Sans, Arial, sans-serif" '
            f'stroke-linejoin="round" stroke-linecap="round">{corps}</svg>')


def touche(x, y, t, w=22, plein=False, fs=11):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="20" rx="4" fill="{N if plein else "#fff"}" stroke="{N}" stroke-width="1.6"/>'
            f'<rect x="{x}" y="{y + 16}" width="{w}" height="4" rx="2" fill="{M}"/>'
            f'<text x="{x + w / 2}" y="{y + 14}" font-size="{fs}" font-weight="bold" text-anchor="middle" fill="{"#fff" if plein else N}">{t}</text>')


def dossier(x, y, nom, s=1.0):
    return (f'<g transform="translate({x},{y}) scale({s})"><path d="M0 4 h12 l4 4 h22 v22 h-38z" fill="{G}" stroke="{N}" stroke-width="1.6"/>'
            f'<path d="M0 10 h38 v20 h-38z" fill="#fff" stroke="{N}" stroke-width="1.6"/></g>'
            f'<text x="{x + 19 * s}" y="{y + 42 * s}" font-size="8.5" text-anchor="middle" fill="{N}">{nom}</text>')


def fichier(x, y, s=1.0):
    return (f'<g transform="translate({x},{y}) scale({s})"><path d="M0 0 h18 l8 8 v26 h-26z" fill="#fff" stroke="{N}" stroke-width="1.6"/>'
            f'<path d="M18 0 v8 h8" fill="none" stroke="{N}" stroke-width="1.4"/><path d="M5 15 h16 M5 20 h16 M5 25 h11" stroke="{M}" stroke-width="2"/></g>')


def main(x, y, miroir=False):
    t = f'translate({x},{y})' + (' scale(-1,1)' if miroir else '')
    return (f'<g transform="{t}" fill="#fff" stroke="{N}" stroke-width="1.6"><path d="M0 40 v-18 q0-4 4-4 q4 0 4 4 v-14 q0-4 4-4 q4 0 4 4 v12 '
            f'v-16 q0-4 4-4 q4 0 4 4 v16 v-12 q0-4 4-4 q4 0 4 4 v22 q0 14 -14 16 h-8 q-10 0 -14 -16z"/></g>')


def bloc(x, y, w, t, motif=""):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="16" rx="4" fill="{motif or G}" stroke="{N}" stroke-width="1.5"/>'
            f'<text x="{x + 6}" y="{y + 11.5}" font-size="8.5" font-weight="bold" fill="{N}">{t}</text>')


def lutin(x, y):
    return (f'<g transform="translate({x},{y})" stroke="{N}" stroke-width="1.6" fill="#fff"><circle cx="14" cy="12" r="11"/>'
            f'<path d="M5 5 l-2 -9 l8 5 M23 5 l2 -9 l-8 5" /><circle cx="10" cy="11" r="1.6" fill="{N}"/><circle cx="18" cy="11" r="1.6" fill="{N}"/>'
            f'<path d="M10 16 q4 3 8 0" fill="none"/><rect x="6" y="23" width="16" height="16" rx="6"/></g>')


DEFS = '<defs><pattern id="hach" width="5" height="5" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="5" stroke="#777" stroke-width="1.4"/></pattern>' \
       '<pattern id="pts" width="5" height="5" patternUnits="userSpaceOnUse"><circle cx="2.5" cy="2.5" r="1" fill="#666"/></pattern></defs>'

N1 = {
 "e1": svg("".join(touche(8 + i * 24, 58, c, plein=c in "FJ") for i, c in enumerate("DFGHJK")) +
           main(22, 14) + main(124, 14, True) +
           f'<path d="M45 46 v8 M115 46 v8" stroke="{N}" stroke-width="1.4" stroke-dasharray="2 2"/>'
           f'<text x="80" y="96" font-size="9" text-anchor="middle" fill="{N}">petites bosses sur F et J</text>'),
 "e2": svg(f'<rect x="10" y="10" width="100" height="48" rx="8" fill="#fff" stroke="{N}" stroke-width="1.8"/>'
           f'<rect x="10" y="10" width="100" height="14" rx="8" fill="{G}" stroke="{N}" stroke-width="1.8"/>'
           f'<text x="60" y="21" font-size="8" text-anchor="middle" fill="{N}">BONJOUR, JE M\'APPELLE</text>'
           f'<text x="22" y="48" font-size="22" font-weight="bold" fill="{N}">M</text><text x="40" y="48" font-size="15" fill="{N}">ialy</text>'
           f'<circle cx="30" cy="40" r="15" fill="none" stroke="{N}" stroke-width="1.4" stroke-dasharray="3 3"/>' +
           touche(110, 66, "⇧ Maj", w=42, fs=9) + f'<path d="M98 62 q10 0 16 6" fill="none" stroke="{N}" stroke-width="1.4"/><path d="M111 64 l4 4 l1 -5" fill="none" stroke="{N}" stroke-width="1.4"/>'),
 "e3": svg("".join(touche(6 + i * 15, 10, "", w=13) for i in range(10)) +
           "".join(f'<text x="{24 + i * 36}" y="68" font-size="26" font-weight="bold" text-anchor="middle" fill="{N}">{c}</text>' for i, c in enumerate("éèçà")) +
           f'<text x="80" y="92" font-size="9" text-anchor="middle" fill="{N}">où se cachent-ils ?</text>'),
 "e4": svg(f'<rect x="12" y="10" width="136" height="80" rx="6" fill="#fff" stroke="{N}" stroke-width="1.8"/>'
           f'<rect x="12" y="10" width="136" height="18" rx="6" fill="{G}" stroke="{N}" stroke-width="1.8"/>'
           f'<text x="22" y="23" font-size="8.5" fill="{N}">Ma fenêtre</text>'
           f'<path d="M96 19 h10" stroke="{N}" stroke-width="2"/><rect x="113" y="14" width="10" height="10" fill="none" stroke="{N}" stroke-width="1.6"/>'
           f'<path d="M131 14 l9 9 M140 14 l-9 9" stroke="{N}" stroke-width="2"/>'
           f'<path d="M24 40 h80 M24 50 h96 M24 60 h70 M24 70 h88" stroke="{M}" stroke-width="3"/>'
           f'<circle cx="101" cy="19" r="9" fill="none" stroke="{N}" stroke-dasharray="2 2"/><circle cx="118" cy="19" r="9" fill="none" stroke="{N}" stroke-dasharray="2 2"/><circle cx="135.5" cy="19" r="9" fill="none" stroke="{N}" stroke-dasharray="2 2"/>'),
 "e5": svg(f'<rect x="10" y="22" width="64" height="56" rx="12" fill="#fff" stroke="{N}" stroke-width="2"/><path d="M26 50 l10 10 l22 -24" fill="none" stroke="{N}" stroke-width="5"/>'
           f'<text x="42" y="94" font-size="11" font-weight="bold" text-anchor="middle" fill="{N}">VRAI</text>'
           f'<rect x="86" y="22" width="64" height="56" rx="12" fill="{G}" stroke="{N}" stroke-width="2"/><path d="M104 36 l28 28 M132 36 l-28 28" stroke="{N}" stroke-width="5"/>'
           f'<text x="118" y="94" font-size="11" font-weight="bold" text-anchor="middle" fill="{N}">FAUX</text>'),
 "e6": svg(dossier(6, 8, "Bureau", .9) + dossier(62, 8, "Mon dossier", .9) + dossier(118, 48, "?", .9) +
           f'<path d="M44 22 h14 M98 22 h8 v38 h8" fill="none" stroke="{N}" stroke-width="1.5"/><path d="M53 18 l5 4 l-5 4 M110 56 l5 4 l-5 4" fill="none" stroke="{N}" stroke-width="1.5"/>'
           f'<circle cx="152" cy="50" r="8" fill="#fff" stroke="{N}" stroke-width="1.6"/><path d="M148 50 h8 M152 46 v8" stroke="{N}" stroke-width="1.8"/>'),
 "e7": svg(fichier(14, 10) + f'<text x="27" y="58" font-size="9" text-anchor="middle" fill="{N}">recette-gateau</text>'
           f'<circle cx="27" cy="78" r="10" fill="#fff" stroke="{N}" stroke-width="1.8"/><path d="M22 78 l4 4 l7 -8" fill="none" stroke="{N}" stroke-width="2.4"/>' +
           fichier(110, 10) + f'<text x="123" y="58" font-size="9" text-anchor="middle" fill="{N}">aaaa</text>'
           f'<circle cx="123" cy="78" r="10" fill="{G}" stroke="{N}" stroke-width="1.8"/><path d="M118 73 l10 10 M128 73 l-10 10" stroke="{N}" stroke-width="2.4"/>'
           f'<text x="75" y="40" font-size="20" text-anchor="middle" fill="{N}">?</text>'),
 "e8": svg(f'<path d="M14 30 h40 l-4 56 h-32z" fill="{G}" stroke="{N}" stroke-width="1.8"/><path d="M10 30 h48 M26 30 v-6 h16 v6" fill="none" stroke="{N}" stroke-width="1.8"/>'
           f'<path d="M26 40 v38 M34 40 v38 M42 40 v38" stroke="{N}" stroke-width="1.2"/>' + fichier(40, 4, .8) +
           f'<path d="M66 20 q20 -14 40 4" fill="none" stroke="{N}" stroke-width="1.8"/><path d="M100 18 l7 7 l-9 2" fill="none" stroke="{N}" stroke-width="1.8"/>' +
           dossier(110, 38, "Textes")),
 "e9": svg(touche(10, 34, "Ctrl", w=40, fs=10) + f'<text x="60" y="49" font-size="16" font-weight="bold" fill="{N}">+</text>' + touche(76, 34, "?", w=24) +
           f'<text x="114" y="49" font-size="16" font-weight="bold" fill="{N}">=</text>'
           f'<rect x="128" y="30" width="26" height="28" rx="3" fill="#fff" stroke="{N}" stroke-width="1.6"/><rect x="133" y="30" width="16" height="9" fill="{G}" stroke="{N}" stroke-width="1.2"/><rect x="132" y="45" width="18" height="10" fill="{G}" stroke="{N}" stroke-width="1.2"/>'
           f'<text x="80" y="84" font-size="9" text-anchor="middle" fill="{N}">quelle lettre ?</text>'),
 "e10": svg(f'<rect x="44" y="4" width="72" height="92" rx="3" fill="#fff" stroke="{N}" stroke-width="1.8"/>'
            f'<text x="80" y="24" font-size="11" font-weight="bold" text-anchor="middle" fill="{N}">MA FAMILLE</text>'
            f'<rect x="56" y="32" width="48" height="34" fill="{G}" stroke="{N}" stroke-width="1.4"/>'
            + "".join(f'<circle cx="{66 + k * 14}" cy="44" r="4" fill="#fff" stroke="{N}"/><path d="M{60 + k * 14} 60 q6 -10 12 0" fill="#fff" stroke="{N}"/>' for k in range(3)) +
            f'<path d="M58 76 h44 M62 84 h36" stroke="{M}" stroke-width="3"/>'
            f'<path d="M30 20 h10 M30 20 l4 -3 M30 20 l4 3" stroke="{N}" stroke-width="1.4"/><text x="4" y="23" font-size="8" fill="{N}">grand</text>'),
 "e11": svg(f'<circle cx="46" cy="52" r="32" fill="#fff" stroke="{N}" stroke-width="2.2"/><rect x="40" y="12" width="12" height="8" rx="2" fill="{G}" stroke="{N}" stroke-width="1.6"/>'
            f'<path d="M46 52 v-22 M46 52 l14 8" stroke="{N}" stroke-width="2.4"/><circle cx="46" cy="52" r="3" fill="{N}"/>'
            f'<text x="46" y="78" font-size="9" font-weight="bold" text-anchor="middle" fill="{N}">2 min</text>' +
            "".join(touche(92 + (i % 3) * 22, 28 + (i // 3) * 24, c, w=20, fs=9) for i, c in enumerate("ZÉBUCH"))),
}

N2 = {
 "e1": svg("".join(f'<rect x="{12 + i * 28}" y="{80 - (i + 1) * 13}" width="20" height="{(i + 1) * 13}" fill="{G if i < 4 else "#fff"}" stroke="{N}" stroke-width="1.6"/>' for i in range(5)) +
           f'<text x="134" y="58" font-size="16" font-weight="bold" text-anchor="middle" fill="{N}">?</text><path d="M8 82 h140" stroke="{N}" stroke-width="1.6"/>'
           f'<text x="80" y="96" font-size="9" text-anchor="middle" fill="{N}">qu\'est-ce qui change ?</text>'),
 "e2": svg(f'<g stroke="{N}" stroke-width="1.8" fill="{G}"><circle cx="20" cy="56" r="11"/><circle cx="48" cy="56" r="11"/><circle cx="76" cy="56" r="11"/><rect x="92" y="45" width="22" height="22"/></g>'
           f'<circle cx="103" cy="40" r="20" fill="none" stroke="{N}" stroke-width="2.4"/><path d="M117 54 l18 18" stroke="{N}" stroke-width="5"/>'
           f'<text x="56" y="92" font-size="9" text-anchor="middle" fill="{N}">qui n\'est pas pareil ?</text>'),
 "e3": svg(f'<g stroke="{N}" stroke-width="1.8" fill="#fff"><path d="M30 20 q16 0 16 24 v20 q0 18 -16 18 q-16 0 -16 -18 v-20 q0 -24 16 -24z"/><path d="M30 20 v18 M14 40 h32"/></g>'
           f'<text x="30" y="96" font-size="9" text-anchor="middle" fill="{N}">je peux toucher</text>'
           f'<rect x="92" y="18" width="62" height="48" rx="4" fill="#fff" stroke="{N}" stroke-width="1.8"/><rect x="92" y="18" width="62" height="10" rx="4" fill="{G}" stroke="{N}" stroke-width="1.8"/>'
           f'<path d="M100 38 h40 M100 46 h46 M100 54 h30" stroke="{M}" stroke-width="3"/>'
           f'<text x="123" y="84" font-size="9" text-anchor="middle" fill="{N}">sur l\'écran</text><text x="80" y="50" font-size="10" font-weight="bold" text-anchor="middle" fill="{N}">ou</text>'),
 "e4": svg(f'<g transform="translate(14,34)" stroke="{N}" stroke-width="1.8"><rect x="0" y="10" width="40" height="30" rx="7" fill="#fff"/><circle cx="13" cy="24" r="4" fill="{N}"/><circle cx="27" cy="24" r="4" fill="{N}"/><path d="M20 10 v-8" /><circle cx="20" cy="0" r="3" fill="{G}"/><rect x="6" y="40" width="10" height="8" fill="{G}"/><rect x="24" y="40" width="10" height="8" fill="{G}"/></g>'
           f'<path d="M62 60 h20 v-22 h22 v-14 h14" fill="none" stroke="{N}" stroke-width="2" stroke-dasharray="4 4"/><path d="M114 20 l6 4 l-6 4" fill="none" stroke="{N}" stroke-width="2"/>'
           f'<g transform="translate(126,8)"><path d="M0 0 v52" stroke="{N}" stroke-width="2"/><rect x="0" y="0" width="24" height="16" fill="#fff" stroke="{N}" stroke-width="1.6"/>'
           f'<rect x="0" y="0" width="8" height="8" fill="{N}"/><rect x="16" y="0" width="8" height="8" fill="{N}"/><rect x="8" y="8" width="8" height="8" fill="{N}"/></g>'),
 "e5": svg(f'<path d="M50 40 v-12 a30 30 0 0 1 60 0 v12" fill="none" stroke="{N}" stroke-width="7"/>'
           f'<rect x="30" y="38" width="100" height="56" rx="10" fill="{G}" stroke="{N}" stroke-width="2"/>'
           + "".join(f'<rect x="{42 + i * 28}" y="52" width="20" height="28" rx="4" fill="#fff" stroke="{N}" stroke-width="1.6"/><text x="{52 + i * 28}" y="72" font-size="14" font-weight="bold" text-anchor="middle" fill="{N}">?</text>' for i in range(3))),
 "e6": svg(f'<path d="M58 14 v72 M86 14 v72 M34 38 h76 M34 62 h76" stroke="{N}" stroke-width="2.4"/>'
           f'<circle cx="46" cy="26" r="7" fill="none" stroke="{N}" stroke-width="2.4"/><circle cx="46" cy="50" r="7" fill="none" stroke="{N}" stroke-width="2.4"/>'
           f'<path d="M93 20 l12 12 M105 20 l-12 12 M65 44 l14 12 M79 44 l-14 12" stroke="{N}" stroke-width="2.4"/>'
           f'<rect x="38" y="66" width="16" height="16" fill="url(#hach)" stroke="{N}" stroke-dasharray="3 2"/>'
           f'<text x="134" y="54" font-size="9" text-anchor="middle" fill="{N}">bloque !</text>' + DEFS),
 "e7": svg(DEFS + "".join(f'<text x="{48 + j * 22}" y="14" font-size="9" font-weight="bold" text-anchor="middle" fill="{N}">{c}</text>' for j, c in enumerate("ABCD")) +
           "".join(f'<text x="30" y="{32 + i * 22}" font-size="9" font-weight="bold" text-anchor="middle" fill="{N}">{i + 1}</text>' for i in range(3)) +
           "".join(f'<rect x="{37 + j * 22}" y="{18 + i * 22}" width="22" height="22" fill="#fff" stroke="{N}" stroke-width="1.4"/>' for i in range(3) for j in range(4)) +
           f'<text x="70" y="58" font-size="15" text-anchor="middle" fill="{N}">●</text>'
           f'<path d="M70 16 v30 M34 51 h26" stroke="{N}" stroke-width="1.4" stroke-dasharray="2 2"/>'
           f'<text x="140" y="56" font-size="11" font-weight="bold" text-anchor="middle" fill="{N}">B2</text><text x="140" y="70" font-size="7.5" text-anchor="middle" fill="{N}">(exemple)</text>'),
 "e8": svg(f'<path d="M56 20 q8 -12 16 0 q-8 12 -16 0z" fill="#fff" stroke="{N}" stroke-width="1.6"/><path d="M64 8 v-4" stroke="{N}"/>'
           f'<path d="M48 26 h32 v6 h-32z" fill="{G}" stroke="{N}" stroke-width="1.6"/>'
           + "".join(f'<path d="M{60 + d} {40 + d} q2 6 0 8 q-3 -2 0 -8z" fill="{G}" stroke="{N}"/>' for d in (0, 8)) +
           main(34, 52) + main(126, 52, True) +
           f'<rect x="110" y="20" width="30" height="18" rx="4" fill="{G}" stroke="{N}" stroke-width="1.6"/><text x="125" y="32" font-size="8" text-anchor="middle" fill="{N}">savon</text>'
           f'<text x="4" y="14" font-size="10" font-weight="bold" fill="{N}">1 → 4</text>'),
 "e9": svg(f'<path d="M80 18 a32 32 0 1 1 -30 22" fill="none" stroke="{N}" stroke-width="3"/><path d="M44 30 l6 12 l10 -8" fill="none" stroke="{N}" stroke-width="3"/>'
           f'<text x="80" y="58" font-size="22" font-weight="bold" text-anchor="middle" fill="{N}">× 4</text>'
           f'<text x="80" y="96" font-size="9" text-anchor="middle" fill="{N}">exemple : 5 + 5 + 5 + 5</text>'),
 "e10": svg(f'<path d="M80 96 v-36 M80 60 l-44 -30 M80 60 l44 -30" stroke="{N}" stroke-width="6"/><path d="M80 96 v-36 M80 60 l-44 -30 M80 60 l44 -30" stroke="#fff" stroke-width="2" stroke-dasharray="4 4"/>'
            f'<rect x="8" y="6" width="52" height="20" rx="4" fill="#fff" stroke="{N}" stroke-width="1.8"/><text x="34" y="20" font-size="10" font-weight="bold" text-anchor="middle" fill="{N}">ALORS</text>'
            f'<rect x="100" y="6" width="52" height="20" rx="4" fill="{G}" stroke="{N}" stroke-width="1.8"/><text x="126" y="20" font-size="10" font-weight="bold" text-anchor="middle" fill="{N}">SINON</text>'
            f'<rect x="56" y="62" width="48" height="18" rx="9" fill="#fff" stroke="{N}" stroke-width="1.8"/><text x="80" y="75" font-size="9" font-weight="bold" text-anchor="middle" fill="{N}">SI … ?</text>'),
 "e11": svg(DEFS + bloc(8, 8, 82, "quand ⚑ cliqué", "url(#pts)") + bloc(8, 26, 66, "répéter 4 fois") + f'<rect x="8" y="42" width="8" height="20" fill="{G}" stroke="{N}" stroke-width="1.5"/>' +
            bloc(16, 44, 78, "avancer de 20") + f'<rect x="8" y="62" width="40" height="8" rx="3" fill="{G}" stroke="{N}" stroke-width="1.5"/>' + bloc(8, 74, 82, "dire J'ai fini !", "url(#hach)") +
            lutin(110, 30) + f'<path d="M104 80 h46" stroke="{N}" stroke-width="1.4"/><path d="M110 74 h28 M134 70 l4 4 l-4 4" fill="none" stroke="{N}" stroke-width="1.6"/>'
            f'<rect x="114" y="8" width="44" height="16" rx="8" fill="#fff" stroke="{N}"/><text x="136" y="19" font-size="7.5" text-anchor="middle" fill="{N}">J\'ai fini !</text>'),
 "e12": svg(DEFS + bloc(8, 10, 70, "dire Bonjour !", "url(#hach)") + bloc(8, 32, 70, "quand ⚑ cliqué", "url(#pts)") + bloc(8, 54, 70, "avancer de 10") + bloc(8, 76, 70, "répéter 10 fois", "#fff") +
            "".join(f'<path d="M82 {18 + k * 22} h18" stroke="{N}" stroke-width="1.4" stroke-dasharray="3 3"/><text x="104" y="{21 + k * 22}" font-size="9" fill="{N}">?</text>' for k in range(4)) +
            f'<text x="112" y="96" font-size="8" fill="{N}">la couleur aide !</text>'),
 "e13": svg(touche(10, 34, "Ctrl", w=40, fs=10) + f'<text x="60" y="49" font-size="16" font-weight="bold" fill="{N}">+</text>' + touche(76, 34, "?", w=24) +
            f'<path d="M140 48 a16 16 0 1 0 -6 12" fill="none" stroke="{N}" stroke-width="2.6"/><path d="M140 36 v12 h-12" fill="none" stroke="{N}" stroke-width="2.6"/>'
            f'<text x="80" y="84" font-size="9" text-anchor="middle" fill="{N}">quelle lettre ?</text>'),
 "e14": svg(f'<g stroke="{N}" stroke-width="1.8" fill="#fff"><path d="M28 18 q14 0 14 20 v18 q0 16 -14 16 q-14 0 -14 -16 v-18 q0 -20 14 -20z"/><path d="M28 18 v16 M14 36 h28"/></g>'
            f'<text x="28" y="90" font-size="9" font-weight="bold" text-anchor="middle" fill="{N}">clic clic</text>'
            f'<path d="M50 30 q8 -6 14 0 M50 40 q8 -6 14 0" fill="none" stroke="{N}" stroke-width="1.4"/>' + dossier(74, 18, "") +
            f'<path d="M126 34 h20 l-3 46 h-14z" fill="{G}" stroke="{N}" stroke-width="1.6"/><path d="M122 34 h28" stroke="{N}" stroke-width="1.8"/>'
            f'<text x="136" y="94" font-size="8" text-anchor="middle" fill="{N}">Corbeille</text>'),
 "e15": svg(dossier(6, 6, "photo-plage", .9) + dossier(62, 6, "mes-dessins", .9) +
            f'<circle cx="23" cy="66" r="9" fill="#fff" stroke="{N}" stroke-width="1.6"/><path d="M19 66 l3 3 l6 -7" fill="none" stroke="{N}" stroke-width="2"/>'
            f'<circle cx="79" cy="66" r="9" fill="#fff" stroke="{N}" stroke-width="1.6"/><path d="M75 66 l3 3 l6 -7" fill="none" stroke="{N}" stroke-width="2"/>' +
            fichier(122, 8, .9) + f'<text x="134" y="52" font-size="8" text-anchor="middle" fill="{N}">Nouveau 2</text>'
            f'<circle cx="134" cy="66" r="9" fill="{G}" stroke="{N}" stroke-width="1.6"/><path d="M130 62 l8 8 M138 62 l-8 8" stroke="{N}" stroke-width="2"/>'),
}
