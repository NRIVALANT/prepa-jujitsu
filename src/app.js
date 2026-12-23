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

const vide = () => ({ faits: {}, genou: {}, poids: {}, menu: {}, achats: {}, sac: {}, activites: {}, choix: {} });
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
  return s;
}
let S = vide(), memoire = true, Synchro = null; // Synchro : ajouté par la version en ligne
try { S = nettoyer(JSON.parse(localStorage.getItem(CLE) || '{}')); } catch { memoire = false; }
const garder = () => { try { localStorage.setItem(CLE, JSON.stringify(S)); } catch { memoire = false; } Synchro?.noter(); };
let jour = auj(), filtre = 'Tous', portions = {}, onglet = 'menus', semaineVue = null;

/* Semaine 0 = reprise, 1 à 8 = programme, 9 = compétition, 10 = après */
const semaine = d => d < DEBUT ? 0 : Math.min(10, Math.floor(ecart(DEBUT, d) / 7) + 1);
const js = d => dte(d).getDay();
const lundi = d => plus(d, -((js(d) + 6) % 7));
const nomSem = w => w === 0 ? 'Reprise en douceur' : w === 9 ? 'Fraîcheur et compétition' : w > 9 ? 'Préparation terminée' : BLOCS[w < 4 ? 0 : w < 7 ? 1 : 2].nom;

