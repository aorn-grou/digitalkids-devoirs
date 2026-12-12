/* Compatibilité avec les vieux navigateurs Windows (Chrome / Edge / Firefox anciens) + mode léger pour les PC lents.
   Écrit en JavaScript ancien (ES5) exprès : il doit marcher partout. */
(function () {
  var E = window.Element && Element.prototype, D = window.Document && Document.prototype, F = window.DocumentFragment && DocumentFragment.prototype;
  function versNoeud(args) {
    var frag = document.createDocumentFragment();
    for (var i = 0; i < args.length; i++) { var a = args[i]; frag.appendChild(a instanceof Node ? a : document.createTextNode(String(a))); }
    return frag;
  }
  [E, D, F].forEach(function (p) {
    if (!p) return;
    if (!p.append) p.append = function () { this.appendChild(versNoeud(arguments)); };
    if (!p.prepend) p.prepend = function () { this.insertBefore(versNoeud(arguments), this.firstChild); };
    if (!p.replaceChildren) p.replaceChildren = function () { while (this.firstChild) this.removeChild(this.firstChild); this.appendChild(versNoeud(arguments)); };
  });
  if (E && !E.matches) E.matches = E.msMatchesSelector || E.webkitMatchesSelector;
  if (E && !E.closest) E.closest = function (s) { var n = this; while (n && n.nodeType === 1) { if (n.matches(s)) return n; n = n.parentNode; } return null; };
  if (E && !E.remove) E.remove = function () { if (this.parentNode) this.parentNode.removeChild(this); };
  if (window.NodeList && !NodeList.prototype.forEach) NodeList.prototype.forEach = Array.prototype.forEach;
  if (!Array.prototype.flat) Array.prototype.flat = function (d) { d = d === undefined ? 1 : d; return d < 1 ? this.slice() : this.reduce(function (acc, x) { return acc.concat(Array.isArray(x) ? x.flat(d - 1) : x); }, []); };
  if (!Array.prototype.includes) Array.prototype.includes = function (v) { return this.indexOf(v) !== -1; };
  if (!String.prototype.includes) String.prototype.includes = function (v) { return this.indexOf(v) !== -1; };
  if (!String.prototype.padStart) String.prototype.padStart = function (n, c) { var s = String(this); c = c || " "; while (s.length < n) s = c + s; return s.slice(-n) === s ? s : s; };
  if (!Object.entries) Object.entries = function (o) { return Object.keys(o).map(function (k) { return [k, o[k]]; }); };
  if (!Object.values) Object.values = function (o) { return Object.keys(o).map(function (k) { return o[k]; }); };
  if (!Object.fromEntries) Object.fromEntries = function (l) { var o = {}; Array.prototype.forEach.call(l, function (p) { o[p[0]] = p[1]; }); return o; };

  /* Mode léger : PC lent ou vieux navigateur → on coupe les effets lourds (flous, animations, ombres). */
  var h = document.documentElement, leger = false;
  try {
    var choix = localStorage.getItem("dk-leger");
    if (choix === "1") leger = true;
    else if (choix !== "0") {
      var vieux = !window.CSS || !CSS.supports || !CSS.supports("display", "grid") || !("IntersectionObserver" in window);
      leger = vieux || (navigator.hardwareConcurrency && navigator.hardwareConcurrency <= 2) || (navigator.deviceMemory && navigator.deviceMemory <= 2) ||
              (window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches);
    }
  } catch (e) { leger = true; }
  if (leger) h.className += " leger";
  window.dkModeLeger = function (on) { try { localStorage.setItem("dk-leger", on ? "1" : "0"); } catch (e) {} location.reload(); };

  /* Si une erreur bloque la page, on l'affiche gentiment au lieu de laisser la page « plantée ». */
  var montre = false;
  window.addEventListener("error", function (ev) {
    if (montre || !ev.filename || ev.filename.indexOf(location.host) === -1) return;
    montre = true;
    var b = document.createElement("div");
    b.style.cssText = "position:fixed;left:12px;right:12px;bottom:12px;z-index:99999;background:#fff3cd;border:2px solid #f0b400;border-radius:12px;padding:12px 14px;font:600 15px sans-serif;color:#5a4300;box-shadow:0 6px 20px rgba(0,0,0,.2)";
    b.innerHTML = "⚠️ Ce navigateur est trop ancien pour une partie de la page. <b>Appuie sur Ctrl + F5</b>. Si ça recommence, ouvre le site avec <b>Google Chrome</b> ou <b>Microsoft Edge</b> à jour. <button style='margin-left:8px;font:inherit;padding:2px 10px;border-radius:8px;border:1px solid #c99a00;background:#fff;cursor:pointer' onclick='this.parentNode.remove()'>OK</button>";
    (document.body || h).appendChild(b);
  });
})();
