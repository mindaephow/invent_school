import json,sys,math,numpy as np,cv2
sys.path.insert(0,'.')
from pnp import fit,cam_from,angles
S=sys.argv[1]; sp=json.load(open(S+'/m13.json',encoding='utf8'))
obj=[p for p,q in sp['pts']]+[p for p,q in sp['check']]; img=[q for p,q in sp['pts']]+[q for p,q in sp['check']]
im=cv2.imread('refs/eqc01/13.jpg');H,W=im.shape[:2]
for name,M in (('standing',np.eye(3)),('lying(10~12 xform)',np.array([[1,0,0],[0,0,1],[0,-1,0]],float))):
    o=[list(M@np.array(p,float)) for p in obj]
    e,rv,tv,K=fit(o,img,W,H,15)
    C,fwd,up,right=cam_from(rv,tv); tgt=np.mean(o,axis=0)
    az,el,r=angles(C,tgt); th,ph=math.radians(az),math.radians(90-el)
    f=np.array(fwd,float); f/=np.linalg.norm(f)
    u0=np.array([0,1,0.])-f*f[1]; u0/=np.linalg.norm(u0); r0=np.cross(f,u0)
    u=np.array(up,float); u/=np.linalg.norm(u)
    roll=math.degrees(math.atan2(u@r0,u@u0))
    pj=cv2.projectPoints(np.float32(o),rv,tv,K,None)[0].reshape(-1,2); er=np.hypot(*(pj-np.array(img)).T)
    print(name,'avg %.2f max %.2f theta %.2f phi %.2f roll %.1f'%(er.mean(),er.max(),th,ph,roll))
