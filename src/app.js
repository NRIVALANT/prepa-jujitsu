/* ---------- Application ---------- */
const $ = s => document.querySelector(s), CLE = 'prepa-jujitsu-v1';
const DEBUT = '2027-01-11', JOUR_J = '2027-03-13', UN_JOUR = 864e5;
const dte = s => { const [y, m, d] = s.split('-').map(Number); return new Date(y, m - 1, d, 12); };
const iso = d => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
const plus = (s, n) => { const d = dte(s); d.setDate(d.getDate() + n); return iso(d); };
const ecart = (a, b) => Math.round((dte(b) - dte(a)) / UN_JOUR);
const fr = (s, o = { weekday: 'long', day: 'numeric', month: 'long' }) => dte(s).toLocaleDateString('fr-FR', o);
const maj = s => s[0].toUpperCase() + s.slice(1);
const nb = (x, d = 1) => x.toLocaleString('fr-FR', { maximumFractionDigits: d });
const auj = () => iso(new Date());

const vide = () => ({ faits: {}, genou: {}, poids: {}, menu: {}, achats: {}, sac: {}, activites: {}, choix: {}, reglages: {}, tests: {}, charges: {} });
const DATE = /^\d{4}-\d\d-\d\d$/, OBJ = x => x && typeof x === 'object' ? x : {};
// Ne garde que des valeurs attendues : sert au chargement et à l'import
function nettoyer(x) {
  const s = vide(); x = OBJ(x);
  for (const [d, v] of Object.entries(OBJ(x.faits))) if (DATE.test(d)) { s.faits[d] = {}; for (const [k, n] of Object.entries(OBJ(v))) if (/^[a-z0-9-]+$/.test(k) && +n > 0) s.faits[d][k] = Math.min(20, Math.round(+n)); }
  for (const [d, v] of Object.entries(OBJ(x.genou))) if (DATE.test(d) && ['ok', 'gene', 'mal'].includes(v)) s.genou[d] = v;
  for (const [d, v] of Object.entries(OBJ(x.poids))) if (DATE.test(d) && +v > 40 && +v < 150) s.poids[d] = +v;
  for (const [k, v] of Object.entries(OBJ(x.menu))) if (/^\d{4}-\d\d-\d\d\/(matin|midi|gouter|soir)$/.test(k) && Object.hasOwn(RE, v)) s.menu[k] = v;
  for (const [k, v] of Object.entries(OBJ(x.achats))) if (/^\d{4}-\d\d-\d\d\/[a-z]+$/.test(k) && v) s.achats[k] = 1;
  for (const [k, v] of Object.entries(OBJ(x.sac))) if (SAC[k] && v) s.sac[k] = 1;
  for (const [k, v] of Object.entries(OBJ(x.activites))) if (/^\d{4}-\d\d-\d\d\/[a-z0-9]{1,12}$/.test(k) && typeof v === 'string' && lireActivite(v)) s.activites[k] = v;
  for (const [d, v] of Object.entries(OBJ(x.choix))) if (DATE.test(d) && ['absent', 'prevu'].includes(v)) s.choix[d] = v;
  if (['oui', 'non'].includes(OBJ(x.reglages).barre)) s.reglages.barre = x.reglages.barre;
  for (const n of ['tests', 'charges']) for (const [k, v] of Object.entries(OBJ(x[n]))) if (/^\d{4}-\d\d-\d\d\/[a-z-]{1,30}$/.test(k) && +v > 0 && +v < 1000) s[n][k] = +v;
  return s;
}
let S = vide(), memoire = true, Synchro = null; // Synchro : ajouté par la version en ligne
try { S = nettoyer(JSON.parse(localStorage.getItem(CLE) || '{}')); } catch { memoire = false; }
const garder = () => { try { localStorage.setItem(CLE, JSON.stringify(S)); } catch { memoire = false; } Synchro?.noter(); };
let jour = auj(), portions = {}, onglet = 'menus';

/* Semaine 0 = reprise, 1 à 8 = programme, 9 = compétition, 10 = après */
const semaine = d => d < DEBUT ? 0 : Math.min(10, Math.floor(ecart(DEBUT, d) / 7) + 1);
const js = d => dte(d).getDay();
const lundi = d => plus(d, -((js(d) + 6) % 7));

// Une ligne du programme pour la colonne c. Sans barre (ou sans réponse), les tractions deviennent un tirage lourd
const barre = () => S.reglages.barre === 'oui';
function ligne([ex, doses, o = {}], c = 0) {
  const v = x => Array.isArray(x) ? x[c] : x, sans = o.sans && !barre(), p = v(o.p);
  return { ex: sans ? 'tirage-lourd' : ex, dose: v(sans ? o.sans : doses), note: sans ? 'par bras, tenu 2 s' : v(o.n) || '', repos: sans ? 60 : o.r ?? 60, ...(p ? { pause: p } : {}), ...(o.a ? { apres: o.a } : {}) };
}
const lignes = (l, c) => l.map(x => ligne(x, c)).map((x, i) => ({ ...x, i })).filter(x => x.dose);

