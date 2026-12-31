"""Version papier (noir et blanc) d'un devoir du dossier devoirs/ + son corrigé.
Lancer : python3 outils/imprimer_devoir.py devoirs/n1-devoir-2.json sortie.pdf corrige.pdf
Feuilles A4 paysage : à gauche les petites leçons, à droite les exercices. Les exercices qui ont
besoin d'un écran ont deux façons : sur le site Digital Kids, ou « sans écran » (le champ « papier »)."""
import html
import json
import random
import re
import sys

from playwright.sync_api import sync_playwright

CSS = """
@page { size: A4 landscape; margin: 0; }
* { box-sizing: border-box; }
body { margin: 0; font: calc(10.2pt * var(--k, 1))/1.3 'DejaVu Sans', sans-serif; color: #000; -webkit-print-color-adjust: exact; }
.feuille { width: 297mm; height: 210mm; display: grid; grid-template-columns: 1fr 1fr; page-break-after: always; overflow: hidden; }
.page { height: 210mm; padding: 9mm 10mm 8mm; display: flex; flex-direction: column; position: relative; overflow: hidden; }
.page + .page { border-left: 1px dashed #888; }
.tete { display: flex; justify-content: space-between; align-items: flex-start; gap: 8px; border-bottom: 2px solid #000; padding-bottom: 4px; margin-bottom: 6px; }
.tete h1 { font-size: 14pt; margin: 0; line-height: 1.15; }
.tete .droite { text-align: right; font-size: 8pt; }
.ident { display: flex; gap: 10px; font-size: 9pt; margin: 2px 0 6px; }
.ident .nomp { flex: 2.4 !important; }
.ident span { flex: 1; border-bottom: 1px dotted #000; padding-bottom: 2px; }
.niv { display: inline-block; border: 1.5px solid #000; border-radius: 10px; padding: 0 7px; font-weight: bold; font-size: 8.5pt; }
.corps { flex: 1; overflow: hidden; }
.pied { display: flex; justify-content: space-between; font-size: 7.5pt; border-top: 1px solid #000; padding-top: 2px; margin-top: 4px; }
.cadre { border: 1.5px solid #000; border-radius: 6px; padding: 5px 8px; margin-bottom: 6px; }
.cadre h3, .lec h3 { margin: 0 0 3px; font-size: 10.5pt; }
.lec { margin-bottom: 7px; break-inside: avoid; }
.lec h3 { border-bottom: 1px solid #000; }
.lec p { margin: 2px 0; }
.ex { border: 1.5px solid #000; border-radius: 6px; padding: 5px 8px 6px; margin-bottom: 6px; break-inside: avoid; }
.ex h3 { margin: 0 0 3px; font-size: 10.5pt; display: flex; justify-content: space-between; gap: 6px; }
.tag { font-size: 7.5pt; border: 1px solid #000; border-radius: 8px; padding: 0 6px; font-weight: bold; white-space: nowrap; height: fit-content; }
.tag.plein { background: #000; color: #fff; }
.consigne { margin: 0 0 4px; font-weight: bold; font-size: 9.5pt; }
.site { font-size: 7.5pt; font-style: italic; margin: 2px 0 0; }
.facon { display: grid; grid-template-columns: 24mm 1fr; gap: 4px; margin: 2px 0; font-size: 9pt; align-items: start; }
.facon b { border: 1px solid #000; border-radius: 4px; text-align: center; font-size: 8pt; padding: 1px 2px; }
kbd { border: 1px solid #000; border-bottom-width: 2px; border-radius: 3px; padding: 0 3px; font: 8.5pt 'DejaVu Sans Mono', monospace; }
.blk { border: 1px solid #000; border-radius: 6px; padding: 0 5px; font-size: 8.5pt; white-space: nowrap; }
.ligne { border-bottom: 1px dotted #000; height: 6.5mm; }
.code-papier { font-family: 'DejaVu Sans Mono', monospace; font-size: 9pt; border: 1px solid #000; padding: 2mm; margin: 1mm 0; white-space: pre; }
.trou { display: inline-block; min-width: 9mm; border-bottom: 1px solid #000; }
.cases { display: flex; flex-wrap: wrap; gap: 3px 12px; }
.case { white-space: nowrap; }
table { border-collapse: collapse; }
table.t td, table.t th, table.mini td, table.mini th { border: 1px solid #000; padding: 2px 6px; font-size: 9pt; }
table.gridtab td, table.gridtab th, table.grille td { border: 1px solid #000; width: 7mm; height: 7mm; text-align: center; font-size: 9pt; padding: 0; }
table.gridtab th { background: #eee; }
table.grille td.mur { background: #000; }
.deux { display: grid; grid-template-columns: 1fr 1fr; gap: 4px 14px; }
.relier { display: grid; grid-template-columns: 1fr 14mm 1fr; gap: 3px 0; align-items: center; font-size: 9pt; }
.relier .g { text-align: right; } .relier .g::after { content: " ●"; } .relier .d::before { content: "● "; }
.vf td.c { width: 13mm; text-align: center; white-space: nowrap; }
.parents td, .parents th { border: 1px solid #000; padding: 2px 5px; font-size: 8pt; }
.parents th { background: #eee; }
.affiche-cadre { border: 1.5px dashed #000; height: 24mm; border-radius: 4px; }
p { margin: 2px 0; }
"""


