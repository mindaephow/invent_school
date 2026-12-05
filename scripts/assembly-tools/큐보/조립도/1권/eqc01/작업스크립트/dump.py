import sys,os,runpy,json
sys.path.insert(0,os.getcwd()); import asmpath
import numpy as np
g=runpy.run_path(asmpath.find('eqc01.py') if hasattr(asmpath,'find') else '큐보/조립도/1권/eqc01/eqc01.py',run_name='probe'); A=g['A']
names=sys.argv[1:]
for k in names:
    q=g[k]; print('==',k,q.name,np.round(q.p,2).tolist())
    for kind in ('pegs','holes'):
        for c in q.conn[kind]:
            w=q.world(kind[:-1],c); print('  ',kind[:-1],c['id'],np.round(w['pos'],1).tolist(),np.round(w['dir'],2).tolist(),w.get('len'))
