(function() {
  "use strict";
  const BLOCS = {
    drapeau: { c: "ev", t: "quand \u{1F3C1} est cliqu\xE9", genre: "chapeau" },
    avancer: { c: "mv", t: "avancer de {10} pas" },
    tourner_d: { c: "mv", t: "tourner \u21BB de {15} degr\xE9s" },
    tourner_g: { c: "mv", t: "tourner \u21BA de {15} degr\xE9s" },
    aller_xy: { c: "mv", t: "aller \xE0 x: {0} y: {0}" },
    aller_hasard: { c: "mv", t: "aller \xE0 position al\xE9atoire" },
    glisser: { c: "mv", t: "glisser en {1} secondes \xE0 position al\xE9atoire" },
    aller_souris: { c: "mv", t: "aller au pointeur de souris" },
    ajouter_x: { c: "mv", t: "ajouter {10} \xE0 x" },
    ajouter_y: { c: "mv", t: "ajouter {10} \xE0 y" },
    orienter: { c: "mv", t: "s'orienter \xE0 {90}" },
    rebondir: { c: "mv", t: "rebondir si le bord est atteint" },
    dire_temps: { c: "lk", t: "dire {Bonjour !} pendant {2} secondes", texte: [0] },
    dire: { c: "lk", t: "dire {Bonjour !}", texte: [0] },
    costume: { c: "lk", t: "costume suivant" },
    taille: { c: "lk", t: "ajouter {10} \xE0 la taille" },
    montrer: { c: "lk", t: "montrer" },
    cacher: { c: "lk", t: "cacher" },
    son: { c: "sd", t: "jouer le son Miaou" },
    attendre: { c: "ct", t: "attendre {1} secondes" },
    repeter: { c: "ct", t: "r\xE9p\xE9ter {10} fois", genre: "c" },
    toujours: { c: "ct", t: "r\xE9p\xE9ter ind\xE9finiment", genre: "c" },
    si_touche: { c: "ct", t: "si touche {Chat} ? alors", genre: "c", lutin: [0] },
    si_bord: { c: "ct", t: "si touche le bord ? alors", genre: "c" },
    score_mettre: { c: "vr", t: "mettre score \xE0 {0}" },
    score_ajouter: { c: "vr", t: "ajouter {1} \xE0 score" }
  };
  const FAMILLES = [["ev", "\xC9v\xE9nements"], ["mv", "Mouvement"], ["lk", "Apparence"], ["sd", "Son"], ["ct", "Contr\xF4le"], ["vr", "Variables"]];
  const parties = (id) => BLOCS[id].t.split(/(\{[^}]*\})/).filter(Boolean);
  const defauts = (id) => parties(id).filter((p) => p[0] === "{").map((p) => p.slice(1, -1));
  const texteBloc = (l) => {
    let i = 0;
    return parties(l.id).map((p) => {
      var _a;
      return p[0] === "{" ? String((_a = l.v[i++]) != null ? _a : "") : p;
    }).join("");
  };
  const el = (tag, attrs, ...kids) => {
    const n = document.createElement(tag);
    for (const [k, v] of Object.entries(attrs || {})) {
      if (k === "class") n.className = v;
      else if (k === "text") n.textContent = v;
      else if (k.startsWith("on")) n.addEventListener(k.slice(2), v);
      else n.setAttribute(k, v);
    }
    kids.flat().forEach((c) => c != null && n.append(c.nodeType ? c : document.createTextNode(c)));
    return n;
  };
  const ANCIENS = {
    "quand \u{1F3C1} est cliqu\xE9": "drapeau",
    "mettre score \xE0 0": "score_mettre",
    "r\xE9p\xE9ter ind\xE9finiment": "toujours",
    "si touche Sprite1 ? alors": "si_touche",
    "ajouter 1 \xE0 score": "score_ajouter",
    "aller \xE0 position al\xE9atoire": "aller_hasard"
  };
  const normaliser = (prog) => (prog || []).map((l) => {
    if (typeof l === "string") return ANCIENS[l] ? { id: ANCIENS[l], v: defauts(ANCIENS[l]), n: 0 } : null;
    if (Array.isArray(l)) return BLOCS[l[0]] ? { id: l[0], n: l[1] || 0, v: l[2] || defauts(l[0]) } : null;
    return l && BLOCS[l.id] ? { id: l.id, n: l.n || 0, v: (l.v && l.v.length ? l.v : defauts(l.id)).map(String) } : null;
  }).filter(Boolean);
  const arbre = (lignes) => {
    const lire = (i, n) => {
      const out = [];
      while (i < lignes.length && lignes[i].n >= n) {
        if (lignes[i].n > n) {
          i++;
          continue;
        }
        const noeud = { l: lignes[i], i, corps: [] };
        i++;
        if (BLOCS[noeud.l.id].genre === "c") {
          const r = lire(i, n + 1);
          noeud.corps = r.out;
          i = r.i;
        }
        noeud.fin = i;
        out.push(noeud);
      }
      return { out, i };
    };
    return lire(0, 0).out;
  };
  const finSousArbre = (lignes, i) => {
    let j = i + 1;
    while (j < lignes.length && lignes[j].n > lignes[i].n) j++;
    return j;
  };
  let audio = null;
  const miaou = () => {
    try {
      audio = audio || new (window.AudioContext || window.webkitAudioContext)();
      const o = audio.createOscillator(), g = audio.createGain(), t = audio.currentTime;
      o.type = "sawtooth";
      o.frequency.setValueAtTime(520, t);
      o.frequency.linearRampToValueAtTime(820, t + 0.12);
      o.frequency.linearRampToValueAtTime(380, t + 0.45);
      g.gain.setValueAtTime(1e-4, t);
      g.gain.exponentialRampToValueAtTime(0.18, t + 0.04);
      g.gain.exponentialRampToValueAtTime(1e-4, t + 0.5);
      o.connect(g).connect(audio.destination);
      o.start(t);
      o.stop(t + 0.52);
    } catch (e) {
    }
  };
  function creer(racine, opt) {
    const lutinsDef = (opt.sprites || []).map((s) => Object.assign({ x: 0, y: 0, taille: 100, programme: [] }, s));
    const progs = {};
    lutinsDef.forEach((s) => {
      progs[s.nom] = normaliser(s.programme);
    });
    let cible = opt.cible || lutinsDef[0] && lutinsDef[0].nom;
    if (opt.programme) progs[cible] = normaliser(opt.programme);
    if (opt.sauvegarde) {
      try {
        const g = JSON.parse(localStorage.getItem(opt.sauvegarde) || "null");
        if (g) Object.keys(g).forEach((k) => {
          if (k in progs) progs[k] = normaliser(g[k]);
        });
      } catch (e) {
      }
    }
    const editables = opt.cible ? [opt.cible] : lutinsDef.map((s) => s.nom);
    const palette = opt.palette === "tout" || !opt.palette ? Object.keys(BLOCS) : opt.palette;
    let curseur = { p: progs[cible].length, k: 0 };
    const zonePalette = el("div", { class: "sc-palette" });
    const zoneProg = el("div", { class: "sc-prog" });
    const onglets = el("div", { class: "sc-onglets" });
    const scene = el("div", { class: "sc-scene", role: "img", "aria-label": "Sc\xE8ne" });
    const moniteur = el("div", { class: "sc-moniteur", hidden: "" });
    const etat = el("p", { class: "sc-etat", text: "Clique sur \u{1F3C1} pour lancer le programme." });
    const btDrapeau = el("button", { type: "button", class: "sc-go", title: "Lancer", "aria-label": "Lancer le programme" }, "\u{1F3C1}");
    const btStop = el("button", { type: "button", class: "sc-stop", title: "Arr\xEAter", "aria-label": "Arr\xEAter" }, "\u25A0");
    const autres = el("details", { class: "sc-autres" });
    scene.append(moniteur);
    racine.append(el(
      "div",
      { class: "sc" },
      el("div", { class: "sc-col sc-col-pal" }, el("div", { class: "sc-titre", text: "Blocs" }), zonePalette),
      el("div", { class: "sc-col sc-col-prog" }, el("div", { class: "sc-titre" }, "Programme ", onglets), zoneProg, autres),
      el(
        "div",
        { class: "sc-col sc-col-scene" },
        el("div", { class: "sc-barre" }, btDrapeau, btStop, etat),
        scene,
        opt.aide ? el("p", { class: "aide sc-aide", text: opt.aide }) : null
      )
    ));
    const L = {};
    lutinsDef.forEach((s) => {
      const d = el("div", { class: "sc-lutin" }, el("span", { class: "sc-emoji", text: s.emoji }), el("div", { class: "sc-bulle", hidden: "" }));
      scene.append(d);
      L[s.nom] = { def: s, dom: d, x: s.x, y: s.y, dir: 90, taille: s.taille, visible: true, costume: 0, bulle: "" };
    });
    const reinit = () => {
      Object.values(L).forEach((s) => Object.assign(s, { x: s.def.x, y: s.def.y, dir: 90, taille: s.def.taille, visible: true, costume: 0, bulle: "" }));
      vars.score = null;
    };
    const vars = { score: null };
    const dessinerScene = () => {
      Object.values(L).forEach((s) => {
        s.dom.style.left = (s.x + 240) / 480 * 100 + "%";
        s.dom.style.top = (180 - s.y) / 360 * 100 + "%";
        s.dom.style.fontSize = "calc(var(--sc-u) * " + (s.taille * 0.6).toFixed(1) + ")";
        s.dom.hidden = !s.visible;
        const e = s.dom.firstChild;
        e.textContent = s.costume % 2 && s.def.emoji2 ? s.def.emoji2 : s.def.emoji;
        e.style.transform = `rotate(${(s.dir - 90).toFixed(0)}deg)` + (s.dir % 360 > 180 || s.dir < 0 && s.dir % 360 > -180 ? " scaleX(-1)" : "");
        const b = s.dom.lastChild;
        b.hidden = !s.bulle;
        b.textContent = s.bulle;
      });
      moniteur.hidden = vars.score === null;
      moniteur.textContent = "score : " + vars.score;
    };
    const pointeur = { x: 0, y: 0 };
    const suivre = (ev) => {
      const r = scene.getBoundingClientRect();
      pointeur.x = Math.max(-240, Math.min(240, (ev.clientX - r.left) / r.width * 480 - 240));
      pointeur.y = Math.max(-180, Math.min(180, 180 - (ev.clientY - r.top) / r.height * 360));
    };
    scene.addEventListener("pointermove", suivre);
    scene.addEventListener("pointerdown", suivre);
    const champ = (l, j, editable, lignes) => {
      const def = BLOCS[l.id];
      if (def.lutin && def.lutin.includes(j)) {
        const noms = lutinsDef.map((s2) => s2.nom).filter((n) => n !== cible);
        if (!editable) return el("span", { class: "sc-val", text: l.v[j] });
        const s = el("select", { class: "sc-val", "aria-label": "lutin" }, noms.map((n) => el("option", { value: n, text: n })));
        if (!noms.includes(l.v[j]) && noms.length) l.v[j] = noms[0];
        s.value = l.v[j];
        s.addEventListener("change", () => {
          l.v[j] = s.value;
          changer(lignes);
        });
        s.addEventListener("click", (e) => e.stopPropagation());
        return s;
      }
      if (!editable) return el("span", { class: "sc-val", text: l.v[j] });
      const texte = def.texte && def.texte.includes(j);
      const i = el("input", { class: "sc-val", type: "text", inputmode: texte ? "text" : "decimal", value: l.v[j], "aria-label": "valeur" });
      const largeur = () => {
        i.style.width = Math.max(2, i.value.length) + 2.2 + "ch";
      };
      largeur();
      i.addEventListener("input", () => {
        l.v[j] = i.value;
        largeur();
        changer(lignes);
      });
      i.addEventListener("click", (e) => e.stopPropagation());
      return i;
    };
    const etiquette = (l, editable, lignes) => {
      let j = 0;
      return parties(l.id).map((p) => p[0] === "{" ? champ(l, j++, editable, lignes) : el("span", { text: p }));
    };
    const dessinerPalette = () => {
      zonePalette.replaceChildren();
      if (opt.lectureSeule) {
        zonePalette.append(el("p", { class: "aide", text: "Exercice valid\xE9 : tu peux encore lancer ton programme avec \u{1F3C1}." }));
        return;
      }
      FAMILLES.forEach(([c, nom]) => {
        const ids = palette.filter((id) => BLOCS[id] && BLOCS[id].c === c);
        if (!ids.length) return;
        zonePalette.append(el("div", { class: "sc-famille " + c, text: nom }));
        ids.forEach((id) => {
          const l = { id, v: defauts(id), n: 0 };
          zonePalette.append(el("button", {
            type: "button",
            class: "sc-blk " + c + (BLOCS[id].genre === "chapeau" ? " chapeau" : "") + (BLOCS[id].genre === "c" ? " cbloc" : ""),
            title: "Clique ou glisse dans le programme",
            onclick: () => {
              if (!glisse.vient) ajouter(id);
            }
          }, etiquette(l, false)));
          if (BLOCS[id].genre !== "chapeau") glissable(zonePalette.lastChild, { id });
        });
      });
    };
    const glisse = { vient: false };
    const cibles = () => [...zoneProg.querySelectorAll(".sc-fente, .sc-fente-vide, .sc-curseur")].map((e) => {
      const r = e.getBoundingClientRect();
      const p = e.dataset.p !== void 0 ? +e.dataset.p : curseur.p, k = e.dataset.k !== void 0 ? +e.dataset.k : curseur.k;
      return { e, p, k, x: r.left, y: r.top + r.height / 2 };
    });
    const plusProche = (x, y) => {
      const zr = zoneProg.getBoundingClientRect();
      if (x < zr.left - 40 || x > zr.right + 40 || y < zr.top - 40 || y > zr.bottom + 40) return null;
      let best = null, bd = 1e9;
      cibles().forEach((c) => {
        const d = Math.abs(y - c.y) * 1.6 + Math.abs(x - (c.x + 20)) * 0.6;
        if (d < bd) {
          bd = d;
          best = c;
        }
      });
      return best;
    };
    const deposer = (src, c) => {
      const lignes = progs[cible];
      if (src.id !== void 0) {
        curseur = { p: c.p, k: c.k };
        ajouter(src.id);
        return;
      }
      const i = src.de, fin = finSousArbre(lignes, i);
      if (c.p > i && c.p <= fin) return;
      const bloc = lignes.splice(i, fin - i);
      const delta = c.k - bloc[0].n;
      bloc.forEach((l) => {
        l.n += delta;
      });
      const p = c.p > i ? c.p - bloc.length : c.p;
      lignes.splice(p, 0, ...bloc);
      curseur = { p: p + bloc.length, k: c.k };
      dessinerProg();
      changer(lignes);
    };
    function glissable(elem, src) {
      elem.classList.add("sc-glissable");
      elem.addEventListener("pointerdown", (ev) => {
        if (ev.button > 0 || ev.target.closest("input, select, .sc-x")) return;
        const x0 = ev.clientX, y0 = ev.clientY;
        let fantome = null, vise = null;
        const bouger = (e) => {
          if (!fantome) {
            if (Math.hypot(e.clientX - x0, e.clientY - y0) < 7) return;
            fantome = elem.cloneNode(true);
            fantome.classList.add("sc-fantome");
            fantome.querySelectorAll(".sc-x").forEach((b) => b.remove());
            document.body.append(fantome);
            racine.classList.add("sc-en-glisse");
            if (src.de !== void 0) elem.closest(".sc-c, .sc-blk").classList.add("sc-parti");
          }
          e.preventDefault();
          fantome.style.left = e.clientX + 6 + "px";
          fantome.style.top = e.clientY - 14 + "px";
          const c = plusProche(e.clientX, e.clientY);
          if (vise) vise.e.classList.remove("sc-vise");
          vise = c;
          if (c) c.e.classList.add("sc-vise");
        };
        const lacher = () => {
          document.removeEventListener("pointermove", bouger);
          document.removeEventListener("pointerup", lacher);
          document.removeEventListener("pointercancel", lacher);
          if (!fantome) return;
          fantome.remove();
          racine.classList.remove("sc-en-glisse");
          glisse.vient = true;
          setTimeout(() => {
            glisse.vient = false;
          }, 50);
          if (vise) deposer(src, vise);
          else dessinerProg();
        };
        document.addEventListener("pointermove", bouger, { passive: false });
        document.addEventListener("pointerup", lacher);
        document.addEventListener("pointercancel", lacher);
      });
    }
    const changer = (lignes) => {
      if (opt.sauvegarde) {
        try {
          localStorage.setItem(opt.sauvegarde, JSON.stringify(progs));
        } catch (e) {
        }
      }
      if (opt.onChange) opt.onChange(lignes);
    };
    const ajouter = (id) => {
      const lignes = progs[cible];
      if (BLOCS[id].genre === "chapeau") {
        if (lignes[0] && lignes[0].id === id) return;
        lignes.unshift({ id, v: defauts(id), n: 0 });
        curseur = { p: Math.min(curseur.p + 1, lignes.length), k: curseur.k };
      } else {
        lignes.splice(curseur.p, 0, { id, v: defauts(id), n: curseur.k });
        curseur = BLOCS[id].genre === "c" ? { p: curseur.p + 1, k: curseur.k + 1 } : { p: curseur.p + 1, k: curseur.k };
      }
      dessinerProg();
      changer(lignes);
    };
    const enlever = (i) => {
      const lignes = progs[cible];
      lignes.splice(i, finSousArbre(lignes, i) - i);
      curseur = { p: lignes.length, k: 0 };
      dessinerProg();
      changer(lignes);
    };
    const placer = (i) => {
      const l = progs[cible][i];
      curseur = BLOCS[l.id].genre === "c" ? { p: i + 1, k: l.n + 1 } : { p: i + 1, k: l.n };
      dessinerProg();
    };
    const sortir = () => {
      const lignes = progs[cible];
      for (let j = curseur.p - 1; j >= 0; j--) {
        if (lignes[j].n === curseur.k - 1 && BLOCS[lignes[j].id].genre === "c") {
          curseur = { p: finSousArbre(lignes, j), k: lignes[j].n };
          break;
        }
      }
      dessinerProg();
    };
    const marque = () => el(
      "div",
      { class: "sc-curseur" },
      el("span", { text: "\u25B8 le prochain bloc va ici" }),
      curseur.k > 0 ? el("button", { type: "button", class: "sc-sortir", onclick: sortir, text: "\u2936 sortir du bloc" }) : null
    );
    const rendre = (noeuds, prof, finPlage, lignes, editable, avecCurseur) => {
      const box = el("div", { class: "sc-liste" });
      const fente = (p) => {
        const f = el("div", { class: "sc-fente", "data-p": p, "data-k": prof, title: "Mettre le prochain bloc ici" });
        f.addEventListener("click", (e) => {
          e.stopPropagation();
          curseur = { p, k: prof };
          dessinerProg();
        });
        return f;
      };
      noeuds.forEach((nd) => {
        if (avecCurseur && curseur.p === nd.i && curseur.k === prof) box.append(marque());
        else if (editable) box.append(fente(nd.i));
        const def = BLOCS[nd.l.id];
        const tete = el(
          "div",
          { class: "sc-blk " + def.c + (def.genre === "chapeau" ? " chapeau" : "") + (nd.l.n === void 0 ? "" : ""), tabindex: editable ? "0" : "-1" },
          etiquette(nd.l, editable, lignes),
          editable ? el("button", { type: "button", class: "sc-x", title: "Enlever ce bloc", "aria-label": "Enlever ce bloc", onclick: (e) => {
            e.stopPropagation();
            enlever(nd.i);
          } }, "\u2715") : null
        );
        if (editable && def.genre !== "chapeau") glissable(tete, { de: nd.i });
        if (editable) {
          tete.addEventListener("click", () => {
            if (!glisse.vient) placer(nd.i);
          });
          tete.addEventListener("keydown", (e) => {
            if (e.key === "Enter") placer(nd.i);
            if (e.key === "Delete") enlever(nd.i);
          });
        }
        if (def.genre === "c") {
          const corps = rendre(nd.corps, prof + 1, nd.fin, lignes, editable, avecCurseur);
          corps.classList.add("sc-corps");
          if (!nd.corps.length && !(avecCurseur && curseur.p === nd.fin && curseur.k === prof + 1)) {
            const vide = el("div", { class: "sc-vide sc-fente-vide", "data-p": nd.fin, "data-k": prof + 1, text: editable ? "\u2026 mets des blocs ici" : "\u2026" });
            if (editable) vide.addEventListener("click", (e) => {
              e.stopPropagation();
              curseur = { p: nd.fin, k: prof + 1 };
              dessinerProg();
            });
            corps.append(vide);
          }
          box.append(el("div", { class: "sc-c " + def.c + (nd.l.id === "toujours" ? " fin-cap" : "") }, tete, corps, el("div", { class: "sc-c-pied " + def.c })));
        } else box.append(tete);
      });
      if (avecCurseur && curseur.p === finPlage && curseur.k === prof) box.append(marque());
      else if (editable && !(prof > 0 && !noeuds.length)) box.append(fente(finPlage));
      return box;
    };
    const dessinerProg = () => {
      const lignes = progs[cible];
      onglets.replaceChildren(...editables.length > 1 ? editables.map((n) => el("button", {
        type: "button",
        class: "sc-onglet" + (n === cible ? " on" : ""),
        onclick: () => {
          cible = n;
          curseur = { p: progs[n].length, k: 0 };
          dessinerProg();
          dessinerPalette();
        }
      }, (lutinsDef.find((s) => s.nom === n) || {}).emoji || "", " ", n)) : [el("span", { class: "sc-pour" }, "du lutin ", el("b", {}, (lutinsDef.find((s) => s.nom === cible) || {}).emoji || "", " ", cible))]);
      const editable = !opt.lectureSeule;
      if (curseur.p > lignes.length) curseur = { p: lignes.length, k: 0 };
      zoneProg.replaceChildren(rendre(arbre(lignes), 0, lignes.length, lignes, editable, editable));
      if (!lignes.length) zoneProg.prepend(el("p", { class: "aide sc-indice", text: editable ? "Clique sur les blocs de gauche : ils s'ajoutent ici, l'un sous l'autre." : "Programme vide." }));
      const lus = lutinsDef.filter((s) => !editables.includes(s.nom) && progs[s.nom].length);
      autres.hidden = !lus.length;
      autres.replaceChildren(
        el("summary", { text: "Voir le programme d\xE9j\xE0 fait des autres lutins" }),
        ...lus.map((s) => el("div", { class: "sc-lu" }, el("b", { text: s.emoji + " " + s.nom }), rendre(arbre(progs[s.nom]), 0, progs[s.nom].length, progs[s.nom], false, false)))
      );
    };
    let gen = 0;
    const image = () => new Promise((r) => requestAnimationFrame(() => r()));
    const pause = (ms, g) => new Promise((r) => {
      const t0 = performance.now();
      const f = () => {
        if (g !== gen || performance.now() - t0 >= ms) r();
        else requestAnimationFrame(f);
      };
      requestAnimationFrame(f);
    });
    const num = (v, d = 0) => {
      const n = parseFloat(String(v).replace(",", "."));
      return isFinite(n) ? n : d;
    };
    const touche = (a, b) => a.visible && b.visible && Math.hypot(a.x - b.x, a.y - b.y) < (a.taille + b.taille) * 0.27;
    const bord = (s) => {
      const r = s.taille * 0.3;
      return s.x - r <= -240 || s.x + r >= 240 || s.y - r <= -180 || s.y + r >= 180;
    };
    const borner = (s) => {
      s.x = Math.max(-240, Math.min(240, s.x));
      s.y = Math.max(-180, Math.min(180, s.y));
    };
    const hasard = (a, b) => Math.round(a + Math.random() * (b - a));
    async function executer(noeuds, s, g, compteur) {
      for (const nd of noeuds) {
        if (g !== gen) return;
        if (++compteur.n > 2e5) throw new Error("trop long");
        const l = nd.l, v = l.v;
        switch (l.id) {
          case "drapeau":
            break;
          case "avancer": {
            const a = (90 - s.dir) * Math.PI / 180;
            s.x += num(v[0]) * Math.cos(a);
            s.y += num(v[0]) * Math.sin(a);
            borner(s);
            break;
          }
          case "tourner_d":
            s.dir += num(v[0]);
            break;
          case "tourner_g":
            s.dir -= num(v[0]);
            break;
          case "aller_xy":
            s.x = num(v[0]);
            s.y = num(v[1]);
            borner(s);
            break;
          case "aller_hasard":
            s.x = hasard(-200, 200);
            s.y = hasard(-140, 140);
            break;
          case "glisser": {
            const x0 = s.x, y0 = s.y, x1 = hasard(-200, 200), y1 = hasard(-140, 140), ms = Math.max(0, num(v[0], 1)) * 1e3, t0 = performance.now();
            while (g === gen) {
              const k = ms ? Math.min(1, (performance.now() - t0) / ms) : 1;
              s.x = x0 + (x1 - x0) * k;
              s.y = y0 + (y1 - y0) * k;
              if (k >= 1) break;
              await image();
            }
            break;
          }
          case "aller_souris":
            s.x = pointeur.x;
            s.y = pointeur.y;
            break;
          case "ajouter_x":
            s.x += num(v[0]);
            borner(s);
            break;
          case "ajouter_y":
            s.y += num(v[0]);
            borner(s);
            break;
          case "orienter":
            s.dir = num(v[0], 90);
            break;
          case "rebondir": {
            const r = s.taille * 0.3;
            if (s.x - r <= -240 || s.x + r >= 240) {
              s.dir = -s.dir;
              s.x = Math.max(-240 + r, Math.min(240 - r, s.x));
            }
            if (s.y - r <= -180 || s.y + r >= 180) {
              s.dir = 180 - s.dir;
              s.y = Math.max(-180 + r, Math.min(180 - r, s.y));
            }
            break;
          }
          case "dire_temps":
            s.bulle = String(v[0]);
            await pause(Math.max(0, num(v[1], 2)) * 1e3, g);
            s.bulle = "";
            break;
          case "dire":
            s.bulle = String(v[0]);
            break;
          case "costume":
            s.costume++;
            break;
          case "taille":
            s.taille = Math.max(10, Math.min(400, s.taille + num(v[0])));
            break;
          case "montrer":
            s.visible = true;
            break;
          case "cacher":
            s.visible = false;
            break;
          case "son":
            miaou();
            break;
          case "attendre":
            await pause(Math.max(0, num(v[0], 1)) * 1e3, g);
            break;
          case "repeter": {
            const n = Math.min(1e4, Math.max(0, Math.floor(num(v[0], 10))));
            for (let k = 0; k < n && g === gen; k++) {
              await executer(nd.corps, s, g, compteur);
              await image();
            }
            break;
          }
          case "toujours":
            while (g === gen) {
              await executer(nd.corps, s, g, compteur);
              await image();
            }
            break;
          case "si_touche": {
            const autre = L[v[0]];
            if (autre && touche(s, autre)) await executer(nd.corps, s, g, compteur);
            break;
          }
          case "si_bord":
            if (bord(s)) await executer(nd.corps, s, g, compteur);
            break;
          case "score_mettre":
            vars.score = num(v[0]);
            break;
          case "score_ajouter":
            vars.score = (vars.score || 0) + num(v[0]);
            break;
        }
      }
    }
    let boucle = false;
    const animer = () => {
      if (!boucle) return;
      dessinerScene();
      requestAnimationFrame(animer);
    };
    const lancer = async () => {
      const g = ++gen;
      reinit();
      boucle = true;
      animer();
      racine.querySelector(".sc").classList.add("en-cours");
      const prog = progs[cible];
      if (!prog.length) etat.textContent = "Ton programme est vide : ajoute des blocs.";
      else if (prog[0].id !== "drapeau") etat.textContent = "\u26A0 Ton programme doit commencer par \xAB quand \u{1F3C1} est cliqu\xE9 \xBB.";
      else etat.textContent = "\u25B6 Le programme tourne\u2026 (\u25A0 pour arr\xEAter)";
      const taches = Object.keys(L).map((nom) => {
        const p = progs[nom];
        if (!p.length || p[0].id !== "drapeau") return Promise.resolve();
        return executer(arbre(p), L[nom], g, { n: 0 }).catch(() => {
          if (g === gen) etat.textContent = "Le programme \xE9tait trop long : il a \xE9t\xE9 arr\xEAt\xE9.";
        });
      });
      await Promise.all(taches);
      if (g === gen) {
        setTimeout(() => {
          if (g === gen) {
            boucle = false;
            dessinerScene();
            racine.querySelector(".sc").classList.remove("en-cours");
          }
        }, 60);
        if (prog.length && prog[0].id === "drapeau") etat.textContent = "\u2713 Programme termin\xE9. Clique encore sur \u{1F3C1} pour recommencer.";
      }
    };
    const arreter = () => {
      gen++;
      boucle = false;
      racine.querySelector(".sc").classList.remove("en-cours");
      etat.textContent = "\u25A0 Arr\xEAt\xE9. Clique sur \u{1F3C1} pour relancer.";
      dessinerScene();
    };
    btDrapeau.addEventListener("click", lancer);
    btStop.addEventListener("click", arreter);
    const echelle = () => scene.style.setProperty("--sc-u", scene.clientWidth / 480 + "px");
    if (window.ResizeObserver) new ResizeObserver(echelle).observe(scene);
    else window.addEventListener("resize", echelle);
    echelle();
    reinit();
    dessinerPalette();
    dessinerProg();
    dessinerScene();
    return { get: () => progs[cible].map((l) => ({ id: l.id, v: l.v.slice(), n: l.n })), stop: arreter, texte: texteBloc };
  }
  window.MiniScratch = { creer, BLOCS, texteBloc };
})();
