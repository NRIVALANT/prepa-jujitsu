# tous les gestes, quatre calculs en parallèle ; relancer reprend où ça s'est arrêté
cd /home/user/r3d2; export DOJO=1 SPP=24 FILS=1 ZONE=1 SORTIE=/home/user/r3d2/final; G="uchikomi tirage squatChaise pont jambeCote genouElas epaules pompe squatLent shadow combo kickLent fente lever hanches lateral gainage pontNu fenteBasse papillon montees saut corde pompeVite"
for t in 0 1 2 3; do (for k in $G; do [ -f final/$k/ok$t ] && continue; TOUR=$t/4 python3 rendu.py $k 800 >/tmp/f_${k}_$t.log 2>&1 && touch final/$k/ok$t; done) & done; wait
