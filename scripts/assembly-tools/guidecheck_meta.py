# 메타 전용 사본 — guidecheck.py 에서 복사(2026-12-23). 큐보 수정은 자동으로 들어오지 않는다. 큐보 전용 값이 남아 있을 수 있다.
# 화면이 그리는 안내 화살표·점의 끝 좌표 점검 — 뷰어(design-assembly.js 536~575줄)의 공식을 그대로 써서 화살표 꼬리·끝이 부품 끝·구멍에 닿는지 숫자로 본다. 읽기만 한다.
#   python guidecheck_meta.py <이름> [번호…]        위반이 있으면 종료코드 1
# 왜 만들었나(2026-11-07 풍차 9번, 사용자 지적): matecheck 는 안내점(marks)이 제자리 구멍에 있는지만 본다. 화면은 거기에 hover·joinOrder 를 더해 화살표 시작·끝을 정하는데
#   그 위치는 아무 도구도 재지 않아, 판의 화살표가 떠 있는 리벳이 아니라 제자리 구멍에서 시작해 리벳 위로 겹쳐 지나가도 "0건" 이었다. 수치는 _asm.json 과 부품 연결점에 다 있다.
# 뷰어 공식(비움직임·비합치기 부품, 새로 놓이는 부품만):
#   hv = hover 또는 (recv 20 / 아니면 22) · depth = pegDepth 또는 5 · 호스트 = 같은 번호의 더 먼저(joinOrder 작음) 끼우는 부품 중 안내점 근처(축 14·옆 4 이내)
#   끼우는 쪽(recv 아님):  꼬리 = m + dir×(hv−depth) → 끝 = m (호스트가 먼저 떠 있으면 m + 호스트 띄움)
#   받는 쪽(recv):         꼬리 = m + 호스트 띄움(호스트 없으면 m) → 끝 = m + dir×hv
# 점검 ① 끼우는 쪽 꼬리가 떠 있는 자기 돌기의 앞서 들어가는 끝에서 3mm 안(긴 축은 안내점이 가운데면 pegDepth = 길이/2 를 준다, G21)  ② 끼우는 쪽 끝이 받는 구멍 축 위(옆 1.5mm, 구멍 길이 안)
#         ③ 받는 쪽 꼬리가 호스트의 떠 있는 위쪽 돌기 끝에서 3mm 안 — 호스트가 있는데 못 찾으면 joinOrder 가 같거나 작아서다(G12)
#         ④ 받는 쪽 끝이 자기 떠 있는 구멍 축 위
# 점검 ⑤ 결합 전 모양(G1): 리벳·T축·부시·볼트·너트가 seated 이거나 dir·marks 가 없으면 위반(noGuide 는 점검 안 됨으로 보고)
# 점검 ⑥ 안내점 자리: marks·settleMarks 가 받는 구멍 축 / 고정된 돌기 끝에서 1.5mm 안(합치는 번호의 settleMarks 는 settle 번호에서 본다)
# 못 보는 것(점검 안 됨으로 따로 보고한다): 합치는 번호(옆자리 settleDir·moveMade), noGuide·seated, dir·marks 없는 부품.
import asmpath  # 조립도 파일 자리 연결
import os, runpy, sys
import numpy as np
from asmlib_meta import euler_to_R
sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
FASTENERS = ("리벳", "T축", "부시", "볼트", "너트")
HOVER, HOVER_RECV, DEPTH = 22.0, 20.0, 5.0   # design-assembly.js 상수 — 바뀌면 같이 바꾼다

from stepchecks_meta import _dims
def _hlen(o, c, w):   # 구멍 길이 — len 이 없는 통과 구멍(스프라켓 h1 등 len=null)은 부품 크기(dims_meta.json)의 구멍 축 방향 폭(두께), 그 밖은 옛 기본 10
    if w.get("len"): return float(w["len"])
    d = _dims().get(o.n)
    if w.get("through") and d: return float(np.array(d, float)[int(np.argmax(np.abs(np.array(c["dir"], float))))])
    return 10.0

