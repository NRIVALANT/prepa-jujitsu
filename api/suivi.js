import { createHmac, randomBytes, scrypt as scryptCb, timingSafeEqual } from 'node:crypto';
import { promisify } from 'node:util';
import { ecrire, lire } from './_stockage.js';

const scrypt = promisify(scryptCb), AN = 365 * 24 * 3600, COOKIE = 'suivi';
const CLE = /^(faits|genou|poids|menu|achats|sac|activites|choix|reglages|tests|charges)\/[A-Za-z0-9/-]{1,80}$/;
// Une page restée sur l'ancienne version ne connaît pas ces rubriques et les effacerait : on ne les lui montre pas
const RECENTE = { 3: /^(activites|choix)\//, 4: /^(reglages|tests|charges)\// };

const signer = (exp, cle) => createHmac('sha256', cle).update(`suivi.${exp}`).digest('hex');
const egal = (a, b) => { const x = Buffer.from(a), y = Buffer.from(b); return x.length === y.length && timingSafeEqual(x, y); };
const cookie = (valeur, duree) => `${COOKIE}=${valeur}; Path=/api; Max-Age=${duree}; HttpOnly; Secure; SameSite=Strict`;

function connecte(req, acces) {
  const [exp, sig] = (new RegExp(`(?:^|; )${COOKIE}=([^;]+)`).exec(req.headers.cookie || '')?.[1] || '').split('.');
  return Boolean(exp && sig && Number(exp) > Date.now() / 1000 && egal(sig, signer(exp, acces.cle)));
}
function ouvrir(res, acces) {
  const exp = Math.floor(Date.now() / 1000) + AN;
  res.setHeader('Set-Cookie', cookie(`${exp}.${signer(exp, acces.cle)}`, AN));
  return res.status(200).json({});
}
const valide = ([k, e]) => CLE.test(k) && Array.isArray(e) && Number.isFinite(e[1]) && e[1] > 0 && e[1] < Date.now() + 864e5
  && (e[0] === null || Number.isFinite(e[0]) || (typeof e[0] === 'string' && e[0].length <= 40));

async function synchro(recues) {
  const neuves = Object.entries(recues).filter(valide);
  for (let essai = 0; essai < 4; essai++) {
    const f = await lire('suivi.json'), entrees = f?.donnees.entrees || {};
    let change = false;
    for (const [k, [v, maj]] of neuves) if (!Object.hasOwn(entrees, k) || maj > entrees[k][1]) { entrees[k] = [v, maj]; change = true; }
    if (Object.keys(entrees).length > 20000) return null;
    if (!change || await ecrire('suivi.json', { entrees }, f ? f.etag : null)) return entrees;
  }
  return null;
}

export default async function handler(req, res) {
  res.setHeader('Cache-Control', 'no-store');
  if (req.method !== 'POST' || !/^application\/json/.test(req.headers['content-type'] || '')) return res.status(405).json({});
  try {
    const { action, mdp, entrees, v } = req.body || {}, acces = (await lire('acces.json'))?.donnees;
    if (action === 'sortir') { res.setHeader('Set-Cookie', cookie('', 0)); return res.status(200).json({}); }
    if (action === 'creer' || action === 'entrer') {
      if (typeof mdp !== 'string' || mdp.length < 10 || mdp.length > 200) return res.status(action === 'creer' ? 400 : 403).json({});
      if (action === 'creer') {
        if (acces) return res.status(409).json({});
        const sel = randomBytes(16).toString('hex'), neuf = { sel, hash: (await scrypt(mdp, sel, 32)).toString('hex'), cle: randomBytes(32).toString('hex') };
        return await ecrire('acces.json', neuf, null) ? ouvrir(res, neuf) : res.status(409).json({});
      }
      if (acces && egal((await scrypt(mdp, acces.sel, 32)).toString('hex'), acces.hash)) return ouvrir(res, acces);
      return res.status(403).json({});
    }
    if (!acces || !connecte(req, acces)) return res.status(401).json({ existe: Boolean(acces) });
    if (action !== 'synchro' || !entrees || typeof entrees !== 'object') return res.status(400).json({});
    const tout = await synchro(entrees);
    return tout ? res.status(200).json({ entrees: Object.fromEntries(Object.entries(tout).filter(([k]) => !Object.entries(RECENTE).some(([n, r]) => !(v >= n) && r.test(k)))) }) : res.status(503).json({});
  } catch (e) {
    console.error(e);
    return res.status(500).json({});
  }
}
