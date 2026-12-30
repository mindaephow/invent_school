# 조립도 "완성" 일괄 점검 — 작업 도중에는 아무것도 막지 않고, 다 만든 뒤(완성에 갔을 때) 한 번에 빠진 것을 찾아 채운다(관리자 지시 2026-10-16).
#   python final_audit.py <이름> [--fix]
#   · 만든 번호(부품이 있는 번호) 전체를 훑어 번호마다 빠진 것을 표로 보여 준다.
#   · --fix : 자동으로 채울 수 있는 것(홀라인 그림 NN_1·NN_2 다시 만들기, 작업 점검 블록 다시 계산)은 채우고, 사람이 판단해야 하는 것은 목록으로 남긴다.
#   점검 항목: 작업 점검 블록 · 읽기 표 7칸 · 읽기 표 부품 = 모델 부품 · 축 파일(_axes.json)과 fit 오차(2px 초과·옮겨 쓴 값 표시) · 그림 3장(NN·NN_1·NN_2) ·
#            비교 증거(cmp/NN.jpg) · 카메라 camSrc · 확인 필요(review) 표시 · 추정 표시. 결과는 refs/<이름>/final_audit.md 로도 저장한다.
import asmpath  # 조립도 파일 자리(큐보/조립도/<권>/<이름>/) 연결
import sys, os, json, subprocess
sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
MARK = "━ 작업 점검 ━"
FIELDS = ["면", "링", "부품", "대조", "방향", "부품방향", "판단과정"]

def load(p, default=None):
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else default

# ── 잠금 대조(규칙 C12, 사용자 2026-12-28): 파일이 다 있는 것과 책과 맞는 것은 다르다. 감독이 번호마다 직접 본 기록이 전부 있어야만 "잠글 수준"이 나온다.
#   python final_audit.py <이름> --대조 <번호|완성> "방향: … / 뜬 위치: … / 바뀐 규칙: … / 재생: …"   (해당 부품이 없으면 "없음"이라고 적는다)
#   대조한 뒤 그 번호 내용이나 완성 화면이 바뀌면 기록은 무효가 된다.
KEYS = ("방향:", "뜬 위치:", "바뀐 규칙:", "재생:")

