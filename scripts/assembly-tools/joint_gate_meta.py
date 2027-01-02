# 메타 전용 관절 빠짐 점검 — 모터가 보이는 번호에 도는 부품을 놓거나 옮겨 끼웠는데 그 번호의 관절이 DB 에 없으면 알려 준다(5_부품사전 G11, 퍼피 7번·디펜더 11번 사고 2026-12-30).
#   python joint_gate_meta.py [<이름> …]   자체 시험 뒤, 이름을 준 조립도의 빠진 번호를 보여 준다
# 쓰는 곳: supervise.py approve(막음) · build_meta.py(경고) · 화면 design-assembly.js JOINT_NAMES['메타'](완료 잠금·번호 표시). 부품 이름을 더하면 화면 목록도 같이 고친다. 부품명이 달라 브랜드마다 따로 둔다(다른 볼트너트 브랜드 = joint_gate_technic.py, 점검 방식을 고치면 거기도 같이 고친다).
import json, re   # DB 읽기는 _jq_meta(브랜드와 상관없이 조립도 id 로 읽는다)
ROTARY = ("모터 혼", "작은바퀴", "중간바퀴", "큰바퀴", "데코바퀴", "휠커넥터", "작은기어", "큰기어", "스프라켓", "긴 축", "80샤프트", "프로펠러")
MOTORS = ("DC모터", "서보모터", "양축서보모터", "130모터",)
SPIN = ("작은바퀴", "중간바퀴", "큰바퀴", "데코바퀴", "작은기어", "큰기어", "스프라켓", "프로펠러")   # part_a(색칠 부품) 금지 — 도는 부품은 묶음 members 에만 넣고 part_a 는 고정 볼트·축이다(2026-12-30). 화면 JOINT_NAMES.spin 과 같게

def rotary(steps, n, done=(), held=()):
    """그 번호에서 모터와 만나는 도는 부품 이름들. 모터가 다른 창고라 가려진 번호(바퀴만 따로 만드는 번호)는 빈 목록."""
    st, hide = steps[n - 1], set(steps[n - 1].get("hideMade") or {})
    if not any(p["n"] in MOTORS and str(i) not in hide and "%d:%d" % (i, k) not in hide for i, s in enumerate(steps[:n], 1) for k, p in enumerate(s.get("parts") or [])): return []
    mv = [(steps[int(k.split(":")[0]) - 1]["parts"][int(k.split(":")[1])]["n"], (v or {}).get("moveGroup")) for k, v in (st.get("moveMade") or {}).items() if int(k.split(":")[0]) not in done
          and not any(nm == steps[int(k.split(":")[0]) - 1]["parts"][int(k.split(":")[1])]["n"] and int(k.split(":")[0]) <= s < n for s, nm in held)]   # held = (관절 번호, 그 관절 묶음의 부품 이름). 앞 번호에서 관절에 묶인 부품을 옮기기만 하면 새로 끼운 것이 아니다(met10 16번 모터 혼, 2026-12-31)   # done = 관절이 등록된 번호. 거기서 만든 것을 옮기기만 하면 관절이 따라간다(met03 13번, 2026-12-30)
    same = {g for m, g in mv if g and m in MOTORS}   # 모터와 한 덩어리로 옮긴 도는 부품은 새로 끼운 것이 아니다 — 관절은 부품에 붙어 따라간다(퍼피 14번, 2026-12-30)
    names = [p["n"] for p in st.get("parts") or []] + [m for m, g in mv if g not in same]
    return sorted({x for x in names if x in ROTARY})

def joint_rows(name):
    import asmpath, _jq_meta
    aid = re.search(r'id: "(met-[^"]+)"', open(asmpath.resolve(name + "_entry.js"), encoding="utf-8").read()).group(1)
    return _jq_meta.get("ivs_assembly_joints", "assembly_id=eq.%s&select=step,joint_id,part_a" % aid)

def spinning(rows, n=None):
    """{번호: ["관절이름표=part_a"]} — part_a 가 도는 부품인 관절."""
    out = {}
    for j in rows:
        if re.sub(r" \d+번$", "", j["part_a"] or "") in SPIN + tuple(x for x in [re.sub(r" \d+번$", "", j["part_a"] or "")] if x.endswith(("브라켓", "프레임"))) and (n is None or int(j["step"]) == int(n)): out.setdefault(int(j["step"]), []).append("%s=%s" % (j["joint_id"], j["part_a"]))
    return out

def bad_a(name, n=None): return spinning(joint_rows(name), n)

def held_rows(name, rows):
    """[(관절 번호, 부품 이름)] — 등록된 관절 묶음에 든 부품."""
    import asmpath, _jq_meta
    aid = re.search(r'id: "([a-z]+-[^"]+)"', open(asmpath.resolve(name + "_entry.js"), encoding="utf-8").read()).group(1)
    at = {j["joint_id"]: int(j["step"]) for j in rows}
    return [(at[g["root_joint_id"]], re.sub(r" \d+번$", "", m["name"])) for g in _jq_meta.get("ivs_assembly_joint_groups", "assembly_id=eq.%s&select=root_joint_id,members" % aid) if g["root_joint_id"] in at for m in g["members"] or []]

