import json,sys,math,numpy as np,cv2
sys.path.insert(0,'.')
from pnp import fit,cam_from
from scipy.optimize import least_squares
for n,spec in ((12,'sp12A'),(13,'sp13A'),(14,'sp14A')):
    sp=json.load(open(sys.argv[1]+'/'+spec+'.json',encoding='utf-8'))
    o=np.array([p for p,q in sp['pts']],float); q=np.array([q for p,q in sp['pts']],float)
    im=cv2.imread('refs/eqc01/%02d.jpg'%n);H,W=im.shape[:2]
    e,rv,tv,K=fit(o.tolist(),q.tolist(),W,H,15)
    if n==14:
        from pnp import planar_pair
    C,fwd,up,right=cam_from(rv,tv)
    f=np.array(fwd,float)/np.linalg.norm(fwd); u=np.array(up,float); u-=f*(u@f); u/=np.linalg.norm(u)
    u0=np.array([0,1,0.])-f*f[1]; u0/=np.linalg.norm(u0); r0=np.cross(f,u0)
    roll=math.degrees(math.atan2(u@r0,u@u0))
    def res(x):
        th,ph,r,tx,ty,tz=x
        tg=np.array([tx,ty,tz]); c=tg+r*np.array([math.sin(th)*math.sin(ph),math.cos(ph),math.cos(th)*math.sin(ph)])
        fw=(tg-c)/np.linalg.norm(tg-c); rt=np.cross(fw,[0,1,0.]); rt/=np.linalg.norm(rt); dn=np.cross(fw,rt)
        P=(o-c)@np.stack([rt,dn,fw]).T
        pr=P[:,:2]/P[:,2:]*K[0,0]+np.array([K[0,2],K[1,2]])
        return (pr-q).ravel()
    best=min((least_squares(res,[t0,p0,600,10,20,0],bounds=([-7,0.02,100,-300,-300,-300],[7,3.12,3000,300,300,300])) for t0 in (-2.5,-1,0,1,2.5) for p0 in (0.4,1.0,2.4)),key=lambda s:s.cost)
    er=np.hypot(*res(best.x).reshape(-1,2).T)
    print(n,'PnP full roll %.1f deg'%roll,'| no-roll best theta %.2f phi %.2f avg %.1f max %.1f'%(((best.x[0]+math.pi)%(2*math.pi))-math.pi,best.x[1],er.mean(),er.max()))