// La séance écrite d'avance ; seance(d), dans adapte.js, l'ajuste à ce qui a été noté
function prevu(d, g = S.genou[d]) {
  const w = semaine(d), j = js(d), it = ([ex, dose, note], repos = 60) => ({ ex, dose, note: note || '', repos });
  if (d === JOUR_J) return { t: 'Championnats de France', s: 'Moins de 77 kg, à Villebon.', l: [], jourJ: true };
  if (w > 9 || d > JOUR_J) return { t: 'Récupération', s: 'La préparation est terminée. Repos, marche et sommeil.', l: [] };
  if (w === 0) return { t: 'Reprise en douceur', s: 'Deux séances comme celle-ci par semaine, avec un jour de repos entre les deux. Choisis tes jours.', ech: ECHAUF.map(x => it(x, 0)), l: REPRISE.map(x => it(x)) };
  if (w === 9) { const x = SEM9[j]; return { ...x, l: x.l.map(y => it(y, y[0] === "uchikomi" ? 120 : 0)), sac: j === 5 }; }
  const b = BLOCS[w < 4 ? 0 : w < 7 ? 1 : 2];
  let l = b.l.filter(x => x[0] === j && x[2][w - b.de]).map(([, ex, r, note]) => it([ex, r[w - b.de], note], ex === 'uchikomi' && w > 6 ? 50 : ex === 'pieds-poings' ? 180 : ['corde', 'fente-basse', 'papillon'].includes(ex) ? 0 : EX[ex].g === 'Hanches' ? 45 : b.repos)).map((x, i) => ({ ...x, i }));
  if (g === 'gene' || g === 'mal') l = l.filter(x => !['petits-sauts', 'fente-basse'].includes(x.ex)).map(x => x.ex === 'corde' ? { ...x, ex: 'shadow', note: 'à la place de la corde' } : x);
  const r = { t: SPORT[j], s: '', l, conseil: l.length ? b.conseil : '' };
  if (j === 6) { r.ech = ECHAUF.map(x => it(x, 0)); r.s = w === 4 ? 'Semaine volontairement plus légère, pour récupérer.' : 'La séance principale de la semaine.'; }
  if (j === 1) r.s = 'Rien à ajouter aujourd’hui.';
  if (j === 2) r.s = '25 min avant le five : haut du corps, puis hanches. Si tu trouves un créneau de jiu-jitsu ce soir-là, il remplace le five à partir de la semaine 3.';
  if (j === 3) r.s = 'La corde et les coups de pied lents se font à l’échauffement, les étirements de hanches après la boxe.';
  if (j === 4) { const k = JEUDI[w >= 8 ? 8 : w === 7 ? 7 : w > 3 ? 4 : 1]; r.s = 'Uchikomi rapides après l’échauffement.'; r.tech = [k[0], k[1], w >= 3 && w <= 7 ? 'Reste 20 min de plus avec un partenaire, sans combat dur : projection principale et sorties d’immobilisation.' : '']; }
  if (j === 5) r.s = 'Jour de repos. Plus de légumes, moins de féculents.';
  if (j === 0) r.s = 'Marche tranquille si tu en as envie. Recharge en féculents le soir, avant le foot.';
  return r;
}
const series = dose => +(dose.match(/^(\d+) (?:x|fois|rounds)/)?.[1] || 1);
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
const btnEx = (x, i, e, d) => {
  const E = EX[x.ex], k = cleIt(x, i, e), n = series(x.dose), f = S.faits[d]?.[k] || 0, s = duree(x.dose);
  return `<li class="ligne ${f >= n ? 'fini' : ''}"><a class="vignette" href="#ex-${x.ex}" aria-label="Voir : ${E.n}">${fixe(E.fig, 1, '')}</a>
  <div class="corps"><a class="titre" href="#ex-${x.ex}">${E.n}</a><p><b>${x.dose}</b>${x.note ? ', ' + x.note : ''}</p>
  <div class="series">${Array.from({ length: n }, (_, j) => `<button id="p-${k}-${j}" class="pt" data-a="serie" data-k="${k}" data-j="${j}" data-n="${n}" data-r="${x.repos}" aria-pressed="${j < f}" aria-label="${E.n}, série ${j + 1} sur ${n}">${j < f ? '✓' : j + 1}</button>`).join('')}${s ? `<button id="c-${k}" class="lien" data-a="chrono" data-s="${s}" data-t="${E.n}">Lancer ${s >= 60 ? s / 60 + ' min' : s + ' s'}</button>` : ''}</div></div></li>`;
};
function vueJour() {
  const d = jour, w = semaine(d), q = seance(d), r = ecart(auj(), JOUR_J), g = S.genou[d], premier = q.l[0]?.ex || (q.jourJ ? 'uchikomi' : js(d) === 3 ? 'shadow' : js(d) === 4 ? 'uchikomi' : 'mob-hanches');
  const tout = [...(q.ech || []).map((x, i) => [x, i, 1]), ...q.l.map((x, i) => [x, i, 0])];
  const tot = tout.reduce((s, [x]) => s + series(x.dose), 0), fait = tout.reduce((s, [x, i, e]) => s + Math.min(series(x.dose), S.faits[d]?.[cleIt(x, i, e)] || 0), 0);
  const liste = (l, e) => `<ul class="liste">${l.map((x, i) => btnEx(x, i, e, d)).join('')}</ul>`;
  return `<section class="tapis"><div class="large duo"><div>
    <div class="jours"><button id="av" data-a="jour" data-n="-1" aria-label="Jour précédent">‹</button><span>${maj(fr(d))}</span><button id="ap" data-a="jour" data-n="1" aria-label="Jour suivant">›</button></div>
    <h1>${q.t}</h1><p class="chapo">${q.s}</p>
    <p class="etat">${w > 0 && w < 10 ? `Semaine ${w} : ${nomSem(w).toLowerCase()}. ` : ''}${r > 0 ? `Encore ${r} jour${r > 1 ? "s" : ""} avant les France.` : r === 0 ? 'C’est aujourd’hui.' : ''}</p>
    ${tot ? `<div class="jauge" role="img" aria-label="${fait} séries faites sur ${tot}"><i style="width:${fait / tot * 100}%"></i></div><p class="petit">${fait === tot ? 'Séance terminée, bien joué.' : `${fait} série${fait > 1 ? 's' : ''} sur ${tot}`}</p>` : ''}
    ${d !== auj() ? `<button id="auj" class="bouton" data-a="auj">Revenir à aujourd’hui</button>` : ''}</div>
    <div class="grand">${animation(EX[premier].fig, EX[premier].n)}</div></div></section>
  <div class="large cols"><div>${blocAdapte(d, q)}
    ${tot || activites(d).length ? `<div class="genou"><h2>Tes genoux aujourd’hui</h2><div class="choix">${[['ok', 'Rien à signaler'], ['gene', 'Une gêne'], ['mal', 'Une douleur']].map(([k, t]) => `<button id="g-${k}" data-a="genou" data-v="${k}" aria-pressed="${g === k}">${t}</button>`).join('')}</div>
    ${g === 'gene' ? '<p class="alerte">La corde devient du shadow-boxing et les petits sauts et l’étirement à genou sont retirés. Reste sur des amplitudes confortables.</p>' : g === 'mal' ? '<p class="alerte">La corde devient du shadow-boxing et les petits sauts et l’étirement à genou sont retirés. Saute aussi tout exercice qui réveille la douleur. Si le genou gonfle, se bloque ou lâche, arrête et consulte un médecin ou un kiné.</p>' : ''}</div>` : ''}
    ${q.ech ? `<h2>Échauffement, 8 min</h2>${liste(q.ech, 1)}` : ''}
    ${q.l.length ? `<h2>${q.ech ? 'Séance' : q.soir ? 'Séance du soir' : 'À ajouter'}</h2>${q.conseil ? `<p>${q.conseil}</p>` : ''}${liste(q.l, 0)}` : ''}
    ${q.tech ? `<h2>Pendant le cours</h2><p><b>${q.tech[0]}.</b> ${maj(q.tech[1])}. ${q.tech[2]}</p>` : ''}
    ${q.jourJ ? `<h2>Déroulé de la journée</h2><dl class="deroule">${JOURJ.map(([a, b]) => `<dt>${a}</dt><dd>${b}</dd>`).join('')}</dl>` : ''}
    ${q.sac || q.jourJ ? `<h2>Ton sac</h2><ul class="coches">${SAC.map((t, i) => `<li><label><input type="checkbox" id="sac-${i}" data-a="sac" data-i="${i}" ${S.sac[i] ? 'checked' : ''}> ${t}</label></li>`).join('')}</ul>` : ''}
  </div><aside><h2>À manger</h2>${q.jourJ ? '<p>Petit-déjeuner léger si le poids le permet, puis pain, banane et eau après la pesée. Un vrai repas t’attend après le dernier combat.</p>' : `<p>${jourFec(d)}</p>${surcharge(d).n && semaine(d) < 8 ? '<p>Tu as dépensé plus que prévu : ajoute une portion de féculents ce soir et bois davantage.</p>' : ''}${repasDu(d)}`}</aside></div>`;
}
const repasDu = (d, change) => `<ul class="repas">${menuDu(d).map(m => `<li><a href="#re-${m.id}">${photo(m.id)}</a><div><small>${m.nom}</small><a class="titre" href="#re-${m.id}">${RE[m.id].n}</a>${change ? `<button id="ch-${d}-${m.k}" class="lien" data-a="changer" data-d="${d}" data-c="${m.k}">Changer</button>` : ''}</div></li>`).join('')}</ul>`;

