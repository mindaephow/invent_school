# 스카이 로보 전용 사본 — _rdset.py 에서 갈라냈다(2026-12-20). 원본(큐보) 수정은 자동으로 들어오지 않는다.
# 분류 ① 결합 방식과 무관한 도구(이름·경로만 바꿈). 함께 쓰는 asmlib_sky·stepchecks_sky·violations_sky 의 결합 규칙은 따로다.
# 읽기 표 한 번호를 채운다: python _rdset_sky.py <번호> <json파일>   (json = {"면":…,"링":…,"부품":…,"대조":…,"방향":…,"부품방향":…,"판단과정":…})
import asmpath  # 조립도 파일 자리(스카이로보/조립도/<권>/<이름>/) 연결
import sys, json
sys.stdout.reconfigure(encoding="utf-8")
f = "autotarget_read.json"; r = json.load(open(f, encoding="utf-8")); r.setdefault(sys.argv[1], {}).update(json.load(open(sys.argv[2], encoding="utf-8")))
json.dump(r, open(f, "w", encoding="utf-8"), ensure_ascii=False, indent=1); print("읽기 표", sys.argv[1], "저장")
