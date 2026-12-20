# 스카이 로보 전용 사본 — hidecheck.py 에서 갈라냈다(2026-12-20). 원본(큐보) 수정은 자동으로 들어오지 않는다.
# 분류 ① 결합 방식과 무관한 도구(이름·경로만 바꿈). 함께 쓰는 asmlib_sky·stepchecks_sky·violations_sky 의 결합 규칙은 따로다.
# 창고정리 점검 — 새 창고에서 만드는 번호인데 다른 창고의 앞 번호 부품이 숨겨지지 않은(hideMade 에 없는) 곳을 찾는다. 읽기만 한다.
#   python hidecheck_sky.py <이름|all>
# 왜 만들었나(2026-11-07 풍차 16·17·20번): 13~22번의 hideMade 가 모두 "1~12번" 복사본이라 새 창고(날개 모듈·축 기어)를 만드는 번호에 앞 창고의 허브가 같이 보였다.
#   A3a 는 번호마다 작업장(화면)을 책과 비교해 책에 없는 앞 번호 부품이 보이면 바로 hideMade 를 고치라고 하지만 도구는 slot·history 유무만 봤다.
# 판정(참고용 — 책 그림이 최종): 번호 k 가 부품을 새로 놓고(합치기만 하는 번호 제외) slot 이 앞 번호 slot 과 다를 때, 앞 번호 중 slot 이 k 와 다른 번호가 hideMade 에 없으면 보고한다.
# 넷째 판정 plan_missing(2026-12-11): 안 만든 번호(_worked_upto 뒤)는 끝 번호까지 hideMade(안 보이는 앞 창고 번호)·showMade(합쳐서 보이는 번호)가 책 그림대로 채워져 있어야 한다 — 위 세 판정은 부품이 없는 번호를 못 본다.
# 둘째 판정(2026-11-08 풍차 18번 — 날개가 4개 보인 사고): 부품마다 지금 있는 창고를 계산한다 = 만든 번호의 창고, 합쳐지는 번호(side.until)가 지났으면 그 번호의 창고, 옮겼으면(moveMade) 옮긴 번호의 창고.
#   번호 k 의 창고가 아닌 곳에 있는 부품이 hideMade 에 없으면(그 번호 화면에 같이 보이면) 보고한다. 같은 slot 이어도 아직 다른 창고에서 기다리는 부품(18번 때 19번에 쓸 모듈)을 잡는다. 책 그림이 최종이다.
import asmpath  # 조립도 파일 자리 연결
import sys, os, json, glob
HERE = os.path.dirname(os.path.abspath(__file__))

def stray_prev(steps):
    """첫 판정 -> [(번호, [앞 번호들])]"""
    bad = []
    for k, s in enumerate(steps, 1):
        if k < 2 or not s.get("parts") or s.get("madeNoPart"): continue
        sl = str(s.get("slot", 1)); prev = str(steps[k - 2].get("slot", 1))
        if sl == prev: continue
        hide = s.get("hideMade") or {}
        def _still_there(j):   # 번호 j 의 부품 중 부품키("j:i")로 숨기지 않았고 moveMade 로 이 번호 창고에 옮겨 오지 않은 것이 남았나(battlebike 8·10, mantis 19)
            for pi, p in enumerate(steps[j - 1].get("parts") or []):
                key = "%d:%d" % (j, pi)
                if key in hide or p.get("copyOf"): continue
                mv = [q for q in range(j + 1, k + 1) if (steps[q - 1].get("moveMade") or {}).get(key)]
                if mv and str(steps[mv[-1] - 1].get("slot", 1)) == sl: continue
                return True
            return False
        vis = [j for j in range(1, k) if str(steps[j - 1].get("slot", 1)) != sl and steps[j - 1].get("parts") and str(j) not in hide and _still_there(j)]
        if vis: bad.append((k, vis))
    return bad

