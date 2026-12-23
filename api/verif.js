import { del } from '@vercel/blob';
import { ecrire, lire } from './_stockage.js';
// Essai temporaire du stockage, sur une branche à part.
export default async function handler(req, res) {
  const r = [], n = 'verif.json';
  try {
    await del(n).catch(e => r.push('del ' + e.message));
    r.push(['absent', await lire(n)]); r.push(['creer', await ecrire(n, { a: 1 }, null)]); r.push(['recreer', await ecrire(n, { a: 9 }, null)]);
    const x = await lire(n); r.push(['lu', x]); r.push(['maj', await ecrire(n, { a: 2 }, x.etag)]); r.push(['maj perimee', await ecrire(n, { a: 3 }, x.etag)]);
    r.push(['relu', await lire(n)]); await del(n);
    r.push(['acces existe', Boolean(await lire('acces.json'))]);
  } catch (e) { r.push(['ERREUR', e.name, e.message]); }
  res.setHeader('Cache-Control', 'no-store'); res.status(200).json(r);
}
