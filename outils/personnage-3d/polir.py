"""Retire de ela/<geste>.npz les sauts d'une seule image (médiane sur trois images, hors des mains)."""
import sys,numpy as np
for k in sys.argv[1:]:
    d=dict(np.load(f'ela/{k}.npz'))
    for b in range(9):
        if f'X{b}' not in d or d[f'f{b}']:continue
        X=d[f'X{b}'];M=np.median([np.roll(X,1,0),X,np.roll(X,-1,0)],0);w=np.zeros(X.shape[1]);w[10:-10]=1;w=np.convolve(w,np.ones(7)/7,'same')[None,:,None]
        d[f'X{b}']=(X*(1-w)+M*w).astype('f');Y=d[f'X{b}'];a=lambda X:np.linalg.norm(np.roll(X,-1,0)-2*X+np.roll(X,1,0),axis=2).max()*100;print(k,b,'à-coup',a(X).round(1),'->',a(Y).round(1))
    np.savez_compressed(f'ela/{k}.npz',**d)
