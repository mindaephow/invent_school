# 큐보 부품 "리모컨" 3D 모양 만들기(2026-12-19). 저장소 루트에서 실행: python scripts/assembly-tools/make_cubo_remote.py
import json,urllib.request,struct,base64
from PIL import Image,ImageDraw,ImageFont
env=dict(l.strip().split('=',1) for l in open('.env.local',encoding='utf-8') if '=' in l and not l.startswith('#'))
u=env['SUPABASE_URL'].strip('"');k=env['SUPABASE_SERVICE_ROLE_KEY'].strip('"')
H={'apikey':k,'Authorization':'Bearer '+k,'Content-Type':'application/json','Prefer':'return=minimal'}
q=u+'/rest/v1/ivs_part_catalog?id=eq.f0258a23-0080-4ceb-869b-63e8269a34b9'
S_,T=0.34,12.0
X=lambda a:(a-200)*S_; Z=lambda b:(b-120)*S_
# 윤곽 = 완성 화면 SVG 의 path 그대로
def quad(p0,c,p1,n=14): return [tuple((1-t)**2*p0[i]+2*(1-t)*t*c[i]+t*t*p1[i] for i in (0,1)) for t in [j/n for j in range(1,n+1)]]
P=[(90,25),(310,25)]
for c,e in (((372,30),(386,105)),((398,195),(350,215)),((308,228),(278,185))): P+=quad(P[-1],c,e)
P.append((122,185))
for c,e in (((92,228),(50,215)),((2,195),(14,105)),((28,30),(90,25))): P+=quad(P[-1],c,e)
P=P[:-1]; P=[(X(a),Z(b)) for a,b in P]
def cr(a,b,c): return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
if sum(P[i-1][0]*P[i][1]-P[i][0]*P[i-1][1] for i in range(len(P)))<0: P=P[::-1]
idx=list(range(len(P))); tri=[]
while len(idx)>3:
    for j in range(len(idx)):
        a,b,c=(P[idx[j-1]],P[idx[j]],P[idx[(j+1)%len(idx)]])
        if cr(a,b,c)<=1e-9: continue
        if any(cr(a,b,P[m])>=0 and cr(b,c,P[m])>=0 and cr(c,a,P[m])>=0 for m in idx if m not in (idx[j-1],idx[j],idx[(j+1)%len(idx)])): continue
        tri.append((a,b,c)); del idx[j]; break
    else: raise SystemExit('삼각분할 실패')
tri.append(tuple(P[i] for i in idx))
# STL 은 Z 가 위(불러올 때 rotateX(-90)): (x, z, h) → (x, -z, h)
V=lambda p,h:(p[0],-p[1],h)
F=[]
for a,b,c in tri: F+=[(V(a,T),V(c,T),V(b,T)),(V(a,0),V(b,0),V(c,0))]
for i in range(len(P)):
    a,b=P[i],P[(i+1)%len(P)]; F+=[(V(a,0),V(b,T),V(b,0)),(V(a,0),V(a,T),V(b,T))]
vol=sum(a[0]*(b[1]*c[2]-b[2]*c[1])-a[1]*(b[0]*c[2]-b[2]*c[0])+a[2]*(b[0]*c[1]-b[1]*c[0]) for a,b,c in F)
if vol<0: F=[(a,c,b) for a,b,c in F]
stl=b'\0'*80+struct.pack('<I',len(F))+b''.join(struct.pack('<12fH',0,0,0,*a,*b,*c,0) for a,b,c in F)
xs=[p[0] for p in P]; zs=[p[1] for p in P]
sh=[{'op':'add','type':'import','color':'#2b2f36','brightness':100,'fileName':'큐보_리모컨_몸체.stl','fileDataUrl':'data:model/stl;base64,'+base64.b64encode(stl).decode(),'x':round((min(xs)+max(xs))/2,2),'y':0,'z':round((min(zs)+max(zs))/2,2),'rx':0,'ry':0,'rz':0}]
def add(**kw): sh.append(dict(op='add',brightness=100,paint=True,**kw))
def cyl(a,b,r,y0,h,c): add(type='wheel',x=round(X(a),2),y=y0+h/2,z=round(Z(b),2),radius=round(r*S_,2),width=h,color=c)
# 글자·화살표: 그림 좌표로 그려서(6배) 가로 토막 상자로 옮긴다 — 한글도 그대로
K=4
def raster(draw,color,top):
    im=Image.new('1',(400*K,250*K),0); draw(ImageDraw.Draw(im))
    step=int(1.4*K)
    for r in range(0,250*K,step):
        c=0
        while c<400*K:
            if im.getpixel((c,min(r+step//2,250*K-1))):
                s0=c
                while c<400*K and im.getpixel((c,min(r+step//2,250*K-1))): c+=1
                add(type='box',x=round(X((s0+c)/2/K),2),y=top+0.2,z=round(Z((r+step/2)/K),2),w=round((c-s0)/K*S_,2),h=0.4,d=round(step/K*S_,2),color=color)
            else: c+=1
def text(a,b,t,size,color,top):
    f=ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf',size*K)
    raster(lambda d:d.text((a*K,b*K),t,font=f,fill=1,anchor='ms'),color,top)
for bx,by,pts in ((100,76,[(100,66),(113,86),(87,86)]),(100,144,[(100,154),(113,134),(87,134)]),(66,110,[(56,110),(76,97),(76,123)]),(134,110,[(144,110),(124,97),(124,123)])):
    cyl(bx,by,20,T,2.2,'#2f9be0'); raster(lambda d,p=pts:d.polygon([(x*K,y*K) for x,y in p],fill=1),'#123b66',T+2.2)
for bx,by,lab in ((300,65,'F1'),(345,110,'F2'),(300,155,'F3'),(255,110,'F4')):
    cyl(bx,by,17,T,2.2,'#f2a72a'); text(bx,by+6,lab,16,'#161616',T+2.2)
cyl(300,110,29,T,0.8,'#e0463c'); cyl(300,110,25,T,1.0,'#2b2f36'); cyl(300,110,23,T,3.0,'#f2a72a'); text(300,119,'R',26,'#161616',T+3.0)
d=json.load(urllib.request.urlopen(urllib.request.Request(q+'&select=data',headers=H),timeout=40))[0]['data']
d['spec']={'shapes':sh}
w,dp=round(max(xs)-min(xs),1),round(max(zs)-min(zs),1)
d['size']={'x':w,'y':15,'z':dp}; d['detail']['크기_mm']={'가로(x)':w,'높이(y)':15,'세로(z)':dp}
urllib.request.urlopen(urllib.request.Request(q,data=json.dumps({'data':d}).encode(),headers=H,method='PATCH'),timeout=60)
print(len(sh),len(F),w,dp)
