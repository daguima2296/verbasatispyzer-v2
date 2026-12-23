/* Le même raisonnement que verbasatispyzer/ironie.py : cacher le compliment, relire le reste. */
(function (hors) {
  "use strict";
  const nu = t => [...t.normalize("NFC")].map(c => c.length > 1 ? c : c.toLowerCase().normalize("NFD")[0]).join("").replace(/[’`]/g, "'");
  function creerIronie(lire, indices, SEUIL = .2, VOISINAGE = 45) {
    const R = Object.fromEntries(Object.entries(indices).map(([k, v]) => [k, new RegExp(v, "g")])), zonesDe = (k, t) => [...t.matchAll(R[k])].map(m => [m.index, m.index + m[0].length, m[0]]);
    const fin = new RegExp("(?:" + indices.contraste + ")\\W*$"), marque = /amazon|cdiscount|c discount|wish|rakuten|ebay/;
    function compliments(texte) {
      const t = nu(texte), z = []; if (zonesDe("heureusement", t).length) return z;
      const polis = zonesDe("politesse", t), seuls = zonesDe("interjection", t).filter(([a, , m]) => /(?:^|[.!?,;:)…])\s*$/.test(t.slice(0, a)) && !(m.includes("merci") && a > 0 && !marque.test(m)));
      for (const [a, b] of [...seuls, ...zonesDe("eloge", t)].sort((x, y) => x[0] - y[0] || x[1] - y[1])) {
        if (z.length && a < z[z.length - 1][1]) continue;
        if (polis.some(([x, y]) => x < b && a < y) || /\b(?:pas|plus|jamais|ni|peu)\s+(?:\w+\s+)?$/.test(t.slice(0, a))) continue;
        if (zonesDe("contraste", t.slice(b, b + VOISINAGE)).length || fin.test(t.slice(0, a))) continue;
        z.push([a, b]);
      }
      return z;
    }
    function lireMots(texte) {
      const t = texte.normalize("NFC"), tout = lire(t, false); let p = tout.probas["1"]; const fige = zonesDe("toujours", nu(t))[0];
      if (fige) return { satisfait: Math.min(p, .05), ironie: true, reste: null, compliments: [fige.slice(0, 2)], lecture: tout, t };
      const niee = new RegExp(indices.niee), n = nu(t), expr = (k, niees = false) => zonesDe(k, n).filter(([a]) => niee.test(n.slice(0, a)) === niees).map(z => z.slice(0, 2));
      const sans = l => { let x = t; [...l].reverse().forEach(([a, b]) => { x = x.slice(0, a) + " " + x.slice(b); }); return x; }, assez = x => x.trim().split(/\s+/).length > 1, mince = x => x.trim().split(/\s+/).length < 5;
      const insultes = expr("insulte");
      if (insultes.length) { const r = sans(insultes), ironie = assez(r) && lire(r, false).probas["1"] > .5 && !zonesDe("contraste", n).length; return { satisfait: Math.min(p, .05), ironie, reste: null, compliments: ironie ? compliments(t) : [], insultes, lecture: tout, t }; }
      const tournures = expr("faux_negatif");
      if (tournures.length) { const r = sans(tournures); if (mince(r) || lire(r, false).probas["1"] > .35) return { satisfait: Math.max(p, .9), ironie: false, reste: null, compliments: [], tournures, lecture: tout, t }; }
      const zones = compliments(t), ecartees = expr("insulte", true); if (ecartees.length && !zones.length) p = Math.max(p, lire(sans(ecartees), false).probas["1"]); let reste = t; [...zones].reverse().forEach(([a, b]) => { reste = reste.slice(0, a) + " " + reste.slice(b); });
      const q = zones.length && reste.trim().split(/\s+/).length > 1 ? lire(reste, false).probas["1"] : null, ironie = q !== null && q < SEUIL;
      return { satisfait: ironie ? Math.min(p, q) : p, ironie, reste: q, compliments: zones, lecture: tout, t, texteReste: reste.replace(/\s+/g, " ").replace(/^[\s,.!?;:]+/, "").trim() };
    }
    return function (texte) { // les mots, puis les smileys
      const r = lireMots(texte), [fache, triste, joyeux] = ["fache", "triste", "joyeux"].map(k => zonesDe("smiley_" + k, r.t).map(z => z.slice(0, 2))), p = r.satisfait;
      if (fache.length) return { ...r, satisfait: Math.min(p, .05), ironie: r.ironie || p > .5, smileys: [...fache, ...triste].sort((a, b) => a[0] - b[0]), humeur: "fache" };
      if (triste.length || (joyeux.length && !r.ironie && !r.insultes)) { const c = p / Math.max(1 - p, 1e-9) * (triste.length ? .2 : 5); return { ...r, satisfait: c / (1 + c), smileys: triste.length ? triste : joyeux, humeur: triste.length ? "triste" : "joyeux" }; }
      return r;
    };
  }
  hors.creerIronie = creerIronie;
})(typeof module !== "undefined" ? module.exports : window);
