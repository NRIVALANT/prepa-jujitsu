/* ---------- Images : mouvements en planches d'images, photos des plats ---------- */
// Chaque mouvement est une planche d'images (IMG.pl). Les gestes rapides portent la durée de chaque image (t) et tournent en boucle.
// Les gestes lents vont et viennent entre la première et la dernière image : k = [aller, pause d'arrivée, retour, pause de départ], en millisecondes.
const FIG = {
  squatChaise: { k: [2200, 250, 1200, 500] }, lever: { k: [1600, 500, 1600, 500] }, leverVite: { p: 'lever', k: [480, 700, 2200, 600] },
  squatLent: { k: [2700, 200, 1500, 350] }, fente: { k: [1500, 300, 1300, 500] },
  pont: { k: [1000, 900, 1500, 400] }, pontVite: { p: 'pontNu', k: [380, 400, 1500, 600] },
  pompe: { k: [1700, 150, 950, 300] }, tirage: { k: [900, 700, 1500, 300] }, tirageVite: { p: 'tirage', k: [320, 250, 1500, 600] },
  gainage: { k: [1700, 100, 1700, 100] }, lateral: { k: [1200, 2200, 1200, 500] }, hanches: { k: [2500, 200, 2500, 250] },
  genouElas: { k: [900, 900, 1900, 300] }, jambeCote: { k: [1000, 900, 1900, 300] }, kickLent: { k: [2400, 1800, 2300, 350] },
  fenteBasse: { k: [1800, 2600, 1500, 500] }, papillon: { k: [1800, 2600, 1500, 400] }, epaules: { k: [2600, 400, 2600, 300] },
  shadow: {}, combo: {}, uchikomi: {}, saut: {}, corde: {}, montees: {}, pompeVite: {},
};
const planche = cle => FIG[cle].p || cle;
const doux = u => u * u * (3 - 2 * u);
function instant(cle, ms) {
  const { t, n } = IMG.pl[planche(cle)];
  if (t) { let r = ms % t.reduce((a, b) => a + b, 0), i = 0; while (r >= t[i] && i < n - 1) r -= t[i++]; return i; }
  const [aller, haut, retour, bas] = FIG[cle].k; let r = ms % (aller + haut + retour + bas);
  if (r < aller) return Math.round(doux(r / aller) * (n - 1)); r -= aller;
  if (r < haut) return n - 1; r -= haut;
  return r < retour ? Math.round((1 - doux(r / retour)) * (n - 1)) : 0;
}
const fixe = (cle, i, alt) => `<span class="cadre"><img class="mvt" src="${IMG.fx[planche(cle)][i]}" width="480" height="360" alt="${alt}"></span>`;
const animation = (cle, alt) => { const p = IMG.pl[planche(cle)]; return `<div class="anim" role="img" aria-label="${alt}" data-anim="${cle}" style="background-image:url(${p.u});background-size:${p.c * 100}% ${p.l * 100}%"></div>`; };
function placer(el, n) { const p = IMG.pl[planche(el.dataset.anim)]; el.style.backgroundPosition = `${p.c > 1 ? n % p.c / (p.c - 1) * 100 : 0}% ${p.l > 1 ? Math.floor(n / p.c) / (p.l - 1) * 100 : 0}%`; }
const photo = (id, alt = '') => `<img class="plat" src="${IMG.ph[id]}" width="640" height="480" alt="${alt}">`;
