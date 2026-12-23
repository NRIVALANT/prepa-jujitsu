/* ---------- Images : mouvements en planches d'images, photos des plats ---------- */
// Chaque mouvement est une planche d'images (IMG.pl) lue selon une suite de repères :
// [image, durée jusqu'au repère suivant, pause sur l'image], en millisecondes. s = les deux positions montrées en fixe.
const FIG = {
  squatChaise: { k: [[0, 2200, 500], [15, 1100, 250]], s: [0, 1] }, leverVite: { p: 'lever', k: [[0, 350, 700], [14, 2200, 700]] },
  squatLent: { k: [[0, 2600, 300], [15, 1500, 200]] }, fente: { k: [[0, 1500, 500], [15, 1200, 350]] },
  pont: { k: [[0, 900, 400], [12, 1500, 900]] }, pontVite: { p: 'pontNu', k: [[0, 260, 600], [12, 1500, 400]] },
  pompe: { k: [[0, 1600, 300], [13, 900, 200]] }, pompeVite: { k: [[0, 240, 250], [8, 220, 40], [14, 1200, 500], [22, 0, 0]] },
  tirage: { k: [[0, 850, 300], [14, 1500, 700]] }, tirageVite: { p: 'tirage', k: [[0, 200, 600], [14, 1500, 250]] },
  gainage: { k: [[0, 1500, 200], [6, 1500, 200]] }, lateral: { k: [[0, 1100, 500], [14, 1100, 2200]] },
  corde: { k: [[0, 520, 0, 1], [16, 0, 0]] }, shadow: { k: [[0, 170, 350], [6, 220, 60], [12, 180, 160], [19, 240, 60], [26, 0, 0]] },
  uchikomi: { k: [[0, 600, 420], [17, 750, 350]] }, saut: { k: [[0, 260, 500], [7, 260, 30], [14, 500, 700], [20, 0, 0]] },
  combo: { k: [[0, 170, 300], [5, 220, 50], [10, 300, 80], [18, 300, 100], [26, 280, 60], [33, 260, 0], [41, 0, 700]] },
  montees: { k: [[0, 650, 120], [16, 650, 120]] }, hanches: { k: [[0, 2400, 250], [18, 2400, 250]] }, genouElas: { k: [[0, 700, 350], [14, 1900, 900]] }, jambeCote: { k: [[0, 900, 300], [14, 1900, 900]] }, kickLent: { k: [[0, 900, 300], [8, 1300, 500], [16, 1900, 2000]], s: [8, 16] },
  fenteBasse: { k: [[0, 1800, 500], [12, 1500, 2600]] }, papillon: { k: [[0, 1800, 400], [12, 1500, 2600]] }, epaules: { k: [[0, 2600, 300], [16, 2600, 500]] },
};
const planche = cle => FIG[cle].p || cle;
function instant(cle, ms) {
  const k = FIG[cle].k; let t = ms % k.reduce((s, x) => s + x[1] + x[2], 0);
  for (let i = 0; i < k.length; i++) { const [a, tr, pa, lin] = k[i], b = k[(i + 1) % k.length][0];
    if (t < pa) return a; t -= pa;
    if (t < tr) { const u = t / tr; return Math.round(a + (b - a) * (lin ? u : u * u * (3 - 2 * u))); } t -= tr; }
  return 0;
}
const fixe = (cle, i, alt) => `<span class="cadre"><img class="mvt" src="${IMG.fx[planche(cle)][i]}" width="480" height="360" alt="${alt}"></span>`;
const animation = (cle, alt) => { const p = IMG.pl[planche(cle)]; return `<div class="anim" role="img" aria-label="${alt}" data-anim="${cle}" style="background-image:url(${p.u});background-size:${p.c * 100}% ${p.l * 100}%"></div>`; };
function placer(el, n) { const p = IMG.pl[planche(el.dataset.anim)]; el.style.backgroundPosition = `${p.c > 1 ? n % p.c / (p.c - 1) * 100 : 0}% ${p.l > 1 ? Math.floor(n / p.c) / (p.l - 1) * 100 : 0}%`; }
const photo = (id, alt = '') => `<img class="plat" src="${IMG.ph[id]}" width="640" height="480" alt="${alt}">`;
