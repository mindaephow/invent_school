import sys,math,numpy as np,cv2
sys.path.insert(0,'.')
from pnp import fit,cam_from,angles,planar_pair
M=np.array([[1,0,0],[0,0,1],[0,-1,0]],float)
im=cv2.imread('refs/eqc01/14.jpg');H,W=im.shape[:2]
near=[((x,9.9,-22.75),q) for x,q in zip((39,26,13,0,-13),((356,220),(400,247.5),(446,277),(491,306),(537.5,335)))]
near+=[((39,y,-21),q) for y,q in zip((-16,-29,-42,-55),((285,293),(249,329),(211,366),(173,403)))]
near+=[((-13,y,-21),q) for y,q in zip((-16,-29,-42,-55),((468,412),(430,448),(392,487),(355,527)))]
FAR={39:((286,397),(252,433),(217,469),(182,506)),-13:((460,515),(427,551),(393,589),(359,629))}
def run(pts,label,want=False):
    o=[list(M@np.array(p,float)) for p,q in pts]; img=[q for p,q in pts]
    (e,rv,tv,K),fv=min(((fit(o,img,W,H,f),f) for f in (15,20,25,30,35)),key=lambda r:r[0][0])
    C,fwd,up,right=cam_from(rv,tv); az,el,_r=angles(C,np.mean(o,axis=0))
    pj=cv2.projectPoints(np.float32(o),rv,tv,K,None)[0].reshape(-1,2); er=np.hypot(*(pj-np.array(img)).T)
    print(label,fv,'avg %.2f max %.2f theta %.2f phi %.2f roll %.1f'%(er.mean(),er.max(),math.radians(az),math.radians(90-el),math.degrees(math.asin(right[1]))),np.round(er,1))
    return rv,tv,K,o
rv,tv,K,o=run(near,'near')
for x,q in FAR.items():
    for first in (-3,-16,-29,-42):
        P=[M@np.array((x,first-13*i,21),float) for i in range(4)]
        pj=cv2.projectPoints(np.float32(P),rv,tv,K,None)[0].reshape(-1,2)
        print('far',x,first,np.round(pj).tolist(),'err',np.round(np.hypot(*(pj-np.array(q)).T),1))
if len(planar_pair(o,[q for p,q in near],K)): 
    for e,r,t in planar_pair(o,[q for p,q in near],K):
        C=cam_from(r,t)[0]; az,el,_=angles(C,np.mean(o,axis=0)); print('pair',round(e,2),round(math.radians(az),2),round(math.radians(90-el),2))

print('--- upright check')
K2=K
for M2,lab in ((M,'lying(+Z up)'),(np.array([[1,0,0],[0,0,-1],[0,1,0]],float),'flipped(-Z up)')):
    o=[list(M2@np.array(p,float)) for p,q in near]; img=[q for p,q in near]
    for e,r,t in planar_pair(o,img,K2):
        C,fwd,up,right=cam_from(r,t); az,el,_=angles(C,np.mean(o,axis=0))
        up=np.array(up)/np.linalg.norm(up)
        far=[M2@np.array((x,-16-13*i,21),float) for x in (39,-13) for i in range(4)]
        pj=cv2.projectPoints(np.float32(far),r,t,K2,None)[0].reshape(-1,2)
        fq=np.array(FAR[39]+FAR[-13])
        for sh in (0,):
            d=np.hypot(*(pj-fq).T)
        print(lab,'avg %.2f theta %.2f phi %.2f up_y %.2f right_y %.2f'%(e,math.radians(az),math.radians(90-el),up[1],right[1]),'cam y %.0f'%C[1])
        print('   far proj',np.round(pj).astype(int).tolist())
