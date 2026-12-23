// Lecture et écriture de petits fichiers JSON dans le stockage privé Vercel Blob.
// En local, DOSSIER_LOCAL les range dans un dossier à la place.
import { get, put, BlobPreconditionFailedError } from '@vercel/blob';
import { readFile, writeFile } from 'node:fs/promises';

const local = process.env.DOSSIER_LOCAL;

export async function lire(nom) {
  if (local) { try { return { donnees: JSON.parse(await readFile(`${local}/${nom}`, 'utf8')) }; } catch (e) { if (e.code === 'ENOENT') return null; throw e; } }
  const r = await get(nom, { access: 'private', useCache: false });
  return r?.stream ? { donnees: await new Response(r.stream).json(), etag: r.blob.etag } : null;
}

// Renvoie false si le fichier a changé entre-temps : il faut alors relire et recommencer.
export async function ecrire(nom, donnees, etag) {
  const texte = JSON.stringify(donnees);
  if (local) { try { await writeFile(`${local}/${nom}`, texte, { flag: etag === null ? 'wx' : 'w' }); return true; } catch (e) { if (e.code === 'EEXIST') return false; throw e; } }
  try {
    await put(nom, texte, { access: 'private', contentType: 'application/json', addRandomSuffix: false, ...(etag ? { ifMatch: etag } : { allowOverwrite: false }) });
    return true;
  } catch (e) {
    if (e instanceof BlobPreconditionFailedError || /already exists/i.test(e.message)) return false;
    throw e;
  }
}
