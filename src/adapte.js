/* ---------- Adaptation du programme ----------
   prevu(d), dans app.js, donne la séance écrite d'avance. seance(d) l'ajuste selon ce qui est noté :
   activités ajoutées, cours manqués, genoux. Rien n'est enregistré : tout se recalcule, donc tout s'annule.
   Charge d'une activité = minutes x effort ressenti (méthode « session-RPE »). Les seuils sont des repères prudents. */
// nom, sollicite surtout les jambes, compte comme cardio, poids dans la charge
const ACTIV = { course: ['Course', 1, 1, 1], fractionne: ['Course fractionnée', 1, 1, 1], velo: ['Vélo', 1, 1, 1], natation: ['Natation', 0, 1, 1], foot: ['Foot ou five', 1, 1, 1], boxe: ['Boxe', 0, 1, 1], jj: ['Jiu-jitsu ou judo', 0, 1, 1], muscu: ['Musculation', 0, 0, 1], marche: ['Marche', 1, 0, .4], autre: ['Autre sport', 0, 1, 1] };
const EFFORT = { 1: ['Facile', 3], 2: ['Moyen', 5], 3: ['Dur', 8] };
const FORME_A = /^([a-z]+),(\d{1,3}),([123])(?:,(\d{1,2}),(\d{1,2}))?$/;
function lireActivite(v) {
  const m = FORME_A.exec(v); if (!m || !Object.hasOwn(ACTIV, m[1]) || +m[2] < 5 || +m[2] > 400) return null;
  return { type: m[1], min: +m[2], effort: +m[3], vite: +m[4] || 0, lent: +m[5] || 0 };
}
const activites = d => Object.entries(S.activites).filter(([k]) => k.startsWith(d + '/')).sort().map(([k, v]) => ({ k, ...lireActivite(v) }));
const direActivite = a => `${ACTIV[a.type][0]}, ${a.min} min${a.vite ? ` (${a.vite} min vite, ${a.lent} min lentement)` : ''}, effort ${EFFORT[a.effort][0].toLowerCase()}`;
const cochees = d => Object.keys(S.faits[d] || {}).length > 0;

// Sport prévu chaque jour : type d'activité, charge habituelle, nom, conseil quand la veille a été grosse
const HABITUEL = {
  1: ['foot', 540, 'le foot', 'Au foot, joue à un rythme modéré.'], 2: ['foot', 420, 'le five', 'Au five, joue à un rythme modéré.'],
  3: ['boxe', 450, 'la boxe', 'En boxe, reste technique, sans sparring dur.'], 4: ['jj', 630, 'le jiu-jitsu', 'En jiu-jitsu, travaille la technique plutôt que le combat dur.'],
};
const aSport = d => semaine(d) > 0 && d < JOUR_J && js(d) in HABITUEL && !(semaine(d) === 9 && js(d) < 3); // ni foot ni five la dernière semaine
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
const deJambes = ex => EX[ex].g === 'Jambes' || ['chaise-explosif', 'petits-sauts', 'pont-rapide', 'corde'].includes(ex);
// Réduit le nombre de séries, ou la durée quand il n'y a qu'un bloc
function moins(dose, f) {
  const n = +dose.match(/^\d+/)[0], m = Math.max(1, Math.round(n * f));
  return dose.replace(/^\d+/, m).replace(/^1 rounds/, '1 round');
}
function alleger(l, s) {
  const f = x => EX[x.ex].g === 'Hanches' || EX[x.ex].g === 'Mobilité' ? 1 : s.n === 2 ? (s.jambes && deJambes(x.ex) ? .5 : .7) : s.jambes ? (deJambes(x.ex) ? .67 : 1) : .75;
  return l.map(x => { const k = f(x); return k < 1 ? { ...x, dose: moins(x.dose, k) } : x; });
}
const direAllege = s => s.n === 2 ? (s.jambes ? 'la séance est nettement plus courte, surtout pour les jambes' : 'la séance est nettement plus courte') : s.jambes ? 'les exercices de jambes ont moins de séries' : 'la séance a un peu moins de séries';

