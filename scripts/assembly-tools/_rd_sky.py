# 스카이 로보 전용 사본 — _rd.py 에서 갈라냈다(2026-12-20). 원본(큐보) 수정은 자동으로 들어오지 않는다.
# 분류 ① 결합 방식과 무관한 도구(이름·경로만 바꿈). 함께 쓰는 asmlib_sky·stepchecks_sky·violations_sky 의 결합 규칙은 따로다.
# 읽기 표 한 번호를 넣는 도우미: python _rd_sky.py <이름> <번호> <json파일>
import asmpath  # 조립도 파일 자리(스카이로보/조립도/<권>/<이름>/) 연결
import json,sys
n,s,f=sys.argv[1],sys.argv[2],sys.argv[3]
p=n+"_read.json"
try: r=json.load(open(p,encoding="utf-8"))
except Exception: r={}
r[s]=json.load(open(f,encoding="utf-8")); json.dump(r,open(p,"w",encoding="utf-8"),ensure_ascii=False,indent=1); print("ok",s)
