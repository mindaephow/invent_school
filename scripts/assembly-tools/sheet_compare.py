# 잠금 대조판: 번호마다 책 | 결합 전 | 재생 끝 | 뒤쪽 을 한 줄로 붙인다(규칙 C12). 화면 그림은 shot_recv.py 로 받은 NNa·NNb·NNc.jpg
#   python sheet_compare.py <이름> <화면 그림 폴더> <번호 ...>   → <폴더>/sheet_NN.jpg (한 번에 3개까지가 보기 좋다)
import sys,os
from PIL import Image,ImageDraw
S=sys.argv[2]; R=os.path.join(os.path.dirname(os.path.abspath(__file__)),"refs",sys.argv[1],"")
ns=[int(x) for x in sys.argv[3:]]; W,H=470,400
def crop(im):   # 가운데 넓게
    w,h=im.size; return im.crop((int(w*.12),int(h*.12),int(w*.88),int(h*.92)))
out=Image.new("RGB",(W*4,H*len(ns)),"white"); d=ImageDraw.Draw(out)
for r,n in enumerate(ns):
    for c,p in enumerate([R+"%02d.jpg"%n]+[S+"/%02d%s.jpg"%(n,k) for k in "abc"]):
        if not os.path.exists(p): continue
        im=Image.open(p).convert("RGB"); im=crop(im) if c else im; im.thumbnail((W-6,H-6)); out.paste(im,(c*W+3,r*H+3))
    d.text((8,r*H+H-18),"%d"%n,fill="red")
out.save(S+"/sheet_%02d.jpg"%ns[0],quality=88)
