import base64
F='/home/user/fonts/node_modules/'
b=lambda p:base64.b64encode(open(F+p,'rb').read()).decode()
face=lambda n,w,p:"@font-face{font-family:'%s';font-weight:%s;font-display:swap;src:url(data:font/woff2;base64,%s) format('woff2')}"%(n,w,b(p))
r=lambda p:open(p,encoding='utf8').read()
fonts=face('Hanken Grotesk','300 800','@fontsource-variable/hanken-grotesk/files/hanken-grotesk-latin-wght-normal.woff2')
icon="data:image/svg+xml,"+"%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='7' fill='%231f2a3c'/%3E%3Cpath d='M3 14h26v6H3z' fill='%23ffffff'/%3E%3C/svg%3E"
import json,glob,os
u=lambda p:'data:image/webp;base64,'+base64.b64encode(open(p,'rb').read()).decode()
M=json.load(open('img/meta.json'))
IMG=dict(pl={k:dict(u=u(f'img/pl-{k}.webp'),c=m['c'],l=m['l'],n=m['n'],**({'t':m['t']} if 't' in m else {})) for k,m in M.items()},fx={k:[u(f'img/fx-{k}-{i}.webp') for i in (0,1)] for k in M},ph={os.path.basename(f)[3:-5]:u(f) for f in sorted(glob.glob('img/ph-*'))})
html=f'''<!DOCTYPE html>
<html lang="fr"><head><meta charset="utf-8"><title>Prépa jujitsu</title>
<meta name="claude:search" content="Appli de préparation au jujitsu fighting : séance du jour, exercices avec personnage 3D animé, menus de la semaine, recettes en photos, liste de courses et suivi du poids. On y coche ses séries, on lance un minuteur et on change ses repas. Style sobre en bleu indigo nuancé, grandes photos de plats.">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><meta name="theme-color" content="#1f2a3c"><link rel="icon" href="{icon}">
<style>
{fonts}
{r('style.css')}</style></head><body>
<nav aria-label="Sections"></nav><main></main>
<div id="minuteur" hidden><span id="mr" role="timer"></span><span id="mt"></span><button data-a="stop">Arrêter</button></div>
<script>
{{
const IMG = {json.dumps(IMG)};
{r('data.js')}
{r('fig.js')}
{r('adapte.js')}
{r('app.js')}
}}
</script></body></html>'''
open('prepa-jujitsu.html','w',encoding='utf8').write(html);print(len(html))