def _has(ks, m, pi=None):
    """키 집합에 번호 m(전체) 또는 그 부품("m:pi"; pi 없으면 "m:" 아무거나)이 있나"""
    return str(m) in ks or (("%d:%d" % (m, pi)) in ks if pi is not None else any(x.startswith("%d:" % m) for x in ks))

def merged_in(steps, m, k, pi=None):
    """합쳐 보이는 판정(stray_loc·plan_missing 이 같이 씀, 2026-12-11 hammerbattle 13번 showMade 11·12): 번호 j(m<j<=k, slot(j)==slot(k))의 showMade 에 앞 번호 m(또는 그 부품 pi)이 있으면
    m 은 j 부터 k 의 창고에 있다. 그 j 의 hideMade 에도 m 이 있으면 숨김이 우선이라 합쳐진 것으로 세지 않는다."""
    sl = str(steps[k - 1].get("slot", 1))
    return any(str(steps[j - 1].get("slot", 1)) == sl and _has(_keyset(steps[j - 1].get("showMade")), m, pi) and not _has(_keyset(steps[j - 1].get("hideMade")), m, pi) for j in range(m + 1, k + 1))

def stray_loc(steps):
    """둘째 판정(부품별 현재 창고) -> [(번호, 만든 번호, [부품 순서들])] — 화면 붉은 표시(violations_sky.py 'store')도 이것을 쓴다"""
    slot_of = lambda n: str(steps[n - 1].get("slot", 1)); out = []
    for k, s in enumerate(steps, 1):
        sl = slot_of(k); hide = s.get("hideMade") or {}; seen = {}
        for m in range(1, k + 1):
            for pi, p in enumerate(steps[m - 1].get("parts") or []):
                if p.get("finalOnly") or p.get("copyOf") or (p.get("hideAt") and k in p["hideAt"]): continue
                u = (p.get("side") or {}).get("until"); at = u if (u and k >= u) else m
                for j in range(m + 1, k + 1):
                    if ((steps[j - 1].get("moveMade") or {}).get("%d:%d" % (m, pi))): at = j
                mvat = (p.get("move") or {}).get("at")   # 옛 방식(part.move): 그 번호부터 옮겨 붙은 것으로 본다(트라이크 머리·팔)
                if mvat and k >= mvat: at = max(at, mvat)   # 뒤 번호의 moveMade(메인 창고로 끌어옴)가 옛 part.move 보다 늦으면 늦은 쪽이 현재 창고다(비행기 7번: 2번에서 세운 1번 판을 7번에 창고 0 으로 끌어옴)
                lfat = (p.get("lift") or {}).get("at")   # 옛 방식(part.lift): 띄워 두었다가 그 번호에 내려와 붙는다(오토건 총몸·기둥 → 받침) — 그 번호부터 있는 창고
                if lfat and k >= lfat: at = max(at, lfat)
                # 받침(목적지): 같은 번호 m 의 부품 일부가 이미 옮겨져 왔다면(양팔저울 23번: 22번의 오른쪽 판·리벳은 옮겨지고 왼쪽 판·리벳은 그 자리) 옮겨지지 않고 남은 부품은 그 위에 합쳐지는 받침이라 그 번호 화면에 보이는 것이 맞다 — 창고 2 에 있어도 오탐하지 않는다(사용자 지시 2026-11-08)
                if at == m and any(((steps[j - 1].get("moveMade") or {}).get("%d:%d" % (m, pj))) for j in range(m + 1, k + 1) for pj in range(len(steps[m - 1].get("parts") or [])) if pj != pi): continue
                if slot_of(at) != sl and str(m) not in hide and ("%d:%d" % (m, pi)) not in hide and not merged_in(steps, m, k, pi): seen.setdefault(m, []).append(pi)
        for m, pis in seen.items(): out.append((k, m, pis))
    return out

def worked_upto(name, n):
    """이 조립도에서 이미 만든 번호의 끝(refs/<이름>/_worked_upto.json). 파일이 없으면 전부 만든 것으로 본다(옛 완성 조립도를 새 판정으로 막지 않음)."""
    try: return int(json.load(open(os.path.join(HERE, "refs", name, "_worked_upto.json"), encoding="utf-8")).get("upto", 0))
    except Exception: return n

