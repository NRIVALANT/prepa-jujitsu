# Prépa jujitsu

Appli personnelle de préparation aux championnats de France de jujitsu fighting : séance du jour, exercices animés, repas, suivi.

- `src/` : `data.js` (exercices, programme, recettes, menus), `fig.js` (animations), `app.js` (écrans), `adapte.js` (ajuste le programme selon les activités notées et les cours manqués ; vérifier avec `node outils/tests/regles.cjs`), `synchro.js` (même suivi sur tous les appareils), `style.css`, `sw.js` (hors connexion).
- `videos/` : un mouvement par fichier, en boucle. `img/` : positions fixes et photos (crédits dans `img/credits.txt`). `polices/`, `icones/`.
- `api/suivi.js` : accès par mot de passe et fusion du suivi. `api/_stockage.js` : seul fichier lié au stockage (Vercel Blob privé).
- `construire.mjs` : assemble le site dans `public/`. Lancer avec `npm run build`. Vercel le fait à chaque envoi sur `main`.
- `outils/` : scripts qui fabriquent les images des mouvements (Blender) et la version en un seul fichier. Les chemins y sont ceux de la machine d'origine. Le personnage part du corps et des textures MakeHuman (CC0, repris du dépôt `NastyFFM/HumanGenWeb`) : `gestes.py`, `main.py` et `rapides.py` décrivent les gestes animés à la main, `modele.py` les refait d'après de vraies démonstrations (mesures dans `releves/`, tirées de vidéos libres et de la base Carnegie Mellon ; les vidéos elles-mêmes ne sont pas reprises), `capture.py` reprend les gestes captés sur de vraies personnes (base Carnegie Mellon, fichiers BVH du dépôt `una-dinosauria/cmu-mocap`, à télécharger à part), `tissu.py` simule le short, `elastique.py` la bande élastique (elle s'enroule sur le corps), `decor.py` fait le dojo, `rendu.py <geste>` calcule les images, `tout.sh` les enchaîne, `assembler.py` pose le personnage sur le décor fixe, puis `videos.py` encode les vidéos.

Mot de passe oublié : supprimer `acces.json` dans le stockage du projet sur Vercel, puis en choisir un nouveau dans l'onglet Suivi. Le suivi est conservé.
