// Vérifie les règles d'adaptation : node outils/tests/regles.cjs
const fs=require('fs'),L=f=>fs.readFileSync(__dirname+'/../../src/'+f,'utf8');
const app=L('app.js').split('/* ---------- Vues')[0];
const T=new Function('localStorage',L('data.js')+L('adapte.js')+app+`;return{duree,minutes,phases,barre,seance,prevu,plus,nettoyer,semaine,EX,series,typeDe,lireTexte,set:x=>{S=nettoyer(x)}}`)({getItem:()=>null,setItem(){}});
let ko=0;const ok=(t,v)=>{if(!v)ko++;console.log(v?'ok   ':'ECHEC',t)};
const voir=d=>{const q=T.seance(d);console.log(`  ${d} S${T.semaine(d)} | ${q.t} | ${q.s}\n    ${q.l.map(x=>x.ex+' '+x.dose).join(', ')}\n    > ${q.raisons.join(' / ')}`);return q};
const a=(o)=>Object.fromEntries(Object.entries(o).map(([k,v])=>[k+'/x1',v]));
const tot=q=>q.l.reduce((s,x)=>s+T.series(x.dose),0);
// 1. sans rien noter : programme identique à l'écrit
T.set({});let same=true;for(let d='2027-01-11';d<'2027-03-20';d=T.plus(d,1)){const p=T.prevu(d),q=T.seance(d);if(JSON.stringify(p.l)!=JSON.stringify(q.l)||q.raisons.length)same=false}ok('rien noté = rien changé',same);
// 2. avant le programme : mardi et samedi
let n=[];for(let d='2026-12-23';d<'2027-01-11';d=T.plus(d,1))if(T.seance(d).l.length)n.push(d);ok('séances '+n,n.join()=='2026-12-26,2026-12-29,2027-01-02,2027-01-05,2027-01-09');for(const d of ['2027-01-02','2027-01-05'])ok('apprentissage : 2 séries, sans cardio',T.seance(d).l.every(x=>/^2 x/.test(x.dose)));voir('2027-01-02');voir('2027-01-05');voir('2026-12-26');voir('2026-12-27');
T.set({activites:a({'2026-12-26':'course,20,1|Course'})});ok('course du samedi : remplace',voir('2026-12-26').l.length==0);voir('2026-12-27');
T.set({activites:a({'2026-12-28':'course,20,3,5,5'})});ok('couru lundi : mardi repos',voir('2026-12-29').l.length==0);ok('mercredi séance',voir('2026-12-30').l.length>0);
T.set({choix:{'2026-12-29':'absent'}});ok('reportée',voir('2026-12-29').l.length==0&&voir('2026-12-30').l.length>0);
T.set({activites:{'2026-12-28/a':'course,20,2','2026-12-30/b':'velo,40,2'}});ok('deux déjà faites',voir('2027-01-02').l.length==0);
T.set({choix:{'2026-12-24':'prevu'}});ok('séance quand même',voir('2026-12-24').l.length>0);
// 3. cours manqué, chaque jour, chaque bloc
for(const [w,d0] of [[1,'2027-01-11'],[5,'2027-02-08'],[8,'2027-03-01'],[9,'2027-03-08']])for(const i of [0,2,3]){const d=T.plus(d0,i);T.set({choix:{[d]:'absent'}});const q=voir(d);ok('manqué',w==9?!q.soir:q.soir&&q.l.length>=3);
 const ks=q.l.map(x=>x.i+x.ex);ok('lignes uniques et existantes',new Set(ks).size==ks.length&&q.l.every(x=>T.EX[x.ex]));
 if(w!=9)ok('index prévus gardés',T.prevu(d).l.every(x=>q.l.some(y=>y.i==x.i&&y.ex==x.ex.replace('uchikomi-duo','uchikomi'))))}
