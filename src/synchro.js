/* ---------- Synchronisation du suivi (version en ligne seulement) ----------
   Chaque information du suivi est une entrée [valeur, date de modification]. La plus récente gagne,
   donc deux appareils modifiés hors connexion se complètent au lieu de s'écraser. */
{
  const CLE_S = 'prepa-jujitsu-synchro', NOMS = ['faits', 'genou', 'poids', 'menu', 'achats', 'sac', 'activites', 'choix', 'reglages', 'tests', 'charges'];
  let O = { v: {}, p: {} }, etat = 'inconnu', message = '', attente = 0, encours = false, encore = false, aRedessiner = false;
  const premier = (() => { try { const x = JSON.parse(localStorage.getItem(CLE_S)); if (x?.v && x?.p) { O = x; return false; } } catch {} return true; })();
  const ecrire = () => { try { localStorage.setItem(CLE_S, JSON.stringify(O)); } catch {} };

  const aplatir = s => {
    const r = {};
    for (const n of NOMS) for (const [k, v] of Object.entries(s[n])) if (n === 'faits') for (const [e, x] of Object.entries(v)) r[`faits/${k}/${e}`] = x; else r[`${n}/${k}`] = v;
    return r;
  };
  const remonter = v => {
    const s = vide();
    for (const [cle, [x]] of Object.entries(v)) { if (x === null) continue; const [n, a, ...b] = cle.split('/'); if (!NOMS.includes(n)) continue; if (n === 'faits') (s.faits[a] ??= {})[b.join('/')] = x; else s[n][[a, ...b].join('/')] = x; }
    return nettoyer(s);
  };
  // Compare le suivi à la dernière version connue et date ce qui a changé
  function reperer(date) {
    const c = aplatir(S); let n = 0;
    const poser = (k, x) => { O.v[k] = [x, Math.max(date, (O.v[k]?.[1] || 0) + 1)]; O.p[k] = 1; n++; };
    for (const [k, x] of Object.entries(c)) if (O.v[k]?.[0] !== x) poser(k, x);
    for (const [k, [x]] of Object.entries(O.v)) if (x !== null && !Object.hasOwn(c, k) && NOMS.includes(k.split('/')[0])) poser(k, null);
    if (n) ecrire();
    return n;
  }
  const appel = async corps => {
    const r = await fetch('/api/suivi', { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(corps) });
    return { code: r.status, ...(await r.json().catch(() => ({}))) };
  };
  const saisie = () => /^(INPUT|TEXTAREA|SELECT)$/.test(document.activeElement?.tagName) && document.activeElement.type !== 'checkbox';
  const redessiner = () => { if (saisie()) aRedessiner = true; else { aRedessiner = false; dessiner(); } };
  const surSuivi = () => { if (location.hash === '#suivi') redessiner(); };

  async function synchroniser() {
    if (encours) { encore = true; return; }
    encours = true;
    try {
      const envoi = Object.fromEntries(Object.keys(O.p).map(k => [k, O.v[k]])), r = await appel({ action: 'synchro', v: 4, entrees: envoi }), avant = etat;
      if (r.code === 200) {
        for (const [k, e] of Object.entries(envoi)) if (O.v[k][1] === e[1]) delete O.p[k];
        let change = false;
        for (const [k, e] of Object.entries(r.entrees)) if (!O.p[k] && (!O.v[k] || e[1] >= O.v[k][1])) { if (O.v[k]?.[0] !== e[0]) change = true; O.v[k] = e; }
        ecrire(); etat = 'ok'; message = '';
        if (change) { S = remonter(O.v); try { localStorage.setItem(CLE, JSON.stringify(S)); } catch {} redessiner(); } else if (avant !== 'ok') surSuivi();
      } else if (r.code === 401) { etat = r.existe ? 'entrer' : 'creer'; if (avant !== etat) surSuivi(); }
      else { etat = 'panne'; if (avant !== etat) surSuivi(); }
    } catch { if (etat !== 'hors') { etat = 'hors'; surSuivi(); } }
    encours = false;
    if (encore) { encore = false; synchroniser(); }
  }
  const bientot = () => { clearTimeout(attente); attente = setTimeout(synchroniser, 4000); };

  Synchro = {
    noter() { if (reperer(Date.now()) && etat !== 'entrer' && etat !== 'creer') bientot(); },
    vue() {
      const f = etat === 'creer' || etat === 'entrer';
      return `<h2>Même suivi partout</h2>${f ? `<p>${etat === 'creer' ? 'Choisis un mot de passe d’au moins 10 caractères. Tu le retaperas une fois sur ton autre appareil.' : 'Tape ton mot de passe une fois, et cet appareil suit les autres.'}</p>
      <form id="fs"><input class="cache" type="text" autocomplete="username" value="prepa-jujitsu" readonly tabindex="-1" aria-hidden="true"><label class="bloc">Mot de passe<input type="password" id="mdp" minlength="10" maxlength="200" autocomplete="${etat === 'creer' ? 'new' : 'current'}-password" required></label><button class="bouton">${etat === 'creer' ? 'Créer mon accès' : 'Se connecter'}</button></form>`
      : etat === 'ok' ? `<p>Ton suivi est le même sur tous tes appareils connectés.</p><button id="sortir" class="lien" data-a="sortir">Déconnecter cet appareil</button>`
      : etat === 'hors' ? '<p>Pas de connexion. Tout est gardé ici et partira au retour d’internet.</p>'
      : etat === 'panne' ? '<p>La synchronisation ne répond pas. Tout est gardé sur cet appareil.</p>' : '<p>Connexion en cours.</p>'}
      <p id="ms" class="petit" role="alert">${message}</p>`;
    },
  };
  ACT.sortir = () => { appel({ action: 'sortir' }).catch(() => {}).then(() => { etat = 'entrer'; dessiner(); }); return false; };
  document.addEventListener('submit', async e => {
    if (e.target.id !== 'fs') return;
    const b = e.target.querySelector('button'), mdp = $('#mdp').value; b.disabled = true; $('#ms').textContent = '';
    let r; try { r = await appel({ action: etat, mdp }); } catch { r = { code: 0 }; }
    if (r.code === 200) { message = ''; document.activeElement?.blur(); await synchroniser(); dessiner(); return; }
    if (r.code === 409) { etat = 'entrer'; message = 'Un accès existe déjà. Tape son mot de passe.'; document.activeElement?.blur(); dessiner(); return; }
    b.disabled = false; $('#ms').textContent = r.code === 403 ? 'Mot de passe incorrect.' : r.code === 400 ? 'Il faut au moins 10 caractères.' : 'La connexion n’a pas abouti. Réessaie dans un instant.';
  });
  document.addEventListener('focusout', () => setTimeout(() => { if (aRedessiner && !saisie()) redessiner(); }, 300));
  document.addEventListener('visibilitychange', () => { if (document.visibilityState === 'visible' || Object.keys(O.p).length) synchroniser(); });
  addEventListener('online', synchroniser);

  // Au premier lancement, l'ancien suivi local complète le suivi en ligne sans jamais le remplacer
  reperer(premier ? 1 : Date.now()); if (premier) ecrire();
  surSuivi(); synchroniser();
  if ('serviceWorker' in navigator) {
    const w = navigator.serviceWorker; let suivi = Boolean(w.controller);
    w.register('/sw.js').then(e => document.addEventListener('visibilitychange', () => { if (document.visibilityState === 'visible') e.update().catch(() => {}); })).catch(() => {});
    // Nouvelle version prête : on recharge, sauf en pleine saisie ou en pleine séance guidée
    w.addEventListener('controllerchange', () => { if (suivi && !saisie() && !saisieA && location.hash !== '#faire') location.reload(); suivi = true; });
  }
}