// Séance à faire le soir quand le cours a été manqué : doses pour les blocs force, explosivité, vitesse
const RATTRAPAGE = {
  1: [['shadow', ['4 x 2 min', '5 x 2 min', '6 x 2 min'], 'accélère sur les 30 dernières secondes'], ['gainage', ['3 x 30 s', '3 x 40 s', '3 x 30 s']], ['kick-lent', ['2 x 5', '2 x 5', '2 x 5'], 'par jambe'], ['papillon', ['2 x 30 s', '2 x 30 s', '2 x 30 s']]],
  2: [['shadow', ['4 x 2 min', '5 x 2 min', '6 x 2 min'], 'par accélérations courtes, comme au five'], ['gainage', ['2 x 30 s', '3 x 30 s', '2 x 30 s']], ['papillon', ['2 x 30 s', '2 x 30 s', '2 x 30 s']]],
  3: [['shadow', ['5 x 2 min', '5 x 3 min', '5 x 3 min'], 'un thème par round : direct, déplacement, contre'], ['pompes', ['2 x 8', '2 x 10', '2 x 8']], ['gainage-lateral', ['2 x 30 s', '2 x 30 s', '2 x 30 s'], 'par côté']],
  4: [['pieds-poings', ['3 rounds de 2 min', '4 rounds de 2 min', '3 rounds de 3 min'], 'à vide, avec une entrée à la fin de chaque enchaînement'], ['pont-fessier', ['2 x 12', '3 x 12', '2 x 12']], ['gainage', ['3 x 30 s', '3 x 40 s', '2 x 30 s']], ['papillon', ['2 x 30 s', '2 x 30 s', '2 x 30 s']]],
};
const minutes = q => Math.max(10, Math.round((q.l.reduce((s, x) => s + series(x.dose) * ((duree(x.dose) || 40) + Math.min(x.repos, 90)), 0) / 60 + (q.ech ? 8 : 0)) / 5) * 5);

const seanceNotee = d => cochees(d) || activites(d).some(a => ACTIV[a.type][2] && a.min >= 15);
function adapterReprise(d, q, r) {
  if (cochees(d)) return q;
  const l = lundi(d), n = Array.from({ length: 7 }, (_, i) => plus(l, i)).filter(x => x !== d && seanceNotee(x)).length, repos = { ...q, t: 'Repos ou marche', l: [], ech: null };
  if (seanceNotee(d)) { const dur = activites(d).some(a => a.effort === 3); r.push('Ton activité du jour compte comme une des deux séances de la semaine.' + (dur ? ' Jusqu’au 10 janvier, garde plutôt un rythme où tu peux parler.' : '')); return { ...repos, t: 'Séance du jour faite', s: 'Repose-toi. L’appli compte cette activité.' }; }
  if (n >= 2) { r.push('Tu as déjà deux séances cette semaine : le reste sert à récupérer.'); return { ...repos, s: 'Tes deux séances de la semaine sont là.' }; }
  if (seanceNotee(plus(d, -1))) { r.push('Tu t’es entraîné hier : un jour de repos avant la prochaine séance.'); return { ...repos, s: 'La prochaine séance peut se faire demain.' }; }
  if (n === 1) q = { ...q, s: 'Une séance déjà faite cette semaine : il en reste une, le jour de ton choix.' };
  return q;
}

