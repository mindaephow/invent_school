# 스카이 로보 전용 사본 — emit.py 에서 갈라냈다(2026-12-20). 원본(큐보) 수정은 자동으로 들어오지 않는다.
# 분류 ① 결합 방식과 무관한 도구(이름·경로만 바꿈). 함께 쓰는 asmlib_sky·stepchecks_sky·violations_sky 의 결합 규칙은 따로다.
# 조립 프로그램이 만든 항목(예: soccer_entry.js)을 public/design-assemblies.js 에 넣는다. 같은 id 가 이미 있으면 그 항목만 바꾼다.
# 사용: python emit_sky.py soccer_entry.js cubo-1-soccer
import asmpath  # 조립도 파일 자리(스카이로보/조립도/<권>/<이름>/) 연결
import re, sys
entry_file, aid = sys.argv[1], sys.argv[2]
path = "../../public/design-assemblies.js"
entry = open(entry_file, encoding="utf-8").read().rstrip()
src = open(path, encoding="utf-8").read()
NL = chr(10)
pat = re.compile("  [{]" + NL + "      id: [\"']" + re.escape(aid) + "[\"'],.*?" + NL + "  [}](?=,?" + NL + "(?:  [{]|[]];))", re.S)
m = pat.search(src)
if m:
    src = src[:m.start()] + entry + src[m.end():]
    print("기존 항목을 바꿨다")
else:
    i = src.rindex(NL + "];")
    head = src[:i].rstrip()
    if not head.endswith(","): head += ","
    src = head + NL + entry + src[i:]
    print("새 항목을 추가했다")
open(path, "w", encoding="utf-8").write(src)
