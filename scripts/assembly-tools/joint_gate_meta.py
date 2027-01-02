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
    return {i: r for i in cand if i not in have for r in [rotary(steps, i, have, held)] if r}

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
    print("시험 통과")
    for a in sys.argv[1:]: print(a, missing(a) or "빠진 관절 없음", "| part_a 위반:", bad_a(a) or "없음")
