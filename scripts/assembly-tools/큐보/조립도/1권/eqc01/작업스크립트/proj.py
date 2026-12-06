import sys,json,math,numpy as np,cv2
sys.path.insert(0,'.')
from pnp import fit,cam_from,angles
spec=json.load(open(sys.argv[1],encoding='utf8')); excl=[int(v) for v in sys.argv[3].split(',')] if len(sys.argv)>3 and sys.argv[3] else []
im=cv2.imread(sys.argv[2]); H,W=im.shape[:2]
obj=[p for i,(p,q) in enumerate(spec['pts']) if i not in excl]; img=[q for i,(p,q) in enumerate(spec['pts']) if i not in excl]
best=None
for fv in range(15,71,5):
    r=fit(obj,img,W,H,fv)
    if r and (best is None or r[0]<best[0][0]): best=(r,fv)
(e,rv,tv,K),fv=best
allo=np.float32([p for p,q in spec['pts']])
pj=cv2.projectPoints(allo,rv,tv,K,None)[0].reshape(-1,2)
for i,((p,q),u) in enumerate(zip(spec['pts'],pj)): print(i,p,q,np.round(u,1).tolist(),round(float(np.hypot(*(u-q))),1), 'x' if i in excl else '')
C=cam_from(rv,tv)[0]; a=angles(C,np.array([13,-20,0.])); print('fov',fv,'err',round(float(e),2),'theta',round(math.radians(a[0]),2),'phi',round(math.radians(90-a[1]),2),'roll',round(a[2],1))
if len(sys.argv)>4:
    ex=json.loads(sys.argv[4])
    for p,u in zip(ex,cv2.projectPoints(np.float32(ex),rv,tv,K,None)[0].reshape(-1,2)): print('extra',p,np.round(u,1).tolist())