function seance(d) {
  const w = semaine(d), j = js(d), r = [], force = S.choix[d] === 'prevu';
  let q = prevu(d);
  const rendre = x => ({ ...x, raisons: r, force });
  if (q.jourJ || w > 9 || d > JOUR_J) return rendre(q);
  if (force) return rendre(q);
  if (w === 0) return rendre(adapterReprise(d, q, r));

  // Genoux : une gêne ou une douleur compte aussi pour les deux jours suivants
  const g = S.genou[d], av = [1, 2].map(n => S.genou[plus(d, -n)]);
  const suite = g === 'gene' || g === 'mal' ? '' : av.includes('mal') ? 'mal' : av.includes('gene') && g !== 'ok' ? 'gene' : '';
  if (suite) { q = prevu(d, suite); r.push(`${suite === 'mal' ? 'Douleur' : 'Gêne'} au genou notée il y a moins de trois jours : pas de course, pas de corde, pas de sauts.`); }
  const genou = suite || (g !== 'ok' && g) || '';

  // Séance du samedi reportée au dimanche
  if (j === 6 && absent(d)) { q = { ...q, l: [], ech: null, conseil: '' }; if (w >= 8) { q.t = 'Repos'; q.s = 'À une semaine des France, on ne rattrape pas. Garde de la fraîcheur.'; } else { q.t = 'Séance reportée à demain'; q.s = 'Elle t’attend dimanche.'; } r.push('Tu as noté que tu ne fais pas la séance aujourd’hui.'); return rendre(q); }
  if (j === 0 && w < 8 && absent(plus(d, -1))) { q = { ...prevu(plus(d, -1), genou), t: 'Prépa physique, 45 à 60 min', s: 'La séance de samedi, reportée à aujourd’hui.' }; r.push('Tu n’as pas fait la séance de samedi : elle passe à dimanche. Demain, joue à un rythme modéré.'); }

  // Cours manqué : une séance à la maison le soir même
  const duJour = activites(d), cardio = duJour.some(a => ACTIV[a.type][2] && a.min >= 15);
  const parti = absent(d) && aSport(d);
  if (parti) {
    const nom = HABITUEL[j][2];
    if (w === 9) { q = { ...q, t: 'Repos ou marche', s: 'Semaine de compétition : rien à rattraper, tu gardes ta fraîcheur.' }; r.push(`Tu as manqué ${nom} : on ne remplace rien cette semaine.`); }
    else {
      const b = w < 4 ? 0 : w < 7 ? 1 : 2, base = q.l.length;
      let plusL = RATTRAPAGE[j].map(([ex, dose, note], i) => ({ ex, dose: w === 8 ? moins(dose[b], .5) : dose[b], note: note || '', repos: EX[ex].g === 'Hanches' ? 0 : 60, i: 20 + i }));
      if (cardio) plusL = plusL.filter(x => !['shadow', 'pieds-poings'].includes(x.ex) || S.faits[d]?.['s' + x.i + '-' + x.ex]);
      if (genou === 'mal') plusL = plusL.filter(x => x.ex !== 'kick-lent').map(x => x.ex === 'pieds-poings' ? { ...x, ex: 'shadow', note: 'avec les poings seulement' } : x);
      q = { ...q, l: [...plusL.filter(x => !q.l.some(y => y.ex === x.ex)), ...q.l].sort((a, c) => (EX[a.ex].g === 'Hanches') - (EX[c.ex].g === 'Hanches')), tech: null, conseil: '', ech: ECHAUF.map(([ex, dose, note], i) => ({ ex, dose, note, repos: 0, i })), soir: true };
      r.push(cardio ? `Tu as manqué ${nom}, mais ton activité fait le cardio : il reste le renforcement et les hanches.` : `Tu as manqué ${nom} : voici une séance pour ce soir${base ? ', avec les exercices déjà prévus' : ''}.${w === 8 ? ' Elle est courte, car les France approchent.' : ''}`);
    }
  }

  // Activités en plus : le jour même, puis le lendemain
  const auj1 = surcharge(d), hier = surcharge(plus(d, -1)), s = hier.n >= auj1.n ? hier : auj1;
  const enPlus = duJour.some(a => ACTIV[a.type][2] && a.min >= 15 && a.type !== HABITUEL[j]?.[0]);
  if (enPlus) { const l = q.l.filter(x => x.ex !== 'corde' || S.faits[d]?.[cleIt(x)]); if (l.length < q.l.length) { q = { ...q, l }; r.push('Ton cardio est déjà fait : la corde est retirée.'); } }
  if (s.n) {
    const quand = s === hier ? 'Hier' : 'Aujourd’hui', quoi = s.l.map(a => `${ACTIV[a.type][0].toLowerCase()} ${a.min} min`).join(', ');
    if (q.l.length) { q = { ...q, l: alleger(q.l, s), t: q.ech && !parti ? 'Prépa physique allégée' : q.t }; r.push(`${quand} : ${quoi}. Pour récupérer, ${direAllege(s)}.`); }
    else if (s === hier && !aSport(d)) r.push(`${quand} : ${quoi}. Garde bien ce jour pour récupérer.`);
    if (s === hier && s.n === 2 && aSport(d) && !parti) r.push((q.l.length ? '' : `Hier : ${s.l.map(a => `${ACTIV[a.type][0].toLowerCase()} ${a.min} min`).join(', ')}. `) + HABITUEL[j][3]);
  }
  if (parti && w < 9) { q.t = `Séance du soir, ${minutes(q)} min`; q.s = `À la maison, à la place ${{ 1: 'du foot', 2: 'du five', 3: 'de la boxe', 4: 'du jiu-jitsu' }[j]}.`; q.course = !genou && !cardio && w < 8 && j < 3; }
  if (w >= 8 && duJour.length && surcharge(d).n) r.push('Dans les deux dernières semaines, évite d’ajouter des séances : la fraîcheur compte plus.');
  return rendre(q);
}

