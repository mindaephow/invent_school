import runpy,sys,numpy as np
sys.path.insert(0,'.'); sys.path.insert(0,'큐보/조립도/1권/eqc01')
ns=runpy.run_path('큐보/조립도/1권/eqc01/eqc01.py', run_name='probe')
for k in ('M5','L5a','L5b','L1a','L1b','B2','T3c','W12','LG1','LG2','BO1','BO2','BR3'):
    p=ns[k]; print('==',k,p.n,'p',np.round(p.p,1))
    for kind in ('peg','hole'):
        for c in p.conn[kind+'s']:
            h=p.world(kind,c); print('  ',kind,c['id'],np.round(h['pos'],1),np.round(h['dir'],2),h.get('len'))
