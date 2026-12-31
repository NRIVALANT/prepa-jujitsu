# calcule tout à la suite, reprend où il s'est arrêté : images dans f31/, images assemblées dans pret31/
cd /home/user/r3d2; export DOJO=1 SPP=12 FILS=1 ZONE=1 SORTIE=/home/user/r3d2/f31
while pgrep -f "tissu.py" >/dev/null; do sleep 3; done
for k in tirageLourd tirageUn pompeElas poingElas kickElas; do [ -f ela/$k.npz ] || echo $k; done | xargs -r -P4 -I{} sh -c 'python3 elastique.py {} >/tmp/e_{} 2>&1'
G=${G:-bulgare souleve ecart kickVite pontUne sautSac sautLongueur tirageLourd tirageUn pompeElas poingElas gainageSac kickElas auSol accel cercles uchikomi combo corde squatLent fente montees pompe tirage saut shadow lateral pompeVite genouElas jambeCote fenteBasse papillon gainage pont}
for k in $G; do for t in 0 1 2 3; do [ -f f31/$k/ok$t ] || echo $k $t; done; done | xargs -P4 -L1 bash -c 'TOUR=$1/4 python3 rendu.py $0 800 >/tmp/f_$0_$1.log 2>&1 && touch f31/$0/ok$1; ls f31/$0/ok* 2>/dev/null | wc -l | grep -q 4 && [ -f f31/$0/fond.png ] && mkdir pret31/.$0 2>/dev/null && python3 assembler.py f31 pret31 $0 >>/tmp/assemble.log 2>&1'
echo fini > /tmp/chaine.fini
