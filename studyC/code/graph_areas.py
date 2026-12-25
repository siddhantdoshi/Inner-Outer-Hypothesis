"""Neighbours by touching AREAS instead of nearest POINTS. Two languages are neighbours if at least MIN grid cells (about 13 km each) of one lie next to the other. A language left alone is joined to the nearest area.
Usage: graph_areas.py -> results/list_edges_areas.csv. Use it in the odds with GRAPH=areas"""
import sys; sys.path.insert(0,'code'); import numpy as np,pandas as pd,border_states as Q; from bayes_model import E,L
from scipy.spatial import cKDTree
NM=list(L.Name); x,y,g,_=Q.grid(); T=cKDTree(np.c_[x*.906,y]); C=np.zeros((31,31),int)
for i,j in T.query_pairs(.36): # up to three cells apart, so narrow blank strips between areas do not cut them
    if g[i]!=g[j]: C[g[i],g[j]]+=1; C[g[j],g[i]]+=1
def edges(m): return sorted((i,j) for i in range(31) for j in range(i+1,31) if C[i,j]>=m)
if __name__=='__main__':
    n=lambda e:', '.join(f'{NM[i]}-{NM[j]}' for i,j in e); A=edges(12); alone=set(range(31))-{k for e in A for k in e}; D=[]
    for i in alone: d,_=cKDTree(np.c_[x*.906,y][g!=i]).query(np.c_[x*.906,y][g==i]); k=g[g!=i][cKDTree(np.c_[x*.906,y][g!=i]).query(np.c_[x*.906,y][g==i])[1][d.argmin()]]; D.append(tuple(sorted((i,int(k)))))
    A=sorted(set(A)|set(D)); P=set(map(tuple,E)); print(f'by points: {len(P)} links; by areas: {len(A)}; in both: {len(P&set(A))}'); print('touch, but not linked by points:',n(sorted(set(A)-P))); print('linked by points, but do not touch:',n(sorted(P-set(A)))); print('joined because alone:',n(D)); print('links if 4 or 30 cells are asked for:',len(edges(4)),len(edges(30))); pd.DataFrame([(NM[i],NM[j]) for i,j in A],columns=['a','b']).to_csv('results/list_edges_areas.csv',index=False)
