# 프로보 테크닉 전용 사본 — test_join_marks.py 에서 복사(2026-12-23). 큐보 수정은 자동으로 들어오지 않는다. 큐보 전용 값이 남아 있을 수 있다.
# join_marks 경계 시험 — 호스트 돌기 끝이 받는 구멍 입구 면에 닿기만 하면(abs(a)=len/2+len/2) 안내점 없음, 안으로 0.1 들어가면 있음. 모형 부품으로 돈다.
#   python test_join_marks_technic.py     통과하면 OK
import sys
import numpy as np
import asmlib_technic as asmlib
sys.stdout.reconfigure(encoding="utf-8")
class P:
    def __init__(s, pegs=(), holes=(), at=None): s.conn = {"pegs": list(pegs), "holes": list(holes)}; s.at = at or {}
    def world(s, kind, c): return s.at[c]
    def hole_near(s, pos, axis=None): return None, None
Z = np.array([0.0, 0, 1])
def marks(a):   # 호스트 돌기(길이 10, 위치 0) 와 구멍(길이 0, 돌기 축 위 a 지점)
    host = P(pegs=["g"], at={"g": {"pos": np.zeros(3), "dir": Z, "len": 10.0}})
    part = P(holes=["h"], at={"h": {"pos": Z * a, "dir": Z, "len": 0.0}})
    return asmlib.join_marks(part, [host])
assert marks(5.0) == [], marks(5.0)          # 면에 닿기만 → 안내점 없음
assert len(marks(4.9)) == 1, marks(4.9)      # 4.9 안쪽 → 안내점(돌기 끝)
print("OK join_marks 경계: 5.0 닿기만 없음·4.9 끼움 있음")