def _keyset(v):
    """hideMade(딕셔너리)·showMade(목록 또는 딕셔너리)를 문자열 키 집합으로 -> {"3", "3:1", ...}"""
    if not v: return set()
    return {str(x) for x in (v.keys() if isinstance(v, dict) else v)}

def plan_missing(steps, upto):
    """넷째 판정(2026-12-11 hammerbattle: 재작업이 13~37번 hideMade 를 지웠는데 안 만든 번호라 아무 도구도 못 잡음) — 안 만든 번호(k > upto) 전부를 끝 번호까지 본다
    -> [(번호, [빠진 앞 번호들])]. 앞 번호 j(slot 이 k 와 다름)가 ① hideMade(k)에 "j" 또는 "j:i" 키로 있거나 ② showMade(k)(그 번호 책 그림에 일부러 보이는 다른 창고 번호 — 합치기 번호용)에 있거나
    ③ 이미 만든 번호 j 의 부품이 전부 moveMade 로 k 의 창고에 옮겨졌거나 ④ 안 만든 번호 m(j<m<=k)의 showMade 에 j 가 있고 slot(m)==slot(k) (m 에서 그 창고로 합쳐진 것)이면 빠진 것이 아니다.
    안 만든 j 는 부품이 아직 없어 위 키만 본다. 이미 만든 j 는 부품이 없으면(madeNoPart) 건너뛴다. 부품·moveMade 가 이미 있는 번호는 만든 번호로 본다(upto 기록이 뒤처진 조립도). 책 그림이 최종 — 채우는 값은 책 그림에서 읽는다."""
    out = []; slot_of = lambda n: str(steps[n - 1].get("slot", 1))
    built = lambda n: n <= upto or bool(steps[n - 1].get("parts") or steps[n - 1].get("moveMade") or steps[n - 1].get("madeNoPart"))   # 만든 번호 = _worked_upto 이하 또는 이미 부품·moveMade 가 있는 번호(upto 기록이 뒤처진 조립도)
    for k in range(max(upto, 0) + 1, len(steps) + 1):
        if built(k): continue   # 이미 부품이 있는 번호는 앞 세 판정(moveMade 로 현재 창고를 아는)이 본다
        sl = slot_of(k); hide = _keyset(steps[k - 1].get("hideMade")); show = _keyset(steps[k - 1].get("showMade")); vis = []
        for j in range(1, k):
            if slot_of(j) == sl: continue
            tag = lambda ks: str(j) in ks or any(x.startswith("%d:" % j) for x in ks)
            if tag(hide) or tag(show): continue
            if merged_in(steps, j, k): continue
            if built(j):
                ps = [(pi, p) for pi, p in enumerate(steps[j - 1].get("parts") or []) if not p.get("finalOnly") and not p.get("copyOf") and not (p.get("hideAt") and k in p["hideAt"])]
                def _at_sl(pi):   # 부품이 moveMade 로 k 의 창고에 옮겨졌나(stray_loc 과 같은 계산: 마지막으로 옮긴 번호의 창고)
                    mv = [q for q in range(j + 1, k + 1) if (steps[q - 1].get("moveMade") or {}).get("%d:%d" % (j, pi))]
                    return bool(mv) and slot_of(mv[-1]) == sl
                if not [pi for pi, _p in ps if not _at_sl(pi)]: continue
            vis.append(j)
        if vis: out.append((k, vis))
    return out