def unit(v): v = np.array(v, float); return v / (np.linalg.norm(v) or 1.0)

def receives_by_hole(q, m, u, hv, thick=None):
    """안내점 m 이 그 부품 '자기 구멍 중심'에 링으로 붙는가(= 구멍으로 받는 부품, recv 표시 필요). 뷰어 공식: 링 = m + 방향×띄움 − 방향×두께/2 가 띄운 구멍 중심."""
    ring = np.array(m, float) + u * hv - u * float(thick or q.extra.get("thick") or 5) / 2
    return any(float(np.linalg.norm(np.array(q.world("hole", c)["pos"]) + u * hv - ring)) <= 1.5 for c in q.conn["holes"])

def tail_on_own_peg(q, m, u, hv, dep):
    """안내점 m 에서 시작하는 돌기 쪽 화살표 꼬리가 그 부품 자기 돌기 끝에 닿는가(= 돌기로 꽂는 부품, recv 불필요)."""
    frm = np.array(m, float) + u * (hv - dep)
    tips = [np.array(w["pos"]) + u * hv - u * w["len"] / 2 for w in (q.world("peg", c) for c in q.conn["pegs"]) if abs(float(np.dot(w["dir"], u))) > 0.9]
    return any(float(np.linalg.norm(frm - t)) <= 3 for t in tips)

_RUN_CACHE = {}   # (이름, 번호들) → run 결과 — build_meta.py 한 번에 rulecheck 와 violations 가 같은 점검을 조립 스크립트째 두 번 돌리던 것을 한 번만 돈다(읽기 전용 점검이라 결과가 같다)
def run(name, only=None):
    ck = (name, tuple(sorted(only)) if only else None)
    if ck not in _RUN_CACHE:
        _RUN_CACHE[ck] = _run_calc(name, only)
    bad, n, skipped = _RUN_CACHE[ck]
    return list(bad), n, list(skipped)