// 4. samedi vers dimanche
T.set({choix:{'2027-01-16':'absent'}});ok('samedi vidé',voir('2027-01-16').l.length==0);ok('dimanche',voir('2027-01-17').l.length>5);T.set({choix:{'2027-03-06':'absent'}});voir('2027-03-06');ok('S8 pas reporté',voir('2027-03-07').l.length==0);
T.set({choix:{'2027-01-19':'absent'}});ok('mardi vidé',voir('2027-01-19').l.length==0);{const q=voir('2027-01-22');ok('mardi reporté au vendredi, avec les hanches',q.l.length==10&&q.ech)}T.set({choix:{'2027-03-02':'absent'}});ok('S8 mardi pas reporté',T.seance('2027-03-05').l.length==5);
// 5. fatigue
T.set({activites:a({'2027-01-22':'course,60,3'})});ok('samedi allégé',tot(voir('2027-01-23'))<tot(T.prevu('2027-01-23')));
T.set({activites:a({'2027-01-22':'fractionne,20,3,5,5'})});voir('2027-01-23');
T.set({activites:a({'2027-01-22':'course,20,1'})});ok('petite sortie : rien',voir('2027-01-23').raisons.length==0);
T.set({activites:a({'2027-01-24':'foot,90,3'})});voir('2027-01-25');
T.set({activites:a({'2027-01-25':'foot,90,2'})});ok('foot du lundi noté : pas un plus',voir('2027-01-26').raisons.length==0);
T.set({activites:a({'2027-01-27':'course,20,2'})});ok('corde retirée',!voir('2027-01-27').l.some(x=>x.ex=='corde'));
T.set({activites:a({'2027-01-27':'boxe,75,2'})});ok('boxe habituelle : corde gardée',voir('2027-01-27').l.some(x=>x.ex=='corde'));
T.set({activites:a({'2027-01-25':'fractionne,20,3,5,5'}),choix:{'2027-01-25':'absent'}});ok('course à la place',!voir('2027-01-25').l.some(x=>x.ex=='shadow'));ok('lendemain normal',voir('2027-01-26').raisons.length==0);
T.set({activites:a({'2027-01-22':'course,60,3'}),choix:{'2027-01-23':'prevu'}});ok('annuler',tot(voir('2027-01-23'))==tot(T.prevu('2027-01-23')));
// 7. affûtage et données douteuses
T.set({activites:a({'2027-03-09':'course,40,3'})});voir('2027-03-09');voir('2027-03-10');ok('jour J intact',T.seance('2027-03-13').jourJ);
const s=T.nettoyer({activites:{'2027-01-01/a':'course,999,2','2027-01-01/b':'constructor,20,2','x/y':'course,20,2','2027-01-01/c':5,'2027-01-01/d':'velo,20,2'},choix:{'2027-01-01':'<b>','2027-01-02':'absent'}});ok('données douteuses rejetées',Object.keys(s.activites).length==1&&Object.keys(s.choix).length==1);
// 8. saisie libre
for(const [t,k] of [['je suis allé courir','course'],['Course','course'],['cours de boxe','boxe'],['footing','course'],['Five entre potes','foot'],['cours de jiu-jitsu','jj'],['escalade','autre'],['VTT','velo'],['judo','jj'],['course à pied','course']])ok(t+' = '+T.typeDe(t),T.typeDe(t)==k);
ok('texte complet',JSON.stringify(T.lireTexte('couru 20 min, 5 min vite 5 min lent'))=='{"min":"20","vite":"5","lent":"5"}');ok('1 h 30',T.lireTexte('foot 1h30').min=='90');
// 9. uchikomi du jeudi : blocs de 10 x 20 s
T.set({});for(const [d,n] of [['2027-01-14',1],['2027-01-21',2],['2027-02-04',2],['2027-02-25',2],['2027-03-04',1]]){const x=T.seance(d).l.find(x=>x.ex=='uchikomi-duo');ok('uchikomi '+d,x&&T.series(x.dose)==10*n&&T.duree(x.dose)==20&&x.repos==10)}
T.set({activites:a({'2027-01-20':'course,60,3'})});ok('uchikomi allégé : un bloc',voir('2027-01-21').l[0].dose=='1 bloc de 10 x 20 s');T.set({});
// 10. nouveau programme : doses de chaque semaine, barre, tests
T.set({});for(const d of ['2027-01-12','2027-01-19','2027-02-02','2027-02-09','2027-02-23','2027-03-02','2027-01-16','2027-01-23','2027-02-06','2027-02-13','2027-02-27','2027-03-06','2027-01-13','2027-01-11','2027-01-15','2027-03-08','2027-03-09','2027-03-11']){const q=voir(d);console.log('    calcul',T.minutes(q),'min');ok('exercices connus',q.l.concat(q.ech||[]).every(x=>T.EX[x.ex]&&x.dose&&T.series(x.dose)>0))}
ok('sans barre : tirage lourd',T.seance('2027-01-12').l[0].ex=='tirage-lourd');T.set({reglages:{barre:'oui'}});ok('avec barre : tractions',T.seance('2027-01-12').l[0].ex=='tractions');
ok('tests aux trois dates',['2027-01-16','2027-02-06','2027-02-27'].every(d=>T.seance(d).l[0].ex=='test')&&T.seance('2027-01-23').l[0].ex!='test');
const c=T.seance('2027-02-13').l.find(x=>x.ex=='combat');ok('cardio : 4 combats, 25 s, 3 min',T.series(c.dose)==20&&c.repos==25&&c.pause==180&&T.phases(c).reduce((s,p)=>s+p.s,0)==30);
ok('contraste : 4 tours, 3 min',T.series('4 tours de 4 exercices')==16&&T.seance('2027-02-13').l[0].pause==180);
T.set({activites:a({'2027-02-12':'course,60,3'})});voir('2027-02-13');
ok('réglages gardés',(()=>{const s=T.nettoyer({reglages:{barre:'<b>'},tests:{'2027-01-16/saut':210,'x':3},charges:{'2027-01-02/bulgare':8,'2027-01-02/<':4}});return !s.reglages.barre&&Object.keys(s.tests).length==1&&Object.keys(s.charges).length==1})());
console.log('ECHECS',ko);
