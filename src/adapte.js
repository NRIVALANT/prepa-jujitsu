/* ---------- Adaptation du programme ----------
   prevu(d), dans app.js, donne la séance écrite d'avance. seance(d) l'ajuste selon ce qui est noté :
   activités ajoutées et cours manqués. Rien n'est enregistré : tout se recalcule, donc tout s'annule.
   Charge d'une activité = minutes x effort ressenti (méthode « session-RPE »). Les seuils sont des repères prudents. */
// nom, sollicite surtout les jambes, compte comme cardio, poids dans la charge, nom court, mots reconnus dans la saisie libre
const ACTIV = {
  course: ['Course', 1, 1, 1, 'Course', /cour(?!s\b|t)|je cours|\brun|jog|footing|fraction|sprint/], fractionne: ['Course fractionnée', 1, 1, 1, 'Course', /^$/],
  velo: ['Vélo', 1, 1, 1, 'Vélo', /v[ée]lo|cycl|vtt/], natation: ['Natation', 0, 1, 1, 'Nage', /nata|nag|piscine|crawl/], foot: ['Foot', 1, 1, 1, 'Foot', /foot|five|futsal/],
  boxe: ['Boxe', 0, 1, 1, 'Boxe', /box/], jj: ['Jiu-jitsu', 0, 1, 1, 'Jiu', /jiu|ju-?jitsu|judo|\bjj|grappling|lutte|mma/], muscu: ['Musculation', 0, 0, 1, 'Muscu', /muscu|renfo|halt[èe]re/],
  marche: ['Marche', 1, 0, .4, 'Marche', /march|rando|balade/], autre: ['Autre sport', 0, 1, 1, 'Sport', /^$/],
};
const EFFORT = { 1: ['Facile', 3], 2: ['Moyen', 5], 3: ['Dur', 8] };
const FORME_A = /^([a-z]+),(\d{1,3}),([123])(?:,(\d{1,2}),(\d{1,2}))?(?:\|([^<>&"|]{1,16}))?$/;
function lireActivite(v) {
  const m = FORME_A.exec(v); if (!m || !Object.hasOwn(ACTIV, m[1]) || +m[2] < 5 || +m[2] > 400) return null;
  return { type: m[1], min: +m[2], effort: +m[3], vite: +m[4] || 0, lent: +m[5] || 0, nom: m[6] || ACTIV[m[1]][0] };
}
const activites = d => Object.entries(S.activites).filter(([k]) => k.startsWith(d + '/')).sort().map(([k, v]) => ({ k, ...lireActivite(v) }));
const titreA = a => `${a.nom}, ${a.min} min`;
const direActivite = a => `${titreA(a)}${a.vite ? ` (${a.vite} min vite, ${a.lent} min lentement)` : ''}, effort ${EFFORT[a.effort][0].toLowerCase()}`;
const cochees = d => Object.keys(S.faits[d] || {}).length > 0;

// Sport prévu chaque jour : type d'activité, charge habituelle, nom, conseil quand la veille a été grosse
const HABITUEL = {
  1: ['foot', 540, 'le foot', 'Au foot, joue à un rythme modéré.', 'du foot', 90, 'Foot'],
  3: ['boxe', 450, 'la boxe', 'À la boxe, reste technique, sans sparring dur.', 'de la boxe', 75, 'Boxe'], 4: ['jj', 630, 'le jiu-jitsu', 'Au jiu-jitsu, travaille la technique plutôt que le combat dur.', 'du jiu-jitsu', 90, 'Jiu-jitsu'],
};
const aSport = d => semaine(d) > 0 && d < JOUR_J && js(d) in HABITUEL && !(semaine(d) === 9 && js(d) < 3); // pas de foot la dernière semaine
const absent = d => S.choix[d] === 'absent';

// Fatigue venue des activités en plus du programme : 0 rien, 1 un peu, 2 beaucoup
function surcharge(d) {
  const h = aSport(d) ? HABITUEL[js(d)] : null, l = activites(d);
  let c = 0, jambes = 0, reste = h ? h[1] : 0;
  for (const a of l) {
    let x = a.min * EFFORT[a.effort][1] * ACTIV[a.type][3];
    // Le sport du jour, ou ce qui remplace un cours manqué, n'est pas un effort en plus
    if (h && (absent(d) || a.type === h[0])) { const p = Math.min(x, reste); x -= p; reste -= p; }
    c += x; if (ACTIV[a.type][1]) jambes += x;
  }
  return { n: c >= 300 ? 2 : c >= 150 ? 1 : 0, jambes: jambes > c / 2, l };
}
const deJambes = ex => EX[ex].g === 'Jambes' || ['sauts', 'corde', 'combat'].includes(ex);
// Réduit le nombre de séries, ou la durée quand il n'y a qu'un bloc
function moins(dose, f) {
  const b = blocs(dose);
  if (b) { const n = Math.max(1, Math.floor(b.n * f)), par = b.n > 1 || !b.s ? b.par : Math.max(1, Math.round(b.par * f)); return `${n} ${b.mot}${n > 1 ? 's' : ''} de ${par} ${b.s ? `x ${b.s} s` : 'exercices'}`; }
  const n = +dose.match(/^\d+/)[0], m = Math.max(1, Math.round(n * f));
  return dose.replace(/^\d+/, m).replace(/^1 rounds/, '1 round');
}
function alleger(l, s) {
  const f = x => x.ex === 'test' || EX[x.ex].g === 'Hanches' || EX[x.ex].g === 'Mobilité' ? 1 : s.n === 2 ? (s.jambes && deJambes(x.ex) ? .5 : .7) : s.jambes ? (deJambes(x.ex) ? .67 : 1) : .75;
  return l.map(x => { const k = f(x); return k < 1 ? { ...x, dose: moins(x.dose, k) } : x; });
}
const direAllege = s => s.n === 2 ? (s.jambes ? 'la séance est nettement plus courte, surtout pour les jambes' : 'la séance est nettement plus courte') : s.jambes ? 'les exercices de jambes ont moins de séries' : 'la séance a un peu moins de séries';

// Séance à faire le soir quand le cours a été manqué : doses pour les blocs force, explosivité, vitesse
const RATTRAPAGE = {
  1: [['shadow', ['4 x 2 min', '5 x 2 min', '6 x 2 min'], 'accélère sur les 30 dernières secondes'], ['gainage', ['3 x 30 s', '3 x 40 s', '3 x 30 s']]],
  3: [['shadow', ['5 x 2 min', '5 x 3 min', '5 x 3 min'], 'un thème par round : direct, déplacement, contre'], ['gainage-lateral', ['2 x 30 s', '2 x 30 s', '2 x 30 s'], 'par côté']],
  4: [['pieds-poings', ['3 rounds de 2 min', '4 rounds de 2 min', '3 rounds de 3 min'], 'à vide, avec une entrée à la fin de chaque enchaînement'], ['pont-fessier', ['2 x 12', '3 x 12', '2 x 12']], ['gainage', ['3 x 30 s', '3 x 40 s', '2 x 30 s']], ['papillon', ['2 x 30 s', '2 x 30 s', '2 x 30 s']]],
};
const echauffement = () => ECHAUF.map((x, i) => ({ ...ligne(x), i }));
const minutes = q => { // durée d'une série, avec les deux côtés, puis les repos
  const une = x => x.ex === 'test' ? 420 : blocs(x.dose)?.mot === 'tour' ? 27 : duree(x.dose) ? phases(x).reduce((s, p) => s + p.s, 0) : repetitions(x) * (RYTHME[x.ex]?.[0] || 3) * (deuxCotes(x) ? 2 : 1) + (deuxCotes(x) ? 12 : 0);
  const l = [...(q.ech || []), ...q.l], fin = l.length - 1;
  return Math.max(5, Math.round(l.reduce((s, x, i) => { const n = series(x.dose); for (let f = 1; f <= n; f++) s += une(x) + pauseApres(x, f, i === fin); return s; }, 0) / 300) * 5);
};

const seanceNotee = d => cochees(d) || activites(d).some(a => ACTIV[a.type][2] && a.min >= 15);
// Avant le 11 janvier : haut du corps le mardi, jambes le samedi, avec un jour de repos entre deux efforts
function adapterReprise(d, r) {
  const jours = [2, 6], l = lundi(d), faite = activites(d)[0], n = Array.from({ length: 7 }, (_, i) => plus(l, i)).filter(x => x !== d && seanceNotee(x)).length;
  const repos = s => ({ t: 'Repos', s, l: [] });
  if (cochees(d)) return legere(d);
  if (absent(d)) return repos('Ta séance passe à demain.');
  if (seanceNotee(d)) return { t: titreA(faite), s: 'C’est noté : ça compte comme une séance. Demain, repos.', l: [] };
  const veille = plus(d, -1), prevue = jours.includes(js(d)), reportee = jours.includes(js(veille)) && !seanceNotee(veille) && (absent(veille) || seanceNotee(plus(d, -2)));
  if (!prevue && !reportee) return repos('Rien à faire aujourd’hui.');
  if (n >= 2) { r.push('Tu as déjà fait tes deux séances de la semaine.'); return repos('Rien à faire aujourd’hui.'); }
  if (seanceNotee(veille)) { r.push('Tu t’es entraîné hier : la séance passe à demain.'); return repos('Laisse ton corps récupérer.'); }
  return legere(d);
}
function legere(d) {
  const j = [1, 2, 3].includes(js(d)) ? 2 : 6, p = PLAN[j], neuf = d >= DEPART;
  const q = { l: (neuf ? APPRENDRE[j] : REPRISE).map((x, i) => ({ ...ligne(x), i })), ech: neuf ? p.ech.map((x, i) => ({ ...ligne(x), i })) : echauffement() };
  return neuf ? { ...q, t: `${j === 6 ? 'Jambes' : p.nom}, ${minutes(q)} min`, mot: p.mot, s: 'Pour apprendre les gestes avant le 11 janvier.', conseil: `Charge légère, geste propre.${j === 6 ? ' Note le poids du sac pendant la séance.' : ''}` } : { ...q, t: `Séance légère, ${minutes(q)} min`, s: 'Pour te remettre en route.' };
}

function seance(d) {
  const w = semaine(d), j = js(d), r = [], force = S.choix[d] === 'prevu';
  let q = prevu(d);
  const rendre = x => ({ ...x, raisons: r, force });
  if (q.jourJ || w > 9 || d > JOUR_J) return rendre(q);
  if (w === 0) return rendre(force ? legere(d) : adapterReprise(d, r));
  if (force) return rendre(q);

  // Séance du samedi reportée au dimanche
  if (j === 6 && absent(d)) return rendre({ t: 'Repos', s: w >= 8 ? 'À une semaine des France, on ne rattrape pas : garde ta fraîcheur.' : 'Ta séance passe à demain.', l: [] });
  // Celle du mardi passe au vendredi, avec les hanches
  if (j === 2 && absent(d)) return rendre({ t: 'Repos', s: w >= 8 ? 'On allège avant les France : rien à rattraper.' : 'Ta séance passe à vendredi.', l: [] });
  if (j === 5 && absent(d)) return rendre({ t: 'Repos', s: 'Rien à faire aujourd’hui.', l: [] });
  if (j === 5 && w < 8 && absent(plus(d, -3))) { const m = prevu(plus(d, -3)); q = { ...m, s: 'La séance de mardi, reportée à aujourd’hui, puis les hanches.', l: [...m.l, ...q.l] }; }
  if (j === 0 && w < 8 && absent(plus(d, -1))) q = { ...prevu(plus(d, -1)), s: 'La séance de samedi, reportée à aujourd’hui.' };

  // Cours manqué : une séance à la maison le soir même
  const duJour = activites(d), cardio = duJour.find(a => ACTIV[a.type][2] && a.min >= 15), parti = absent(d) && aSport(d);
  if (parti && w === 9) q = { t: 'Repos', s: 'Semaine de compétition : rien à rattraper, garde ta fraîcheur.', l: [] };
  else if (parti) {
    const b = w < 4 ? 0 : w < 7 ? 1 : 2;
    let plusL = RATTRAPAGE[j].map(([ex, dose, note], i) => ({ ex, dose: w === 8 ? moins(dose[b], .5) : dose[b], note: note || '', repos: EX[ex].g === 'Hanches' ? 0 : 60, i: 20 + i }));
    const chezToi = q.l.map(x => x.ex === 'uchikomi-duo' ? { ...x, ex: 'uchikomi', note: 'à l’élastique' } : x);
    if (cardio) plusL = plusL.filter(x => !['shadow', 'pieds-poings'].includes(x.ex) || S.faits[d]?.['s' + x.i + '-' + x.ex]);
    plusL = plusL.filter(x => !q.l.some(y => y.ex === x.ex));
    // Mercredi, les coups de pied rapides passent en premier ; sinon les hanches se font à la fin
    q = { l: j === 3 ? [...chezToi, ...plusL] : [...plusL, ...chezToi].sort((a, c) => (EX[a.ex].g === 'Hanches') - (EX[c.ex].g === 'Hanches')), ech: cardio ? null : echauffement(), soir: true };
  }

  // Activités en plus : le jour même, puis le lendemain
  const auj1 = surcharge(d), hier = surcharge(plus(d, -1)), s = hier.n >= auj1.n ? hier : auj1;
  const enPlus = duJour.some(a => ACTIV[a.type][2] && a.min >= 15 && a.type !== HABITUEL[j]?.[0]);
  if (enPlus) { const l = q.l.filter(x => x.ex !== 'corde' || S.faits[d]?.[cleIt(x)]); if (l.length < q.l.length) { q = { ...q, l }; if (!parti) r.push('Ton cardio est déjà fait : la corde est retirée.'); } }
  if (s.n) {
    const quand = s === hier ? 'Hier' : 'Aujourd’hui', quoi = s.l.map(a => `${a.nom.toLowerCase()} ${a.min} min`).join(', ');
    if (q.l.length) { q = { ...q, l: alleger(q.l, s) }; r.push(`${quand} : ${quoi}. Pour récupérer, ${direAllege(s)}.`); }
    if (s === hier && s.n === 2 && aSport(d) && !parti) r.push((q.l.length ? '' : `Hier : ${quoi}. `) + HABITUEL[j][3]);
  }
  if (w >= 8 && surcharge(d).n) r.push('Dans les deux dernières semaines, évite d’ajouter des séances : la fraîcheur compte plus.');

  // Titre : ce qui est vraiment fait ce jour-là
  const sport = aSport(d) && duJour.find(a => a.type === HABITUEL[j][0]);
  if (parti && w < 9) { q.t = cardio ? titreA(cardio) : `Séance du soir, ${minutes(q)} min`; q.s = `À la place ${HABITUEL[j][4]}.` + (cardio ? ' Quelques exercices pour compléter.' : ' À faire chez toi.'); }
  else if (sport && !parti) q.t = titreA(sport);
  else if ((j === 5 || j === 0) && !q.l.length && duJour.length) { q.t = titreA(duJour[0]); q.s = 'C’est noté.'; }
  else if (q.nom && !parti) q.t = `${q.nom}, ${minutes(q)} min`;
  return rendre(q);
}
// Un mot par jour, pour la bande de la semaine
function court(d) {
  if (d === JOUR_J) return 'France';
  const q = seance(d), a = activites(d);
  if (d > JOUR_J) return 'Repos';
  if (absent(d) && aSport(d)) return a.length ? ACTIV[a[0].type][4] : q.l.length ? 'Séance' : 'Repos';
  if (aSport(d)) return { 1: 'Foot', 3: 'Boxe', 4: 'Jiu' }[js(d)];
  return q.l.length ? q.mot || 'Séance' : a.length ? ACTIV[a[0].type][4] : 'Repos';
}

/* ---------- Activité du jour : saisie libre ---------- */
const esc = t => String(t).replace(/[&<>"]/g, c => `&#${c.charCodeAt(0)};`);
let saisieA = null; // formulaire ouvert, gardé ici pour survivre à un réaffichage
const typeDe = nom => Object.keys(ACTIV).find(k => ACTIV[k][5].test(nom.toLowerCase())) || 'autre';
// « course 20 min, 5 min vite 5 min lent » remplit aussi les autres cases
function lireTexte(t) {
  const x = t.toLowerCase(), h = /(\d{1,2})\s*h(?:eures?)?\s*(\d{1,2})?/.exec(x), m = [...x.matchAll(/(\d{1,3})\s*min/g)].map(y => +y[1]), v = /(\d{1,2})\s*(?:min\w*)?\s*(?:de course\s*)?(?:vite|rapide|intens)/.exec(x), l = /(\d{1,2})\s*(?:min\w*)?\s*(?:de course\s*)?lent/.exec(x);
  return { ...(h ? { min: String(h[1] * 60 + +(h[2] || 0)) } : m.length ? { min: String(Math.max(...m)) } : {}), ...(v && l ? { vite: v[1], lent: l[1] } : {}) };
}
function formActivite() {
  const a = saisieA, h = aSport(jour) && HABITUEL[js(jour)];
  return `<form id="fa"><label class="bloc">Activité<input type="text" id="a-nom" maxlength="80" autocomplete="off" placeholder="Course, vélo, foot…" value="${esc(a.nom)}" required></label>
    <label class="bloc">Durée en minutes<input type="text" inputmode="numeric" id="a-min" maxlength="3" value="${esc(a.min)}" required></label>
    <div id="a-inter" class="deux" ${typeDe(a.nom) === 'course' ? '' : 'hidden'}><label class="bloc">Minutes vite<input type="text" inputmode="numeric" id="a-vite" maxlength="2" placeholder="facultatif" value="${esc(a.vite)}"></label><label class="bloc">Minutes lentement<input type="text" inputmode="numeric" id="a-lent" maxlength="2" placeholder="facultatif" value="${esc(a.lent)}"></label></div>
    <p class="bloc">C’était comment ?</p><div class="choix" role="group" aria-label="Effort">${Object.entries(EFFORT).map(([k, v]) => `<button type="button" id="a-e${k}" data-a="effort" data-v="${k}" aria-pressed="${+k === a.effort}">${v[0]}</button>`).join('')}</div>
    ${h ? `<div id="a-place" class="choix" role="group" aria-label="Remplace ou s’ajoute" ${typeDe(a.nom) === h[0] ? 'hidden' : ''}>${[['1', `À la place ${h[4]}`], ['', `En plus ${h[4]}`]].map(([v, t]) => `<button type="button" id="a-p${v}" data-a="place" data-v="${v}" aria-pressed="${!!v === a.place}">${t}</button>`).join('')}</div>` : ''}
    <p id="aerr" class="petit" role="alert"></p><button class="bouton">Enregistrer</button> <button type="button" id="a-non" class="lien" data-a="fermerA">Annuler</button>${a.k ? ' <button type="button" id="a-sup" class="lien" data-a="oterActivite">Supprimer</button>' : ''}</form>`;
}
function ouvrirActivite(k) {
  const h = aSport(jour) && HABITUEL[js(jour)], a = k && lireActivite(S.activites[k]);
  saisieA = a ? { k, nom: a.nom, min: String(a.min), effort: a.effort, vite: a.vite || '', lent: a.lent || '', place: absent(jour) }
    : h && !absent(jour) && !activites(jour).some(x => x.type === h[0]) ? { nom: h[6], min: String(h[5]), effort: 2, vite: '', lent: '', place: true } : { nom: '', min: '', effort: 2, vite: '', lent: '', place: absent(jour) };
}
function enregistrerActivite() {
  const a = saisieA, nom = a.nom.trim(), type = typeDe(nom), m = +a.min, v = +a.vite, l = +a.lent, h = aSport(jour) && HABITUEL[js(jour)];
  if (!nom) return 'Écris ce que tu as fait.';
  if (!/^\d+$/.test(a.min) || m < 5 || m > 400) return 'Écris une durée entre 5 et 400 minutes.';
  const inter = type === 'course' && (a.vite || a.lent);
  if (inter && !(v > 0 && l > 0 && v + l <= m)) return 'Écris les minutes vite et lentement, ou laisse les deux cases vides.';
  const libelle = (/\d/.test(nom) || nom.length > 16) && type !== 'autre' ? ACTIV[type][0] : nom.replace(/[<>&"|]/g, '').slice(0, 16).trim() || ACTIV[type][0];
  S.activites[a.k || `${jour}/${Date.now().toString(36)}`] = `${type},${m},${a.effort}${inter ? `,${v},${l}` : ''}|${maj(libelle)}`;
  if (h) { if (type !== h[0] && a.place) S.choix[jour] = 'absent'; else if (absent(jour)) delete S.choix[jour]; }
  saisieA = null; garder(); return '';
}
