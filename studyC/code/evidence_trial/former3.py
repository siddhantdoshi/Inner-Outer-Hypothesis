"""Lean transformer. Every word in every language is a token. Inside a word: gather from languages sharing my form, from near ones sharing it, and from near ones that do not (worked out once). Between words: attention through 8 shared summary points per language."""
import torch; from torch import nn
class Block(nn.Module):
    def __init__(s,h,p,g=8):
        super().__init__(); s.m=nn.Linear(3*h,h); s.ind=nn.Parameter(torch.randn(g,h)*.3); s.k2,s.v2,s.q3,s.v3=[nn.Linear(h,h) for _ in range(4)]; s.n=nn.ModuleList([nn.LayerNorm(h) for _ in range(3)]); s.f=nn.Sequential(nn.Linear(h,2*h),nn.GELU(),nn.Dropout(p),nn.Linear(2*h,h)); s.d=nn.Dropout(p)
    def forward(s,x,P,ok):
        y=s.n[0](x); x=x+s.d(s.m(torch.cat([p@y for p in P],-1))); y=s.n[1](x); H=y.shape[-1]; a=torch.softmax((s.k2(y)@s.ind.T/H**.5).masked_fill(ok[...,None]==0,-1e4),1).permute(0,2,3,1); g=a@s.v2(y).transpose(1,2); z=torch.softmax(s.q3(y).transpose(1,2)@g.transpose(2,3)/H**.5,-1); x=x+s.d((z@s.v3(g)).transpose(1,2)); return x+s.d(s.f(s.n[2](x)))
class Former(nn.Module):
    def __init__(s,n,dist,typ,h=64,depth=3,p=.15,c=64,words=None):
        super().__init__(); d=torch.tensor(dist/1000.,dtype=torch.float32); s.register_buffer('near',torch.exp(-d/.35)); s.register_buffer('typ',typ.clone()); s.words=words; s.ctx=nn.Sequential(nn.Linear(n,256),nn.GELU(),nn.LayerNorm(256),nn.Dropout(.35),nn.Linear(256,c)); s.lang=nn.Embedding(31,h); s.kind=nn.Embedding(3,h); s.old=nn.Embedding(3,h); s.share=nn.Linear(2,h); s.b=nn.ModuleList([Block(h,p) for _ in range(depth)]); s.g=nn.Linear(h,1); s.out=nn.Sequential(nn.Linear(4*h+c,192),nn.GELU(),nn.Dropout(.3),nn.Linear(192,1))
    def forward(s,x,W,O):
        t=s.typ[:W.shape[1]]
        if s.training and s.words: # a different part of the words at every step: faster, and no single word can be learnt by heart
            i=torch.cat([torch.randperm(93,device=W.device)[:s.words[0]],93+torch.randperm(59,device=W.device)[:s.words[1]]]); W,O,t=W[:,i],O[:,i],t[i]
        W=W.float(); miss=W[...,0]==255; ok=(~miss).float(); a,b=W[...,0],W[...,1]; eq=lambda p,q:p[...,None]==q[...,None,:]; same=(eq(a,a)|eq(a,b)|eq(b,a)|eq(b,b)).float()*ok[...,None]*ok[:,:,None]; r=lambda m:m/m.sum(-1,keepdim=True).clamp(min=1e-3); nr=s.near*ok[:,:,None]; P=(r(same),r(same*s.near),r((1-same)*nr)); sh=torch.stack([same.mean(3),(same*s.near).sum(3)/s.near.sum(1)],-1)
        u=s.lang.weight[None,None]+s.kind(t)[None,:,None]+s.share(sh)+s.old(torch.where(miss,2,O.long()))
        for l in s.b: u=l(u,P,ok)
        w=(u*ok[...,None]).sum(2)/ok.sum(2,keepdim=True).clamp(min=1); p=[]
        for k in(0,1): v=w[:,t==k]; q=torch.softmax(s.g(v),1); p+=[v.mean(1),(q*v).sum(1)]
        return s.out(torch.cat(p+[s.ctx(x)],1))[:,0]
