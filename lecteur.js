/* La lecture d'une phrase, à l'identique de assistant/lecteur.py : le sens des mots, les mots, leurs morceaux. */
(function (hors) {
  "use strict";
  const nu = t => t.toLowerCase().replace(/œ/g, "oe").replace(/æ/g, "ae").normalize("NFD").replace(/[\u0300-\u036f]/g, "");
  const mots = t => nu(t).match(/[a-z]{2,}/g) || [];
  function morceaux(t) {
    const o = [];
    for (const m of nu(t).split(/\s+/)) {
      if (!m) continue; const w = " " + m + " ";
      for (let n = 3; n <= 5; n++) { o.push(w.slice(0, n)); let k = 0; while (k + n < w.length) { k++; o.push(w.slice(k, k + n)); } if (!k) break; }
    }
    return o;
  }
  const proche = (a, b) => { // une lettre en trop, en moins, changée, ou deux lettres inversées
    if (Math.abs(a.length - b.length) > 1) return false;
    let i = 0; while (i < a.length && a[i] === b[i]) i++;
    const x = a.slice(i), y = b.slice(i);
    return x.slice(1) === y.slice(1) || x === y.slice(1) || x.slice(1) === y || (x[0] === y[1] && x[1] === y[0] && x.slice(2) === y.slice(2));
  };
  function creerVecteurs(d) {
    const voc = d.mots.split(" "), place = new Map(voc.map((m, i) => [m, i])), octets = typeof Buffer !== "undefined" ? Buffer.from(d.q, "base64") : Uint8Array.from(atob(d.q), c => c.charCodeAt(0));
    const q = new Int8Array(octets.buffer, octets.byteOffset, octets.length), D = d.dim, E = new Float64Array(q.length), memo = new Map();
    for (let i = 0; i < voc.length; i++) { let n = 0; for (let j = 0; j < D; j++) n += q[i * D + j] ** 2; n = Math.sqrt(n); for (let j = 0; j < D; j++) E[i * D + j] = q[i * D + j] / n; }
    const connus = voc.map((m, i) => [m, d.vus[i]]).filter(x => x[1] > 0 && x[0].length > 3);
    function corriger(m) { // un mot inconnu prend l'orthographe du mot proche le plus courant
      if (place.has(m) || m.length < 4) return m;
      if (!memo.has(m)) memo.set(m, (connus.filter(x => proche(m, x[0])).sort((a, b) => b[1] - a[1])[0] || [m])[0]);
      return memo.get(m);
    }
    return { place, E, D, idf: d.idf, amorti: d.amorti, corriger };
  }
  function creerLecteur(V, M) {
    const K = M.classes.length === 2 ? 1 : M.classes.length;
    return function lire(texte, corriger = true) {
      const ecrits = mots(texte), lus = corriger ? ecrits.map(V.corriger) : ecrits, corrige = lus.some((m, i) => m !== ecrits[i]);
      const propre = corrige ? lus.join(" ") : texte, z = [...M.biais], part = lus.map(() => new Array(K).fill(0));
      const v = new Float64Array(V.D), ici = [];
      lus.forEach((m, i) => { const p = V.place.get(m); if (p === undefined) return; ici.push([i, p]); for (let j = 0; j < V.D; j++) v[j] += V.E[p * V.D + j] * V.idf[p]; });
      let n = V.amorti; for (const x of v) n += x * x; n = Math.sqrt(n);
      for (const [i, p] of ici) for (let k = 0; k < K; k++) { let s = 0; for (let j = 0; j < V.D; j++) s += V.E[p * V.D + j] * M.sens[k][j]; s *= V.idf[p] / n; z[k] += s; part[i][k] += s; }
      const tfidf = (liste, table, partage) => {
        const tf = new Map(); liste.forEach(([t, ou]) => { if (Object.hasOwn(table, t)) { const x = tf.get(t) || []; x.push(ou); tf.set(t, x); } });
        let c = 0; for (const [t, o] of tf) c += ((1 + Math.log(o.length)) * table[t][0]) ** 2; c = Math.sqrt(c) || 1;
        for (const [t, o] of tf) { const f = (1 + Math.log(o.length)) * table[t][0] / c; for (let k = 0; k < K; k++) { const s = f * table[t][k + 1]; z[k] += s; if (partage) o.flat().forEach(i => { if (part[i]) part[i][k] += s / o.flat().length; }); } }
        return tf.size;
      };
      const paires = []; lus.forEach((m, i) => { paires.push([m, [i]]); if (i) paires.push([lus[i - 1] + " " + m, [i - 1, i]]); });
      const connus = tfidf(paires, M.mots, true); tfidf(morceaux(propre).map(m => [m, []]), M.morceaux, false);
      let p; if (K === 1) { const s = 1 / (1 + Math.exp(-z[0])); p = [1 - s, s]; } else { const max = Math.max(...z), e = z.map(x => Math.exp(x - max)), s = e.reduce((a, b) => a + b, 0); p = e.map(x => x / s); }
      const probas = Object.fromEntries(M.classes.map((c, i) => [c, p[i]])), k = p.indexOf(Math.max(...p));
      return { probas, sujet: M.classes[k], confiance: p[k], part, ecrits, lus, connus: ici.length + connus };
    };
  }
  Object.assign(hors, { creerVecteurs, creerLecteur, decouperMots: mots, decouperMorceaux: morceaux, sansAccents: nu });
})(typeof module !== "undefined" ? module.exports : window);