def missing(name, n=None):
    """{번호: [도는 부품]} — 관절이 없는 번호만. n 을 주면 그 번호만 본다."""
    import asmpath
    steps = json.load(open(asmpath.resolve(name + "_asm.json"), encoding="utf-8"))["steps"]
    cand = {i: r for i in ([int(n)] if n else range(1, len(steps) + 1)) for r in [rotary(steps, i)] if r}
    rows = joint_rows(name) if cand else []
    have, held = {int(j["step"]) for j in rows}, held_rows(name, rows) if cand else []
    out = {i: r for i in cand if i not in have for r in [rotary(steps, i, have, held)] if r}
    # 한 조립도의 경첩 중 일부만 관절 표시(part_a)면 나머지가 안 칠해진다(met21 20번, 사용자 2027-01-02)
    all_rows = rows or joint_rows(name)
    painted = {j["part_a"] for j in all_rows}
    count, hinge = {}, {}
    for i, st in enumerate(steps, 1):
        for p in st.get("parts") or []:
            count[p["n"]] = count.get(p["n"], 0) + 1
            if p["n"] == "경첩": hinge["경첩 %d번" % count[p["n"]]] = i
    if painted & set(hinge):
        for h, i in hinge.items():
            if h not in painted and (n is None or i == int(n)): out.setdefault(i, []).append(h + "(관절 표시 없음)")
    return out

def locked(parts, joints, groups):
    """움직일 수 없는 곳에 표시한 관절(사용자 2027-01-02): 묶음 부품과 바깥 부품을 함께 꿰는 돌기(볼트·서포트·축)가 어느 관절 축에도 없으면 고정된 것.
    parts {이름: (구멍[(자리,방향)], 돌기[(자리,방향,길이)])} 완성 자리 · joints [(묶음, part_a, 축점, 축방향)] · groups {묶음: (부모, [이름])}. 경첩은 그 자체가 관절이라 뺀다. [(묶음, [부품], 설명)]"""
    import numpy as np
    def on(p, o, d, r=1.5): return float(np.linalg.norm(np.cross(np.asarray(p) - o, d))) < r
    axes = [(np.asarray(o, float), np.asarray(d, float) / np.linalg.norm(d)) for _g, _a, o, d in joints]
    def members(g):
        s = set(groups.get(g, (None, []))[1])
        for h, (par, _m) in groups.items():
            if par == g: s |= members(h)
        return s
    lines = []
    for n, (_h, pegs) in parts.items():
        for pos, d, ln in pegs:
            pos, d = np.asarray(pos, float), np.asarray(d, float)
            th = {n} | {m for m, (hs, _p) in parts.items() if m != n and any(abs(float(np.dot(hd, d))) > 0.95 and on(hp, pos, d) and abs(float(np.dot(np.asarray(hp) - pos, d))) <= ln / 2 + 3 for hp, hd in hs)}
            if any(x.startswith("경첩") for x in th) or any(abs(float(np.dot(d, a))) > 0.95 and on(pos, o, a) for o, a in axes): continue
            lines.append({x for x in th if not x.startswith("너트")})
    out = []
    for g in sorted({j[0] for j in joints}):
        mv = members(g)
        bad = next((t for t in lines if t & mv and t - mv), None)
        if bad: out.append((g, sorted(bad), "관절 묶음 %s 는 움직일 수 없음 — %s 가 회전축 밖에서 고정돼 있음(관절을 지우거나 고친다)" % (g, "·".join(sorted(bad)))))
    return out

if __name__ == "__main__":
    import sys
    A = [{"parts": [{"n": "DC모터"}]}, {"parts": [{"n": "작은바퀴"}], "hideMade": {"1": "다른 창고"}}, {"parts": [{"n": "8볼트"}], "moveMade": {"2:0": {}}}, {"parts": [{"n": "너트"}]}]
    assert [rotary(A, i) for i in (1, 2, 3, 4)] == [[], [], ["작은바퀴"], []]
    B = lambda g: A[:3] + [{"moveMade": {"1:0": {"moveGroup": "몸통"}, "2:0": {"moveGroup": g}}}]
    assert rotary(B("몸통"), 4) == [] and rotary(B("바퀴1"), 4) == ["작은바퀴"] and rotary(B(None), 4) == ["작은바퀴"]
    assert rotary(A, 3, {2}) == [] and rotary(A, 3, {1}) == ["작은바퀴"]
    assert rotary(A, 3, {1}, [(2, "작은바퀴")]) == [] and rotary(A, 3, {1}, [(1, "작은바퀴")]) == ["작은바퀴"]
    R = [{"step": 4, "joint_id": "a", "part_a": "작은바퀴 1번"}, {"step": 4, "joint_id": "b", "part_a": "5볼트 13번"}]
    assert spinning(R) == {4: ["a=작은바퀴 1번"]} and spinning(R, 5) == {}
    P = {"볼트 1번": ([], [((0, 0, 0), (0, 1, 0), 8)]), "팔 1번": ([((0, 0, 0), (0, 1, 0))], []), "몸 1번": ([((0, 2, 0), (0, 1, 0))], [])}
    G_ = {"arm": (None, ["팔 1번", "볼트 1번"])}
    assert locked(P, [("arm", "볼트 1번", (0, 0, 0), (0, 1, 0))], G_) == [] and locked(P, [("arm", "x", (20, 0, 0), (0, 1, 0))], G_)
    print("시험 통과")
    for a in sys.argv[1:]: print(a, missing(a) or "빠진 관절 없음", "| part_a 위반:", bad_a(a) or "없음")
