# 스카이 로보 전용 사본 — release_old.py 에서 갈라냈다(2026-12-20). 원본(큐보) 수정은 자동으로 들어오지 않는다.
# 분류 ① 결합 방식과 무관한 도구(이름·경로만 바꿈). 함께 쓰는 asmlib_sky·stepchecks_sky·violations_sky 의 결합 규칙은 따로다.
# release_start_sky.py 의 규칙 00-1 ⑥ 부분(옛 작업 산출물 치우기) — 파일 쪽 순수 함수. DB 는 release_start_sky.py 가 한다.
#   번호 k 가 대상 = upto < k < 99 (책 원본 NN.jpg(index 의 idx 0)·00*·99* 는 건드리지 않는다).
import json, os, re, glob, shutil


def targets(refs, upto):
    """index.json 에서 대상 번호의 파생 그림 항목(idx>=1)과 대상 번호 집합."""
    ix = json.load(open(os.path.join(refs, "index.json"), encoding="utf-8")) if os.path.exists(os.path.join(refs, "index.json")) else []
    ok = lambda s: isinstance(s, int) and upto < s < 99
    return ix, [e for e in ix if ok(e["step"]) and e["idx"] >= 1], {e["step"] for e in ix if ok(e["step"])}


def plan(refs, evid_path, upto):
    """지울 것 목록(바꾸지 않는다): {evidence:[번호], fits:[경로], axes:[경로], imgs:[index 항목]}"""
    ix, drv, steps = targets(refs, upto)
    ev = json.load(open(evid_path, encoding="utf-8")) if evid_path and os.path.exists(evid_path) else {}
    evk = sorted(int(k) for k in ev if str(k).isdigit() and upto < int(k) < 99)
    allsteps = steps | set(evk)
    fits, axes = [], []
    for k in sorted(allsteps):
        fits += sorted(glob.glob(os.path.join(refs, "fits", "%02d_*.json" % k)))
        a = os.path.join(refs, "%02d_axes.json" % k)
        if os.path.exists(a): axes.append(a)
    return {"evidence": evk, "fits": fits, "axes": axes, "imgs": drv}


def apply(refs, evid_path, upto, ts):
    """백업·이동·index 정리를 실제로 한다. plan 과 같은 dict 를 돌려준다."""
    p = plan(refs, evid_path, upto)
    if p["evidence"]:
        bd = os.path.join(refs, "_release_backup"); os.makedirs(bd, exist_ok=True)
        ev = json.load(open(evid_path, encoding="utf-8"))
        shutil.copy2(evid_path, os.path.join(bd, ts + "_evidence.json"))
        for k in p["evidence"]: ev.pop(str(k), None)
        json.dump(ev, open(evid_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    old = os.path.join(refs, "_old", ts)
    mv = [(f, os.path.join(old, os.path.relpath(f, refs))) for f in p["fits"] + p["axes"]]
    mv += [(os.path.join(refs, e["file"]), os.path.join(old, e["file"])) for e in p["imgs"]]
    for s, d in mv:
        if os.path.exists(s):
            os.makedirs(os.path.dirname(d), exist_ok=True); shutil.move(s, d)
    if p["imgs"]:
        ixf = os.path.join(refs, "index.json"); ix = json.load(open(ixf, encoding="utf-8"))
        drop = {(e["step"], e["idx"]) for e in p["imgs"]}
        json.dump([e for e in ix if (e["step"], e["idx"]) not in drop], open(ixf, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return p