def stray_copy(steps):
    """셋째 판정(2026-12-08 viking 10번 — 6~9번 둘째 벌 복사본이 쓰이기 전에 ㄷ자로 보임): 복사본(copyOf) 부품이 번호 k 에서 hideAt 밖이라 보이는데
    나중 번호의 moveMade 로 가져오게 되어 있고 그 번호 전이면 보고한다 -> [(번호, 만든 번호, [부품 순서들])]. copy_to_slot 의 until 은 '쓰는 번호'(moveMade 가 있는 번호)여야 한다."""
    out = []
    for k, s in enumerate(steps, 1):
        seen = {}
        for m in range(1, k + 1):
            for pi, p in enumerate(steps[m - 1].get("parts") or []):
                if not p.get("copyOf") or p.get("finalOnly") or (p.get("hideAt") and k in p["hideAt"]): continue
                if m not in (p.get("hideAt") or []): continue   # 만든 번호부터 보관(숨김)으로 둔 복사본만 — 처음부터 보이게 둔 복사본(formula1 8번 둘째 벌)은 뜻한 것
                key = "%d:%d" % (m, pi)
                use = [j for j in range(1, len(steps) + 1) if key in (steps[j - 1].get("moveMade") or {})]
                if not use or use[0] <= k: continue   # 나중에 moveMade 로 가져오는 복사본이 그 전 번호에 보일 때만(가져오는 방식이 다른 도면은 건너뜀)
                seen.setdefault(m, []).append(pi)
        for m, pis in seen.items(): out.append((k, m, pis))
    return out

def twin_ranges(steps):
    """책 "N~M번 2개 만들기" 범위 -> [(N, M)]. 번호 설명의 "▣ 사용 부품" 줄 끝 표시로 읽는다: "(N~M번 2개 만들기)" 는 그 범위, "(2벌)"·"(2개분)" 은 이어진 번호끼리 한 범위."""
    import re
    tagged = set(); out = []
    for k, s in enumerate(steps, 1):
        m = re.search(r"▣ 사용 부품:.*", s.get("note") or "")
        if not m: continue
        r = re.search(r"\((\d+)\s*~\s*(\d+)번\s*2개 만들기\)", m.group(0))
        if r: tagged.update(range(int(r.group(1)), min(int(r.group(2)), len(steps)) + 1))
        elif re.search(r"\((?:2벌|2개분|2개 만들기)\)", m.group(0)): tagged.add(k)
    for k in sorted(tagged):
        if out and out[-1][1] == k - 1: out[-1][1] = k
        else: out.append([k, k])
    return [tuple(r) for r in out]

def _twin_shifts(parts, tol=0.6):
    """이 번호의 부품(복사본 제외)이 "같은 묶음 둘이 나란히"(한쪽을 v 만큼 평행이동하면 다른 쪽과 이름·자세가 전부 겹침)인 v 후보들."""
    import numpy as np
    P = [p for p in parts if not p.get("copyOf") and p.get("p") is not None]
    if len(P) < 2 or len(P) % 2: return []
    key = lambda p: (p.get("n"), tuple(round(float(x), 2) for x in (p.get("r") or (0, 0, 0))))
    pos = [np.array(p["p"], float) for p in P]; out = []
    for j in range(1, len(P)):
        if key(P[j]) != key(P[0]): continue
        v = pos[j] - pos[0]
        if np.linalg.norm(v) < 1 or any(np.linalg.norm(v - w) < tol or np.linalg.norm(v + w) < tol for w in out): continue
        used = set(); ok = True
        for a in range(len(P)):
            if a in used: continue
            b = next((b for b in range(len(P)) if b != a and b not in used and key(P[b]) == key(P[a])
                      and min(np.linalg.norm(pos[b] - pos[a] - v), np.linalg.norm(pos[a] - pos[b] - v)) < tol), None)
            if b is None: ok = False; break
            used |= {a, b}
        if ok: out.append(v)
    return out