def digests(name):
    import hashlib
    h = lambda x: hashlib.sha256(json.dumps(x, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()[:16]
    steps = [{k: v for k, v in s.items() if k != "note"} for s in load(os.path.join(HERE, name + "_asm.json"), {"steps": []})["steps"]]
    d = {str(i): h(s) for i, s in enumerate(steps, 1)}
    e = open(asmpath.ap(name, "_entry.js"), encoding="utf-8").read(); i = e.find("finalBands:")
    d["완성"] = h([steps, json.JSONDecoder().raw_decode(e[e.index("[", i):])[0] if i >= 0 else None])
    return d

def review_state(digest, rec):   # → 못 본(또는 본 뒤 바뀐) 번호 목록
    return [k for k in digest if (rec.get(k) or {}).get("digest") != digest[k]]

def review(name, n=None, text=None):
    import time, rule_status
    p = os.path.join(HERE, "refs", name, "lock_review.json"); rec = load(p, {}); dg = digests(name)
    if n is not None:
        if n not in dg: sys.exit("❌ 그런 번호가 없다: %s" % n)
        part = [text.split(k, 1)[1].split(" / ")[0].strip() if k in text else "" for k in KEYS]
        if not all(part): sys.exit("❌ 대조 기록에 %s 이(가) 비었다 — 책과 화면을 나란히 보고 본 것을 적는다" % ", ".join(k for k, v in zip(KEYS, part) if not v))
        rec[n] = {"digest": dg[n], "본것": text, "때": time.strftime("%Y-%m-%d %H:%M")}
        json.dump(rec, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    left = review_state(dg, rec)
    try: allst = json.load(open(rule_status.FILE, encoding="utf-8")).get("lockreview") or {}
    except (OSError, ValueError): allst = {}
    allst[name] = {"done": len(dg) - len(left), "total": len(dg), "left": left}
    rule_status.put("lockreview", allst)   # 화면 하단 '잠금 대조' 칩
    return left

def main():
    if len(sys.argv) < 2: sys.exit(__doc__)
    name = sys.argv[1]; fix = "--fix" in sys.argv
    D = os.path.join(HERE, "refs", name)
    if "--대조" in sys.argv:
        a = sys.argv[sys.argv.index("--대조") + 1:]
        if len(a) < 2: sys.exit("사용: final_audit.py <이름> --대조 <번호|완성> \"방향: … / 뜬 위치: … / 바뀐 규칙: … / 재생: …\"")
        left = review(name, a[0], a[1]); print("대조 기록 저장: %s번 — 남은 번호 %d개: %s" % (a[0], len(left), ", ".join(left) or "없음")); return
    asm = load(os.path.join(HERE, name + "_asm.json"), {"steps": []})["steps"]
    read = load(os.path.join(HERE, name + "_read.json"), {})
    checks = load(os.path.join(HERE, name + "_checks.json"), {})
    index = load(os.path.join(D, "index.json"), [])
    have = {}
    for r in index: have.setdefault(r["step"], set()).add(r["idx"])
    made = [i + 1 for i, s in enumerate(asm) if s.get("parts")]
    if not made: sys.exit("만든 번호가 없다")
    blocking = checks.get("blocking") or []
    rows = []; fixable = {"img": [], "note": False}
    for n in made:
        s = asm[n - 1]; miss = []; warn = []
        if MARK not in s.get("note", ""): miss.append("작업 점검 블록 없음"); fixable["note"] = True
        rd = read.get(str(n))
        if not rd: miss.append("읽기 표 없음")
        else:
            for f in FIELDS:
                if not str(rd.get(f, "")).strip(): miss.append("읽기 표 '%s' 빈칸" % f)
            txt = " ".join(str(rd.get(f, "")) for f in FIELDS)
            if "추정" in txt: warn.append("읽기 표에 '추정' 표시")
        for x in blocking:
            if x.startswith("%d번:" % n): miss.append("점검 미충족 — " + x.split(":", 1)[1].strip())
        ax = load(os.path.join(D, "%02d_axes.json" % n))
        if not ax: miss.append("축 파일(_axes.json) 없음")
        else:
            fit = ax.get("fit") or {}
            if not fit: miss.append("축 파일에 fit(계산 근거) 없음 — 손으로 쓴 값")
            else:
                if fit.get("carried"): warn.append("카메라는 다른 번호 값을 옮김")
                if float(fit.get("err_px", 0)) > 2.0: warn.append("카메라 fit 오차 %.2fpx (상한 2px 초과)" % float(fit["err_px"]))
        idxs = have.get(n, set())
        for k in (0, 1, 2):
            if k not in idxs or not os.path.exists(os.path.join(D, ("%02d.jpg" % n) if k == 0 else ("%02d_%d.jpg" % (n, k)))):
                miss.append("그림 idx%d 없음" % k); fixable["img"].append(n) if k else None
        if not any(os.path.exists(os.path.join(D, "cmp", "%02d.%s" % (n, e))) for e in ("jpg", "png")): miss.append("책↔화면 비교 증거(record_check) 없음")
        if s.get("camSrc") not in ("eye", "fit"): miss.append("카메라를 책에 맞추지 않음(%s)" % s.get("camSrc"))
        if s.get("review"): warn.append("확인 필요(마무리 안 됨) 표시")
        why = str((rd or {}).get("판단과정", ""))   # D14(rulecheck 와 같은 기준): 격자·카메라를 못 만든 사유를 판단과정에 적었으면 빠진 것이 아니라 ⚠
        fits = [f for f in os.listdir(os.path.join(D, "fits")) if f.startswith("%02d_" % n)] if os.path.isdir(os.path.join(D, "fits")) else []   # 1·2번 그림은 격자가 있는 번호만 필수(D14, rulecheck holeline_img 와 같은 기준)
        for tag, keys in (("⚠ 격자", ("점검 미충족 — 책 그림 격자", "점검 미충족 — 책 그림 원본") + (() if fits else ("그림 idx1", "그림 idx2"))), ("⚠ 카메라", ("축 파일(_axes.json) 없음",))):
            hit = [x for x in miss if x.startswith(keys)]
            if tag in why and hit:
                miss = [x for x in miss if x not in hit]; warn.append(tag[2:] + " 못 만듦(사유는 읽기 표 판단과정)")
        rows.append((n, miss, warn))
    if fix:
        did = []
        for n in sorted(set(fixable["img"])):
            r = subprocess.run([sys.executable, "refs_rect.py", name, str(n)], cwd=HERE, capture_output=True, text=True, encoding="utf-8", env=dict(os.environ, PYTHONIOENCODING="utf-8"))
            did.append("%d번 홀라인 그림 다시 만듦(%s)" % (n, "성공" if r.returncode == 0 else "실패"))
        if fixable["note"]:
            r = subprocess.run([sys.executable, asmpath.ap(name, ".py")], cwd=HERE, capture_output=True, text=True, encoding="utf-8", env=dict(os.environ, PYTHONIOENCODING="utf-8"))
            did.append("작업 점검 블록 다시 계산(%s)" % ("성공" if r.returncode == 0 else "실패"))
        print("── 자동으로 채운 것 ──"); print("\n".join("  " + d for d in did) or "  (채울 것 없음)")
        print("  ※ 채운 뒤 `python build.py %s --write` 로 저장하고 이 점검을 다시 돌려 확인한다." % name)
    # 마무리 리마인드(체크리스트) 형식 — 빠진 것은 ☐, 추정/확인 필요 표시는 같은 종류끼리 묶어서 한 줄로
    by = {}
    for n, m, w in rows:
        for x in w: by.setdefault(x if not x.startswith("카메라 fit 오차") else "카메라 fit 오차 상한 초과", []).append((n, x))
    lines = ["━ 완성 마무리 점검 (만든 번호 %d개: %d~%d번) ━" % (len(made), made[0], made[-1])]
    miss_rows = [(n, m) for n, m, _ in rows if m]
    lines.append(("☐ 빠진 것 있음 — " + ", ".join("%d번" % n for n, _ in miss_rows)) if miss_rows else "☑ 파일·기록은 빠진 것 없음(작업 점검·읽기 표·축·그림·비교 증거·카메라 출처) — 책과 맞다는 뜻이 아니다")
    for n, m in miss_rows:
        for x in m: lines.append("   ☐ %d번: %s" % (n, x))
    for key, lst in by.items():
        ns = ", ".join("%d" % n for n, _ in lst)
        detail = "" if not key.startswith("카메라 fit") else " (" + "; ".join("%d번 %s" % (n, x.split("오차 ")[1].split(" ")[0]) for n, x in lst) + ")"
        lines.append("⚠ %s — %s번%s" % (key, ns, detail))
    lines.append("※ 마무리한 번호는 번호판 파랑, 확인 필요(review)는 주황. 완료 버튼을 누르면 주황이 파랑으로 바뀐다.")
    left = review(name)
    lines.append("■ 판정: " + ("아직 잠글 수준이 아니다 — " + " · ".join(([("감독이 책과 대조하지 않았거나 대조 뒤 바뀐 번호 %d개: " % len(left)) + ", ".join(left)] if left else []) + (["빠진 파일·기록 있음"] if miss_rows else []))
                 if left or miss_rows else "번호마다 대조 기록 있음 — 잠글 수준(rulecheck ❌0·위반 0·하단 빨간 칩도 함께 확인)"))
    out = chr(10).join(lines); print(out)
    with open(os.path.join(D, "final_audit.md"), "w", encoding="utf-8") as f: f.write(out)
    print("저장: refs/%s/final_audit.md" % name)

if __name__ == "__main__": main()
