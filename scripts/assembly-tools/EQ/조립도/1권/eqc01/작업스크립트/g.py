import runpy,sys,numpy as np,os
sys.path.insert(0,'.')
import asmpath
A=runpy.run_path('eqc01.py',run_name='probe')["A"]
os.chdir('.')
for k,st in enumerate(A.steps[:10],1):
    for q in st.parts:
        print(k,q.name,q.n,np.round(q.p,1),"holes:"," ".join("%s(%.1f,%.1f,%.1f)"%((h['id'],)+tuple(q.p+q.R@np.array(h['pos'],float))) for h in q.conn['holes'][:9]))
        print("      pegs:"," ".join("%s(%.1f,%.1f,%.1f)"%((h['id'],)+tuple(q.p+q.R@np.array(h['pos'],float))) for h in q.conn['pegs']))
