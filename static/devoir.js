(function() {
  "use strict";
  const D = window.DEVOIR, FAITS = window.FAITS || {};
  const el = (tag, attrs, ...kids) => {
    const n = document.createElement(tag);
    for (const [k, v] of Object.entries(attrs || {})) {
      if (k === "class") n.className = v;
      else if (k === "text") n.textContent = v;
      else if (k === "html") n.innerHTML = v;
      else if (k.startsWith("on")) n.addEventListener(k.slice(2), v);
      else n.setAttribute(k, v);
    }
    kids.flat().forEach((c) => c != null && n.append(c.nodeType ? c : document.createTextNode(c)));
    return n;
  };
  const melange = (arr, graine) => {
    const a = arr.slice();
    let s = 0;
    for (const ch of graine) s = s * 31 + ch.charCodeAt(0) >>> 0;
    for (let i = a.length - 1; i > 0; i--) {
      s = s * 1103515245 + 12345 >>> 0;
      const j = s % (i + 1);
      [a[i], a[j]] = [a[j], a[i]];
    }
    return a;
  };
  const boutonsChoix = (options, valeur, onChange) => {
    const box = el("div", { class: "opts" });
    options.forEach((o, i) => {
      const b = el("button", { type: "button", class: "choix-btn" + (valeur === i ? " on" : ""), text: o });
      b.addEventListener("click", () => {
        box.querySelectorAll(".choix-btn").forEach((x) => x.classList.remove("on"));
        b.classList.add("on");
        onChange(i);
      });
      box.append(b);
    });
    return box;
  };
  const T = {};
  T.relier = (zone, ex, prev) => {
    const rep = Object.assign({}, prev || {});
    ex.data.gauche.forEach((g, i) => {
      const sel = el("select", { "aria-label": g }, el("option", { value: "", text: "\u2014 choisis \u2014" }), ex.data.droite.map((d) => el("option", { value: d, text: d })));
      sel.value = rep[g] || "";
      sel.addEventListener("change", () => {
        rep[g] = sel.value;
      });
      const coul = (ex.data.couleurs || [])[i];
      zone.append(el("div", { class: "ligne-rel" }, coul ? el("span", { class: "blk " + coul, text: g }) : el("span", { class: "etiq", text: g }), el("span", { text: "\u2192" }), sel));
    });
    return { get: () => rep };
  };
  T.classer = (zone, ex, prev) => {
    const rep = Object.assign({}, prev || {});
    let choisi = null;
    const reserve = el("div", { class: "jetons" });
    const cols = {};
    const grille = el("div", { class: "colonnes" });
    ex.data.categories.forEach((c) => {
      const zoneJ = el("div", { class: "jetons" });
      const col = el("div", { class: "col", role: "button", tabindex: "0" }, el("h4", { text: c }), zoneJ);
      const poser = () => {
        if (choisi) {
          rep[choisi] = c;
          dessiner();
          choisi = null;
        }
      };
      col.addEventListener("click", poser);
      col.addEventListener("keydown", (e) => {
        if (e.key === "Enter") poser();
      });
      cols[c] = zoneJ;
      grille.append(col);
    });
    const dessiner = () => {
      reserve.replaceChildren();
      Object.values(cols).forEach((z) => z.replaceChildren());
      ex.data.items.forEach((it) => {
        const j = el("button", { type: "button", class: "jeton" + (choisi === it ? " sel" : ""), text: it });
        j.addEventListener("click", (e) => {
          e.stopPropagation();
          if (choisi && choisi !== it && rep[it]) {
            rep[choisi] = rep[it];
            choisi = null;
            dessiner();
            return;
          }
          choisi = it;
          if (rep[it]) {
            delete rep[it];
          }
          dessiner();
        });
        (rep[it] ? cols[rep[it]] : reserve).append(j);
      });
    };
    zone.append(el("p", { class: "aide", text: "Clique sur un mot, puis sur la bonne colonne." }), reserve, grille);
    dessiner();
    return { get: () => rep };
  };
  T.vraifaux = (zone, ex, prev) => {
    const rep = (prev || []).slice();
    ex.data.items.forEach((q, i) => {
      const box = el("div", { class: "vf" });
      [["Vrai", true], ["Faux", false]].forEach(([t, v]) => {
        const b = el("button", { type: "button", class: "choix-btn" + (rep[i] === v ? " on" : ""), text: t });
        b.addEventListener("click", () => {
          rep[i] = v;
          box.querySelectorAll("button").forEach((x) => x.classList.remove("on"));
          b.classList.add("on");
        });
        box.append(b);
      });
      zone.append(el("div", { class: "ligne-rel", style: "justify-content:space-between" }, el("span", { style: "font-weight:700;flex:1;min-width:200px", text: q }), box));
    });
    return { get: () => rep };
  };
  T.trous = (zone, ex, prev) => {
    const p = el("div", { class: "texte-trous" });
    let k = 0;
    p.innerHTML = ex.data.texte.replace(/\[\]/g, () => `<input class="trou" type="text" data-i="${k++}" maxlength="3" autocomplete="off" spellcheck="false">`);
    zone.append(p);
    const ins = [...p.querySelectorAll("input")];
    (prev || []).forEach((v, i) => {
      if (ins[i]) ins[i].value = v;
    });
    return { get: () => ins.map((i) => i.value) };
  };
  T.quiz = (zone, ex, prev) => {
    const rep = (prev || []).slice();
    if (ex.data.html) zone.append(el("div", { html: ex.data.html }));
    ex.data.items.forEach((it, i) => {
      const q = el("div", { class: "q" }, el("div", { style: "font-weight:800", text: it.q }));
      if (it.kind === "choix") {
        q.append(boutonsChoix(it.options, rep[i], (v) => {
          rep[i] = v;
        }));
      } else {
        const inp = el("input", { type: "text", placeholder: it.placeholder || "ta r\xE9ponse", autocomplete: "off", style: "margin-top:6px;width:min(260px,100%)" });
        inp.value = rep[i] || "";
        inp.addEventListener("input", () => {
          rep[i] = inp.value;
        });
        q.append(inp);
      }
      zone.append(q);
    });
    return { get: () => rep };
  };
  T.ordre = (zone, ex, prev) => {
    const rep = Object.assign({}, prev || {});
    const n = ex.data.items.length;
    ex.data.items.forEach((it) => {
      const sel = el("select", { "aria-label": it }, el("option", { value: "", text: "n\xB0" }), Array.from({ length: n }, (_, i) => el("option", { value: String(i + 1), text: String(i + 1) })));
      sel.value = rep[it] ? String(rep[it]) : "";
      sel.addEventListener("change", () => {
        rep[it] = sel.value;
      });
      zone.append(el("div", { class: "ligne-rel" }, sel, el("span", { style: "font-weight:700", text: it })));
    });
    return { get: () => rep };
  };
  T.blocs = (zone, ex, prev) => {
    let prog = (prev || []).slice();
    const reserve = el("div", { class: "reserve" }), zoneProg = el("div", { class: "prog-blocs" });
    const dessiner = () => {
      reserve.replaceChildren(el("div", { class: "aide", text: "Les blocs : clique pour les ajouter" }));
      zoneProg.replaceChildren(el("div", { class: "aide", text: "Mon programme : clique sur un bloc pour l'enlever" }));
      ex.data.blocs.forEach((b) => {
        if (prog.includes(b.t)) return;
        reserve.append(el("button", { type: "button", class: "blk " + b.c, text: b.t, onclick: () => {
          prog.push(b.t);
          dessiner();
        } }));
      });
      prog.forEach((t, i) => {
        const b = ex.data.blocs.find((x) => x.t === t) || { c: "ct" };
        zoneProg.append(el("button", { type: "button", class: "blk " + b.c, style: `margin-left:${Math.min(i, 4) * 0}px`, text: i + 1 + ". " + t, onclick: () => {
          prog.splice(i, 1);
          dessiner();
        } }));
      });
    };
    zone.append(el("div", { class: "deux" }, reserve, zoneProg));
    dessiner();
    return { get: () => prog };
  };
  T.scratch = (zone, ex, prev) => window.MiniScratch.creer(zone, Object.assign({}, ex.data, { programme: prev, lectureSeule: prev !== void 0 && !window.APERCU }));
  T.etapes = (zone, ex, prev) => {
    const coches = (prev || []).slice();
    const liste = el("ol", { class: "etapes" });
    ex.data.etapes.forEach((t, i) => {
      const cb = el("input", { type: "checkbox", "aria-label": "\xC9tape " + (i + 1) + " r\xE9ussie" });
      cb.checked = !!coches[i];
      cb.addEventListener("change", () => {
        coches[i] = cb.checked;
        li.classList.toggle("ok", cb.checked);
      });
      const li = el("li", { class: coches[i] ? "ok" : "" }, el("label", {}, cb, el("span", { html: t })));
      liste.append(li);
    });
    if (ex.data.lien) zone.append(el("a", { class: "btn petit bleu", href: ex.data.lien, target: "_blank", rel: "noopener", text: ex.data.lien_texte || "\u{1F431} Ouvrir Scratch" }));
    zone.append(el("p", { class: "aide", text: "Fais chaque \xE9tape sur l'ordinateur, puis coche-la \u2713." }), liste);
    return { get: () => ex.data.etapes.map((_, i) => !!coches[i]) };
  };
  let skulptPret = null;
  const chargerSkulpt = () => skulptPret || (skulptPret = new Promise((ok, ko) => {
    const base = (window.STATIC_URL || "/static/") + "skulpt/";
    const s1 = document.createElement("script");
    s1.src = base + "skulpt.min.js";
    s1.onerror = ko;
    s1.onload = () => {
      const s2 = document.createElement("script");
      s2.src = base + "skulpt-stdlib.js";
      s2.onload = ok;
      s2.onerror = ko;
      document.head.append(s2);
    };
    document.head.append(s1);
  }));
  T.python = (zone, ex, prev) => {
    const p = prev || {};
    const code = el("textarea", { class: "py-code", spellcheck: "false", autocapitalize: "off", autocomplete: "off", rows: String(ex.data.lignes || 6), "aria-label": "Ton code Python" });
    code.value = p.code !== void 0 ? p.code : ex.data.depart || "";
    code.placeholder = ex.data.placeholder || "\u270F\uFE0F \xC9cris ton code ici\u2026";
    code.addEventListener("keydown", (e) => {
      if (e.key === "Tab") {
        e.preventDefault();
        code.setRangeText("    ", code.selectionStart, code.selectionEnd, "end");
      }
      if (e.key === "Enter") {
        const avant = code.value.slice(0, code.selectionStart), ligne = avant.slice(avant.lastIndexOf("\n") + 1);
        let dec = (ligne.match(/^ */) || [""])[0];
        if (/:\s*$/.test(ligne)) dec += "    ";
        e.preventDefault();
        code.setRangeText("\n" + dec, code.selectionStart, code.selectionEnd, "end");
      }
    });
    const sortie = el("pre", { class: "py-sortie", "aria-live": "polite" });
    let texteSortie = p.sortie || "";
    sortie.textContent = texteSortie || "Le r\xE9sultat s'affichera ici.";
    const lancer = el("button", { type: "button", class: "btn petit bleu", text: "\u25B6 Ex\xE9cuter" });
    lancer.addEventListener("click", async () => {
      lancer.disabled = true;
      lancer.textContent = "\u2026";
      texteSortie = "";
      sortie.textContent = "";
      sortie.classList.remove("py-erreur");
      try {
        await chargerSkulpt();
        Sk.configure({
          output: (t) => {
            if (texteSortie.length > 4e3) return;
            texteSortie += t;
            sortie.textContent = texteSortie;
          },
          read: (f) => {
            if (!Sk.builtinFiles || !Sk.builtinFiles.files[f]) throw new Error("Module introuvable : " + f);
            return Sk.builtinFiles.files[f];
          },
          inputfunTakesPrompt: true,
          execLimit: 6e3,
          yieldLimit: 200,
          __future__: Sk.python3,
          inputfun: (q) => new Promise((ok) => {
            texteSortie += q;
            sortie.textContent = texteSortie;
            const champ = el("input", { class: "py-input", "aria-label": "R\xE9ponse" });
            sortie.append(champ);
            champ.focus();
            champ.addEventListener("keydown", (e) => {
              if (e.key === "Enter") {
                const v = champ.value;
                champ.remove();
                texteSortie += v + "\n";
                sortie.textContent = texteSortie;
                ok(v);
              }
            });
          })
        });
        await Sk.misceval.asyncToPromise(() => Sk.importMainWithBody("<stdin>", false, code.value, true));
        if (!texteSortie) {
          sortie.textContent = "(le programme n'a rien affich\xE9)";
        }
      } catch (err) {
        let m = String(err && err.toString ? err.toString() : err);
        const aide = [
          ["NameError", "Python ne conna\xEEt pas ce mot : v\xE9rifie l'orthographe (print en minuscules, nom de variable)."],
          ["SyntaxError", "La phrase est mal \xE9crite : un guillemet, une parenth\xE8se ou un deux-points \xAB : \xBB oubli\xE9 ?"],
          ["IndentationError", "Le d\xE9calage n'est pas bon : d\xE9cale de 4 espaces les lignes sous if, else, for, while."],
          ["TypeError", "Tu m\xE9langes du texte et un nombre : mets int( ) autour de input( )."],
          ["TimeLimitError", "Le programme tourne trop longtemps : une boucle qui ne s'arr\xEAte jamais ?"]
        ].find(([k]) => m.indexOf(k) !== -1);
        texteSortie += (texteSortie ? "\n" : "") + "\u274C " + m;
        sortie.textContent = texteSortie + (aide ? "\n\u{1F4A1} " + aide[1] : "");
        sortie.classList.add("py-erreur");
      }
      lancer.disabled = false;
      lancer.textContent = "\u25B6 Ex\xE9cuter";
    });
    zone.append(el("div", { class: "py" }, el("div", { class: "py-tete" }, el("span", { text: "\u{1F40D} main.py" }), lancer), code, el("div", { class: "py-tete" }, el("span", { text: "R\xE9sultat" })), sortie));
    return { get: () => ({ code: code.value, sortie: texteSortie }) };
  };
  T.grille_clic = (zone, ex, prev) => {
    let rep = prev || "";
    const { plateau, cols, rows, pion } = ex.data;
    const g = el("div", { class: "plateau", style: `grid-template-columns:24px repeat(${cols.length},52px)` });
    g.append(el("span"));
    cols.split("").forEach((c) => g.append(el("span", { style: "color:#fff;text-align:center;font-weight:800", text: c })));
    plateau.forEach((row, i) => {
      g.append(el("span", { style: "color:#fff;font-weight:800;align-self:center;text-align:center", text: rows[i] }));
      row.forEach((c, j) => {
        const nom = cols[j] + rows[i];
        const b = el("button", { type: "button", class: "case" + (c ? "" : " clic"), text: c || (rep === nom ? pion : ""), "aria-label": nom });
        if (!c) b.addEventListener("click", () => {
          rep = nom;
          g.querySelectorAll(".case.clic").forEach((x) => {
            x.textContent = "";
            x.classList.remove("choisi");
          });
          b.textContent = pion;
          b.classList.add("choisi");
          info.textContent = "Tu as choisi la case " + nom + ".";
        });
        if (rep === nom) b.classList.add("choisi");
        g.append(b);
      });
    });
    const info = el("p", { class: "aide", text: rep ? "Tu as choisi la case " + rep + "." : "Clique sur une case vide." });
    zone.append(g, info);
    return { get: () => rep };
  };
  T.texte = (zone, ex, prev) => {
    const t = el("textarea", { rows: ex.data.lignes || 5, placeholder: ex.data.placeholder || "", spellcheck: "false" });
    t.value = prev || "";
    zone.append(t);
    return { get: () => t.value };
  };
  T.chemin = (zone, ex, prev) => {
    const G = ex.data.grille;
    let prog = (prev || []).slice();
    const fl = { H: "\u2191", B: "\u2193", G: "\u2190", D: "\u2192" }, pas = { H: [-1, 0], B: [1, 0], G: [0, -1], D: [0, 1] };
    const plateau = el("div", { class: "plateau", style: `grid-template-columns:repeat(${G[0].length},52px)` });
    const cases = G.map((row) => row.map((c) => {
      const b = el("div", { class: "case" + (c === "#" ? " mur" : "") });
      plateau.append(b);
      return b;
    }));
    const depart = (() => {
      for (let i = 0; i < G.length; i++) for (let j = 0; j < G[0].length; j++) if (G[i][j] === "R") return [i, j];
    })();
    const progBox = el("div", { class: "programme", "aria-live": "polite" });
    const msg = el("p", { class: "aide" });
    const dessiner = (jusqua) => {
      G.forEach((row, i2) => row.forEach((c, j2) => {
        const b = cases[i2][j2];
        b.classList.remove("robot", "trace");
        b.textContent = c === "D" ? "\u{1F6A9}" : "";
      }));
      let [i, j] = depart;
      const n = jusqua == null ? 0 : jusqua;
      for (let k = 0; k < n; k++) {
        const [di, dj] = pas[prog[k]];
        const ni = i + di, nj = j + dj;
        if (ni < 0 || nj < 0 || ni >= G.length || nj >= G[0].length || G[ni][nj] === "#") {
          msg.textContent = "Oups ! Le robot se cogne au pas " + (k + 1) + ".";
          break;
        }
        cases[i][j].classList.add("trace");
        i = ni;
        j = nj;
      }
      cases[i][j].classList.add("robot");
      cases[i][j].textContent = "\u{1F916}";
      progBox.textContent = prog.map((m) => fl[m]).join(" ") || " ";
    };
    const boutons = el(
      "div",
      { class: "fleches" },
      ["H", "B", "G", "D"].map((m) => el("button", { type: "button", "aria-label": fl[m], text: fl[m], onclick: () => {
        prog.push(m);
        msg.textContent = "";
        dessiner(0);
      } })),
      el("button", { type: "button", style: "width:auto;padding:0 14px;font-size:16px;background:#E5392B", text: "Effacer", onclick: () => {
        prog.pop();
        dessiner(0);
      } }),
      el("button", { type: "button", style: "width:auto;padding:0 14px;font-size:16px;background:#1FA34A", text: "\u25B6 Tester", onclick: () => {
        msg.textContent = "";
        let k = 0;
        const step = () => {
          dessiner(k);
          if (k < prog.length && !msg.textContent) {
            k++;
            setTimeout(step, 280);
          } else if (!msg.textContent) {
            const [ii, jj] = (() => {
              let [a, b] = depart;
              for (const m of prog) {
                a += pas[m][0];
                b += pas[m][1];
              }
              return [a, b];
            })();
            msg.textContent = G[ii] && G[ii][jj] === "D" ? "Bravo ! Le robot est arriv\xE9. Tu peux valider." : "Le robot n'est pas encore sur le drapeau.";
          }
        };
        step();
      } })
    );
    zone.append(el("div", { style: "display:flex;gap:18px;flex-wrap:wrap;align-items:flex-start" }, plateau, el("div", { style: "flex:1;min-width:220px" }, el("b", { text: "Mon programme :" }), progBox, boutons, msg)));
    dessiner(0);
    return { get: () => prog };
  };
  T.fenetre = (zone, ex) => {
    const journal = [];
    let etat = "normale";
    const noms = { agrandir: "Agrandir", retrecir: "Remettre en petit", reduire: "R\xE9duire", restaurer: "Faire revenir", fermer: "Fermer" };
    const etapes = el("div", { class: "etapes" }, ex.data.etapes.map((e, i) => el("span", { "data-e": e, text: i + 1 + ". " + (noms[e] || e) })));
    const ecran = el("div", { class: "ecran" });
    const fen = el("div", { class: "fen" });
    const tache = el("div", { class: "tache-barre" });
    const icone = el("button", { type: "button", text: "\u{1F5D1} Corbeille", hidden: "" });
    const noter = (a) => {
      journal.push(a);
      let k = 0;
      journal.forEach((x) => {
        if (ex.data.etapes[k] === x) k++;
      });
      etapes.querySelectorAll("span").forEach((s, i) => s.classList.toggle("ok", i < k));
    };
    const bMin = el("button", { type: "button", title: "R\xE9duire", text: "\u2014", onclick: () => {
      fen.hidden = true;
      icone.hidden = false;
      etat = "reduite";
      noter("reduire");
    } });
    const bMax = el("button", { type: "button", title: "Agrandir", text: "\u25A1", onclick: () => {
      fen.classList.toggle("max");
      noter(fen.classList.contains("max") ? "agrandir" : "retrecir");
    } });
    const bX = el("button", { type: "button", class: "x", title: "Fermer", text: "\u2715", onclick: () => {
      fen.hidden = true;
      icone.hidden = true;
      etat = "fermee";
      noter("fermer");
      fin.hidden = false;
    } });
    icone.addEventListener("click", () => {
      fen.hidden = false;
      icone.hidden = true;
      etat = "normale";
      noter("restaurer");
    });
    fen.append(el("div", { class: "fen-barre" }, el("span", { text: "\u{1F5D1} Corbeille" }), el("span", {}, bMin, bMax, bX)), el("div", { class: "fen-corps", text: "La Corbeille est vide." }));
    tache.append(el("span", { style: "color:#fff;font-weight:800", text: "\u229E" }), icone);
    const fin = el("div", { class: "fen-corps", style: "position:absolute;inset:0 0 38px 0;color:#fff", hidden: "" });
    const rouvrir = el("button", { type: "button", class: "btn petit gris", text: "Recommencer", onclick: () => {
      journal.length = 0;
      fen.hidden = false;
      fen.classList.remove("max");
      icone.hidden = true;
      fin.hidden = true;
      noter("debut");
      journal.length = 0;
      etapes.querySelectorAll("span").forEach((s) => s.classList.remove("ok"));
    } });
    fin.append(el("div", { style: "text-align:center" }, el("p", { text: "Fen\xEAtre ferm\xE9e." }), rouvrir));
    ecran.append(fen, fin, tache);
    zone.append(ecran, etapes);
    return { get: () => journal.slice() };
  };
  T.affiche = (zone, ex, prev) => {
    const IMAGES = ["\u{1F3EB}", "\u{1F468}\u200D\u{1F469}\u200D\u{1F467}\u200D\u{1F466}", "\u26BD", "\u{1F3C0}", "\u{1F4DA}", "\u{1F422}", "\u{1F431}", "\u{1F334}", "\u{1F3A8}", "\u{1F3E0}", "\u{1F31E}", "\u{1F389}", "\u{1F35A}", "\u{1F68C}"];
    const COULEURS = ["#000000", "#062A78", "#0B47C4", "#FF7A00", "#E5392B", "#1FA34A", "#7B3FE4"];
    const TAILLES = [12, 14, 16, 18, 24, 28, 36, 48, 60];
    const page = el("div", { class: "w-page", contenteditable: "true", spellcheck: "false", "aria-label": "Page du document" });
    const nettoyer = (html) => {
      const doc = new DOMParser().parseFromString("<div>" + (html || "") + "</div>", "text/html");
      const ok = /* @__PURE__ */ new Set(["P", "DIV", "B", "STRONG", "I", "EM", "U", "SPAN", "BR", "FONT"]);
      const propre = (n) => {
        [...n.childNodes].forEach((c) => {
          if (c.nodeType === 3) return;
          if (c.nodeType !== 1 || !ok.has(c.tagName)) {
            c.remove();
            return;
          }
          [...c.attributes].forEach((at) => {
            if (!["style", "class", "color", "contenteditable"].includes(at.name)) c.removeAttribute(at.name);
          });
          if (/url\s*\(|expression/i.test(c.getAttribute("style") || "")) c.removeAttribute("style");
          propre(c);
        });
      };
      propre(doc.body.firstChild);
      return doc.body.firstChild.innerHTML;
    };
    if (prev && prev.html) page.innerHTML = nettoyer(prev.html);
    else if (prev && prev.titre) page.innerHTML = `<p style="font-size:${+prev.taille || 16}px;text-align:${prev.align || "left"}">${prev.gras ? "<b>" : ""}${String(prev.titre).replace(/[<>&]/g, "")}${prev.gras ? "</b>" : ""}</p>` + (prev.image ? `<p style="text-align:${prev.align || "left"}"><span class="w-img" contenteditable="false">${prev.image}</span></p>` : "") + `<p>${String(prev.texte || "").replace(/[<>&]/g, "")}</p>`;
    else page.innerHTML = "<p><br></p>";
    try {
      document.execCommand("defaultParagraphSeparator", false, "p");
    } catch (e) {
    }
    const blocs = () => [...page.children].filter((n) => /^(P|DIV)$/.test(n.tagName));
    const blocDe = (node) => {
      while (node && node.parentNode !== page) node = node.parentNode;
      return node && node.parentNode === page ? node : null;
    };
    const blocsSelection = () => {
      const sel = window.getSelection();
      if (!sel.rangeCount || !page.contains(sel.anchorNode)) return [];
      const r = sel.getRangeAt(0), a = blocDe(r.startContainer), z = blocDe(r.endContainer);
      if (!a) return [];
      const tous = blocs();
      const i = tous.indexOf(a);
      let j = tous.indexOf(z);
      if (j > i && r.endOffset === 0) j--;
      return tous.slice(i, (j < 0 ? i : j) + 1);
    };
    const garderSel = (b) => b.addEventListener("mousedown", (e) => e.preventDefault());
    const cmd = (c, v) => {
      page.focus();
      document.execCommand(c, false, v);
      majOutils();
    };
    const outil = (txt, titre, f, style) => {
      const b = el("button", { type: "button", class: "w-btn", title: titre, "aria-label": titre, text: txt, style: style || "" });
      garderSel(b);
      b.addEventListener("click", f);
      return b;
    };
    const selTaille = el("select", { class: "w-taille", title: "Taille du texte", "aria-label": "Taille du texte" }, TAILLES.map((t) => el("option", { value: t, text: t })));
    selTaille.addEventListener("change", () => {
      let bs = blocsSelection();
      if (!bs.length) bs = blocs().slice(0, 1);
      bs.forEach((b) => {
        b.style.fontSize = selTaille.value + "px";
        b.querySelectorAll("[style*='font-size'], font[size]").forEach((x) => {
          x.style.fontSize = "";
          x.removeAttribute("size");
        });
      });
      page.focus();
      majOutils();
    });
    const bG = outil("G", "Gras (Ctrl + B)", () => cmd("bold"), "font-weight:900");
    const bI = outil("I", "Italique (Ctrl + I)", () => cmd("italic"), "font-style:italic;font-family:serif");
    const bS = outil("S", "Soulign\xE9 (Ctrl + U)", () => cmd("underline"), "text-decoration:underline");
    const couls = el("span", { class: "w-groupe" }, COULEURS.map((c) => outil("", "Couleur du texte", () => cmd("foreColor", c), `background:${c};width:22px;height:22px;border-radius:50%;padding:0;min-width:0`)));
    const bAg = outil("\u21E4", "Aligner \xE0 gauche", () => cmd("justifyLeft"));
    const bAc = outil("\u2261", "Centrer", () => cmd("justifyCenter"));
    const bAd = outil("\u21E5", "Aligner \xE0 droite", () => cmd("justifyRight"));
    const choixImg = el("div", { class: "w-images", hidden: "" }, IMAGES.map((i) => outil(i, "Ins\xE9rer " + i, () => {
      page.focus();
      choixImg.hidden = true;
      document.execCommand("insertHTML", false, `<span class="w-img" contenteditable="false">${i}</span>&nbsp;`);
      majOutils();
    }, "font-size:24px")));
    const bImg = outil("\u{1F5BC} Image", "Insertion \u2192 Image", () => {
      choixImg.hidden = !choixImg.hidden;
    });
    const bAnn = outil("\u21B6", "Annuler (Ctrl + Z)", () => cmd("undo"));
    const bRef = outil("\u21B7", "R\xE9tablir (Ctrl + Y)", () => cmd("redo"));
    const barre = el(
      "div",
      { class: "w-barre" },
      el("span", { class: "w-groupe" }, bAnn, bRef),
      el("span", { class: "w-groupe" }, el("span", { class: "w-lab", text: "Taille" }), selTaille),
      el("span", { class: "w-groupe" }, bG, bI, bS),
      couls,
      el("span", { class: "w-groupe" }, bAg, bAc, bAd),
      el("span", { class: "w-groupe" }, bImg)
    );
    const majOutils = () => {
      const bs = blocsSelection();
      const b = bs[0];
      if (b) {
        const t = parseInt(b.style.fontSize) || 16;
        selTaille.value = TAILLES.includes(t) ? String(t) : "16";
      }
      try {
        bG.classList.toggle("on", document.queryCommandState("bold"));
        bI.classList.toggle("on", document.queryCommandState("italic"));
        bS.classList.toggle("on", document.queryCommandState("underline"));
        const al = b ? getComputedStyle(b).textAlign : "";
        bAg.classList.toggle("on", /left|start/.test(al));
        bAc.classList.toggle("on", /center/.test(al));
        bAd.classList.toggle("on", /right|end/.test(al));
      } catch (e) {
      }
    };
    document.addEventListener("selectionchange", () => {
      if (page.contains(document.getSelection().anchorNode)) majOutils();
    });
    page.addEventListener("input", () => {
      [...page.childNodes].forEach((n) => {
        if (n.nodeType === 3 && n.textContent.trim()) {
          const p = document.createElement("p");
          page.insertBefore(p, n);
          p.append(n);
        }
      });
      if (!page.firstChild) page.innerHTML = "<p><br></p>";
    });
    page.addEventListener("paste", (e) => {
      e.preventDefault();
      document.execCommand("insertText", false, (e.clipboardData || window.clipboardData).getData("text"));
    });
    const regle = el("div", { class: "w-regle" });
    zone.append(
      el(
        "div",
        { class: "w-fenetre" },
        el("div", { class: "w-titre" }, el("span", { text: "\u{1F4DD} affiche \u2013 Traitement de texte" })),
        el("div", { class: "w-menus" }, ["Fichier", "\xC9dition", "Affichage", "Insertion", "Format"].map((m) => el("span", { text: m }))),
        barre,
        choixImg,
        el("div", { class: "w-fond" }, regle, page)
      ),
      el("p", { class: "aide", text: "\xC9cris ton titre sur la 1re ligne, appuie sur Entr\xE9e, puis \xE9cris ta phrase. Pour mettre en forme : s\xE9lectionne d'abord le texte (glisse la souris dessus), puis clique sur un bouton." })
    );
    const get = () => {
      const bs = blocs().filter((b) => b.textContent.replace(/ /g, " ").trim() || b.querySelector(".w-img"));
      const avecTexte = bs.filter((b) => b.cloneNode(true).textContent && [...b.childNodes].some((n) => !(n.nodeType === 1 && n.classList.contains("w-img")) && n.textContent.replace(/ /g, " ").trim()));
      const sansImg = (b) => {
        const c = b.cloneNode(true);
        c.querySelectorAll(".w-img").forEach((x) => x.remove());
        return c.textContent.replace(/ /g, " ").trim();
      };
      const tb = avecTexte[0];
      let gras = false, taille = 16, align = "left", couleur = "";
      if (tb) {
        taille = parseInt(tb.style.fontSize) || 16;
        align = /center/.test(getComputedStyle(tb).textAlign) ? "center" : /right|end/.test(getComputedStyle(tb).textAlign) ? "right" : "left";
        const w = document.createTreeWalker(tb, NodeFilter.SHOW_TEXT);
        let n, tous = true, un = false;
        while (n = w.nextNode()) {
          if (!n.textContent.trim()) continue;
          un = true;
          if (parseInt(getComputedStyle(n.parentElement).fontWeight) < 600) tous = false;
          couleur = couleur || getComputedStyle(n.parentElement).color;
        }
        gras = un && tous;
      }
      const img = page.querySelector(".w-img");
      return {
        titre: tb ? sansImg(tb) : "",
        taille,
        gras,
        align,
        couleur,
        image: img ? img.textContent : "",
        texte: avecTexte.slice(1).map(sansImg).join(" "),
        html: page.innerHTML.slice(0, 15e3)
      };
    };
    return { get };
  };
  T.frappe = (zone, ex, prev) => {
    const duree = ex.data.duree || 120;
    let reste = duree, tic = null, fini = !!prev;
    const chrono = el("span", { class: "chrono", text: fini ? "Termin\xE9" : fmt(reste) });
    const zoneT = el("textarea", { rows: 6, disabled: "", spellcheck: "false", placeholder: "Clique sur Commencer, puis tape ici\u2026" });
    if (prev) zoneT.value = prev.texte || "";
    const go = el("button", { type: "button", class: "btn bleu petit", text: "\u25B6 Commencer", onclick: () => {
      if (tic || fini) return;
      zoneT.disabled = false;
      zoneT.focus();
      go.disabled = true;
      tic = setInterval(() => {
        reste--;
        chrono.textContent = fmt(reste);
        if (reste <= 0) {
          clearInterval(tic);
          zoneT.disabled = true;
          fini = true;
          chrono.textContent = "Temps \xE9coul\xE9 ! Clique sur Valider.";
        }
      }, 1e3);
    } });
    zoneT.addEventListener("paste", (e) => e.preventDefault());
    zone.append(
      el("div", { class: "modele", text: ex.data.texte }),
      el("div", { style: "display:flex;gap:14px;align-items:center;margin:10px 0;flex-wrap:wrap" }, go, chrono),
      zoneT,
      el("p", { class: "aide", text: "Le copier-coller est d\xE9sactiv\xE9 : tape avec tes doigts !" })
    );
    return { get: () => ({ texte: zoneT.value }) };
    function fmt(s) {
      return Math.floor(s / 60) + ":" + String(s % 60).padStart(2, "0");
    }
  };
  T.dossiers = (zone, ex) => {
    const arbre = JSON.parse(JSON.stringify(ex.data.arbre));
    const corbeille = JSON.parse(JSON.stringify(ex.data.corbeille || {}));
    let chemin = ["Bureau"], sel = null, dansCorbeille = false;
    const noeud = (ch) => ch.reduce((n, p) => n[p], arbre);
    const estDossier = (v) => v !== null && typeof v === "object";
    const barre = el("div", { class: "explo-barre" });
    const fil = el("div", { class: "chemin" }), items = el("div", { class: "items" }), msg = el("div", { class: "explo-msg" }), form = el("div", { class: "mini-form", hidden: "" });
    const dire = (t) => {
      msg.textContent = t;
    };
    const demander = (texte, valeurInit, ok) => {
      form.hidden = false;
      form.replaceChildren();
      const inp = el("input", { type: "text", value: valeurInit, maxlength: "30", "aria-label": texte });
      const valider = () => {
        const v = inp.value.trim();
        if (!v) return;
        form.hidden = true;
        ok(v);
      };
      inp.addEventListener("keydown", (e) => {
        if (e.key === "Enter") valider();
      });
      form.append(el("b", { text: texte }), inp, el("button", { type: "button", class: "btn petit", text: "OK", onclick: valider }), el("button", { type: "button", class: "btn petit gris", text: "Annuler", onclick: () => {
        form.hidden = true;
      } }));
      inp.focus();
      inp.select();
    };
    const choisirDossier = (ok) => {
      const liste = [];
      const parcours = (n, ch) => {
        for (const [k, v] of Object.entries(n)) if (estDossier(v)) {
          liste.push(ch.concat(k));
          parcours(v, ch.concat(k));
        }
      };
      parcours(arbre, []);
      form.hidden = false;
      form.replaceChildren();
      const s = el("select", { "aria-label": "Dossier de destination" }, liste.map((c) => el("option", { value: c.join("/"), text: c.join(" \u203A ") })));
      form.append(el("b", { text: "D\xE9placer vers :" }), s, el("button", { type: "button", class: "btn petit", text: "D\xE9placer", onclick: () => {
        form.hidden = true;
        ok(s.value.split("/"));
      } }), el("button", { type: "button", class: "btn petit gris", text: "Annuler", onclick: () => {
        form.hidden = true;
      } }));
    };
    const B = (t, f) => el("button", { type: "button", text: t, onclick: f });
    barre.append(
      B("\u2190 Retour", () => {
        if (dansCorbeille) {
          dansCorbeille = false;
        } else if (chemin.length > 1) chemin.pop();
        sel = null;
        dessiner();
      }),
      B("\u{1F4C1} Nouveau dossier", () => {
        if (dansCorbeille) return dire("On ne cr\xE9e pas de dossier dans la Corbeille.");
        demander("Nom du dossier :", "Nouveau dossier", (v) => {
          const n = noeud(chemin);
          if (n[v] !== void 0) return dire("Ce nom existe d\xE9j\xE0 ici.");
          n[v] = {};
          sel = v;
          dire("Dossier \xAB " + v + " \xBB cr\xE9\xE9.");
          dessiner();
        });
      }),
      B("\u270F\uFE0F Renommer", () => {
        if (!sel || dansCorbeille) return dire("Clique d'abord sur un fichier ou un dossier.");
        const ext = !estDossier(noeud(chemin)[sel]) && sel.includes(".") ? sel.slice(sel.lastIndexOf(".")) : "";
        demander("Nouveau nom :", ext ? sel.slice(0, -ext.length) : sel, (v) => {
          const n = noeud(chemin);
          const nv = ext && !v.endsWith(ext) ? v + ext : v;
          if (n[nv] !== void 0) return dire("Ce nom existe d\xE9j\xE0.");
          n[nv] = n[sel];
          delete n[sel];
          sel = nv;
          dire("Renomm\xE9 en \xAB " + nv + " \xBB.");
          dessiner();
        });
      }),
      B("\u27A1\uFE0F D\xE9placer vers\u2026", () => {
        if (!sel || dansCorbeille) return dire("Clique d'abord sur un fichier ou un dossier.");
        choisirDossier((dest) => {
          const n = noeud(chemin), d = noeud(dest);
          if (d === n[sel]) return dire("Impossible de le mettre dans lui-m\xEAme.");
          if (d[sel] !== void 0) return dire("Il y a d\xE9j\xE0 ce nom l\xE0-bas.");
          d[sel] = n[sel];
          delete n[sel];
          dire("\xAB " + sel + " \xBB est maintenant dans " + dest.join(" \u203A ") + ".");
          sel = null;
          dessiner();
        });
      }),
      B("\u{1F5D1} Supprimer", () => {
        if (!sel || dansCorbeille) return dire("Clique d'abord sur un fichier ou un dossier.");
        const n = noeud(chemin);
        corbeille[sel] = { origine: chemin.join("/"), contenu: n[sel] };
        delete n[sel];
        dire("\xAB " + sel + " \xBB est dans la Corbeille.");
        sel = null;
        dessiner();
      }),
      B("\u{1F5D1} Ouvrir la Corbeille", () => {
        dansCorbeille = true;
        sel = null;
        dessiner();
      }),
      B("\u267B\uFE0F Restaurer", () => {
        if (!dansCorbeille || !sel) return dire("Ouvre la Corbeille et clique sur le fichier \xE0 r\xE9cup\xE9rer.");
        const c = corbeille[sel];
        const orig = typeof c === "string" ? c : c.origine;
        const contenu = typeof c === "string" ? null : c.contenu;
        try {
          const d = orig.split("/").reduce((n, p) => n[p], arbre);
          d[sel] = contenu;
          delete corbeille[sel];
          dire("\xAB " + sel + " \xBB est revenu dans " + orig.split("/").join(" \u203A ") + ".");
          sel = null;
          dessiner();
        } catch (e) {
          dire("Le dossier d'origine n'existe plus.");
        }
      })
    );
    const dessiner = () => {
      items.replaceChildren();
      if (dansCorbeille) {
        fil.textContent = "\u{1F5D1} Corbeille";
        const noms2 = Object.keys(corbeille);
        if (!noms2.length) items.append(el("span", { class: "aide", text: "La Corbeille est vide." }));
        noms2.forEach((nm) => items.append(el("button", { type: "button", class: "item" + (sel === nm ? " sel" : ""), onclick: () => {
          sel = nm;
          dessiner();
        } }, el("span", { class: "ic", text: nm.includes(".") ? "\u{1F4C4}" : "\u{1F4C1}" }), el("span", { text: nm }))));
        return;
      }
      fil.textContent = "\u{1F4C2} " + chemin.join(" \u203A ");
      const n = noeud(chemin);
      const noms = Object.keys(n);
      if (!noms.length) items.append(el("span", { class: "aide", text: "Ce dossier est vide." }));
      noms.forEach((nm) => {
        const v = n[nm];
        const it = el("button", { type: "button", class: "item" + (sel === nm ? " sel" : "") }, el("span", { class: "ic", text: estDossier(v) ? "\u{1F4C1}" : nm.endsWith(".png") ? "\u{1F5BC}" : "\u{1F4C4}" }), el("span", { text: nm }));
        it.addEventListener("click", () => {
          sel = nm;
          dessiner();
        });
        it.addEventListener("dblclick", () => {
          if (estDossier(v)) {
            chemin.push(nm);
            sel = null;
            dessiner();
          }
        });
        items.append(it);
      });
    };
    zone.append(el("p", { class: "aide", text: "Double-clic sur un dossier pour l'ouvrir. Un clic pour choisir un fichier ou un dossier." }), el("div", { class: "explo" }, barre, fil, items, form, msg));
    dessiner();
    return { get: () => ({ arbre }) };
  };
  const etats = {};
  const classeNote = (n) => n >= 14 ? "" : n >= 10 ? " n-moy" : " n-faible";
  const montrerResultat = (id, note, corrige) => {
    const res = document.getElementById("res-" + id);
    if (D.examen) res.replaceChildren(el("div", { class: "corr enregistre" }, el("b", { text: "\u2713 R\xC9PONSE ENREGISTR\xC9E" }), el("span", { text: "Bien jou\xE9 ! Passe \xE0 l'exercice suivant." })));
    else res.replaceChildren(
      el("span", { class: "note-ronde" + classeNote(note) }, String(Math.round(note)), el("small", { text: "/20" })),
      el("div", { class: "corr" }, el("b", { text: "CORRIG\xC9" }), el("span", { text: corrige || "" }))
    );
    res.hidden = false;
    const sec = document.getElementById("exo-" + id);
    sec.classList.add("verrou");
    const bt = sec.querySelector(".valider");
    bt.disabled = true;
    bt.textContent = "Valid\xE9 \u2713";
  };
  const majSuivi = (faits, total, moy) => {
    document.getElementById("suivi-txt").textContent = `${faits} / ${total} exercices valid\xE9s`;
    document.getElementById("suivi-barre").style.width = Math.round(100 * faits / total) + "%";
    const sm = document.getElementById("suivi-moy");
    if (sm) sm.textContent = moy == null ? "\u2013" : String(moy).replace(".", ",");
    if (faits === total) {
      const f = document.getElementById("fin");
      f.hidden = false;
      const fm = document.getElementById("fin-moy");
      if (fm) fm.textContent = String(moy).replace(".", ",");
    }
  };
  D.exercices.forEach((ex) => {
    const zone = document.getElementById("zone-" + ex.id);
    const f = T[ex.type];
    if (!f) {
      zone.textContent = "Type d'exercice inconnu.";
      return;
    }
    const fait = FAITS[ex.id];
    etats[ex.id] = f(zone, ex, fait ? fait.reponse : void 0);
    if (fait) montrerResultat(ex.id, fait.note, fait.corrige);
    if (window.APERCU && window.CORRIGES[ex.id]) {
      const res = document.getElementById("res-" + ex.id);
      res.replaceChildren(el("div", { class: "corr" }, el("b", { text: "CORRIG\xC9 (visible seulement par l'animateur)" }), el("span", { text: window.CORRIGES[ex.id] || "" })));
      res.hidden = false;
    }
  });
  const majPoints = (pts) => {
    let somme = 0;
    document.querySelectorAll(".pts-partie").forEach((b) => {
      const v = (pts || {})[b.dataset.nom];
      if (v == null) return;
      somme += v;
      b.firstChild.textContent = String(v);
      b.classList.add("fait");
      b.classList.toggle("plein", v >= 5);
      b.classList.toggle("bas", v < 3);
    });
    return somme;
  };
  const noteExo = (id, note) => {
    const b = document.getElementById("pts-" + id);
    if (!b || note == null) return;
    const v = Math.round(note);
    b.firstChild.textContent = String(v);
    b.classList.add("fait");
    b.classList.toggle("plein", v >= 20);
    b.classList.toggle("bas", v < 10);
  };
  Object.entries(FAITS).forEach(([id, f]) => noteExo(id, f.note));
  const notes = Object.values(FAITS).map((x) => x.note);
  majPoints(window.POINTS);
  majSuivi(notes.length, D.exercices.length, D.examen ? window.NOTE_FINALE : window.NOTE20);
  document.querySelectorAll(".py-essai").forEach((z) => T.python(z, { data: { depart: z.dataset.code || "", lignes: Number(z.dataset.lignes || 4), placeholder: "\u270F\uFE0F Recopie ici le code de la question, puis clique sur \u25B6 Ex\xE9cuter pour voir si tu avais raison." } }));
  if (window.MODE_EXERCICE) {
    const M = window.MODE_EXERCICE, reussis = /* @__PURE__ */ new Set(), total = D.exercices.length;
    const suivi = () => {
      document.getElementById("suivi-txt").textContent = `${reussis.size} / ${total} exercices r\xE9ussis`;
      document.getElementById("suivi-barre").style.width = Math.round(100 * reussis.size / total) + "%";
      document.getElementById("fin").hidden = reussis.size !== total;
    };
    const montrerCorrection = (id) => {
      const res = document.getElementById("res-" + id);
      let c = res.querySelector(".corr-x");
      if (!c) {
        const v = window.CORRIGES[id] || "";
        c = window.CORRIGES_HTML ? el("div", { class: "corr corr-x corr-riche" }, el("b", { text: "\u2705 LA CORRECTION, POINT PAR POINT" }), el("div", { html: v })) : el("div", { class: "corr corr-x" }, el("b", { text: "CORRECTION" }), el("span", { text: v }));
        res.append(c);
      }
      res.hidden = false;
      c.scrollIntoView({ block: "nearest", behavior: "smooth" });
    };
    document.querySelectorAll(".corriger").forEach((bt) => bt.addEventListener("click", () => montrerCorrection(bt.dataset.id)));
    document.getElementById("toutes-corrections").addEventListener("click", () => D.exercices.forEach((x) => montrerCorrection(x.id)));
    document.querySelectorAll(".valider").forEach((bt) => bt.addEventListener("click", async () => {
      const id = bt.dataset.id, res = document.getElementById("res-" + id);
      bt.disabled = true;
      bt.textContent = "Je v\xE9rifie\u2026";
      try {
        const r = await fetch(window.URL_VALIDER, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ niveau: M.niveau, lecon: M.lecon, source: M.source || "", ex: id, reponse: etats[id].get() }) });
        const j = await r.json();
        if (!r.ok) throw new Error(j.erreur || "Erreur");
        const garde = res.querySelector(".corr-x");
        const msg = j.note >= 20 ? "Bravo, tout est juste ! \u{1F389}" : j.note >= 10 ? "Presque ! Corrige ce qui est faux et v\xE9rifie encore." : "Essaie encore, ou regarde la correction.";
        res.replaceChildren(
          el("span", { class: "note-ronde" + classeNote(j.note) }, String(j.note).replace(".", ","), el("small", { text: "/20" })),
          el("div", { class: "corr" }, el("b", { text: j.note >= 20 ? "R\xC9USSI" : "PAS ENCORE" }), el("span", { text: msg })),
          garde || ""
        );
        res.hidden = false;
        if (j.note >= 20) reussis.add(id);
        suivi();
      } catch (e) {
        res.replaceChildren(el("div", { class: "corr", text: "Pas de connexion : v\xE9rifie internet et r\xE9essaie." }));
        res.hidden = false;
      }
      bt.disabled = false;
      bt.textContent = "V\xE9rifier encore \u2713";
    }));
    suivi();
    return;
  }
  document.querySelectorAll(".valider").forEach((bt) => bt.addEventListener("click", async () => {
    const id = bt.dataset.id;
    if (window.APERCU) {
      bt.textContent = "Aper\xE7u : pas de note";
      return;
    }
    if (bt.dataset.confirme !== "1") {
      bt.dataset.confirme = "1";
      bt.textContent = "S\xFBr ? Clique encore pour valider";
      setTimeout(() => {
        if (!bt.disabled) {
          bt.dataset.confirme = "";
          bt.textContent = "Valider \u2713";
        }
      }, 4e3);
      return;
    }
    bt.disabled = true;
    bt.textContent = "Correction\u2026";
    try {
      const r = await fetch(window.URL_VALIDER, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ devoir: D.id, ex: id, reponse: etats[id].get() }) });
      const j = await r.json();
      if (!r.ok) throw new Error(j.erreur || "Erreur");
      montrerResultat(id, j.note, j.corrige);
      noteExo(id, j.note);
      majPoints(j.points);
      majSuivi(j.faits, j.total, D.examen ? j.moyenne : j.note20);
    } catch (e) {
      bt.disabled = false;
      bt.dataset.confirme = "";
      bt.textContent = "Valider \u2713";
      const res = document.getElementById("res-" + id);
      res.replaceChildren(el("div", { class: "corr", text: "La note n'a pas pu \xEAtre envoy\xE9e. V\xE9rifie internet et r\xE9essaie." }));
      res.hidden = false;
    }
  }));
})();
