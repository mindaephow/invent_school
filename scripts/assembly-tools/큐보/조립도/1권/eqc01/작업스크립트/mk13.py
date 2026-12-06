import json,sys,numpy as np
S=sys.argv[1]; M=np.array([[1,0,0],[0,0,1],[0,-1,0]],float)
sp=json.load(open(S+'/m13.json',encoding='utf-8'))
t=lambda p:[round(float(v),3) for v in M@np.array(p,float)]
pts=[[t(p),q] for p,q in sp['pts']]
out={"pts":pts,"check":[[t(p),q] for p,q in sp['check']],"grid":{k:t(v) for k,v in sp['grid'].items()},"axes_target":t((13,-20,22.9)),
"note":"다리 둘(+Z) 구멍 h3~h7 10 + 위 줄 돌기 5(다리1 h1, 1x3 h1~h3, 다리2 h1), 단서 = 뒤 3단 -Z 끝 아래 모서리 2 (xform 눕힘 화면 좌표, 10~14번 같은 눕힘)"}
json.dump(out,open(S+'/sp13A.json','w',encoding='utf-8'),ensure_ascii=False)
