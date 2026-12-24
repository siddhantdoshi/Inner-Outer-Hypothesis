"""Dry run: do the List A files load, and does data with no geography stay clear of TWO? Every row is scrambled across languages, so nothing about the real result is shown. Usage: list_dry_run.py seeds [matrix files, comma-separated; default List A]"""
import os,sys; os.environ['NODES']='results/list_nodes.csv'; sys.path.insert(0,'code'); import numpy as np,pandas as pd,bayes_masked as K; from bayes_model import L,E
F=(sys.argv[2] if len(sys.argv)>2 else 'list_a_matrix').split(','); S=np.vstack([pd.read_csv(f'results/{f}.csv')[list(L.Name)].values for f in F])
for seed in map(int,sys.argv[1].split(',')):
    R=np.random.default_rng(seed); X=np.array([R.permutation(r) for r in S]); r=K.fit((X==1).astype(int),(X>=0).astype(int),N=100,seed=seed)
    print(f'{len(L)} languages, {len(E)} links, {len(S)} forms from {"+".join(F)}, scrambled with seed {seed}: log10 Bayes factor for TWO {r[0]:.1f}, share carried {r[1]:.2f}',flush=True)
