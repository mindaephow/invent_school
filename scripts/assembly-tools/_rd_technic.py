# 프로보 테크닉 전용 사본 — _rd.py 에서 복사(2026-12-23). 큐보 수정은 자동으로 들어오지 않는다. 큐보 전용 값이 남아 있을 수 있다.
# 읽기 표 한 번호를 넣는 도우미: python _rd_technic.py <이름> <번호> <json파일>
import asmpath  # 조립도 파일 자리(프로보테크닉/조립도/<권>/<이름>/) 연결
import json, sys
n,s,f=sys.argv[1],sys.argv[2],sys.argv[3]
p=n+"_read.json"
try: r=json.load(open(p,encoding="utf-8"))
except Exception: r={}
r[s]=json.load(open(f,encoding="utf-8")); json.dump(r,open(p,"w",encoding="utf-8"),ensure_ascii=False,indent=1); print("ok",s)
