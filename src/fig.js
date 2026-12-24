/* ---------- Images : mouvements en vidéo, positions fixes, photos des plats ---------- */
// Chaque mouvement est une courte vidéo en boucle, une par thème (IMG.v = [clair, sombre]), et deux positions fixes (IMG.fx = [départ, geste]).
// La position de départ s'affiche en attendant la vidéo, et reste seule si l'appareil ne peut pas la lire.
const calme = matchMedia('(prefers-reduced-motion: reduce)'), nuit = matchMedia('(prefers-color-scheme: dark)');
const sombre = () => { const t = document.documentElement.dataset.theme; return t ? t === 'dark' : nuit.matches; };
const fixe = (cle, i, alt) => `<span class="cadre"><img class="mvt" src="${IMG.fx[cle][i]}" width="480" height="360" alt="${alt}"></span>`;
const animation = (cle, alt) => `<div class="anim" role="img" aria-label="${alt}" data-anim="${cle}"><img src="${IMG.fx[cle][calme.matches ? 1 : 0]}" width="640" height="480" alt=""></div>`;
let film = null; // la vidéo en cours : { u, v }, gardée d'un affichage à l'autre pour ne pas repartir de zéro
async function charger(u) {
  // lue en entier d'abord : une vidéo servie par la copie hors connexion ne peut pas être lue par morceaux
  if (!u.startsWith('data:')) { const r = await fetch(u); if (!r.ok) throw new Error(r.status); return r.blob(); }
  return new Blob([Uint8Array.from(atob(u.slice(u.indexOf(',') + 1)), c => c.charCodeAt(0))], { type: u.slice(5, u.indexOf(';')) });
}
function jouer() {
  const v = film?.v; if (!v?.isConnected || !v.src || document.hidden) return;
  // lecture automatique refusée (téléphone en économie d'énergie) : on touche l'image pour lancer
  v.play().then(() => v.parentElement?.classList.remove('arret'), e => { if (e.name === 'NotAllowedError') v.parentElement?.classList.add('arret'); });
}
function animer() {
  const el = document.querySelector('[data-anim]'), u = el && !calme.matches && IMG.v[el.dataset.anim][+sombre()];
  if (film && film.u !== u) { film.v.pause(); film.v.remove(); URL.revokeObjectURL(film.v.src); film = null; }
  if (!u) return;
  if (!film) {
    const v = document.createElement('video'), f = film = { u, v };
    v.muted = v.loop = v.playsInline = true; v.setAttribute('muted', ''); v.setAttribute('playsinline', ''); v.disableRemotePlayback = true;
    v.addEventListener('playing', () => v.classList.add('pret'));
    charger(u).then(b => { if (film === f) { v.src = URL.createObjectURL(b); jouer(); } }).catch(() => { if (film === f) { v.remove(); film = null; } });
  }
  if (film.v.parentElement !== el) { el.append(film.v); el.onclick = jouer; }
  jouer();
}
document.addEventListener('visibilitychange', jouer);
nuit.addEventListener('change', animer); calme.addEventListener('change', animer);
new MutationObserver(animer).observe(document.documentElement, { attributeFilter: ['data-theme'] });
const photo = (id, alt = '') => `<img class="plat" src="${IMG.ph[id]}" width="640" height="480" alt="${alt}">`;
