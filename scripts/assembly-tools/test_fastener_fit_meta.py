# 볼트 점검 시험(메타·프로보 테크닉 공용): 맞게 끼운 것은 0건, 뜸·겹침·짧음은 잡힌다. 가짜 부품만 쓴다.
#   python test_fastener_fit_meta.py     통과하면 OK
import numpy as np
from types import SimpleNamespace as NS
import stepchecks_meta, stepchecks_technic

def part(n, y, pegs=(), holes=()):
    return NS(n=n, p=np.array((0.0, y, 0.0)), R=np.eye(3), new=True, conn={"pegs": list(pegs), "holes": [{"id": "h1", "pos": [0, 0, 0], "dir": [0, 1, 0], "len": t} for t in holes]})
for sc, bn, nn in ((stepchecks_meta, "8볼트", "너트"), (stepchecks_technic, "8mm볼트", "플랜지너트")):
    dims = {bn: [5, 9.2, 5]}   # 머리 1.2 + 몸통 8, 머리 밑 = y 0
    bolt = part(bn, 4.0, pegs=[{"id": "p1", "pos": [0, 0, 0], "dir": [0, 1, 0], "len": 8}])
    def run(plate_y=1.0, br_y=2.5, nut_y=4.0):
        return [(k, g) for k, _, _, g in sc.bolt_fit([bolt, part("메인프레임", plate_y, holes=[2]), part("23브라켓", br_y, holes=[1]), part(nn, nut_y, holes=[2])], dims)]
    assert run() == [], run()                                              # 판 2 + 브라켓 1 + 너트 2, 끝이 3 남는 것은 정상
    assert run(nut_y=5.0) == [("nut", 1.0)], run(nut_y=5.0)                # 너트가 뜸
    assert run(br_y=2.0) == [("plate", -0.5), ("nut", 0.5)], run(br_y=2.0)  # 판끼리 겹침
    assert run(1.5, 3.0, 4.5) == [("head", 0.5)]                           # 머리가 뜸
    assert run(0.0, 1.5, 3.0) == [("head", -1.0)]                          # 머리가 파묻힘
    assert ("short", 1.0) in run(nut_y=8.0)                                # 볼트가 짧음
    shaft = part("DC모터", 4.5, pegs=[{"id": "p1", "pos": [0, -2, 0], "dir": [0, 1, 0], "len": 8}], holes=[4])   # 앞 구멍에 끼운 축 + 축 끝 나사 구멍
    assert [k for k, _, _, _ in sc.bolt_fit([bolt, part("작은바퀴", 3.5, holes=[7]), shaft], dims)] == []
print("OK")
