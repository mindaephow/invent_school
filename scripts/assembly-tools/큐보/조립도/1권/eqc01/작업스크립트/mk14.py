import json,sys,numpy as np
S=sys.argv[1]; M=np.array([[1,0,0],[0,0,1],[0,-1,0]],float)
t=lambda p:[round(float(v),3) for v in M@np.array(p,float)]
pts=[((x,9.9,-22.75),q) for x,q in zip((39,26,13,0,-13),((356,220),(400,247.5),(446,277),(491,306),(537.5,335)))]
pts+=[((39,y,-21),q) for y,q in zip((-16,-29,-42,-55),((285,293),(249,329),(211,366),(173,403)))]
pts+=[((-13,y,-21),q) for y,q in zip((-16,-29,-42,-55),((468,412),(430,448),(392,487),(355,527)))]
pts+=[((39,y,21),q) for y,q in zip((-16,-29,-42,-55),((286,397),(252,433),(217,469),(182,506)))]
pts+=[((-13,y,21),q) for y,q in zip((-16,-29,-42,-55),((460,515),(427,551),(393,589),(359,629)))]
out={"pts":[[t(p),list(q)] for p,q in pts],"grid":{"origin":t((39,9.9,-22.75)),"col":t((-13,0,0)),"row":t((0,-13,0))},"axes_target":t((13,-20,0)),
"note":"새 다리 둘(-Z) 구멍 h3~h6 8 + 위 줄 돌기 5(다리 h1, 1x3 h1~h3, 다리 h1) + 아래 보이는 13번까지의 다리 둘(+Z) 구멍 h3~h6 8 (xform 눕힘 화면 좌표)"}
json.dump(out,open(S+'/sp14A.json','w',encoding='utf-8'),ensure_ascii=False)
