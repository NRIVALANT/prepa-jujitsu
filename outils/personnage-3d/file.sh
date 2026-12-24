# file d'attente des calculs : ajoute des gestes dans file.txt, un par ligne ; « fin » arrête
cd /home/user/r3d2; export FILS=1 SPP=8 SORTIE=/home/user/r3d2/out6; touch file.txt; i=1
while :; do k=$(sed -n "${i}p" file.txt); [ "$k" = fin ] && break; [ -z "$k" ] && { sleep 3; continue; }
 until [ -f tis/$k.npz ]; do sleep 2; done; sleep 1; for t in 0 1 2 3; do TOUR=$t/4 python3 rendu.py $k 720 >/tmp/r_${k}_$t.log 2>&1 & done; wait
 mkdir -p /mnt/project-files/appli-prepa/images-3d; cp -r out6/$k /mnt/project-files/appli-prepa/images-3d/; echo "$(date +%T) $k $(ls out6/$k/*.png|wc -l)"; i=$((i+1)); done
