cd /home/user/r3d2; export DOJO=1 SPP=24 FILS=1 ZONE=1 SORTIE=/home/user/r3d2/final
for k in combo uchikomi lever squatChaise genouElas lateral fenteBasse montees; do for t in 0 1 2 3; do [ -f final/$k/ok$t ] || echo $k $t; done; done | xargs -P4 -L1 bash -c 'TOUR=$1/4 python3 rendu.py $0 800 >/tmp/f_$0_$1.log 2>&1 && touch final/$0/ok$1'
