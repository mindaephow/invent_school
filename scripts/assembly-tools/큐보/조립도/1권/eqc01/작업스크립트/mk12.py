import json,sys,numpy as np
M=np.array([[1,0,0],[0,0,1],[0,-1,0]],float)
S=sys.argv[1]
P=lambda p:[round(float(v),3) for v in M@np.array(p,float)]
pts=[((x,9.9,22.75),q) for x,q in zip((-13,0,13,26,39),((605,379),(667,356),(729,332),(790,308),(852,283)))]
pts+=[((-13,y,21.15),q) for y,q in zip((-15.9,-28.9,-41.9,-54.9),((680,470),(719,513),(758,556),(799,600)))]
pts+=[((39,-2.9,19.2),(891,334)),((39,-12.8,12.8),(916,389)),((39,-12.8,-0.2),(917,444)),((39,-12.8,-13.2),(915,496))]
pts+=[((32.6,-2.9,z),q) for z,q in zip((12.8,6.3,-0.2,-6.7,-13.2),((859.5,372.5),(860,399),(860,425.5),(860,452),(860,478)))]
obj=[[P(p),list(q)] for p,q in pts]
tgt=P((13,0,0))
note="3점 묶음: L5a 앞면 윗돌기 끝 5 + 11번 다리 h3~h6 관통 틈 4 + 뒤 3단 +Z 끝 나사 구멍 1·아래 돌기 끝 3 + 뒤 3단 -X 면 구멍 5 (xform 눕힘 화면 좌표)"
def spec(origin,col,row,n):
    return {"pts":obj,"grid":{"origin":P(origin),"col":P(col),"row":P(row)},"axes_target":tgt,"note":n+" — "+note}
json.dump(spec((-13,3.5,12.8),(6.5,0,0),(0,0,-12.8),"받는 쪽 5단 바닥 구멍 줄(L5a·M5·L5b)"),open(S+"/sp12A.json","w",encoding="utf-8"),ensure_ascii=False)
json.dump(spec((32.6,-2.9,12.8),(0,0,-6.5),(0,-1,0),"끼우는 쪽 새 3단 -X 면 구멍 줄"),open(S+"/sp12B.json","w",encoding="utf-8"),ensure_ascii=False)
