import sys,math,numpy as np,cv2
sys.path.insert(0,'.')
from pnp import fit,cam_from,angles
M=np.array([[1,0,0],[0,0,1],[0,-1,0]],float)
im=cv2.imread('refs/eqc01/12.jpg');H,W=im.shape[:2]
body=[((-13,9.9,22.75),(605,379)),((0,9.9,22.75),(667,356)),((13,9.9,22.75),(729,332)),((26,9.9,22.75),(790,308)),((39,9.9,22.75),(852,283))]
leg=[((-13,-15.9,21.15),(680,470)),((-13,-28.9,21.15),(719,513)),((-13,-41.9,21.15),(758,556)),((-13,-54.9,21.15),(799,600))]
def rear(x): return [((x,-2.9,19.4),(891,334)),((x,-12.8,13),(916,389)),((x,-12.8,0),(917,444)),((x,-12.8,-13),(914,500))]
for xr in (26,39,52):
    pts=body+leg+rear(xr)
    o=[list(M@np.array(p,float)) for p,q in pts]; img=[q for p,q in pts]
    best=min(((fit(o,img,W,H,f),f) for f in (15,20,25,30,35)),key=lambda r:r[0][0])
    (e,rv,tv,K),fv=best
    C,_,_,right=cam_from(rv,tv); az,el,_r=angles(C,np.mean(o,axis=0))
    pj=cv2.projectPoints(np.float32(o),rv,tv,K,None)[0].reshape(-1,2); er=np.hypot(*(pj-np.array(img)).T)
    print(xr,fv,'avg %.2f max %.2f theta %.2f phi %.2f roll %.1f'%(er.mean(),er.max(),math.radians(az),math.radians(90-el),math.degrees(math.asin(right[1]))),np.round(er,1))