function vueProgramme() {
  const w = semaineVue ?? Math.min(9, semaine(jour)), l0 = w ? plus(DEBUT, (w - 1) * 7) : lundi(jour < DEBUT ? jour : auj() < DEBUT ? auj() : '2027-01-04');
  return `<section class="tapis bas"><div class="large"><h1>Programme</h1><p class="chapo">Du 11 janvier au 13 mars, avec une reprise douce avant.</p>
  <div class="semaines" role="group" aria-label="Semaines">${Array.from({ length: 10 }, (_, i) => `<button id="w-${i}" class="b${i && i < 4 ? 1 : i > 3 && i < 7 ? 2 : i > 6 && i < 9 ? 3 : i === 9 ? 4 : 0}" data-a="sem" data-w="${i}" aria-pressed="${i === w}">${i ? 'S' + i : 'Reprise'}</button>`).join('')}</div></div></section>
  <div class="large"><h2>${w ? 'Semaine ' + w + ' : ' : ''}${w ? nomSem(w).toLowerCase() : nomSem(w)}</h2><p>${w ? `Du ${fr(l0, { day: 'numeric', month: 'long' })} au ${fr(plus(l0, 6), { day: 'numeric', month: 'long' })}. ` : ''}${w === 0 ? 'Deux séances par semaine jusqu’au 10 janvier, les jours de ton choix. Une course ou un autre sport compte pour une séance.' : w === 9 ? 'Le travail est fait : tu gardes la vitesse et tu arrives frais.' : BLOCS[w < 4 ? 0 : w < 7 ? 1 : 2].conseil}</p>
  <ul class="plan">${(w === 0 ? [l0] : Array.from({ length: 7 }, (_, i) => plus(l0, i))).map(d => { const q = w ? seance(d) : prevu(d); return `<li class="${d === auj() ? 'ici' : ''}"><button id="d-${d}" data-a="ouvrir" data-d="${d}"><span class="quand">${w ? maj(fr(d, { weekday: 'long' })) : 'À faire 2 fois'}</span><span class="quoi">${q.t}${w && q.raisons.length ? ' <em>adapté</em>' : ''}</span><span class="det">${q.l.length ? q.l.map(x => `${EX[x.ex].n} ${x.dose}`).join(', ') : q.s}</span></button></li>`; }).join('')}</ul>
  <h2>Face aux ceintures noires</h2><p>Peu de techniques, très bien maîtrisées, et un combat mené là où ta boxe aide.</p>
  <ol class="combat"><li><b>Marquer à distance.</b> Une ou deux frappes, puis sors de l’axe avant la saisie. Les coups de poing directs à la tête sont sanctionnés.</li><li><b>Choisir la saisie.</b> Juste après une frappe, jamais en reculant. Une projection forte, un contre.</li><li><b>Sortir vite du sol.</b> Une immobilisation de moins de 10 s ne donne aucun point : bouge dès la première seconde.</li><li><b>Éviter les pénalités.</b> Chaque faute mineure donne 1 point à l’adversaire.</li></ol>
  <p><a href="https://claude.ai/code/artifact/ea27c8f9-9864-42de-bfb9-9855f256df4c">Ouvrir le document de préparation complet</a></p></div>`;
}
function vueExercices() {
  const gr = ['Tous', ...new Set(Object.values(EX).map(e => e.g))];
  return `<section class="tapis bas"><div class="large"><h1>Exercices</h1><p class="chapo">Choisis un exercice pour voir le mouvement animé.</p><div class="choix">${gr.map((g, i) => `<button id="f-${i}" data-a="filtre" data-g="${g}" aria-pressed="${g === filtre}">${g}</button>`).join('')}</div></div></section>
  <div class="large"><ul class="grille">${Object.entries(EX).filter(([, e]) => filtre === 'Tous' || e.g === filtre).map(([k, e]) => `<li><a href="#ex-${k}">${fixe(e.fig, 1, '')}<strong>${e.n}</strong><span>${e.mat}</span></a></li>`).join('')}</ul></div>`;
}
function vueEx(k) {
  const e = EX[k];
  return `<section class="tapis"><div class="large duo"><div><a class="retour" href="#exercices">Tous les exercices</a><h1>${e.n}</h1><p class="chapo">${e.mat.startsWith('Sans') ? e.mat : 'Matériel : ' + e.mat[0].toLowerCase() + e.mat.slice(1)}</p><button id="pause" class="bouton" data-a="pause">${anime ? 'Mettre en pause' : 'Lancer l’animation'}</button></div><div class="grand">${animation(e.fig, e.n)}</div></div></section>
  <div class="large cols"><div><h2>Comment faire</h2><ol class="etapes">${e.how.map(x => `<li>${x}</li>`).join('')}</ol><h2>L’erreur à éviter</h2><p>${e.err}</p>${e.genou ? `<h2>Pour tes genoux</h2><p class="alerte">${e.genou}</p>` : ''}
  <p><a href="https://www.youtube.com/results?search_query=${encodeURIComponent(e.n + ' exercice technique')}" target="_blank" rel="noopener">Chercher une vidéo de ce mouvement</a> (avec internet)</p></div>
  <aside><h2>Les deux positions</h2>${[e.a, e.b].map((t, i) => `<figure>${fixe(e.fig, i, t)}<figcaption>${t}</figcaption></figure>`).join('')}</aside></div>`;
}
function vueRepas() {
  const l = lundi(jour), js7 = Array.from({ length: 7 }, (_, i) => plus(l, i));
  let c = '';
  if (onglet === 'menus') c = `<p>Protéines visées : 105 à 150 g par jour. Tous les menus sont sans lactose ou presque : boisson de soja, lait sans lactose et un peu de comté affiné. Valeurs estimées à partir de moyennes : si ton poids ne monte pas, ajoute du pain ou une crêpe. À partir de 76 kg, reviens aux quantités prévues.</p><div class="semaine">${js7.map(d => { const t = menuDu(d).reduce((s, m) => { const n = nut(m.id); return [s[0] + n[0], s[1] + n[1]]; }, [0, 0]);
    return `<section class="${d === auj() ? 'ici' : ''}"><h2>${maj(fr(d, { weekday: 'long', day: 'numeric' }))}</h2>${repasDu(d, 1)}<p class="petit">Environ ${Math.round(t[1])} g de protéines, ${nb(Math.round(t[0] / 50) * 50, 0)} kcal</p></section>`; }).join('')}</div>`;
  if (onglet === 'recettes') c = [['plat', 'Midi et soir'], ['matin', 'Matin'], ['gouter', 'Goûter']].map(([t, n]) => `<h2>${n}</h2><ul class="grille plats">${Object.entries(RE).filter(([, r]) => r.c === t).map(([k, r]) => `<li><a href="#re-${k}">${photo(k)}<strong>${r.n}</strong><span>${r.m} min, ${Math.round(nut(k)[1])} g de protéines</span></a></li>`).join('')}</ul>`).join('');
  if (onglet === 'courses') { const { rayons, texte } = courses(l), P2 = portions.courses || 1;
    c = `<div class="barre"><span>Pour</span>${pas('courses', P2, P2 > 1 ? 'personnes' : 'personne')}<button id="copie" class="bouton" data-a="copier">Copier la liste</button></div><div class="rayons">${rayons.map(([r, x]) => `<section><h2>${r}</h2><ul class="coches">${x.map(([a, g]) => `<li><label><input type="checkbox" id="a-${a}" data-a="achat" data-k="${l}/${a}" ${S.achats[l + '/' + a] ? 'checked' : ''}> <span>${AL[a][0].replace(/, (poids cru|égoutté)/, '')}</span> <b>${qte(a, g, 1)}</b></label></li>`).join('')}</ul></section>`).join('')}</div><textarea id="texte" class="cache" readonly aria-label="Liste de courses en texte">${texte}</textarea>`; }
  return `<section class="tapis bas"><div class="large"><h1>Repas</h1>${onglet === 'recettes' ? `<p class="chapo">${Object.keys(RE).length} recettes, sans aubergine ni betterave.</p>` : `<div class="jours"><button id="sa" data-a="jour" data-n="-7" aria-label="Semaine précédente">‹</button><span>Semaine du ${fr(l, { day: 'numeric', month: 'long' })}</span><button id="sp" data-a="jour" data-n="7" aria-label="Semaine suivante">›</button></div>`}
  <div class="choix">${[['menus', 'Menus'], ['recettes', 'Recettes'], ['courses', 'Courses']].map(([k, n]) => `<button id="o-${k}" data-a="onglet" data-o="${k}" aria-pressed="${k === onglet}">${n}</button>`).join('')}</div></div></section><div class="large">${c}</div>`;
}
const pas = (k, n, u) => `<span class="pas"><button id="m-${k}" data-a="portion" data-k="${k}" data-n="-1" aria-label="Moins" ${n < 2 ? 'disabled' : ''}>−</button><b>${n} ${u}</b><button id="q-${k}" data-a="portion" data-k="${k}" data-n="1" aria-label="Plus">+</button></span>`;
function courses(l) {
  const s = {}, p = portions.courses || 1;
  for (let i = 0; i < 7; i++) if (plus(l, i) !== JOUR_J) menuDu(plus(l, i)).forEach(m => Object.entries(RE[m.id].i).forEach(([a, g]) => s[a] = (s[a] || 0) + g * p));
  const rayons = ['Fruits et légumes', 'Viande et poisson', 'Frais', 'Surgelés', 'Épicerie'].map(r => [r, Object.entries(s).filter(([a]) => AL[a][3] === r)]).filter(r => r[1].length);
  return { rayons, texte: rayons.map(([r, x]) => r + '\n' + x.map(([a, g]) => `- ${AL[a][0].replace(/, (poids cru|égoutté)/, '')} : ${qte(a, g, 1)}`).join('\n')).join('\n\n') };
}
function vueRe(k) {
  const r = RE[k], n = portions[k] || r.base || 1, [c, p] = nut(k);
  return `<section class="tapis"><div class="large duo"><div><a class="retour" href="#repas">Tous les repas</a><h1>${r.n}</h1><p class="chapo">${r.m} min. Par portion, environ ${Math.round(p)} g de protéines et ${Math.round(c / 10) * 10} kcal.</p>${pas(k, n, n > 1 ? 'portions' : 'portion')}</div><div class="grand">${photo(k, r.n)}</div></div></section>
  <div class="large cols inverse"><div><h2>Préparation</h2><ol class="etapes">${r.s.map(x => `<li>${x}</li>`).join('')}</ol><h2>Conservation</h2><p>${r.k}</p></div>
  <aside><h2>Ingrédients</h2><ul class="ingr">${Object.entries(r.i).map(([a, g]) => `<li><span>${AL[a][0]}</span><b>${qte(a, g * n)}</b></li>`).join('')}</ul></aside></div>`;
}
function vueSuivi() {
  const P1 = Object.entries(S.poids).sort((a, b) => a[0] < b[0] ? -1 : 1), d3 = P1.slice(-3), moy = d3.length ? d3.reduce((s, x) => s + x[1], 0) / d3.length : 0;
  const msg = !P1.length ? 'Note ton poids 3 matins par semaine, à jeun. La moyenne compte plus qu’une pesée isolée.' : moy >= 77 ? 'Tu es au-dessus de la limite. Retire le supplément de 200 à 300 kcal, sans sauna ni privation d’eau.' : moy > 76.3 ? 'Au-dessus de 76,3 kg : retire le supplément de 200 à 300 kcal, par exemple en réduisant le goûter.' : moy < 75.8 ? 'Garde le supplément de 200 à 300 kcal par jour, jusqu’à 76 kg.' : 'Tu es dans la cible. Stabilise.';
  const jf = Object.entries(S.faits).filter(([, v]) => Object.keys(v).length).map(x => x[0]).sort().reverse(), gn = Object.entries(S.genou).filter(([, v]) => v !== 'ok').sort().reverse();
  return `<section class="tapis bas"><div class="large"><h1>${moy ? nb(moy) + ' kg de moyenne' : 'Suivi'}</h1><p class="chapo">${msg}</p>
  <form id="fp" class="barre"><label>Date <input type="date" id="pd" value="${auj()}" max="${auj()}" required></label><label>Poids en kg <input type="text" inputmode="decimal" id="pk" placeholder="75,2" required></label><button class="bouton">Enregistrer</button></form><p id="perr" class="petit" role="alert"></p></div></section>
  <div class="large cols"><div><h2>Courbe de poids</h2>${P1.length ? courbe(P1) + `<ul class="hist">${P1.slice().reverse().slice(0, 12).map(([d, k]) => `<li><span>${maj(fr(d, { weekday: 'short', day: 'numeric', month: 'short' }))}</span><b>${nb(k)} kg</b><button id="x-${d}" class="lien" data-a="oter" data-d="${d}" aria-label="Supprimer la pesée du ${fr(d)}">Supprimer</button></li>`).join('')}</ul>` : '<p>La courbe apparaît à la première pesée, avec la limite de 77 kg.</p>'}</div>
  <aside><h2>Séances</h2><p>${jf.length ? `${jf.length} ${jf.length > 1 ? 'jours' : 'jour'} d’entraînement noté${jf.length > 1 ? 's' : ''}. Dernier : ${fr(jf[0])}.` : 'Coche tes séries dans l’onglet Jour, elles s’ajoutent ici.'}</p>
  ${listeActivites()}<h2>Genoux</h2><p>${gn.length ? gn.slice(0, 6).map(([d, v]) => `${maj(fr(d, { day: 'numeric', month: 'long' }))} : ${v === 'mal' ? 'douleur' : 'gêne'}`).join('<br>') : 'Aucune gêne notée.'}</p>
  ${Synchro ? Synchro.vue() : '<h2>Passer le suivi d’un appareil à l’autre</h2><p>Ton PC et ton téléphone gardent chacun leur suivi. Copie-le ici, puis colle-le sur l’autre appareil.</p>'}<button id="exp" class="bouton" data-a="exporter">Copier mon suivi</button>
  <label class="bloc">Suivi à coller<textarea id="imp" rows="3"></textarea></label><button id="impb" class="bouton" data-a="importer">Remplacer le suivi de cet appareil</button><p id="etat" class="petit" role="status">${memoire ? '' : 'Ce navigateur ne garde pas les données : ton suivi disparaîtra à la fermeture.'}</p></aside></div>`;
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

/* ---------- Navigation, animation, minuteur ---------- */
const NAV = [['jour', 'Jour'], ['programme', 'Programme'], ['exercices', 'Exercices'], ['repas', 'Repas'], ['suivi', 'Suivi']];
const VUES = { jour: vueJour, programme: vueProgramme, exercices: vueExercices, repas: vueRepas, suivi: vueSuivi };
let anime = !matchMedia('(prefers-reduced-motion: reduce)').matches, t0 = performance.now();
function dessiner(haut) {
  const h = location.hash.slice(1) || 'jour', id = h.slice(3), ex = h.startsWith('ex-') && Object.hasOwn(EX, id), re = h.startsWith('re-') && Object.hasOwn(RE, id);
  const v = ex ? 'exercices' : re ? 'repas' : Object.hasOwn(VUES, h) ? h : 'jour', foc = document.activeElement?.id;
  $('main').innerHTML = ex ? vueEx(id) : re ? vueRe(id) : VUES[v]();
  $('nav').innerHTML = NAV.map(([k, n]) => `<a href="#${k}" ${k === v ? 'aria-current="page"' : ''}>${n}</a>`).join('');
  document.title = (ex ? EX[id].n : re ? RE[id].n : NAV.find(x => x[0] === v)[1]) + ' - Prépa jujitsu';
  if (haut) { scrollTo(0, 0); t0 = performance.now(); } else if (foc) document.getElementById(foc)?.focus({ preventScroll: true });
}
function boucle(t) { if (anime && !document.hidden) for (const e of document.querySelectorAll('[data-anim]')) placer(e, instant(e.dataset.anim, Math.max(0, t - t0))); requestAnimationFrame(boucle); }
let fin = 0, tic = 0, son = null;
function bip() { try { [0, .22, .44].forEach(x => { const o = son.createOscillator(), g = son.createGain(); o.frequency.value = 880; g.gain.value = .25; o.connect(g).connect(son.destination); o.start(son.currentTime + x); o.stop(son.currentTime + x + .13); }); } catch {} try { navigator.vibrate?.([200, 100, 200]); } catch {} }
function minuteur(s, titre) {
  try { son ??= new AudioContext(); son.resume(); } catch {}
  clearInterval(tic); fin = Date.now() + s * 1000; const m = $('#minuteur'); m.hidden = false; $('#mt').textContent = titre;
  const maj1 = () => { const r = Math.max(0, Math.ceil((fin - Date.now()) / 1000)); $('#mr').textContent = Math.floor(r / 60) + ':' + String(r % 60).padStart(2, '0'); if (!r) { clearInterval(tic); $('#mt').textContent = 'Terminé'; bip(); tic = setInterval(() => { clearInterval(tic); m.hidden = true; }, 4000); } };
  tic = setInterval(maj1, 250); maj1();
}
async function copier(t, b, zone) { try { await navigator.clipboard.writeText(t); b.textContent = 'Copié'; } catch { const z = $(zone); z.classList.remove('cache'); z.value = t; z.focus(); z.select(); b.textContent = 'Sélectionné : fais Copier'; } }
const ACT = {
  jour: b => { jour = plus(jour, +b.dataset.n); saisieA = null; }, auj: () => { jour = auj(); saisieA = null; },
  ouvrir: b => { jour = b.dataset.d; saisieA = null; location.hash = 'jour'; return false; }, sem: b => { semaineVue = +b.dataset.w; },
  serie: b => { const { k, j, n, r } = b.dataset, f = S.faits[jour] ??= {}, a = f[k] || 0; f[k] = +j < a ? +j : +j + 1; if (f[k] > a && f[k] < +n && +r) minuteur(+r, 'Repos'); if (!f[k]) delete f[k]; garder(); },
  chrono: b => { minuteur(+b.dataset.s, b.dataset.t); return false; }, stop: () => { clearInterval(tic); $('#minuteur').hidden = true; return false; },
  genou: b => { if (S.genou[jour] === b.dataset.v) delete S.genou[jour]; else S.genou[jour] = b.dataset.v; garder(); },
  filtre: b => { filtre = b.dataset.g; }, onglet: b => { onglet = b.dataset.o; }, pause: () => { anime = !anime; },
  portion: b => { const k = b.dataset.k; portions[k] = Math.max(1, Math.min(12, (portions[k] || RE[k]?.base || 1) + +b.dataset.n)); },
  changer: b => { const { d, c } = b.dataset, m = menuDu(d).find(x => x.k === c), l = Object.keys(RE).filter(k => RE[k].c === m.c && RE[k].f === RE[m.base].f), n = l[(l.indexOf(m.id) + 1) % l.length]; if (n === m.base) delete S.menu[d + '/' + c]; else S.menu[d + '/' + c] = n; garder(); },
  achat: b => { if (b.checked) S.achats[b.dataset.k] = 1; else delete S.achats[b.dataset.k]; garder(); return false; },
  sac: b => { if (b.checked) S.sac[b.dataset.i] = 1; else delete S.sac[b.dataset.i]; garder(); return false; },
  copier: b => { copier($('#texte').value, b, '#texte'); return false; }, exporter: b => { copier(JSON.stringify(S), b, '#imp'); return false; },
  importer: () => { let x; try { x = JSON.parse($('#imp').value); if (!x || !x.faits || !x.poids) throw 0; } catch { $('#etat').textContent = 'Ce texte n’est pas un suivi. Copie-le en entier depuis l’autre appareil.'; return false; } S = nettoyer(x); garder(); dessiner(); $('#etat').textContent = 'Suivi remplacé.'; return false; },
  ajouter: () => { saisieA = { ...NEUVE }; }, fermerA: () => { saisieA = null; }, effort: b => { saisieA.effort = +b.dataset.v; },
  couru: () => { saisieA = { ...NEUVE, type: 'fractionne', effort: 3 }; },
  choix: b => { if (b.dataset.v) S.choix[jour] = b.dataset.v; else delete S.choix[jour]; garder(); },
  oterActivite: b => { delete S.activites[b.dataset.k]; garder(); },
  oter: b => { delete S.poids[b.dataset.d]; garder(); },
};
document.addEventListener('click', e => { const b = e.target.closest('[data-a]'); if (b && ACT[b.dataset.a](b) !== false) dessiner(); });
// Le formulaire d'activité vit dans saisieA : chaque frappe y est recopiée
const noterSaisie = e => { const k = { 'a-type': 'type', 'a-min': 'min', 'a-vite': 'vite', 'a-lent': 'lent' }[e.target.id]; if (!k || !saisieA) return; saisieA[k] = e.target.value.trim(); if (k === 'type') { $('#a-inter').hidden = e.target.value !== 'fractionne'; } };
document.addEventListener('input', noterSaisie); document.addEventListener('change', noterSaisie);
document.addEventListener('submit', e => { e.preventDefault(); if (e.target.id === 'fa') { const m = enregistrerActivite(); if (m) $('#aerr').textContent = m; else { document.activeElement?.blur(); dessiner(); } return; } if (e.target.id !== 'fp') return; const d = $('#pd').value, k = parseFloat($('#pk').value.replace(',', '.')); if (!DATE.test(d) || !(k > 40 && k < 150)) { $('#perr').textContent = 'Écris un poids en kilos, par exemple 75,2.'; return; } S.poids[d] = Math.round(k * 10) / 10; garder(); dessiner(); });
addEventListener('hashchange', () => { if (location.hash !== '#programme') semaineVue = null; dessiner(true); });
dessiner(true); requestAnimationFrame(boucle);
