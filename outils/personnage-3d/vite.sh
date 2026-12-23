# aperçu rapide sans tissu : vite.sh <pas> <gestes...>
cd /home/user/r3d2; p=$1; shift; export VITE=1 SORTIE=/tmp/vit SPP=2 SUB=1 FILS=1
for k in "$@"; do rm -rf /tmp/vit/$k; echo $k; done | xargs -P 4 -I{} sh -c "python3 rendu.py {} 400 $p >/tmp/v_{} 2>&1 || tail -3 /tmp/v_{}"
python3 pl.py /tmp/vit "$@"
