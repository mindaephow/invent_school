import json,numpy as np,cv2,sys,runpy,os
sys.path.insert(0,'.'); import asmpath
from pnp import fit,cam_from,angles
d=json.load(open('refs/eqc01/fits/15_A.json',encoding='utf8'))
e,rv,tv,K=fit(d['xyz3d'],d['xyz3d_img'],1000 if 0 else cv2.imread('refs/eqc01/15.jpg').shape[1],cv2.imread('refs/eqc01/15.jpg').shape[0],15)
print(e)
pr=lambda P: np.round(cv2.projectPoints(np.float32(P),rv,tv,K,None)[0].reshape(-1,2),1)
x=-26
for z,nm in ((9.9,'Y8 outer face'),(8.15,'Y8 mid'),(-8.15,'Y5 mid')):
    pts=[(-26,y,z) for y in (9.7,22.7,35.7,48.7,61.7,74.7)]+[(-32.5,90.3,z),(-41.7,99.5,z),(-50.9,108.7,z)]
    print(nm,[("h%d"%(9-i),tuple(p)) for i,p in enumerate(pr(pts))])
for nm,P in [('T3a top',(-26,68.1,6.4)),('T3a top-x',(-32.4,68.1,0)),('T3a holes',[(-32.4,y,0) for y in (35.7,42.2,48.7,55.2,61.7)]),('B2 end',(-32.4,22.7,0)),('M5 end',(-32.4,9.9,0))]:
    P=np.atleast_2d(P); print(nm,pr(P).tolist())

neck=[((-26,22.7,9.9),(500,357.7)),((-26,35.7,9.9),(504,315)),((-26,48.7,9.9),(507.3,273)),((-26,61.7,9.9),(510.7,230.7)),((-32.5,90.3,9.9),(505,138)),((-41.7,99.5,9.9),(487,111)),((-50.9,108.7,9.9),(468,83)),
 ((-32.4,35.7,0),(465,313)),((-32.4,48.7,0),(467,270)),((-32.4,61.7,0),(463,227))]
H,W=cv2.imread('refs/eqc01/15.jpg').shape[:2]
for fv in (10,15,20,25,30):
    e1,r1,t1,K1=fit(d['xyz3d']+[a for a,b in neck],d['xyz3d_img']+[list(b) for a,b in neck],W,H,fv)
    er=np.linalg.norm(cv2.projectPoints(np.float32(d['xyz3d']+[a for a,b in neck]),r1,t1,K1,None)[0].reshape(-1,2)-np.array(d['xyz3d_img']+[list(b) for a,b in neck]),axis=1)
    C=cam_from(r1,t1)[0]; az,el,_=angles(C,np.array([13.,-20,0]))
    print(fv,'avg',round(er.mean(),2),'max',round(er.max(),2),'neck',np.round(er[19:],1).tolist(),'theta',round(np.radians(az),2),'phi',round(np.radians(90-el),2))
