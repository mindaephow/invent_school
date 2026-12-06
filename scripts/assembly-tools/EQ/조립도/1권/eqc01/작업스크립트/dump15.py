import sys,runpy,numpy as np
sys.path.insert(0,'.'); import asmpath
g=runpy.run_path('EQ/조립도/1권/eqc01/eqc01.py',run_name='x')
def show(nm,ids=None):
    p=g[nm]
    for kind in ('holes','pegs'):
        for c in p.conn.get(kind,[]):
            if ids and c['id'] not in ids: continue
            if c.get('notch'): continue
            w=p.world('hole' if kind=='holes' else 'peg',c)
            print(nm,kind,c['id'],np.round(w['pos'],1).tolist(),np.round(w['dir'],0).tolist(),w.get('len'))
for n in ('LG1','LG2','LG3','LG4'): show(n,['h1','h2','h7'])
for n in ('BO1','BO2'): print(n,np.round(g[n].p,2).tolist(),g[n].conn.get('size'))
for n in ('FT1','FT3'): print(n,np.round(g[n].p,2).tolist()); show(n,['h1','h2'])
for n in ('M5','B2','L5a','L5b','L1a','L1b','W12','T3c','T3a','T3b','Y5','Y8','O8','B2s','TF'):
    p=g[n]; print(n,p.n,np.round(p.p,2).tolist())
