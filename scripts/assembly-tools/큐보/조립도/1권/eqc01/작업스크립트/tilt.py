import json,sys,math,numpy as np,cv2
sys.path.insert(0,'.')
from pnp import fit,cam_from,angles
S=sys.argv[1]; sp=json.load(open(S+'/m13.json',encoding='utf8'))
obj=[p for p,q in sp['pts']]+[p for p,q in sp['check']]; img=[q for p,q in sp['pts']]+[q for p,q in sp['check']]
im=cv2.imread('refs/eqc01/13.jpg');H,W=im.shape[:2]
e,rv,tv,K=fit([p for p,q in sp['pts']],[q for p,q in sp['pts']],W,H,15)
C,fwd,up,right=cam_from(rv,tv)
f=np.array(fwd,float)/np.linalg.norm(fwd); u=np.array(up,float); u-=f*(u@f); u/=np.linalg.norm(u); r=np.cross(f,u)
th,ph=-0.31,1.30
d=np.array([math.sin(th)*math.sin(ph),math.cos(ph),math.cos(th)*math.sin(ph)]); f2=-d
u2=np.array([0,1,0.])-f2*f2[1]; u2/=np.linalg.norm(u2); r2=np.cross(f2,u2)
M=np.stack([r2,u2,f2],1)@np.stack([r,u,f],1).T
print('m',[[round(float(v),6) for v in row] for row in M],'det',np.linalg.det(M),'angle',math.degrees(math.acos((np.trace(M)-1)/2)))
t=lambda p:[round(float(v),3) for v in M@np.array(p,float)]
sp2=dict(sp); sp2['pts']=[[t(p),q] for p,q in sp['pts']]; sp2['check']=[[t(p),q] for p,q in sp['check']]
sp2['grid']={k:t(v) for k,v in sp['grid'].items()}
sp2['note']=sp['note']+' (xform 13번 화면 좌표)'
json.dump(sp2,open(S+'/m13x.json','w',encoding='utf8'),ensure_ascii=False)
