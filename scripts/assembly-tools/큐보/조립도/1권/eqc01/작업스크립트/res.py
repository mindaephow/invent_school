import json,sys,numpy as np,cv2
sys.path.insert(0,'.')
from pnp import fit
sp=json.load(open(sys.argv[1],encoding='utf-8')); im=cv2.imread(sys.argv[2]);H,W=im.shape[:2]
o=[p for p,q in sp['pts']];img=[q for p,q in sp['pts']]
e,rv,tv,K=fit(o,img,W,H,15)
pj=cv2.projectPoints(np.float32(o),rv,tv,K,None)[0].reshape(-1,2)
for p,q,r in zip(o,img,pj): print(p,q,np.round(r,1),round(float(np.hypot(*(r-q))),1))
