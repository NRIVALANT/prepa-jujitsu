// Vérifie les règles d'adaptation : node outils/tests/regles.cjs
const fs=require('fs'),L=f=>fs.readFileSync(__dirname+'/../../src/'+f,'utf8');
const app=L('app.js').split('/* ---------- Vues')[0];
const T=new Function('localStorage',L('data.js')+L('adapte.js')+app+`;return{seance,prevu,plus,nettoyer,semaine,EX,series,set:x=>{S=nettoyer(x)}}`)({getItem:()=>null,setItem(){}});
let ko=0;const ok=(t,v)=>{if(!v)ko++;console.log(v?'ok   ':'ECHEC',t)};
const voir=d=>{const q=T.seance(d);console.log(`  ${d} S${T.semaine(d)} | ${q.t} | ${q.s}\n    ${q.l.map(x=>x.ex+' '+x.dose).join(', ')}\n    > ${q.raisons.join(' / ')}`);return q};
const a=(o)=>Object.fromEntries(Object.entries(o).map(([k,v])=>[k+'/x1',v]));
const tot=q=>q.l.reduce((s,x)=>s+T.series(x.dose),0);
// 1. sans rien noter : programme identique à l'écrit
T.set({});let same=true;for(let d='2026-12-20';d<'2027-03-20';d=T.plus(d,1)){const p=T.prevu(d),q=T.seance(d);if(JSON.stringify(p.l)!=JSON.stringify(q.l)||p.t!=q.t||q.raisons.length)same=false}ok('rien noté = rien changé',same);
// 2. reprise
T.set({activites:a({'2026-12-26':'course,20,1'})});ok('course compte',voir('2026-12-26').l.length==0);ok('repos lendemain',voir('2026-12-27').l.length==0);ok('semaine suivante normale',voir('2026-12-28').l.length>0);
T.set({activites:a({'2026-12-29':'fractionne,20,3,5,5'}),faits:{'2026-12-31':{'s0-pompes':2}}});voir('2026-12-28');voir('2026-12-29');ok('2 faites',voir('2027-01-02').l.length==0);ok('cochée = gardée',voir('2026-12-31').l.length>0);
// 3. cours manqué, chaque jour, chaque bloc
for(const [w,d0] of [[1,'2027-01-11'],[5,'2027-02-08'],[8,'2027-03-01'],[9,'2027-03-08']])for(let i=0;i<4;i++){const d=T.plus(d0,i);T.set({choix:{[d]:'absent'}});const q=voir(d);ok('manqué',w==9?!q.soir&&(i>1||!q.raisons.length):q.soir&&q.l.length>=3);
 const ks=q.l.map(x=>x.i+x.ex);ok('lignes uniques et existantes',new Set(ks).size==ks.length&&q.l.every(x=>T.EX[x.ex]));
 const p=T.prevu(d).l;ok('index prévus gardés',w==9||p.every(x=>q.l.some(y=>y.i==x.i&&y.ex==x.ex)))}
// 4. samedi vers dimanche
T.set({choix:{'2027-01-16':'absent'}});ok('samedi vidé',voir('2027-01-16').l.length==0);ok('dimanche',voir('2027-01-17').l.length>5);T.set({choix:{'2027-03-06':'absent'}});voir('2027-03-06');ok('S8 pas reporté',voir('2027-03-07').l.length==0);
// 5. fatigue
T.set({activites:a({'2027-01-22':'course,60,3'})});ok('samedi allégé',tot(voir('2027-01-23'))<tot(T.prevu('2027-01-23')));
T.set({activites:a({'2027-01-22':'fractionne,20,3,5,5'})});voir('2027-01-23');
T.set({activites:a({'2027-01-22':'course,20,1'})});ok('petite sortie : rien',voir('2027-01-23').raisons.length==0);
T.set({activites:a({'2027-01-24':'foot,90,3'})});voir('2027-01-25');
T.set({activites:a({'2027-01-25':'foot,90,2'})});ok('foot du lundi noté : pas un plus',voir('2027-01-26').raisons.length==0);
T.set({activites:a({'2027-01-27':'course,20,2'})});ok('corde retirée',!voir('2027-01-27').l.some(x=>x.ex=='corde'));
T.set({activites:a({'2027-01-27':'boxe,75,2'})});ok('boxe habituelle : corde gardée',voir('2027-01-27').l.some(x=>x.ex=='corde'));
T.set({activites:a({'2027-01-25':'fractionne,20,3,5,5'}),choix:{'2027-01-25':'absent'}});ok('course à la place',!voir('2027-01-25').l.some(x=>x.ex=='shadow'));ok('lendemain normal',voir('2027-01-26').raisons.length==0);
// 6. genoux
T.set({genou:{'2027-02-12':'gene'}});ok('sauts retirés le lendemain',!voir('2027-02-13').l.some(x=>x.ex=='petits-sauts'));
T.set({genou:{'2027-02-12':'gene','2027-02-13':'ok'}});ok('ok le lendemain : normal',voir('2027-02-13').l.some(x=>x.ex=='petits-sauts'));
T.set({genou:{'2027-02-11':'mal'},choix:{'2027-02-11':'absent'}});ok('douleur : pas de pieds-poings',!voir('2027-02-11').l.some(x=>x.ex=='pieds-poings'));
T.set({activites:a({'2027-01-22':'course,60,3'}),choix:{'2027-01-23':'prevu'}});ok('annuler',tot(voir('2027-01-23'))==tot(T.prevu('2027-01-23')));
// 7. affûtage et données douteuses
T.set({activites:a({'2027-03-09':'course,40,3'})});voir('2027-03-09');voir('2027-03-10');ok('jour J intact',T.seance('2027-03-13').jourJ);
const s=T.nettoyer({activites:{'2027-01-01/a':'course,999,2','2027-01-01/b':'constructor,20,2','x/y':'course,20,2','2027-01-01/c':5,'2027-01-01/d':'velo,20,2'},choix:{'2027-01-01':'<b>','2027-01-02':'absent'}});ok('données douteuses rejetées',Object.keys(s.activites).length==1&&Object.keys(s.choix).length==1);
console.log('ECHECS',ko);