/* ---------- Bloc « Un changement ? » de l'onglet Jour ---------- */
let saisieA = null; // formulaire ouvert, gardé ici pour survivre à un réaffichage
const NEUVE = { type: 'course', min: '20', effort: 2, vite: '5', lent: '5' };
function blocAdapte(d, q) {
  const l = activites(d), parti = absent(d), jeu = d <= JOUR_J, coche = cochees(d);
  const raisons = q.raisons.length || q.force ? `<div class="adapte" role="status"><h2>${q.force ? 'Programme prévu gardé' : 'Programme adapté'}</h2>${q.raisons.map(x => `<p>${x}</p>`).join('')}${q.course ? '<p>Tu préfères sortir ? 20 min de course, 5 min vite puis 5 min lentement, remplacent le shadow-boxing.</p>' : ''}
    ${q.force ? '<button id="readapter" class="lien" data-a="choix" data-v="">Adapter à nouveau</button>' : parti ? '' : '<button id="garder" class="lien" data-a="choix" data-v="prevu">Garder le programme prévu</button>'}${q.course ? '<button id="couru" class="lien" data-a="couru">J’ai couru 20 min</button>' : ''}</div>` : '';
  if (!jeu) return raisons;
  const manque = aSport(d) ? ['Je n’y suis pas allé', 'Finalement, j’y suis allé'] : js(d) === 6 && semaine(d) > 0 && semaine(d) < 9 && (!coche || parti) ? ['Je ne peux pas aujourd’hui', 'Finalement, je la fais'] : null;
  const suite = l.length ? seance(plus(d, 1)).raisons : [];
  return `${raisons}<div class="change"><h2>Un changement ?</h2>
    ${l.length ? `<ul class="hist">${l.map(a => `<li><span>${direActivite(a)}</span><button id="xa-${a.k.slice(11)}" class="lien" data-a="oterActivite" data-k="${a.k}" aria-label="Supprimer : ${ACTIV[a.type][0]}">Supprimer</button></li>`).join('')}</ul><p class="petit">${suite.length ? 'Le lendemain : ' + suite.map(x => x.replace(/^Hier : .*? min\. /, '')).join(' ').replace(/^./, c => c.toLowerCase()) : 'Le lendemain ne change pas.'}</p>` : ''}
    ${saisieA ? formActivite() : `<div class="choix"><button id="ajout" data-a="ajouter">${d > auj() ? 'Prévoir une activité' : 'J’ai fait autre chose'}</button>${manque ? `<button id="absent" data-a="choix" data-v="${parti ? '' : 'absent'}">${manque[+parti]}</button>` : ''}</div>`}</div>`;
}
function formActivite() {
  const a = saisieA;
  return `<form id="fa"><label class="bloc">Activité<select id="a-type">${Object.entries(ACTIV).map(([k, v]) => `<option value="${k}" ${k === a.type ? 'selected' : ''}>${v[0]}</option>`).join('')}</select></label>
    <label class="bloc">Durée en minutes<input type="text" inputmode="numeric" id="a-min" maxlength="3" value="${esc(a.min)}" required></label>
    <div id="a-inter" class="deux" ${a.type === 'fractionne' ? '' : 'hidden'}><label class="bloc">Minutes vite<input type="text" inputmode="numeric" id="a-vite" maxlength="2" value="${esc(a.vite)}"></label><label class="bloc">Minutes lentement<input type="text" inputmode="numeric" id="a-lent" maxlength="2" value="${esc(a.lent)}"></label></div>
    <div class="choix" role="group" aria-label="Effort ressenti">${Object.entries(EFFORT).map(([k, v]) => `<button type="button" id="a-e${k}" data-a="effort" data-v="${k}" aria-pressed="${+k === a.effort}">${v[0]}</button>`).join('')}</div>
    ${[0, 1, 2].some(n => ['gene', 'mal'].includes(S.genou[plus(jour, -n)])) ? '<p class="petit">Ton genou est sensible en ce moment : évite la course, préfère la marche ou la natation.</p>' : ''}
    <p id="aerr" class="petit" role="alert"></p><button class="bouton">Enregistrer</button> <button type="button" id="a-non" class="lien" data-a="fermerA">Annuler</button></form>`;
}
const esc = t => String(t).replace(/[&<>"]/g, c => `&#${c.charCodeAt(0)};`);
function enregistrerActivite() {
  const a = saisieA, m = +a.min, v = +a.vite, l = +a.lent, f = a.type === 'fractionne';
  if (!/^\d+$/.test(a.min) || m < 5 || m > 400) return 'Écris une durée entre 5 et 400 minutes.';
  if (f && !(v > 0 && l > 0 && v + l <= m)) return 'Écris les minutes vite et lentement, plus courtes que la durée totale.';
  S.activites[`${jour}/${Date.now().toString(36)}`] = `${a.type},${m},${a.effort}${f ? `,${v},${l}` : ''}`;
  saisieA = null; garder(); return '';
}
