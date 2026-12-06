import sys,math,numpy as np,cv2
sys.path.insert(0,'.')
from pnp import fit,cam_from,angles
M=np.array([[1,0,0],[0,0,1],[0,-1,0]],float)
im=cv2.imread('refs/eqc01/12.jpg');H,W=im.shape[:2]
base=[((0,9.9,22.75),(670,359)),((13,9.9,22.75),(725,332)),((26,9.9,22.75),(787,307)),((39,9.9,22.75),(847,282)),
 ((-13,-2.9,25),(642,415)),((-13,-15.9,22.9),(680,469)),((-13,-28.9,22.9),(719,512))]
for xr in (26,39,52):
    pts=base+[((xr,-2.9,19.4),(889,335)),((xr+9.95,-2.9,13),(911,384)),((xr+9.95,-2.9,0),(909,433)),((xr+9.95,-2.9,-13),(904,490))]
    o=[list(M@np.array(p,float)) for p,q in pts]; img=[q for p,q in pts]
    best=min((fit(o,img,W,H,f) for f in (15,20,25,35)),key=lambda r:r[0] if r else 1e9)
    e,rv,tv,K=best
    C,_,_,_=cam_from(rv,tv); az,el,_r=angles(C,np.mean(o,axis=0))
    pj=cv2.projectPoints(np.float32(o),rv,tv,K,None)[0].reshape(-1,2); er=np.hypot(*(pj-np.array(img)).T)
    print(xr,'avg %.2f max %.2f theta %.2f phi %.2f'%(er.mean(),er.max(),math.radians(az),math.radians(90-el)),np.round(er,1))