// La séance écrite d'avance ; seance(d), dans adapte.js, l'ajuste à ce qui a été noté
function prevu(d) {
  const w = semaine(d), j = js(d);
  if (d === JOUR_J) return { t: 'Championnats de France', s: 'Moins de 77 kg, à Villebon.', l: [], jourJ: true };
  if (w > 9 || d > JOUR_J) return { t: 'Récupération', s: 'La préparation est terminée. Repos, marche et sommeil.', l: [] };
  if (w === 9) { const x = SEM9[j]; return { ...x, l: lignes(x.l), ...(x.ech ? { ech: lignes(x.ech) } : {}), sac: j === 5 }; }
  const p = PLAN[j], c = COL[w];
  if (!p || !w) return { t: SPORT[0], s: 'Marche tranquille si tu en as envie.', l: [] };
  const r = { t: p.nom || SPORT[j], nom: p.nom, mot: p.mot, titre: p.titre, s: '', l: lignes(p.l, c), conseil: p.conseil || '' };
  if (p.ech) { r.ech = lignes(p.ech); r.s = w === 4 ? 'Semaine allégée, pour récupérer.' : w === 8 ? 'Moins de séries, mais toujours rapide.' : j === 6 ? 'La plus grosse séance de la semaine.' : 'Ta séance de force du haut du corps, à la place du five.'; }
  if (TESTS.dates.includes(d)) r.l.unshift({ ex: 'test', dose: 'Juste après l’échauffement', note: '', repos: 0, i: 90, jour: d });
  if (j === 1) { r.s = 'Les hanches se font quand tu veux dans la journée.'; if (w === 8) r.t = 'Foot, 45 min maximum'; }
  if (j === 3) r.s = 'Fais d’abord ces exercices, puis va à la boxe.';
  if (j === 4) { const k = JEUDI[w >= 8 ? 8 : w === 7 ? 7 : w > 3 ? 4 : 1]; r.s = 'Un exercice à faire à la fin du cours, avec un partenaire.'; r.conseil = w === 1 ? 'Un seul bloc cette semaine, à fond.' : w === 8 ? 'Un seul bloc : on allège avant les France.' : 'Chaque série à fond. Si tu récupères mal, arrête-toi après le premier bloc.'; r.tech = k; }
  if (j === 5) r.s = 'À part ça, repos.';
  return r;
}
// Séries enchaînées avec une longue pause entre les groupes : « 2 blocs de 10 x 20 s », « 3 combats de 5 x 30 s », « 4 tours de 4 exercices »
const blocs = dose => { const m = /^(\d+) (bloc|combat|tour)s? de (\d+) (?:x (\d+) s|exercices)$/.exec(dose); return m && { n: +m[1], mot: m[2], par: +m[3], s: +(m[4] || 0) }; };
const series = dose => { const b = blocs(dose); return b ? b.n * b.par : seriesSimples(dose); };
const seriesSimples = dose => +(dose.match(/^(\d+) (?:x|fois|rounds)/)?.[1] || 1);
const deuxCotes = x => /par (côté|jambe|bras)/.test(x.note);
// Étapes d'un effort chronométré : positions du gainage, moments du cardio, ou les deux côtés
function phases(x) {
  const s = duree(x.dose), P = EX[x.ex].phases;
  return P ? P.map(([n, t, fig]) => ({ n, s: t || s, fig })) : deuxCotes(x) ? [{ n: 'Premier côté', s }, { n: 'Change de côté', s }] : [{ n: '', s }];
}
function duree(dose) { if (/fois$/.test(dose)) return 60; const m = dose.match(/(\d+) (s|min)$/); return m ? m[1] * (m[2] === 'min' ? 60 : 1) : 0; }
// x.i : place d'origine dans la séance, pour que les séries cochées restent les bonnes quand la liste change
const cleIt = (x, i, e) => (e ? 'e' : 's') + (x.i ?? i) + '-' + x.ex;

/* Repas */
const nut = id => Object.entries(RE[id].i).reduce((s, [a, g]) => [s[0] + AL[a][1] * g / 100, s[1] + AL[a][2] * g / 100], [0, 0]);
function menuDu(d) {
  const base = MENUS[((Math.floor(ecart('2026-12-21', d) / 7) % 2) + 2) % 2][js(d)];
  return CRENEAUX.map(([k, nom, c], i) => ({ k, nom, c, id: S.menu[d + '/' + k] || base[i], base: base[i] }));
}
const qte = (a, g, achat) => { const u = AL[a][4]; if (u && achat) return String(Math.ceil(g / u - .01)); if (u) { const n = Math.max(.5, Math.round(g / u * 2) / 2); return nb(n) + (n > 1 ? '' : ' pièce'); } const liquide = ['soja', 'laitsl', 'coco'].includes(a); return g >= 1000 ? nb(g / 1000, 2) + (liquide ? ' l' : ' kg') : Math.round(g / 5) * 5 + (liquide ? ' ml' : ' g'); };
const jourFec = d => [5].includes(js(d)) ? 'Un quart de féculents dans l’assiette, plus de légumes.' : js(d) === 0 ? 'Un quart de féculents le midi, la moitié le soir.' : 'La moitié de l’assiette en féculents.';

/* ---------- Vues ---------- */
// « 2 x 8 » devient « 2 séries de 8 répétitions »
function direDose(dose) {
  const b = blocs(dose), pl = b?.n > 1 ? 's' : ''; if (b) return b.s ? `${b.n} ${b.mot}${pl} de ${b.par} ${b.mot === 'combat' ? 'efforts' : 'séries'} de ${b.s} secondes` : `${dose} à la suite`;
  const m = /^(\d+) x (\d+(?: à \d+)?)( s)?$/.exec(dose); if (!m) return /fois$/.test(dose) ? dose + ' 1 min' : dose;
  return `${m[1]} série${m[1] > 1 ? 's' : ''} de ${m[2]}${m[3] ? ' secondes' : ' répétitions'}`;
}
const etapes = (d, q = seance(d)) => [...(q.ech || []).map((x, i) => [x, i, 1]), ...q.l.map((x, i) => [x, i, 0])].map(([x, i, e]) => { const k = cleIt(x, i, e), n = series(x.dose); return { x, e, k, n, f: Math.min(n, S.faits[d]?.[k] || 0) }; });
const ligneEx = ({ x, k, n, f }) => `<li class="ligne ${f >= n ? 'fini' : ''}"><a href="#ex-${x.ex}">${fixe(EX[x.ex].fig, 1, '')}<span><strong>${EX[x.ex].n}</strong><small>${direDose(x.dose)}${x.note ? ', ' + x.note : ''}</small></span></a>
  <button id="p-${k}" class="pt" data-a="cocher" data-k="${k}" data-n="${n}" aria-pressed="${f >= n}" aria-label="${EX[x.ex].n} : fait">${f >= n ? '✓' : ''}</button></li>`;

