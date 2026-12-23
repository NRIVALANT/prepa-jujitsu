# calcule tous les gestes, 4 à la fois
cd /home/user/r3d2; export FILS=1 SPP=10; unset VITE POSE SORTIE SUB NU
for k in combo shadow saut hanches uchikomi epaules squatLent kickLent fente squatChaise montees pompeVite lever genouElas jambeCote tirage pompe pont pontNu lateral papillon fenteBasse corde gainage; do [ -f out/$k/temps.json ] || echo $k; done | xargs -P 4 -I{} sh -c 'python3 rendu.py {} >/tmp/r_{} 2>&1 && echo fini {} >>/tmp/fini2 || echo RATE {} >>/tmp/fini2'