def nettoyer(h):
    """HTML des leçons : on garde gras/italique/kbd/blk, sans couleurs."""
    return re.sub(r'class="blk [a-z]+"', 'class="blk"', h or "")


def esc(t):
    return html.escape(str(t))


SERRE = {}
ECRAN = {"affiche", "dossiers", "fenetre", "frappe", "scratch", "python", "typingclub"}


def papier(ex, num):
    t, d = ex["type"], ex.get("data", {})
    out = []
    if t in ECRAN:
        out.append(f'<div class="facon"><b>💻 Ordinateur</b><span>{esc(ex.get("ordinateur", "Fais-le avec les logiciels de l\'ordinateur."))}</span></div>')
        out.append(f'<div class="facon"><b>📱 Tablette</b><span>{esc(ex.get("tablette", "Fais-le avec les applications de la tablette."))}</span></div>')
        out.append(f'<div class="facon"><b>✏️ Sans écran</b><span>{esc(ex.get("papier", "Fais-le sur la feuille."))}</span></div>')
        if t == "affiche":
            out.append('<div class="affiche-cadre"></div>')
        elif t == "python":
            if d.get("depart"):
                out.append(f'<pre class="code-papier">{esc(d["depart"])}</pre>')
            out.append('<div class="ligne"></div>' * max(4, min(8, int(d.get("lignes", 6)))))
        elif t == "typingclub":
            out.append("".join(f'<p class="tc-papier">Niveau <b>{n}</b> : ⭐ étoiles ……… · mots/min ……… · précision ………%</p>' for n in d.get("lecons", [])))
        elif t in ("dossiers", "frappe", "fenetre", "scratch"):
            out.append('<div class="ligne"></div><div class="ligne"></div>')
        out.append(f'<p class="site">Tu as accès au site Digital Kids ? Tu peux aussi faire l\'exercice {num} en ligne.</p>')
        return "".join(out)
    if t == "relier":
        droite = list(d["droite"])
        random.Random(ex["id"] + ex["titre"]).shuffle(droite)
        rows = "".join(f'<span class="g">{esc(g)}</span><span></span><span class="d">{esc(dr)}</span>' for g, dr in zip(d["gauche"], droite))
        return f'<div class="relier">{rows}</div>'
    if t == "texte":
        return '<div class="ligne"></div>' * min(5, d.get("lignes", 4))
    if t == "trous":
        return "<p style='line-height:2'>" + re.sub(r"\[\]", '<span class="trou"></span>', d["texte"]) + "</p>"
    if t == "vraifaux":
        rows = "".join(f'<tr><td>{esc(q)}</td><td class="c">☐ V</td><td class="c">☐ F</td></tr>' for q in d["items"])
        return f'<table class="t vf" style="width:100%">{rows}</table>'
    if t == "classer":
        items = " · ".join(esc(i) for i in d["items"])
        cols = "".join(f"<th>{esc(c)}</th>" for c in d["categories"])
        vides = "".join("<tr>" + "<td>&nbsp;</td>" * len(d["categories"]) + "</tr>" for _ in range((len(d["items"]) + 1) // 2))
        return f'<p><i>{items}</i></p><table class="t" style="width:100%"><tr>{cols}</tr>{vides}</table>'
    if t == "ordre":
        return '<div class="cases">' + "".join(f'<span class="case">( &nbsp; ) {esc(i)}</span>' for i in d["items"]) + "</div>"
    if t == "chemin":
        g = d["grille"]
        rows = "".join("<tr>" + "".join(f'<td class="{"mur" if c == "#" else ""}">{"" if c == "#" else ("R" if c == "R" else ("D" if c == "D" else ""))}</td>' for c in r) + "</tr>" for r in g)
        return f'<div style="display:flex;gap:10px;align-items:center"><table class="grille">{rows}</table><span>{esc(ex.get("papier", "Dessine le chemin avec des flèches."))}<br>Mes flèches : ………………………………</span></div>'
    if t == "grille_clic":
        cols, rws = d["cols"], d["rows"]
        sym = {"X": "X", "O": "O", "": ""}
        head = "<tr><th></th>" + "".join(f"<th>{c}</th>" for c in cols) + "</tr>"
        rows = "".join(f"<tr><th>{rws[i]}</th>" + "".join(f"<td><b>{sym.get(c, c)}</b></td>" for c in r) + "</tr>" for i, r in enumerate(d["plateau"]))
        return f'<div style="display:flex;gap:10px;align-items:center"><table class="gridtab">{head}{rows}</table><span>La case est : ………</span></div>'
    if t == "quiz":
        h = d.get("html", "")
        for it in d.get("items", []):
            if it["kind"] == "champ":
                h += f'<p>{esc(it["q"])} ……………</p>'
            else:
                h += f'<p>{esc(it["q"])} &nbsp; ' + " &nbsp; ".join(f"☐&nbsp;{esc(o)}" for o in it["options"]) + "</p>"
        return h
    return ""


def consigne_papier(ex):
    """Les consignes écrites pour l'écran (« clique… ») deviennent des consignes pour la feuille."""
    c = ex.get("consigne_papier") or ex["consigne"]
    if ex["type"] == "chemin":
        return "Amène le robot R jusqu'au drapeau D sans toucher les murs (cases noires)."
    c = re.sub(r"[Cc]lique sur la case", "Écris la case", c)
    c = re.sub(r"[Cc]lique sur les flèches pour amener", "Amène", c)
    c = c.replace(", puis lance.", ".").replace(" puis clique sur <b>Valider</b>.", ".")
    c = c.replace(" Clique sur <b>▶ Exécuter</b>, vérifie le résultat, puis <b>Valider</b>.", "")
    return nettoyer(c)


def chap(ex):
    return f'<div class="chap">📘 {esc(ex["chapitre"])}</div>' if ex.get("chapitre") else ""


def dessin(ex):
    return f'<div class="dess">{ex["dessin"]}</div>' if ex.get("dessin") else ""


PARTIES = {}   # id du 1er exercice de chaque partie → (numéro, « ex. 1 à 3 ») (rempli par construire)


def parties_devoir(d):
    """Comme le logiciel : niveau 3, les exercices d'un devoir à la maison en 4 parties notées sur 5."""
    exos = d["exercices"]
    if d.get("niveau") != 3 or len(exos) < 4:   # seulement le niveau 3
        return {}
    if d.get("examen"):   # contrôle ou examen : une case par partie du bulletin (sur 5)
        out, vu = {}, []
        for k, x in enumerate(exos, 1):
            b = x.get("bulletin")
            if b and b not in vu:
                vu.append(b)
                nums = [i for i, y in enumerate(exos, 1) if y.get("bulletin") == b]
                out[x["id"]] = (len(vu), f"{b} · exercices {nums[0]} à {nums[-1]}" if len(nums) > 1 else f"{b} · exercice {nums[0]}")
        return out
    base, reste = divmod(len(exos), 4)
    out, k = {}, 0
    for p in range(4):
        n = base + (1 if p < reste else 0)
        out[exos[k]["id"]] = (p + 1, f"exercice {k + 1}" if n == 1 else f"exercices {k + 1} à {k + n}")
        k += n
    return out


def tete_partie(ex):
    if ex["id"] not in PARTIES:
        return ""
    n, nums = PARTIES[ex["id"]]
    return f'<div class="partie-pdf"><span><b>Partie {n}</b> · {nums}</span><span class="case-note"><i></i>/ 5</span></div>'


def bloc_ex(ex, num):
    t = tete_partie(ex)
    return f'<div class="bloc-partie">{t}{bloc_ex_seul(ex, num)}</div>' if t else bloc_ex_seul(ex, num)


def bloc_ex_seul(ex, num):
    tag = '<span class="tag">3 façons</span>' if ex["type"] in ECRAN else '<span class="tag plein">Tout le monde</span>'
    return ((f'<div class="ex"><h3><span>Exercice {num} : {esc(ex["titre"])}</span><span class="droite-h3">{tag}</span></h3>{chap(ex)}{dessin(ex)}'
            f'<p class="consigne">{consigne_papier(ex)}</p>{papier(ex, num)}</div>') if ex["type"] not in ECRAN else (
            f'<div class="ex"><h3><span>Exercice {num} : {esc(ex["titre"])}</span><span class="droite-h3">{tag}</span></h3>{chap(ex)}{dessin(ex)}'
            + (f'<p class="consigne">{consigne_papier(ex)}</p>' if ex["type"] == "python" else "") + f'{papier(ex, num)}</div>'))


def bloc_lecon(ex, num):
    if ex.get("indice"):   # évaluation : un petit indice au lieu de la leçon
        return f'<div class="lec"><h3>{num}. {esc(ex["titre"])}</h3>{chap(ex)}<p>💡 {nettoyer(ex["indice"])}</p></div>'
    return f'<div class="lec"><h3>{num}. {esc(ex["titre"])}</h3>{nettoyer(ex.get("lecon", ""))}</div>'


def tableau_parents(d):
    if d.get("examen"):
        return ('<table class="parents" style="width:100%;margin-top:6px"><tr><th style="text-align:left">Réservé à l\'animateur</th><th>Note</th></tr>'
                '<tr><td>Total de l\'évaluation</td><td>……… / 20</td></tr><tr><td>Signature des parents</td><td></td></tr></table>')
    lignes = ["lire et suivre une consigne", "faire les exercices seul(e)", "utiliser le clavier et la souris" if d["niveau"] == 1 else "expliquer son programme"]
    return ('<table class="parents" style="width:100%;margin-top:6px"><tr><th style="text-align:left">Pour les parents · mon enfant sait…</th><th>Seul</th><th>Avec aide</th><th>Pas encore</th></tr>'
            + "".join(f"<tr><td>{x}</td><td>☐</td><td>☐</td><td>☐</td></tr>" for x in lignes) + "</table>")


def page_gauche(d, k, total, lecons_html, premiere, derniere=False):
    ident = ('<div class="ident"><span class="nomp">Nom et prénom :</span><span>Classe :</span><span>Date :</span><b class="case-total">Note : <i></i> / 20</b></div>'
             '<div class="cadre"><h3>Comment faire ton devoir ?</h3><p>Lis la petite leçon à gauche, puis fais les exercices à droite. '
             'Les exercices « <b>2 façons</b> » se font <b>sur le site Digital Kids</b> (ordinateur ou tablette) ou <b>sans écran</b>, sur la feuille. '
             'Rapporte la feuille à la prochaine séance.</p></div>') if premiere else ""
    return (f'<div class="page"><div class="tete"><h1>{esc(d["titre"].split(" · ")[0])}<br><small style="font-size:10pt">{esc(" · ".join(d["titre"].split(" · ")[1:]))}</small></h1>'
            f'<div class="droite">Digital Kids Anjanahary<br>{esc(d["semaine"])}<br><span class="niv">Niveau {d["niveau"]}</span></div></div>'
            f'{ident}<div class="corps">{lecons_html}{tableau_parents(d) if derniere else ""}</div>'
            f'<div class="pied"><span>Devoir à la maison · Niveau {d["niveau"]}</span><span>Feuille {k}/{total} · leçons</span></div></div>')


def page_droite(d, k, total, ex_html, derniere):
    parents = ""
    return (f'<div class="page"><div class="tete"><h1>Exercices · feuille {k}</h1><div class="droite">Niveau {d["niveau"]}<br>{esc(d["semaine"])}</div></div>'
            f'<div class="corps">{ex_html}{parents}</div>'
            f'<div class="pied"><span>Devoir à la maison · Niveau {d["niveau"]}</span><span>Feuille {k}/{total} · exercices</span></div></div>')


def construire(d, paquets, essai=False):
    """Une feuille A4 paysage = 2 colonnes : on écrit les petites leçons puis les exercices, et le texte
    continue de la colonne de gauche à celle de droite (comme un journal)."""
    total = len(paquets)
    PARTIES.clear(); PARTIES.update(parties_devoir(d))
    feuilles = []
    titre1 = esc(d["titre"].split(" · ")[0]); titre2 = esc(" · ".join(d["titre"].split(" · ")[1:]))
    for k, (debut, fin) in enumerate(paquets, 1):
        exs = d["exercices"][debut:fin]
        premiere = debut == 0 if essai else k == 1
        derniere = fin == len(d["exercices"]) if essai else k == total
        intro = ('<div class="ident"><span class="nomp">Nom et prénom :</span><span>Classe :</span><span>Date :</span><b class="case-total">Note : <i></i> / 20</b></div>'
                 '<div class="cadre"><h3>Comment faire ton évaluation ?</h3><p>Lis le petit indice 💡, réfléchis, puis fais l\'exercice. '
                 'Les exercices « <b>3 façons</b> » : choisis ta ligne : 💻 <b>ordinateur</b>, 📱 <b>tablette</b> ou ✏️ <b>sans écran</b> (sur la feuille). '
                 'Pas d\'écran ? Tout se fait sur la feuille. Montre tout ce que tu as appris !</p></div>') if premiere and d.get("examen") else (
                 '<div class="ident"><span class="nomp">Nom et prénom :</span><span>Classe :</span><span>Date :</span><b class="case-total">Note : <i></i> / 20</b></div>'
                 '<div class="cadre"><h3>Comment faire ton devoir ?</h3><p>Lis la petite leçon, puis fais l\'exercice. '
                 'Les exercices « <b>3 façons</b> » : choisis ta ligne : 💻 <b>ordinateur</b>, 📱 <b>tablette</b> ou ✏️ <b>sans écran</b> (sur la feuille). '
                 'Pas d\'écran ? Tout se fait sur la feuille. Rapporte la feuille à la prochaine séance.</p></div>') if premiere else ""
        lec = ('<h2 class="sec">Les petits indices</h2>' if d.get("examen") else '<h2 class="sec">Les petites leçons</h2>') + "".join(bloc_lecon(e, debut + i + 1) for i, e in enumerate(exs))
        exh = '<h2 class="sec">Les exercices</h2>' + "".join(bloc_ex(e, debut + i + 1) for i, e in enumerate(exs))
        feuilles.append(
            f'<div class="feuille">'
            f'<div class="tete tg"><h1>{titre1}<br><small style="font-size:10pt">{titre2}</small></h1><div class="droite">Digital Kids Anjanahary<br><span class="niv">Niveau {d["niveau"]}</span></div></div>'
            f'<div class="tete td"><h1>Feuille {k} / {total}</h1><div class="droite">{esc(d["semaine"])}<br>Exercices {debut + 1} à {fin}</div></div>'
            f'<div class="flux">{intro}{lec}{exh}{tableau_parents(d) if derniere else ""}</div>'
            f'<div class="pied pg"><span>{"Évaluation" if d.get("examen") else "Devoir à la maison"} · Niveau {d["niveau"]}</span><span>Feuille {k}/{total}</span></div>'
            f'<div class="pied pd"><span>Digital Kids Anjanahary</span><span>Feuille {k}/{total}</span></div></div>')
    return f"<!doctype html><html><head><meta charset='utf-8'><style>{CSS}{CSS_FLUX}{SERRE.get('css', '')}</style></head><body>{''.join(feuilles)}</body></html>"


CSS_FLUX = """
.dess { float: right; width: 44mm; margin: 0 0 1mm 2mm; border: 1px solid #000; border-radius: 6px; padding: 1mm; background: #fff; } .dess svg { display: block; width: 100%; height: auto; filter: grayscale(1) contrast(1.15); } .ex::after { content: ""; display: block; clear: both; }
.partie-pdf { display: flex; justify-content: space-between; align-items: center; border: 2px solid #000; border-radius: 8px; padding: 1mm 3mm; margin: 3mm 0 1.5mm; font-size: 10.5pt; background: #eee; break-after: avoid; }
.partie-pdf .case-note { background: #fff; font-size: 10.5pt; }
.droite-h3 { display: flex; gap: 4px; align-items: center; flex-shrink: 0; }
.case-note { border: 1.5px solid #000; border-radius: 5px; padding: 0 4px; font-size: 9pt; font-weight: bold; white-space: nowrap; display: inline-flex; align-items: flex-end; gap: 2px; height: 6mm; }
.case-note i { display: inline-block; width: 8mm; }
.case-total { border: 2px solid #000; border-radius: 6px; padding: 1mm 3mm; font-size: 10pt; white-space: nowrap; display: inline-flex; align-items: flex-end; gap: 3px; }
.case-total i { display: inline-block; width: 12mm; border-bottom: 1px dotted #000; }
.ident { align-items: flex-end; }
.chap { font-size: 8pt; font-weight: bold; border: 1px solid #000; border-radius: 8px; display: inline-block; padding: 0 6px; margin: 1px 0 2px; }
.feuille { display: grid; grid-template-columns: 1fr 1fr; grid-template-rows: auto 1fr auto; column-gap: 18mm; padding: 8mm 10mm 7mm; position: relative; }
.feuille::after { content: ""; position: absolute; left: 50%; top: 6mm; bottom: 6mm; border-left: 1px dashed #888; }
.flux { grid-column: 1 / 3; columns: 2; column-gap: 18mm; column-fill: balance; overflow: hidden; min-height: 0; }
.sec { font-size: 11pt; margin: 2px 0 4px; text-transform: uppercase; letter-spacing: .5px; }
.flux .cadre, .flux .ident, .flux .lec, .flux .ex, .flux .bloc-partie, .flux table.parents { break-inside: avoid; }
"""


def deborde(page, h):
    page.set_content(h)
    return page.evaluate("[...document.querySelectorAll('.flux')].some(c => c.scrollWidth > c.clientWidth + 2)")


def corrige_html(d):
    items = "".join(f'<div class="ex"><h3><span>Exercice {i}. {esc(e["titre"])}</span></h3>{chap(e)}<p>{esc(e["corrige"])}</p></div>' for i, e in enumerate(d["exercices"], 1))
    return (f"<!doctype html><html><head><meta charset='utf-8'><style>{CSS}@page{{size:A4 portrait;margin:12mm}} .col{{columns:2;column-gap:8mm}}</style></head><body>"
            f'<div class="tete"><h1>Corrigé · {esc(d["titre"])}</h1><div class="droite">Pour l\'animateur<br>{esc(d["semaine"])}</div></div>'
            f'<div class="col">{items}</div></body></html>')


NOIR_BLANC_JS = r"""() => {
  const re = /(\p{Extended_Pictographic}(?:\uFE0F|\u200D\p{Extended_Pictographic})*)/gu;
  const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT); const ns = []; let n;
  while ((n = w.nextNode())) { re.lastIndex = 0; if (re.test(n.textContent)) ns.push(n); }
  ns.forEach(t => { re.lastIndex = 0; const sp = document.createElement('span'); sp.innerHTML = t.textContent.replace(/[&<>]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;'}[c])).replace(re, '<span class="emo">$1</span>'); t.replaceWith(sp); });
  const st = document.createElement('style');
  st.textContent = '.emo{filter:grayscale(1) contrast(1.2)} *:not(.emo){-webkit-print-color-adjust:exact}';
  document.head.appendChild(st);
}"""


def main(src, sortie, sortie_corrige, cible=3):
    d = json.load(open(src, encoding="utf-8"))
    n = len(d["exercices"])
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page()
        # on vise le même nombre de feuilles qu'avant (3) : on resserre un peu la mise en page si besoin
        def emballer():
            paquets, debut = [], 0
            while debut < n:
                fin = debut + 1
                while fin < n and not deborde(pg, construire(d, [(debut, fin + 1)], essai=True)):
                    fin += 1
                paquets.append((debut, fin))
                debut = fin
            return paquets
        for k in (1, 0.95, 0.9, 0.86, 0.82, 0.79):
            SERRE["css"] = (f":root{{--k:{k}}} .feuille{{padding:{7 * k + 1:.1f}mm 10mm 6mm}} .ex{{margin-bottom:{4 * k:.1f}px;padding:{4 * k:.1f}px 7px}}"
                            f" .ligne{{height:{5.5 * k:.1f}mm}} .affiche-cadre{{height:{20 * k:.0f}mm}} table.gridtab td,table.gridtab th,table.grille td{{width:{6.5 * k:.1f}mm;height:{6.5 * k:.1f}mm}}")
            paquets = emballer()
            h = construire(d, paquets)
            if not deborde(pg, h) and len(paquets) <= int(cible):
                # même nombre de feuilles, mais exercices mieux répartis (les plus équilibrées d'abord)
                import itertools
                nb = len(paquets)
                options = []
                for coupes in itertools.combinations(range(1, n), nb - 1):
                    bornes = (0,) + coupes + (n,)
                    tailles = [b - a for a, b in zip(bornes, bornes[1:])]
                    options.append((max(tailles) - min(tailles), list(zip(bornes, bornes[1:]))))
                for _, essai in sorted(options, key=lambda o: o[0]):
                    if not deborde(pg, construire(d, essai)):
                        paquets, h = essai, construire(d, essai)
                        break
                break
            # sinon : on essaie toutes les façons de couper en « cible » feuilles
            import itertools
            trouve = None
            for coupes in itertools.combinations(range(1, n), int(cible) - 1):
                bornes = (0,) + coupes + (n,)
                essai = list(zip(bornes, bornes[1:]))
                if not deborde(pg, construire(d, essai)):
                    trouve = essai
                    break
            if trouve:
                paquets, h = trouve, construire(d, trouve)
                break
        pg.set_content(h)
        pg.evaluate(NOIR_BLANC_JS)   # vrai noir et blanc : les émojis en gris, tout le texte en noir
        pg.pdf(path=sortie, width="297mm", height="210mm", print_background=True)
        pg.set_content(corrige_html(d))
        pg.evaluate(NOIR_BLANC_JS)
        pg.pdf(path=sortie_corrige, format="A4", print_background=True, margin={"top": "12mm", "bottom": "12mm", "left": "12mm", "right": "12mm"})
        b.close()
    print(sortie, ":", len(paquets), "feuille(s)", paquets)


if __name__ == "__main__":
    main(*sys.argv[1:5])