// La même bande de jours sert aux séances et aux repas
function bande(mot) {
  const l = lundi(jour), f = plus(l, 6), o = { day: 'numeric', month: 'long' };
  return `<div class="jours"><button id="av" data-a="jour" data-n="-7" aria-label="Semaine précédente">‹</button><span>${l === lundi(auj()) ? 'Cette semaine' : `Du ${fr(l, l.slice(0, 7) === f.slice(0, 7) ? { day: 'numeric' } : o)} au ${fr(f, o)}`}</span><button id="ap" data-a="jour" data-n="7" aria-label="Semaine suivante">›</button></div>
  <div class="bande" role="group" aria-label="Jours">${Array.from({ length: 7 }, (_, i) => plus(l, i)).map(d => `<button id="b-${js(d)}" data-a="aller" data-d="${d}" class="${d === auj() ? 'ici' : ''}${mot && seanceNotee(d) && d <= auj() ? ' fait' : ''}" aria-pressed="${d === jour}" aria-label="${fr(d)}${mot ? ', ' + court(d) : ''}"><span>${maj(fr(d, { weekday: 'short' }).slice(0, 3))}</span><b>${dte(d).getDate()}</b>${mot ? `<small>${court(d)}</small>` : ''}</button>`).join('')}</div>`;
}
const quand = d => d === auj() ? 'Aujourd’hui' : d === plus(auj(), 1) ? 'Demain' : d === plus(auj(), -1) ? 'Hier' : maj(fr(d));

const choixBarre = q => !q.l.some(x => ['tractions', 'tirage-lourd', 'contraste'].includes(x.ex)) ? '' : `<div class="choix" role="group" aria-label="Barre de traction">${[['oui', 'J’ai une barre de traction'], ['non', 'Je n’en ai pas']].map(([v, t]) => `<button id="barre-${v}" data-a="barre" data-v="${v}" aria-pressed="${S.reglages.barre === v}">${t}</button>`).join('')}</div>${S.reglages.barre ? '' : '<p class="petit">Tant que tu n’as pas répondu, la séance est prévue sans barre.</p>'}`;
// Case où noter un résultat, gardé à chaque frappe
const champ = (n, k, nom, indice = '') => `<input type="text" inputmode="decimal" maxlength="5" autocomplete="off" id="c-${n}-${k.replace('/', '-')}" data-m="${n}" data-k="${k}" aria-label="${nom}" placeholder="${indice}" value="${S[n][k] ? nb(S[n][k]) : ''}">`;
const testsDe = d => TESTS.l.filter(([k]) => k !== 'tractions' || S.reglages.barre !== 'non').map(([k, n]) => `<label class="bloc">${n}${champ('tests', d + '/' + k, n)}</label>`).join('');
function mesure(ex) { // poids du sac ou nombre de tractions, avec la dernière valeur en rappel
  const m = EX[ex].mes; if (!m) return '';
  const avant = Object.keys(S.charges).filter(k => k.endsWith('/' + ex) && k.slice(0, 10) < jour).sort().pop();
  return `<label class="bloc">${m}${champ('charges', jour + '/' + ex, m, avant ? 'Dernière fois : ' + nb(S.charges[avant]) : '')}</label>`;
}

function vueJour() {
  const d = jour, w = semaine(d), q = seance(d), r = ecart(auj(), JOUR_J), L = etapes(d, q), A = activites(d), tot = L.reduce((s, x) => s + x.n, 0), fait = L.reduce((s, x) => s + x.f, 0);
  const premier = q.l.find(x => EX[x.ex].fig)?.ex || (q.jourJ || js(d) === 4 ? 'uchikomi' : js(d) === 3 ? 'shadow' : 'mob-hanches'), sport = aSport(d), parti = absent(d), apres = d > JOUR_J;
  const liste = e => `<ul class="liste">${L.filter(x => !!x.e === e).map(ligneEx).join('')}</ul>`;
  const bouton = (id, a, v, t) => `<button id="${id}" class="lien" data-a="${a}" data-v="${v}">${t}</button>`;
  const suite = A.length && !apres ? seance(plus(d, 1)).raisons.filter(x => /^Hier|^Tu t’es/.test(x)) : [];
  return `<section class="tapis"><div class="large">${bande(1)}<div class="duo"><div>
    <p class="chapo">${quand(d)}</p><h1>${q.t}</h1><p class="chapo">${q.s}</p>
    ${tot ? fait ? `<div class="jauge" role="img" aria-label="${fait} séries faites sur ${tot}"><i style="width:${fait / tot * 100}%"></i></div>` : '' : ''}
    ${tot ? fait === tot ? '<p><b>Séance terminée, bien joué.</b></p>' : `<a class="bouton grandb" id="go" href="#faire">${fait ? 'Continuer' : 'Commencer'}</a>` : ''}
    ${saisieA || q.jourJ || apres ? '' : `<div class="actions">${sport && !parti && !A.length ? bouton('modif', 'activite', '', d > auj() ? 'Changer l’activité' : 'J’ai fait autre chose') + bouton('absent', 'choix', 'absent', 'Je n’y vais pas')
      : bouton('modif', 'activite', '', 'Ajouter une activité') + (sport && parti && !A.length ? bouton('absent', 'choix', '', 'Finalement, j’y vais') : '') + (!sport && parti ? bouton('absent', 'choix', '', 'Finalement, je la fais') : !sport && tot && !fait && !q.force && w < 9 && js(d) !== 0 ? bouton('absent', 'choix', 'absent', 'Pas aujourd’hui') : '') + (w === 0 && !tot && !parti && !A.length ? bouton('garder', 'choix', 'prevu', 'Faire une séance quand même') : '')}</div>`}</div>
    <div class="grand">${animation(EX[premier].fig, EX[premier].n)}</div></div></div></section>
  <div class="large corps">
    ${saisieA ? `<h2>${saisieA.k ? 'Modifier l’activité' : 'Ton activité'}</h2>${formActivite()}` : ''}
    ${A.length && !saisieA ? `<h2>${d > auj() ? 'Prévu par toi' : 'Ce que tu as fait'}</h2><ul class="hist">${A.map(a => `<li><span>${direActivite(a)}</span><button id="xa-${a.k.slice(11)}" class="lien" data-a="activite" data-v="${a.k}" aria-label="Modifier : ${esc(a.nom)}">Modifier</button></li>`).join('')}</ul>${suite.length ? `<p class="petit">Le lendemain sera allégé pour récupérer.</p>` : ''}` : ''}
    ${q.force && w ? `<p class="alerte">Tu as gardé la séance complète. ${bouton('readapter', 'choix', '', 'L’alléger')}</p>` : q.raisons.length ? `<p class="alerte" role="status">${q.raisons.join(' ')} ${L.length ? bouton('garder', 'choix', 'prevu', 'Garder la séance complète') : ''}</p>` : ''}
    ${q.ech ? `<h2>Échauffement</h2>${liste(true)}` : ''}
    ${q.l.length ? `<h2>${q.titre && !q.soir ? q.titre : q.soir && !q.ech ? 'Pour compléter' : 'Exercices'}</h2>${q.conseil ? `<p>${q.conseil}</p>` : ''}${choixBarre(q)}${liste(false)}` : ''}
    ${q.tech ? `<h2>Pendant le cours</h2><p><b>${q.tech[0]}.</b> ${maj(q.tech[1])}.</p>` : ''}
    ${q.jourJ ? `<h2>Déroulé de la journée</h2><dl class="deroule">${JOURJ.map(([a, b]) => `<dt>${a}</dt><dd>${b}</dd>`).join('')}</dl>
    <h2>En combat</h2><ol class="combat"><li><b>Marque à distance.</b> Une ou deux frappes, puis sors de l’axe avant la saisie. Les coups de poing directs à la tête sont sanctionnés.</li><li><b>Choisis la saisie.</b> Juste après une frappe, jamais en reculant.</li><li><b>Sors vite du sol.</b> Une immobilisation de moins de 10 s ne donne aucun point : bouge dès la première seconde.</li><li><b>Évite les fautes.</b> Chaque faute mineure donne 1 point à l’adversaire.</li></ol>` : ''}
    ${q.sac || q.jourJ ? `<h2>Ton sac</h2><ul class="coches">${SAC.map((t, i) => `<li><label><input type="checkbox" id="sac-${i}" data-a="sac" data-i="${i}" ${S.sac[i] ? 'checked' : ''}> ${t}</label></li>`).join('')}</ul>` : ''}
    ${r > 0 ? `<p class="petit compte">${r} jour${r > 1 ? 's' : ''} avant les France.</p>` : ''}
  </div>`;
}

