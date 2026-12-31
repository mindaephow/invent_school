# 메타 전용 사본 — test_violations.py 에서 복사(2026-12-23). 큐보 수정은 자동으로 들어오지 않는다. 큐보 전용 값이 남아 있을 수 있다.
# 위반 수집 시험 — cubo_joint_check 가 낸 메시지가 겹침·틈·방향으로 분류되고 화면 부품 키가 붙는지(풍차). 실제 위반이 없어도 돌도록 점검기를 대신해 가짜 위반을 낸다.
#   python test_violations_meta.py     통과하면 OK
import asmpath, violations_meta as V, cubo_joint_check_meta as cj
A = V._load("met09"); real = cj.check   # 이 점검은 메타 조립도에서만 돈다(큐보 조립도를 쓰면 빈 결과)
def fake(A_, k):
    out = []
    if k == 12:
        vs = cj.view(A_, k); r, f = vs[0], vs[1]
        cj._em(out, "규칙8 리벳 틈: 리벳↔315프레임 +2.0mm", r, f); cj._em(out, "규칙3 315프레임↔315프레임 겹침: 구멍 중심 간격 5.0mm", f)
        cj._em(out, "규칙10 메인보드 방향이 책과 다름", f)
    return out
cj.check = fake
try: r = V.collect("met09")
finally: cj.check = real
t = {v["type"]: v["keys"] for v in r["12"] if v["type"] in ("gap", "overlap", "orient")}
assert set(t) == {"gap", "overlap", "orient"}, t
assert all(k.count(":") == 1 for ks in t.values() for k in ks) and t["gap"], t
print("OK 위반 수집 분류", {k: len(v) for k, v in t.items()})
# 너트 묻힘(met09 3번, 2026-12-31): recv 로 놓으면 너트 2개가 세로 315프레임과 같은 높이(2mm 아래)였는데 위반 0개였다
A = V._load("met09"); assert not V.nut_sunk(A, 3), V.nut_sunk(A, 3)
for q in A.steps[2].parts:
    if q.n == "너트": q.p = q.p - (0, 2, 0)
r = V.nut_sunk(A, 3)
assert len(r) == 2 and all("315프레임" in m for _, m in r), r
print("OK 너트 묻힘", [m for _, m in r])
