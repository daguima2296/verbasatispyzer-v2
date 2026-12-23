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
    return function (texte) {
      const t = texte.normalize("NFC"), tout = lire(t, false), p = tout.probas["1"], fige = zonesDe("toujours", nu(t))[0];
      if (fige) return { satisfait: Math.min(p, .05), ironie: true, reste: null, compliments: [fige.slice(0, 2)], lecture: tout, t };
      const zones = compliments(t); let reste = t; [...zones].reverse().forEach(([a, b]) => { reste = reste.slice(0, a) + " " + reste.slice(b); });
      const q = zones.length && reste.trim().split(/\s+/).length > 1 ? lire(reste, false).probas["1"] : null, ironie = q !== null && q < SEUIL;
      return { satisfait: ironie ? Math.min(p, q) : p, ironie, reste: q, compliments: zones, lecture: tout, t, texteReste: reste.replace(/\s+/g, " ").replace(/^[\s,.!?;:]+/, "").trim() };
    };
  }
  hors.creerIronie = creerIronie;
})(typeof module !== "undefined" ? module.exports : window);