/* ---------- Séance guidée : un exercice à la fois ---------- */
let guide = null, chrono = null; // guide : place dans la séance ; chrono : effort ou repos en cours
const direSerie = (dose, f, n) => { const b = blocs(dose), un = b && { bloc: 'série', combat: 'effort', tour: 'exercice' }[b.mot]; return b ? maj(`${b.n > 1 || b.mot !== 'bloc' ? `${b.mot} ${Math.floor(f / b.par) + 1} sur ${b.n}, ` : ''}${un} ${f % b.par + 1} sur ${b.par}`) : `Série ${f + 1} sur ${n}`; };
// Dans le bloc contraste, chaque « série » est un exercice différent
const duTour = (dose, f) => { const b = blocs(dose); if (b?.mot !== 'tour') return null; const i = f % b.par; return TOUR[i === 3 && !barre() ? 4 : i]; };
const temps = s => Math.floor(s / 60) + ':' + String(s % 60).padStart(2, '0');
const reste = () => Math.max(0, Math.ceil((chrono.fin - Date.now()) / 1000));
function vueFaire() {
  const L = etapes(jour);
  if (guide === null || guide >= L.length) guide = L.findIndex(x => x.f < x.n);
  if (guide < 0) return `<section class="tapis plein"><div class="large centre"><h1>Séance terminée</h1><p class="chapo">Bien joué. Bois, mange, récupère.</p><a class="bouton grandb" href="#jour">Retour</a></div></section>`;
  const { x, e, n, f } = L[guide], b = blocs(x.dose), s = duree(x.dose), fini = f >= n, T = fini ? null : duTour(x.dose, f), ex = T ? T[0] : x.ex, E = EX[ex], P = chrono?.ph?.[chrono.k], fig = P?.fig || E.fig, note = T ? T[2] : x.note, m = /^\d+ x (\d+(?: à \d+)?)$/.exec(x.dose), suivant = L[guide + 1];
  const but = T ? T[1] : m ? `${m[1]} répétitions` : s ? (s >= 60 ? s / 60 + ' min' : s + ' secondes') : direDose(x.dose), pret = chrono?.type === 'pret', repos = chrono?.type === 'repos' || pret;
  return `<section class="tapis plein"><div class="large guide"><div class="haut"><a class="retour" href="#jour">Quitter</a><span>${e ? 'Échauffement' : 'Exercice'} ${guide + 1} sur ${L.length}</span></div>
    <div class="jauge" aria-hidden="true"><i style="width:${L.reduce((a, y) => a + y.f, 0) / L.reduce((a, y) => a + y.n, 0) * 100}%"></i></div>
    <div class="duo">${fig ? `<div class="grand">${animation(fig, E.n)}</div>` : ''}<div>
    <h1>${pret ? 'Prépare-toi' : repos ? 'Repos' : E.n}</h1>
    ${chrono ? `<p id="gros" role="timer">${temps(reste())}</p>${P?.n ? `<p id="cote" class="but">${P.n}</p>` : ''}${repos ? `<p class="chapo">Ensuite : ${E.n.toLowerCase()}. ${direSerie(x.dose, f, n)}</p>` : blocs(x.dose) ? `<p class="chapo">${direSerie(x.dose, f, n)}</p>` : ''}
      <button id="passer" class="bouton grandb" data-a="passer">${pret ? 'Commencer tout de suite' : repos ? 'Passer le repos' : 'Arrêter'}</button>`
    : `<p class="but">${but}${note ? `<small>${note}</small>` : ''}</p>${n > 1 ? `<p class="chapo">${fini ? 'Fait' : direSerie(x.dose, f, n)}</p>` : ''}
      ${fini ? '' : s ? `<button id="lancer" class="bouton grandb" data-a="lancer">Démarrer</button><button id="valider" class="lien" data-a="${blocs(x.dose) ? 'blocfait' : 'valider'}">${b?.n > 1 ? `Ce ${b.mot} est déjà fait` : 'C’est déjà fait'}</button>` : `<button id="valider" class="bouton grandb" data-a="valider">${n > 1 && !b ? 'Série terminée' : 'C’est fait'}</button>`}${x.ex === 'test' ? testsDe(x.jour) : mesure(ex)}`}
    <div class="actions">${guide ? '<button id="g-av" class="lien" data-a="etape" data-n="-1">Précédent</button>' : ''}${suivant ? `<button id="g-ap" class="lien" data-a="etape" data-n="1">Exercice suivant</button>` : fini ? '<button id="g-fin" class="lien" data-a="finir">Terminer</button>' : ''}</div></div></div></div></section>
    <div class="large corps"><h2>Comment faire</h2><ol class="etapes">${E.how.map(t => `<li>${t}</li>`).join('')}</ol><p><b>À éviter.</b> ${E.err}</p></div>`;
}
function valider(bloc) { // bloc : coche d'un coup la fin du bloc en cours
  const L = etapes(jour), c = L[guide]; if (!c) return;
  const b = blocs(c.x.dose), f = bloc && b ? (Math.floor(c.f / b.par) + 1) * b.par : c.f + 1; (S.faits[jour] ??= {})[c.k] = Math.min(c.n, f); chrono = null; garder();
  if (f < c.n) { const p = b && f % b.par === 0 ? c.x.pause : c.x.repos; if (p) lancerChrono('repos', p); return; }
  const i = L.findIndex((x, i) => i > guide && x.f < x.n); guide = i < 0 ? null : i; // null : reprend un exercice sauté, ou termine
  if (i > 0 && c.x.apres) lancerChrono('repos', c.x.apres);
}
function lancerChrono(type, s, ph) {
  try { son ??= new AudioContext(); son.resume(); } catch {}
  chrono = { type, s, fin: Date.now() + s * 1000, ph, k: 0 };
}
const lancerEffort = x => { const ph = phases(x); lancerChrono('effort', ph.reduce((t, p) => t + p.s, 0), ph); };
function battre() {
  if (!chrono) return;
  const r = reste(), g = $('#gros'); if (g) g.textContent = temps(r);
  if (r && chrono.ph) { // étape suivante de l'effort
    let k = 0, t = chrono.s - r; while (k < chrono.ph.length - 1 && t >= chrono.ph[k].s) t -= chrono.ph[k++].s;
    if (k !== chrono.k) { const f = chrono.ph[k].fig !== chrono.ph[chrono.k].fig; chrono.k = k; bip(1); if (f) dessiner(); else if ($('#cote')) $('#cote').textContent = chrono.ph[k].n; }
  }
  if (r) return;
  bip(); const c = etapes(jour)[guide], b = c && blocs(c.x.dose);
  if (chrono.type === 'effort') valider();
  else if (b?.s && (chrono.type === 'pret' || c.f % b.par)) lancerEffort(c.x); // dans un bloc, tout s'enchaîne sans toucher l'écran
  else chrono = null;
  dessiner();
}
setInterval(battre, 250);
let veille = null; // garde l'écran allumé pendant la séance guidée, si le téléphone le permet
async function ecranAllume(oui) { try { if (oui && !veille) { veille = await navigator.wakeLock.request('screen'); veille.addEventListener('release', () => { veille = null; }); } else if (!oui && veille) await veille.release(); } catch {} }

