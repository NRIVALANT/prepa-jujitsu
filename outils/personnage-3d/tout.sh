cd /home/user/r3d
for k in combo shadow pompeVite saut squatChaise hanches uchikomi corde montees epaules squatLent fente lever tirage lateral pompe pont pontNu gainage genouElas jambeCote kickLent fenteBasse papillon; do echo $k; done | xargs -P 2 -I{} sh -c 'SPP=10 python3 rendu.py {} all 0.9 >/tmp/log_{}.txt 2>&1; echo fini {} >> /tmp/fini.txt'