def _run_calc(name, only=None):
    g = runpy.run_path(name + ".py", run_name="probe")
    A = next(v for v in g.values() if hasattr(v, "steps") and hasattr(v, "parts") and hasattr(v, "meta"))
    import stepchecks_meta as stepchecks
    bad, skipped, n = [], [], 0
    mates = A.meta.get("guideMode") == "mates"   # mates 는 화면이 marks+두께 링을 버리고 DB 연결점으로 그린다(design-assembly.js guidesOut) → 그 공식의 링 위치 검사는 화면에 없는 것을 잰다
    _orig = {id(q_): (np.array(q_.p, float), np.array(q_.R, float)) for q_ in A.parts}   # 번호마다 처음 자세에서 시작한다 — 앞 번호의 옆자리 자세가 남아 합치는 번호를 틀리게 재던 오탐을 막는다(토끼 15번, 2026-11-08)
    for k in range(1, len(A.steps) + 1):
        for q_ in A.parts: q_.p, q_.R = _orig[id(q_)][0].copy(), _orig[id(q_)][1].copy()
        if only and k not in only: continue
        for q in A.parts:
            if q.step.index <= k: q.p, q.R = stepchecks.pose_at(A, q, k)
        new = [q for q in A.parts if q.step.index == k and q.conn]
        for q in A.parts:   # 뷰어가 그리는 자세로: 옆자리 묶음은 side 자세(placed~until 직전), 이 번호에서만 다른 자세(poseAt)가 있으면 그 자세
            sd = q.extra.get('side'); pa = (q.extra.get('poseAt') or {}).get(str(k))
            if pa and q.step.index <= k: q.p, q.R = np.array(pa['p'], float), euler_to_R(pa['r'])
            elif sd and q.step.index <= k < sd['until']: q.p, q.R = np.array(sd['p'], float), euler_to_R(sd['r'])
        for key_, e_ in (A.steps[k - 1].kw.get("moveMade") or {}).items():   # 옮기는 번호: 안내점이 있는 부품은 화면 공식대로 링이 "움직이는 부품 자기 구멍"에 있어야 한다(G23)
            if not e_.get("marks"): continue
            s_, i_ = map(int, key_.split(":")); q = A.steps[s_ - 1].parts[i_]; u = unit(e_["dir"]); hv = float(e_.get("hover") or HOVER); n += len(e_["marks"])
            for m in e_["marks"]:
                m = np.array(m, float)
                if e_.get("recv"): ring = m + u * hv - u * float(q.extra.get("thick") or 5) / 2   # 뷰어: 받는 쪽 링 = 화살표 끝 − 방향×두께/2
                else: ring = m                                                                  # 뷰어: 돌기 쪽 링은 고정된 구멍 입구(m)
                own = min(float(np.linalg.norm(np.array(q.world("hole", c)["pos"]) + u * hv - ring)) for c in q.conn["holes"]) if e_.get("recv") else 0.0
                if e_.get("recv") and own > 1.5 and not mates: bad.append((k, "%s(옮김) 링 %s 가 자기 구멍 중심에서 %.1fmm 떨어짐(≤1.5)" % (q.n, np.round(ring, 1).tolist(), own)))
                if not e_.get("recv") and receives_by_hole(q, m, u, hv) and not tail_on_own_peg(q, m, u, hv, float(q.extra.get("pegDepth") or DEPTH)): bad.append((k, "%s(옮김) 구멍으로 받는 부품(안내점이 자기 구멍 중심)인데 recv 표시가 없어 링이 고정된 돌기 끝 %s 에 찍힌다(G23a)" % (q.n, np.round(m, 1).tolist())))
        for q in A.parts:   # 안내점 자리(⑥): marks·settleMarks 가 받는 구멍 축(끼우는 쪽) 또는 고정된 돌기 끝(받는 쪽, recv)에서 1.5mm 안인지
            e2 = q.extra; sets = []
            if q.step.index == k and e2.get("marks") and not e2.get("noGuide") and not e2.get("seated"): sets.append(e2["marks"])
            if (e2.get("side") or {}).get("until") == k and e2.get("settleMarks"): sets.append(e2["settleMarks"])
            for ms in sets:
                for m in ms:
                    m = np.array(m, float); best = 1e9
                    for o in A.parts:
                        if o is q or o.step.index > k or not o.conn: continue
                        if (e2.get("settleRecv", e2.get("recv")) if (e2.get("side") or {}).get("until") == k else e2.get("recv")):
                            for c in o.conn["pegs"]:
                                w = o.world("peg", c)
                                best = min([best] + [float(np.linalg.norm(m - (np.array(w["pos"]) + np.array(w["dir"]) * w["len"] / 2 * sg))) for sg in (1, -1, 0)])
                                if o.n.endswith("축"):   # 통과 부품(축)은 부시가 축 위 어디든 앉는다(블록 면에 닿는 자리, 2026-11-09 — 사용자 2026-11-08 '얼마나 들어가는지는 모른다'): 안내점이 축 길이 안의 축선 위면 자리다
                                    _u = unit(w["dir"]); _r = m - np.array(w["pos"]); _al = float(_r @ _u)
                                    if abs(_al) <= w["len"] / 2 + 1: best = min(best, float(np.linalg.norm(_r - _u * _al)))
                        else:
                            for c in o.conn["holes"]:
                                w = o.world("hole", c); uu = unit(w["dir"]); r = m - np.array(w["pos"]); al = float(r @ uu)
                                if abs(al) <= _hlen(o, c, w) / 2 + 3: best = min(best, float(np.linalg.norm(r - uu * al)))
                    n += 1
                    if best > 1.5: bad.append((k, "%s 안내점 %s 가 %s에서 %s떨어져 있다(≤1.5) — 안내점이 자기 자리가 아니다" % (q.n, np.round(m, 1).tolist(), "고정된 돌기 끝" if e2.get("recv") else "받는 구멍 축", ("%.1fmm " % best) if best < 1e8 else "(받는 쪽 없음) ")))
        for q in new:   # 결합 전 모양(G1): 리벳·T축·부시·볼트·너트는 항상 띄워서 화살표로 — seated·방향 없음·안내점 없음이면 위반, noGuide 는 확인 필요
            if q.n in FASTENERS:
                e_ = q.extra
                if e_.get("seated"): bad.append((k, "%s: seated(꽂힌 채)로 그려졌다 — 책이 꽂은 모양이어도 결합 전(띄워서 화살표)으로 만든다(G1)" % q.n))
                elif e_.get("noGuide"): skipped.append((k, "%s: noGuide(안내 없음) — 결합 전 모양인지 화면에서 본다" % q.n))
                elif (not e_.get("dir") and e_.get("settleDir") is None) or not (e_.get("marks") or e_.get("settleMarks")): bad.append((k, "%s: 띄우는 방향(dir)이나 안내점(marks)이 없어 결합 전 모습으로 안 그려진다(G1)" % q.n))
        def info(h):   # 이 번호에서 h 가 그려지는 방식 → (방향, 띄움, 순서, recv, 안내점, 종류) | None  (뷰어 isNew·settling 분기와 같다)
            e = h.extra; side = e.get("side") or {}
            if side.get("until") == k:   # 옆자리에서 이 번호에 합쳐지는 부품: settleDir(없으면 dir)·settleHover·settleMarks·settleOrder
                d = e.get("settleDir") if e.get("settleDir") is not None else e.get("dir")
                if d is None: return None
                return unit(d), float(e.get("settleHover") or HOVER), e.get("settleOrder") or 1, bool(e.get("settleRecv", e.get("recv"))), e.get("settleMarks") or [], "합치기"
            if h.step.index == k and (not side or k < side.get('until', 0)):   # 옆자리에서 처음 놓이는 번호도 보통 방식(hover·dir·marks)으로 그려진다
                if not e.get("dir"): return None
                rv = bool(e.get("recv")); return unit(e["dir"]), float(e.get("hover") or (HOVER_RECV if rv else HOVER)), e.get("joinOrder") or 1, rv, e.get("marks") or [], "보통"
            return None
        cand = [(h, info(h)) for h in A.parts if h.conn]; cand = [(h, i_) for h, i_ in cand if i_]
        for q, (u, hv, order, recv, m_, kind) in cand:
            ex = q.extra
            if not m_ or ex.get("noGuide") or ex.get("seated"): continue
            dep = float(ex.get("pegDepth") or DEPTH)
            def host_shift(m):
                for h, (hu, hhv, hord, _r, _m, _k) in cand:
                    if h is q or hord >= order: continue
                    d = np.array(h.p, float) - m; al = float(d @ u)
                    lim_ = 40 if h.n.endswith("축") else 14   # 긴 축(65mm)은 끝 돌기가 중심에서 멀다 — 호스트 거리 허용을 길이에 맞춘다
                    if (abs(al) < lim_ and np.linalg.norm(d - u * al) < 4 or any(abs(float((np.array(w2["pos"]) - m) @ u)) < lim_ and np.linalg.norm((np.array(w2["pos"]) - m) - u * float((np.array(w2["pos"]) - m) @ u)) < 4 for w2 in (h.world("peg", c2) for c2 in h.conn["pegs"])) or any(abs(float((np.array(mk_, float) - m) @ u)) < lim_ and np.linalg.norm((np.array(mk_, float) - m) - u * float((np.array(mk_, float) - m) @ u)) < 4 for mk_ in (h.extra.get("marks") or []))) and any(min(float(np.linalg.norm(np.array(w_["pos"]) + np.array(w_["dir"]) * w_["len"] / 2 * sg_ - m)) for sg_ in (1, -1, 0)) < 3 for w_ in (h.world("peg", c_) for c_ in h.conn["pegs"])): return hu * hhv, h   # 호스트는 그 안내점에 자기 돌기가 있는 부품만(구멍뿐인 프레임은 호스트가 아니다)
                return None, None
            fm_ = ex.get('faceMarks') or []
            for i_, m in enumerate(m_):
                m = np.array(m, float); n += 1
                sh, host = host_shift(m)
                if ex.get("pegTarget") and not recv:   # 고정된 부품의 끝 면(서포트 위 끝 등, 돌기 연결점이 없음)에 구멍이 얹힘: 안내점 = 그 끝 면 가운데(그 부품 구멍의 입구) 이고 내 구멍이 같은 축이어야 한다(met02 6번, 2026-12-30)
                    def _on(o, end):
                        for c in o.conn["holes"]:
                            w = o.world("hole", c); d_ = unit(w["dir"]); r = m - np.array(w["pos"]); al = float(r @ d_)
                            if abs(float(d_ @ u)) > 0.98 and np.linalg.norm(r - d_ * al) <= 1.5 and (abs(abs(al) - _hlen(o, c, w) / 2) <= 1.5 if end else abs(al) <= _hlen(o, c, w) / 2 + 1.5): return True
                        return False
                    if not _on(q, False): bad.append((k, "%s 안내점 %s 가 자기 구멍 축 위에 없음(pegTarget)" % (q.n, np.round(m, 1).tolist())))
                    if not any(o is not q and o.step.index <= k and o.conn and _on(o, True) for o in A.parts): bad.append((k, "%s 안내점 %s 에 고정된 부품의 끝 면이 없음(pegTarget)" % (q.n, np.round(m, 1).tolist())))
                    continue
                if not recv:
                    frm = m + u * (hv - dep); to = m + (sh if sh is not None else 0)
                    tips = [np.array(w["pos"]) + u * hv - u * w["len"] / 2 for w in (q.world("peg", c) for c in q.conn["pegs"]) if abs(float(np.dot(w["dir"], u))) > 0.9]   # 끼울 때 앞서 들어가는 끝 = 돌기 중심 − 띄움방향×길이/2 (리벳 p1·긴 축 모두)
                    dist = [(float(abs((frm - t) @ u)), float(np.linalg.norm((frm - t) - u * ((frm - t) @ u)))) for t in tips]
                    if (not tips or min(a + b for a, b in dist) > 3) and receives_by_hole(q, m, u, hv): bad.append((k, "%s 구멍으로 받는 부품(안내점이 자기 구멍 중심)인데 recv 표시가 없다(G23a)" % q.n))
                    if not tips or min(a + b for a, b in dist) > 3: bad.append((k, "%s 화살표 꼬리 %s 가 떠 있는 돌기 끝에서 %s 떨어짐(≤3, %s)" % (q.n, np.round(frm, 1).tolist(), ("%.1fmm" % min(a + b for a, b in dist)) if tips else "받는 쪽을 향한 돌기 없음", kind)))
                    if sh is None:
                        ok = False
                        for o in A.parts:
                            if o is q or o.step.index > k or not o.conn: continue
                            for hc in o.conn["holes"]:
                                h = o.world("hole", hc); r = to - np.array(h["pos"]); al = float(r @ unit(h["dir"]))
                                if np.linalg.norm(r - unit(h["dir"]) * al) <= 1.5 and abs(al) <= _hlen(o, hc, h) / 2 + 3: ok = True
                        if not ok: bad.append((k, "%s 화살표 끝 %s 가 받는 구멍 축 위에 없음(%s)" % (q.n, np.round(to, 1).tolist(), kind)))
                else:
                    frm = m + (sh if sh is not None else 0); to = (np.array(fm_[i_], float) if i_ < len(fm_) else m) + u * hv   # 화면: 받는 부품 화살표 끝 = faceMarks(있으면) + 방향×띄움
                    if sh is not None:
                        tips = [np.array(w["pos"]) + sh + np.array(w["dir"]) * w["len"] / 2 * sg for w in (host.world("peg", c) for c in host.conn["pegs"]) for sg in ((1, -1) if host.n.endswith("축") else (1,)) if float(np.dot(w["dir"], u)) * sg > 0.9 or (host.n.endswith("축") and abs(float(np.dot(w["dir"], u))) > 0.9)]   # 축(양 끝을 쓰는 통과 부품, G21)은 어느 끝이든 화살표 꼬리가 될 수 있다 — 부시는 축에 결합만 하고 얼마나 들어가는지는 모른다(사용자 2026-11-08)
                        if not tips or min(float(np.linalg.norm(frm - t)) for t in tips) > 3: bad.append((k, "%s 화살표 꼬리 %s 가 호스트(%s)의 떠 있는 위쪽 돌기 끝에서 3mm 넘게 떨어짐(%s)" % (q.n, np.round(frm, 1).tolist(), host.n, kind)))
                    else:
                        floating = [h for h, (hu, hhv, hord, hr, _m, _k) in cand if h is not q and not hr and not h.extra.get("carriedByHost") and hord <= order and h.conn and any(min(float(np.linalg.norm(np.array(w["pos"]) + np.array(w["dir"]) * w["len"] / 2 * sg - m)) for sg in (1, -1)) < 3 for w in (h.world("peg", c) for c in h.conn["pegs"]))]
                        if floating: bad.append((k, "%s 안에 떠 있는 %s 가 있는데 순서(%s)가 그보다 크지 않아 화살표가 리벳 끝이 아니라 제자리 끝 %s 에서 시작한다(G12, %s)" % (q.n, floating[0].n, order, np.round(m, 1).tolist(), kind)))
                    ok = False
                    for hc in q.conn["holes"]:
                        h = q.world("hole", hc); r = to - (np.array(h["pos"]) + u * hv); al = float(r @ unit(h["dir"]))
                        if np.linalg.norm(r - unit(h["dir"]) * al) <= 1.5 and abs(al) <= _hlen(q, hc, h) / 2 + 3.05: ok = True   # 8볼트 끝 = 너트 가운데에서 꼭 4(판 2+브라켓 1) — 소수 오차
                    _ring = to - u * float(ex.get("thick") or 5) / 2; _own = min(float(np.linalg.norm(_ring - (np.array(q.world("hole", hc2)["pos"]) + u * hv))) for hc2 in q.conn["holes"])   # 링 = 화살표 끝 − 방향×두께/2 가 자기 구멍 중심에 1.5mm 안이어야 한다(옮김 점검과 같은 기준, 허용 5.6mm 는 토끼 14번 부시의 4.3mm 어긋남을 놓쳤다)
                    if ok and _own > 1.5 and not mates: bad.append((k, "%s 링 %s 가 자기 구멍 중심에서 %.1fmm 떨어짐(≤1.5, %s)" % (q.n, np.round(_ring, 1).tolist(), _own, kind))); ok = True
                    if not ok: bad.append((k, "%s 화살표 끝 %s 가 떠 있는 자기 구멍 축 위에 없음(%s)" % (q.n, np.round(to, 1).tolist(), kind)))
    return bad, n, skipped

def main():
    a = sys.argv[1:]
    if not a: sys.exit(__doc__)
    bad, n, skipped = run(a[0], {int(x) for x in a[1:]} or None)
    print("%s: 안내 화살표 %d개 점검, 위반 %d곳" % (a[0], n, len(bad)))
    for k, m in bad: print("   ❌ %d번 %s" % (k, m))
    if skipped: print("   ⚠ 점검 안 됨: " + ", ".join("%d번(%s)" % t for t in sorted(set(skipped))[:12]))
    sys.exit(1 if bad else 0)

if __name__ == "__main__": main()