const repasDu = (d, change) => `<ul class="repas">${menuDu(d).map(m => `<li><a href="#re-${m.id}">${photo(m.id)}</a><div><small>${m.nom}</small><a class="titre" href="#re-${m.id}">${RE[m.id].n}</a>${change ? `<button id="ch-${d}-${m.k}" class="lien" data-a="changer" data-d="${d}" data-c="${m.k}">Changer</button>` : ''}</div></li>`).join('')}</ul>`;

function vueEx(k) {
  const e = EX[k];
  return `<section class="tapis"><div class="large duo"><div><a class="retour" href="#jour">Retour à la séance</a><h1>${e.n}</h1><p class="chapo">${e.mat}</p></div>${e.fig ? `<div class="grand">${animation(e.fig, e.n)}</div>` : ''}</div></section>
  <div class="large corps"><h2>Comment faire</h2><ol class="etapes">${e.how.map(x => `<li>${x}</li>`).join('')}</ol><p><b>À éviter.</b> ${e.err}</p></div>`;
}
function vueRepas() {
  const l = lundi(jour);
  let c = '';
  if (onglet === 'menus') { const t = menuDu(jour).reduce((s, m) => { const n = nut(m.id); return [s[0] + n[0], s[1] + n[1]]; }, [0, 0]);
    c = jour === JOUR_J ? '<h2>Jour des France</h2><p>Petit-déjeuner léger si le poids le permet, puis pain, banane et eau après la pesée. Un vrai repas après le dernier combat.</p>'
      : `<h2>${quand(jour)}</h2><p>${jourFec(jour)}${surcharge(jour).n && semaine(jour) < 8 ? ' Tu as beaucoup bougé : ajoute une portion de féculents ce soir et bois davantage.' : ''}</p>${repasDu(jour, 1)}<p class="petit">Environ ${Math.round(t[1])} g de protéines et ${nb(Math.round(t[0] / 50) * 50, 0)} kcal sur la journée.</p>`; }
  if (onglet === 'recettes') c = [['plat', 'Midi et soir'], ['matin', 'Matin'], ['gouter', 'Goûter']].map(([t, n]) => `<h2>${n}</h2><ul class="grille plats">${Object.entries(RE).filter(([, r]) => r.c === t).map(([k, r]) => `<li><a href="#re-${k}">${photo(k)}<strong>${r.n}</strong><span>${r.m} min, ${Math.round(nut(k)[1])} g de protéines</span></a></li>`).join('')}</ul>`).join('');
  if (onglet === 'courses') { const { rayons, texte, total } = courses(l), P2 = portions.courses || 1;
    c = `<div class="barre"><span>Pour</span>${pas('courses', P2, P2 > 1 ? 'personnes' : 'personne')}<button id="copie" class="bouton" data-a="copier">Copier la liste</button></div><p class="total">Environ <b>${nb(Math.round(total), 0)} €</b> pour la semaine${P2 > 1 ? `, soit ${nb(Math.round(total / P2), 0)} € par personne` : ''}</p><p class="petit">Estimation avec des prix E.Leclerc relevés en 2026, à la quantité utilisée. En caisse à Paridis, compte un peu plus : les paquets s’achètent entiers. Poissons, brocoli, haricots verts et épinards sont comptés surgelés.</p><div class="rayons">${rayons.map(([r, x]) => `<section><h2>${r}</h2><ul class="coches">${x.map(([a, g]) => `<li><label><input type="checkbox" id="a-${a}" data-a="achat" data-k="${l}/${a}" ${S.achats[l + '/' + a] ? 'checked' : ''}> <span>${AL[a][0].replace(/, (poids cru|égoutté)/, '')}</span> <b>${qte(a, g, 1)}</b><i>${euros(cout(a, g))}</i></label></li>`).join('')}</ul></section>`).join('')}</div><textarea id="texte" class="cache" readonly aria-label="Liste de courses en texte">${texte}</textarea>`; }
  return `<section class="tapis bas"><div class="large"><h1>Repas</h1><div class="choix">${[['menus', 'Menu du jour'], ['courses', 'Courses'], ['recettes', 'Recettes']].map(([k, n]) => `<button id="o-${k}" data-a="onglet" data-o="${k}" aria-pressed="${k === onglet}">${n}</button>`).join('')}</div>${onglet === 'recettes' ? '' : bande()}</div></section><div class="large">${c}</div>`;
}
const pas = (k, n, u) => `<span class="pas"><button id="m-${k}" data-a="portion" data-k="${k}" data-n="-1" aria-label="Moins" ${n < 2 ? 'disabled' : ''}>−</button><b>${n} ${u}</b><button id="q-${k}" data-a="portion" data-k="${k}" data-n="1" aria-label="Plus">+</button></span>`;
const cout = (a, g) => { const u = AL[a][4]; return (u ? Math.ceil(g / u - .01) * u : g) / 1000 * PRIX[a]; };
const euros = x => Math.max(.05, x).toLocaleString('fr-FR', { style: 'currency', currency: 'EUR' });
function courses(l) {
  const s = {}, p = portions.courses || 1;
  for (let i = 0; i < 7; i++) if (plus(l, i) !== JOUR_J) menuDu(plus(l, i)).forEach(m => Object.entries(RE[m.id].i).forEach(([a, g]) => s[a] = (s[a] || 0) + g * p));
  const rayons = ['Fruits et légumes', 'Viande et poisson', 'Frais', 'Surgelés', 'Épicerie'].map(r => [r, Object.entries(s).filter(([a]) => AL[a][3] === r)]).filter(r => r[1].length);
  const total = Object.entries(s).reduce((t, [a, g]) => t + cout(a, g), 0);
  return { rayons, total, texte: rayons.map(([r, x]) => r + '\n' + x.map(([a, g]) => `- ${AL[a][0].replace(/, (poids cru|égoutté)/, '')} : ${qte(a, g, 1)}`).join('\n')).join('\n\n') + `\n\nEnviron ${nb(Math.round(total), 0)} €` };
}
function vueRe(k) {
  const r = RE[k], n = portions[k] || r.base || 1, [c, p] = nut(k);
  return `<section class="tapis"><div class="large duo"><div><a class="retour" href="#repas">Retour aux repas</a><h1>${r.n}</h1><p class="chapo">${r.m} min. Par portion, environ ${Math.round(p)} g de protéines et ${Math.round(c / 10) * 10} kcal.</p>${pas(k, n, n > 1 ? 'portions' : 'portion')}</div><div class="grand">${photo(k, r.n)}</div></div></section>
  <div class="large cols inverse"><div><h2>Préparation</h2><ol class="etapes">${r.s.map(x => `<li>${x}</li>`).join('')}</ol><h2>Conservation</h2><p>${r.k}</p></div>
  <aside><h2>Ingrédients</h2><ul class="ingr">${Object.entries(r.i).map(([a, g]) => `<li><span>${AL[a][0]}</span><b>${qte(a, g * n)}</b></li>`).join('')}</ul></aside></div>`;
}
function vueSuivi() {
  const P1 = Object.entries(S.poids).sort((a, b) => a[0] < b[0] ? -1 : 1), d3 = P1.slice(-3), moy = d3.length ? d3.reduce((s, x) => s + x[1], 0) / d3.length : 0;
  const msg = !P1.length ? 'Note ton poids 3 matins par semaine, à jeun. La moyenne compte plus qu’une pesée isolée.' : moy >= 77 ? 'Tu es au-dessus de la limite. Retire le supplément de 200 à 300 kcal, sans sauna ni privation d’eau.' : moy > 76.3 ? 'Au-dessus de 76,3 kg : retire le supplément de 200 à 300 kcal, par exemple en réduisant le goûter.' : moy < 75.8 ? 'Garde le supplément de 200 à 300 kcal par jour, jusqu’à 76 kg.' : 'Tu es dans la cible. Stabilise.';
  const jf = Object.entries(S.faits).filter(([, v]) => Object.keys(v).length).map(x => x[0]).sort().reverse();
  return `<section class="tapis bas"><div class="large"><h1>${moy ? nb(moy) + ' kg de moyenne' : 'Suivi'}</h1><p class="chapo">${msg}</p>
  <form id="fp" class="barre"><label>Date <input type="date" id="pd" value="${auj()}" max="${auj()}" required></label><label>Poids en kg <input type="text" inputmode="decimal" id="pk" placeholder="75,2" required></label><button class="bouton">Enregistrer</button></form><p id="perr" class="petit" role="alert"></p></div></section>
  <div class="large cols"><div><h2>Courbe de poids</h2>${P1.length ? courbe(P1) + `<ul class="hist">${P1.slice().reverse().slice(0, 12).map(([d, k]) => `<li><span>${maj(fr(d, { weekday: 'short', day: 'numeric', month: 'short' }))}</span><b>${nb(k)} kg</b><button id="x-${d}" class="lien" data-a="oter" data-d="${d}" aria-label="Supprimer la pesée du ${fr(d)}">Supprimer</button></li>`).join('')}</ul>` : '<p>La courbe apparaît à la première pesée, avec la limite de 77 kg.</p>'}</div>
  <aside><h2>Séances</h2><p>${jf.length ? `${jf.length} ${jf.length > 1 ? 'jours' : 'jour'} d’entraînement noté${jf.length > 1 ? 's' : ''}. Dernier : ${fr(jf[0])}.` : 'Tes séances terminées s’ajoutent ici.'}</p>
  ${vueTests()}${listeActivites()}
  ${Synchro ? Synchro.vue() : ''}<details><summary>Copier le suivi à la main</summary><p>Copie-le ici, puis colle-le sur l’autre appareil.</p><button id="exp" class="bouton" data-a="exporter">Copier mon suivi</button>
  <label class="bloc">Suivi à coller<textarea id="imp" rows="3"></textarea></label><button id="impb" class="bouton" data-a="importer">Remplacer le suivi de cet appareil</button><p id="etat" class="petit" role="status">${memoire ? '' : 'Ce navigateur ne garde pas les données : ton suivi disparaîtra à la fermeture.'}</p></details></aside></div>`;
}
function vueTests() {
  const jourT = d => fr(d, { day: 'numeric', month: 'short' });
  return `<h2>Tests</h2><p>Trois samedis, juste après l’échauffement.</p><table class="tests"><thead><tr><th></th>${TESTS.dates.map(d => `<th scope="col">${jourT(d)}</th>`).join('')}</tr></thead><tbody>${TESTS.l.map(([k, n]) => `<tr><th scope="row">${n}</th>${TESTS.dates.map(d => `<td>${champ('tests', d + '/' + k, `${n}, ${jourT(d)}`)}</td>`).join('')}</tr>`).join('')}</tbody></table>`;
}
function listeActivites() {
  const l = Object.keys(S.activites).sort().reverse().slice(0, 8);
  return l.length ? `<h2>Activités ajoutées</h2><p>${l.map(k => `${maj(fr(k.slice(0, 10), { day: 'numeric', month: 'long' }))} : ${direActivite(lireActivite(S.activites[k])).toLowerCase()}`).join('<br>')}</p>` : '';
}
function courbe(p) {
  const v = p.map(x => x[1]), lo = Math.min(74, ...v) - .5, hi = Math.max(77, ...v) + .5, n = Math.max(1, ecart(p[0][0], p.at(-1)[0])), X = d => p.length < 2 ? 330 : 44 + ecart(p[0][0], d) / n * 540, Y = k => 210 - (k - lo) / (hi - lo) * 190;
  const rep = (k, t, c) => `<path d="M44 ${Y(k)}H600" stroke="${c}" stroke-width="2" stroke-dasharray="3 5"/><text x="48" y="${Y(k) - 6}">${t}</text>`;
  return `<svg class="courbe" viewBox="0 0 610 240" role="img" aria-label="Poids de ${nb(v[0])} à ${nb(v.at(-1))} kg">${rep(77, 'Limite 77 kg', 'var(--ink)')}${rep(76, 'Cible 76 kg', 'var(--doux)')}<path d="M${p.map(([d, k]) => X(d).toFixed(1) + ' ' + Y(k).toFixed(1)).join('L')}" fill="none" stroke="var(--fort)" stroke-width="3" stroke-linejoin="round"/>${p.map(([d, k]) => `<circle cx="${X(d)}" cy="${Y(k)}" r="5" fill="var(--fort)"><title>${fr(d)} : ${nb(k)} kg</title></circle>`).join('')}<text x="44" y="234">${fr(p[0][0], { day: 'numeric', month: 'short' })}</text>${p.length > 1 ? `<text x="600" y="234" text-anchor="end">${fr(p.at(-1)[0], { day: 'numeric', month: 'short' })}</text>` : ''}</svg>`;
}

