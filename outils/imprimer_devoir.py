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
body { margin: 0; font: 10.2pt/1.35 'DejaVu Sans', sans-serif; color: #000; -webkit-print-color-adjust: exact; }
.feuille { width: 297mm; height: 210mm; display: grid; grid-template-columns: 1fr 1fr; page-break-after: always; overflow: hidden; }
.page { height: 210mm; padding: 9mm 10mm 8mm; display: flex; flex-direction: column; position: relative; overflow: hidden; }
.page + .page { border-left: 1px dashed #888; }
.tete { display: flex; justify-content: space-between; align-items: flex-start; gap: 8px; border-bottom: 2px solid #000; padding-bottom: 4px; margin-bottom: 6px; }
.tete h1 { font-size: 14pt; margin: 0; line-height: 1.15; }
.tete .droite { text-align: right; font-size: 8pt; }
.ident { display: flex; gap: 10px; font-size: 9pt; margin: 2px 0 6px; }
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
.facon { display: grid; grid-template-columns: 22mm 1fr; gap: 4px; margin: 2px 0; font-size: 9pt; align-items: start; }
.facon b { border: 1px solid #000; border-radius: 4px; text-align: center; font-size: 8pt; padding: 1px 2px; }
kbd { border: 1px solid #000; border-bottom-width: 2px; border-radius: 3px; padding: 0 3px; font: 8.5pt 'DejaVu Sans Mono', monospace; }
.blk { border: 1px solid #000; border-radius: 6px; padding: 0 5px; font-size: 8.5pt; white-space: nowrap; }
.ligne { border-bottom: 1px dotted #000; height: 6.5mm; }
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


ECRAN = {"affiche", "dossiers", "fenetre", "frappe", "scratch"}


def papier(ex, num):
    t, d = ex["type"], ex.get("data", {})
    out = []
    if t in ECRAN:
        out.append(f'<div class="facon"><b>Sur le site</b><span>Fais l\'exercice {num} sur le site Digital Kids (bouton Valider).</span></div>')
        out.append(f'<div class="facon"><b>Sans écran</b><span>{esc(ex.get("papier", "Fais-le sur papier."))}</span></div>')
        if t == "affiche":
            out.append('<div class="affiche-cadre"></div>')
        elif t in ("dossiers", "frappe", "fenetre", "scratch"):
            out.append('<div class="ligne"></div><div class="ligne"></div>')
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
                h += f'<p>{esc(it["q"])}<br>' + " &nbsp; ".join(f"☐ {esc(o)}" for o in it["options"]) + "</p>"
        return h
    return ""


def bloc_ex(ex, num):
    tag = '<span class="tag">2 façons</span>' if ex["type"] in ECRAN else '<span class="tag plein">Tout le monde</span>'
    return (f'<div class="ex"><h3><span>Exercice {num} : {esc(ex["titre"])}</span>{tag}</h3>'
            f'<p class="consigne">{nettoyer(ex["consigne"])}</p>{papier(ex, num)}</div>') if ex["type"] not in ECRAN else (
            f'<div class="ex"><h3><span>Exercice {num} : {esc(ex["titre"])}</span>{tag}</h3>{papier(ex, num)}</div>')


def bloc_lecon(ex, num):
    return f'<div class="lec"><h3>{num}. {esc(ex["titre"])}</h3>{nettoyer(ex.get("lecon", ""))}</div>'


def page_gauche(d, k, total, lecons_html, premiere):
    ident = ('<div class="ident"><span>Prénom :</span><span>Classe :</span><span>Date :</span></div>'
             '<div class="cadre"><h3>Comment faire ton devoir ?</h3><p>Lis la petite leçon à gauche, puis fais les exercices à droite. '
             'Les exercices « <b>2 façons</b> » se font <b>sur le site Digital Kids</b> (ordinateur ou tablette) ou <b>sans écran</b>, sur la feuille. '
             'Rapporte la feuille à la prochaine séance.</p></div>') if premiere else ""
    return (f'<div class="page"><div class="tete"><h1>{esc(d["titre"].split(" · ")[0])}<br><small style="font-size:10pt">{esc(" · ".join(d["titre"].split(" · ")[1:]))}</small></h1>'
            f'<div class="droite">Digital Kids Anjanahary<br>{esc(d["semaine"])}<br><span class="niv">Niveau {d["niveau"]}</span></div></div>'
            f'{ident}<div class="corps">{lecons_html}</div>'
            f'<div class="pied"><span>Devoir à la maison · Niveau {d["niveau"]}</span><span>Feuille {k}/{total} · leçons</span></div></div>')


def page_droite(d, k, total, ex_html, derniere):
    parents = ""
    if derniere:
        lignes = ["lire et suivre une consigne", "faire les exercices seul(e)", "utiliser le clavier et la souris" if d["niveau"] == 1 else "expliquer son programme"]
        parents = ('<table class="parents" style="width:100%;margin-top:4px"><tr><th style="text-align:left">Pour les parents · mon enfant sait…</th><th>Seul</th><th>Avec aide</th><th>Pas encore</th></tr>'
                   + "".join(f"<tr><td>{x}</td><td>☐</td><td>☐</td><td>☐</td></tr>" for x in lignes) + "</table>")
    return (f'<div class="page"><div class="tete"><h1>Exercices · feuille {k}</h1><div class="droite">Niveau {d["niveau"]}<br>{esc(d["semaine"])}</div></div>'
            f'<div class="corps">{ex_html}{parents}</div>'
            f'<div class="pied"><span>Devoir à la maison · Niveau {d["niveau"]}</span><span>Feuille {k}/{total} · exercices</span></div></div>')


def construire(d, paquets, essai=False):
    """essai=True : une seule feuille de test (sans le tableau des parents, sauf si elle contient le dernier exercice)."""
    total = len(paquets)
    feuilles = []
    for k, (debut, fin) in enumerate(paquets, 1):
        exs = d["exercices"][debut:fin]
        lec = "".join(bloc_lecon(e, debut + i + 1) for i, e in enumerate(exs))
        exh = "".join(bloc_ex(e, debut + i + 1) for i, e in enumerate(exs))
        premiere = debut == 0 if essai else k == 1
        derniere = fin == len(d["exercices"]) if essai else k == total
        feuilles.append(f'<div class="feuille">{page_gauche(d, k, total, lec, premiere)}{page_droite(d, k, total, exh, derniere)}</div>')
    return f"<!doctype html><html><head><meta charset='utf-8'><style>{CSS}</style></head><body>{''.join(feuilles)}</body></html>"


def deborde(page, h):
    page.set_content(h)
    return page.evaluate("[...document.querySelectorAll('.corps')].some(c => c.scrollHeight > c.clientHeight + 1)")


def corrige_html(d):
    items = "".join(f'<div class="ex"><h3><span>Exercice {i}. {esc(e["titre"])}</span></h3><p>{esc(e["corrige"])}</p></div>' for i, e in enumerate(d["exercices"], 1))
    return (f"<!doctype html><html><head><meta charset='utf-8'><style>{CSS}@page{{size:A4 portrait;margin:12mm}} .col{{columns:2;column-gap:8mm}}</style></head><body>"
            f'<div class="tete"><h1>Corrigé · {esc(d["titre"])}</h1><div class="droite">Pour l\'animateur<br>{esc(d["semaine"])}</div></div>'
            f'<div class="col">{items}</div></body></html>')


def main(src, sortie, sortie_corrige):
    d = json.load(open(src, encoding="utf-8"))
    n = len(d["exercices"])
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page()
        # on remplit chaque feuille avec le plus d'exercices possible sans déborder
        paquets, debut = [], 0
        while debut < n:
            fin = debut + 1
            while fin < n and not deborde(pg, construire(d, [(debut, fin + 1)], essai=True)):
                fin += 1
            paquets.append((debut, fin))
            debut = fin
        h = construire(d, paquets)
        if deborde(pg, h):  # la dernière feuille a le tableau des parents : on la recoupe si besoin
            a, z = paquets[-1]
            if z - a > 1:
                paquets[-1:] = [(a, z - 1), (z - 1, z)]
                h = construire(d, paquets)
        pg.set_content(h)
        pg.pdf(path=sortie, width="297mm", height="210mm", print_background=True)
        pg.set_content(corrige_html(d))
        pg.pdf(path=sortie_corrige, format="A4", print_background=True, margin={"top": "12mm", "bottom": "12mm", "left": "12mm", "right": "12mm"})
        b.close()
    print(sortie, ":", len(paquets), "feuille(s)", paquets)


if __name__ == "__main__":
    main(*sys.argv[1:4])
