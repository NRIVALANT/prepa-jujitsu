// Assemble le site dans public/ : une page, un script, un style, et des images au nom versionné.
import { createHash } from 'node:crypto';
import { cpSync, mkdirSync, readFileSync, readdirSync, rmSync, writeFileSync } from 'node:fs';

const lire = f => readFileSync(f, 'utf8'), empreinte = b => createHash('sha256').update(b).digest('hex').slice(0, 10);
rmSync('public', { recursive: true, force: true }); mkdirSync('public/f', { recursive: true });
const fichiers = ['/'];
const poser = (nom, contenu) => { const i = nom.lastIndexOf('.'), u = `/f/${nom.slice(0, i)}.${empreinte(contenu)}${nom.slice(i)}`; writeFileSync('public' + u, contenu); fichiers.push(u); return u; };

const image = Object.fromEntries(readdirSync('img').filter(f => f.endsWith('.webp')).map(f => [f.slice(0, -5), poser(f, readFileSync('img/' + f))]));
// Vidéos des mouvements, une par thème. VIDEOS=dossier : autres fichiers (les tests lisent du .webm).
const dossier = process.env.VIDEOS || 'videos', video = {};
for (const f of readdirSync(dossier).sort()) { const [, k, c] = f.match(/^(\w+)-(clair|sombre)\./); (video[k] ??= [])[c === 'clair' ? 0 : 1] = poser(f, readFileSync(`${dossier}/${f}`)); }
const IMG = {
  v: video,
  fx: Object.fromEntries(Object.keys(video).map(k => [k, [image[`fx-${k}-0`], image[`fx-${k}-1`]]])),
  ph: Object.fromEntries(Object.keys(image).filter(k => k.startsWith('ph-')).map(k => [k.slice(3), image[k]])),
};
const police = poser('hanken-grotesk.woff2', readFileSync('polices/hanken-grotesk.woff2'));
const style = poser('style.css', `@font-face{font-family:'Hanken Grotesk';font-weight:300 800;font-display:swap;src:url(${police}) format('woff2')}\n` + lire('src/style.css'));
const script = poser('appli.js', `{\nconst IMG = ${JSON.stringify(IMG)};\n${['data', 'fig', 'adapte', 'app', 'synchro'].map(f => lire(`src/${f}.js`)).join('\n')}\n}\n`);

cpSync('icones', 'public/icones', { recursive: true });
fichiers.push('/manifest.webmanifest', '/icones/icone-192.png');
writeFileSync('public/manifest.webmanifest', JSON.stringify({ name: 'Prépa jujitsu', short_name: 'Prépa', lang: 'fr', start_url: '/', scope: '/', display: 'standalone', background_color: '#1f2a3c', theme_color: '#1f2a3c', icons: [
  { src: '/icones/icone-192.png', sizes: '192x192', type: 'image/png' }, { src: '/icones/icone-512.png', sizes: '512x512', type: 'image/png' }, { src: '/icones/masque-512.png', sizes: '512x512', type: 'image/png', purpose: 'maskable' }] }));
const page = `<!DOCTYPE html>
<html lang="fr"><head><meta charset="utf-8"><title>Prépa jujitsu</title>
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="robots" content="noindex"><meta name="theme-color" content="#1f2a3c">
<meta name="apple-mobile-web-app-title" content="Prépa"><link rel="apple-touch-icon" href="/icones/apple.png"><link rel="icon" href="/icones/favicon.png">
<link rel="manifest" href="/manifest.webmanifest"><link rel="preload" href="${police}" as="font" type="font/woff2" crossorigin><link rel="stylesheet" href="${style}"></head><body>
<nav aria-label="Sections"></nav><main></main>
<script src="${script}" defer></script></body></html>
`;
writeFileSync('public/index.html', page);
writeFileSync('public/sw.js', lire('src/sw.js').replace('__VERSION__', empreinte(page + fichiers.join())).replace('__FICHIERS__', JSON.stringify(fichiers)));
console.log(fichiers.length + ' fichiers');
