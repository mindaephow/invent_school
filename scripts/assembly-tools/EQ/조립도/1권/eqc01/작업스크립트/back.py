import sys,json,numpy as np,cv2
sys.path.insert(0,'.')
from pnp import fit
spec=json.load(open(sys.argv[1])); excl=[14,15,16]
im=cv2.imread(sys.argv[2]); H,W=im.shape[:2]
obj=[p for i,(p,q) in enumerate(spec['pts']) if i not in excl]; img=[q for i,(p,q) in enumerate(spec['pts']) if i not in excl]
best=min((r for r in ((fit(obj,img,W,H,f)) for f in range(15,71,5)) if r),key=lambda r:r[0])
e,rv,tv,K=best; R=cv2.Rodrigues(rv)[0]; C=(-R.T@tv).ravel()
def back(u,y):
    d=R.T@np.linalg.solve(K,np.array([u[0],u[1],1.])); t=(y-C[1])/d[1]; p=C+t*d; return np.round(p,1).tolist()
for u in json.loads(sys.argv[3]): print(u, back(u,float(sys.argv[4])))
