cd /home/user/r3d2; grep -v fin file.txt | xargs -P 4 -I{} sh -c '[ -f tis/{}.npz ] || python3 tissu.py {} > /tmp/ts_{} 2>&1; tail -1 /tmp/ts_{}' > simul.log 2>&1