/* ---------- Navigation, animation ---------- */
const NAV = [['jour', 'Séances'], ['repas', 'Repas'], ['suivi', 'Suivi']];
const VUES = { jour: vueJour, faire: vueFaire, repas: vueRepas, suivi: vueSuivi };
let origine = 'jour', place = 0, courante = ''; // page et hauteur à retrouver en quittant une fiche
function dessiner(haut) {
  const h = location.hash.slice(1) || 'jour', id = h.slice(3), ex = h.startsWith('ex-') && Object.hasOwn(EX, id), re = h.startsWith('re-') && Object.hasOwn(RE, id);
  const v = ex ? 'jour' : re ? 'repas' : Object.hasOwn(VUES, h) ? h : 'jour', onglet1 = v === 'faire' ? 'jour' : v, foc = document.activeElement?.id;
  if (v !== 'faire') { guide = chrono = null; }
  ecranAllume(v === 'faire');
  $('main').innerHTML = ex ? vueEx(id) : re ? vueRe(id) : VUES[v]();
  $('nav').innerHTML = NAV.map(([k, n]) => `<a href="#${k}" ${k === onglet1 ? 'aria-current="page"' : ''}>${n}</a>`).join('');
  document.title = (ex ? EX[id].n : re ? RE[id].n : NAV.find(x => x[0] === onglet1)[1]) + ' - Prépa jujitsu';
  if (haut) { const fiche = /^(ex|re)-/; scrollTo(0, fiche.test(courante) && h === origine ? place : 0); if (!fiche.test(h)) origine = h; courante = h; } else if (foc) document.getElementById(foc)?.focus({ preventScroll: true });
  animer();
}
let son = null;
function bip(court) { try { (court ? [0] : [0, .22, .44]).forEach(x => { const o = son.createOscillator(), g = son.createGain(); o.frequency.value = 880; g.gain.value = .25; o.connect(g).connect(son.destination); o.start(son.currentTime + x); o.stop(son.currentTime + x + .13); }); } catch {} try { navigator.vibrate?.([200, 100, 200]); } catch {} }
async function copier(t, b, zone) { try { await navigator.clipboard.writeText(t); b.textContent = 'Copié'; } catch { const z = $(zone); z.classList.remove('cache'); z.value = t; z.focus(); z.select(); b.textContent = 'Sélectionné : fais Copier'; } }
const ACT = {
  jour: b => { jour = plus(jour, +b.dataset.n); saisieA = null; }, auj: () => { jour = auj(); saisieA = null; },
  aller: b => { jour = b.dataset.d; saisieA = null; },
  cocher: b => { const { k, n } = b.dataset, f = S.faits[jour] ??= {}; if (f[k] >= +n) delete f[k]; else f[k] = +n; if (!Object.keys(f).length) delete S.faits[jour]; garder(); },
  valider: () => { try { son ??= new AudioContext(); son.resume(); } catch {} valider(); }, blocfait: () => valider(true), passer: () => { const c = etapes(jour)[guide], b = c && blocs(c.x.dose); if (b?.s && chrono?.type !== 'effort' && (chrono?.type === 'pret' || c.f % b.par)) lancerEffort(c.x); else chrono = null; }, etape: b => { guide += +b.dataset.n; chrono = null; }, finir: () => { guide = null; },
  lancer: () => { const { x } = etapes(jour)[guide]; if (blocs(x.dose)) lancerChrono('pret', 10); else lancerEffort(x); },
  onglet: b => { onglet = b.dataset.o; },
  portion: b => { const k = b.dataset.k; portions[k] = Math.max(1, Math.min(12, (portions[k] || RE[k]?.base || 1) + +b.dataset.n)); },
  changer: b => { const { d, c } = b.dataset, m = menuDu(d).find(x => x.k === c), l = Object.keys(RE).filter(k => RE[k].c === m.c && RE[k].f === RE[m.base].f), n = l[(l.indexOf(m.id) + 1) % l.length]; if (n === m.base) delete S.menu[d + '/' + c]; else S.menu[d + '/' + c] = n; garder(); },
  achat: b => { if (b.checked) S.achats[b.dataset.k] = 1; else delete S.achats[b.dataset.k]; garder(); return false; },
  sac: b => { if (b.checked) S.sac[b.dataset.i] = 1; else delete S.sac[b.dataset.i]; garder(); return false; },
  copier: b => { copier($('#texte').value, b, '#texte'); return false; }, exporter: b => { copier(JSON.stringify(S), b, '#imp'); return false; },
  importer: () => { let x; try { x = JSON.parse($('#imp').value); if (!x || !x.faits || !x.poids) throw 0; } catch { $('#etat').textContent = 'Ce texte n’est pas un suivi. Copie-le en entier depuis l’autre appareil.'; return false; } S = nettoyer(x); garder(); dessiner(); $('#etat').textContent = 'Suivi remplacé.'; return false; },
  activite: b => { ouvrirActivite(b.dataset.v); }, fermerA: () => { saisieA = null; }, effort: b => { saisieA.effort = +b.dataset.v; }, place: b => { saisieA.place = !!b.dataset.v; },
  barre: b => { S.reglages.barre = b.dataset.v; garder(); },
  choix: b => { if (b.dataset.v) S.choix[jour] = b.dataset.v; else delete S.choix[jour]; garder(); },
  oterActivite: () => { delete S.activites[saisieA.k]; if (absent(jour) && !activites(jour).length) delete S.choix[jour]; saisieA = null; garder(); },
  oter: b => { delete S.poids[b.dataset.d]; garder(); },
};
document.addEventListener('click', e => { const b = e.target.closest('[data-a]'); if (b && ACT[b.dataset.a](b) !== false) dessiner(); });
// Le formulaire d'activité vit dans saisieA : chaque frappe y est recopiée
const noterSaisie = e => {
  const k = { 'a-nom': 'nom', 'a-min': 'min', 'a-vite': 'vite', 'a-lent': 'lent' }[e.target.id]; if (!k || !saisieA) return;
  saisieA[k] = e.target.value.trim(); if (k !== 'nom') return;
  for (const [c, v] of Object.entries(lireTexte(saisieA.nom))) { saisieA[c] = v; $('#a-' + c).value = v; }
  const t = typeDe(saisieA.nom); $('#a-inter').hidden = t !== 'course'; if ($('#a-place')) $('#a-place').hidden = t === HABITUEL[js(jour)][0];
};
document.addEventListener('input', noterSaisie);
document.addEventListener('input', e => {
  const { m, k } = e.target.dataset; if (!m) return;
  const v = parseFloat(e.target.value.replace(',', '.')); if (v > 0 && v < 1000) S[m][k] = v; else delete S[m][k];
  garder();
});
document.addEventListener('submit', e => { e.preventDefault(); if (e.target.id === 'fa') { const m = enregistrerActivite(); if (m) $('#aerr').textContent = m; else { document.activeElement?.blur(); dessiner(); } return; } if (e.target.id !== 'fp') return; const d = $('#pd').value, k = parseFloat($('#pk').value.replace(',', '.')); if (!DATE.test(d) || !(k > 40 && k < 150)) { $('#perr').textContent = 'Écris un poids en kilos, par exemple 75,2.'; return; } S.poids[d] = Math.round(k * 10) / 10; garder(); dessiner(); });
addEventListener('scroll', () => { if (courante === origine && (location.hash.slice(1) || 'jour') === courante) place = scrollY; }, { passive: true });
addEventListener('hashchange', () => dessiner(true));
history.scrollRestoration = 'manual';
dessiner(true);