def twin_built(steps):
    """"2개 만들기" 둘째 벌을 복사(copy_to_slot)하지 않고 같은 번호에 새로 만들어 나란히 놓은 곳(A3) -> [(번호, [부품 순서], 글)].
    판정: 2개 만들기 범위에서 부품이 있는 번호 전부가 ① 모델 부품 수(복사본 제외) ≥ ▣ 사용 부품 수 이고 ② 같은 v 로 "같은 묶음 둘이 나란히"일 때.
    한 벌 안에 같은 부품이 둘 있는 번호(양팔저울 25번 15프레임 2)는 ① 이나 "범위 전부가 같은 v" 에서 걸러진다. 거울로 만든 둘째 벌(드롭체커)은 평행이동이 아니라 안 걸린다(F9)."""
    import re, numpy as np
    out = []
    for n, m in twin_ranges(steps):
        ks = [k for k in range(n, m + 1) if any(not p.get("copyOf") for p in steps[k - 1].get("parts") or [])]
        if not ks: continue
        common = None; ok = True
        for k in ks:
            real = [p for p in steps[k - 1]["parts"] if not p.get("copyOf")]
            mu = re.search(r"▣ 사용 부품:\s*(.*)", steps[k - 1].get("note") or "")
            used = sum(int(x) for x in re.findall(r"\s(\d+)\s*(?:,|$)", re.sub(r"\([^)]*\)", "", mu.group(1)).strip() + ",")) if mu else 0
            vs = _twin_shifts(real)
            if not vs or (used and len(real) < used): ok = False; break
            common = vs if common is None else [v for v in common if any(np.linalg.norm(v - w) < 0.6 or np.linalg.norm(v + w) < 0.6 for w in vs)]
            if not common: ok = False; break
        if ok and common:
            v = common[0]
            for k in ks:
                out.append((k, [i for i, p in enumerate(steps[k - 1]["parts"]) if not p.get("copyOf")],
                            "%d~%d번 2개 만들기인데 둘째 벌을 새로 만들어 나란히 놓음(간격 x %+.0f·y %+.0f·z %+.0f) — 한 벌만 만들고 둘째 벌은 copy_to_slot 으로 다른 창고에 복사한다(A3)" % (n, m, v[0], v[1], v[2])))
    return out

def main():
    sys.stdout.reconfigure(encoding="utf-8")
    name = sys.argv[1] if len(sys.argv) > 1 else "all"
    files = sorted([_f for _b in ("스카이로보",) for _f in glob.glob(os.path.join(HERE, _b, "조립도", "*", "*", "*_asm.json"))]) if name == "all" else [asmpath.resolve(name + "_asm.json")]
    total = 0
    for f in files:
        try: steps = json.load(open(f, encoding="utf-8"))["steps"]
        except Exception: continue
        bad, loc2, cp = stray_prev(steps), stray_loc(steps), stray_copy(steps); nm = os.path.basename(f).replace("_asm.json", "")
        tw = twin_built(steps); up = worked_upto(nm, len(steps)); pm = plan_missing(steps, up)
        total += len(bad) + len(loc2) + len(tw) + len(cp) + len(pm)
        if pm: print("%s: 안 만든 번호(%d번 뒤)에 앞 창고 번호가 hideMade·showMade 에 없는 곳 %d곳 %s" % (nm, up, len(pm), [(k, ",".join(str(x) for x in v[:6]) + ("…%d개" % len(v) if len(v) > 6 else "")) for k, v in pm][:12]))
        for k, _pis, msg in tw: print("%s: %d번 %s" % (nm, k, msg))
        if cp: print("%s: 쓰이기 전인 복사본(copyOf)이 화면에 보이는 곳 %d곳 %s" % (nm, len(cp), [(k, "%d번의 %d개" % (m, len(p))) for k, m, p in cp][:12]))
        if loc2: print("%s: 다른 창고에 있는데 이 번호 화면에 보이는 부품 %d곳 %s" % (nm, len(loc2), [(k, "%d번의 %d개" % (m, len(p))) for k, m, p in loc2][:12]))
        if bad or name != "all": print("%s: 앞 창고 부품이 숨겨지지 않은 번호 %d곳 %s" % (nm, len(bad), [(k, "%d~%d번" % (v[0], v[-1])) for k, v in bad][:10]))
    print("합계 %d곳" % total); sys.exit(1 if total else 0)

if __name__ == "__main__": main()
