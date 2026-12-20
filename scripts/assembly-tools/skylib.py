# 스카이 로보(J-Robo) 조립도 공통 — eqlib.py 에서 갈라냈다(이름 접두어 sky). 조립은 asmlib 그대로 쓰고 finish·R_cols 는 eqlib 것을 그대로 쓴다.
import os, sys
import asmpath
from asmlib_sky import *

SKY = {"sky": ("a8918b61-84ea-4965-9845-6170d3f01b80", "스카이 로보", "sky-1-")}   # 접두어 → (교재 행: 스카이 로보 1단계, 브랜드, id 앞부분)


def start(name, chapter_title, book, camera, main):
    book_id, brand, pre = SKY[name[:3]]
    A = Asm(pre + name, chapter_title, book, camera=camera, brand=brand, listNote="", guideMode="mates")
    A.main = main
    if "--relock" not in sys.argv: A.load_fixes(name + "_fixes.json")
    A.load_links(name + "_links.json", relock="--relock" in sys.argv)
    return A


def Ry(deg):
    """세계 y 축(위) 둘레로 deg 도 돌리는 회전행렬(프레임을 판 위에서 돌려 놓을 때)."""
    a = np.radians(deg); c, s = np.cos(a), np.sin(a)
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])


# ── eqlib.py 에서 가져온 사본(finish·R_cols·follow_pose_marks) — 스카이가 EQ 쪽 수정에 따라가지 않게
def follow_pose_marks(A):
    """부품이 처음 놓이는 번호의 poseAt 이 위치만 옮기는(회전 같음) 자세면, 그 부품의 안내점(marks·faceMarks)도 같은 만큼 옮긴다 — 화면은 poseAt 로 부품만
    옮겨 그리고 안내점은 제자리 좌표 그대로 그려 구멍 축에서 어긋난다(eqcfox 4번 볼트). 회전이 다른 poseAt 은 손으로 안내(dir·marks)를 같이 옮긴다(eqk04 1번)."""
    for s in A.steps:
        for q in s.parts:
            pa = (q.extra.get("poseAt") or {}).get(str(s.index))
            if not pa: continue
            p0, R0 = q._base if getattr(q, "_base", None) else (q.p, q.R)
            if not np.allclose(euler_to_R(pa["r"]), np.array(R0, float), atol=1e-3): continue
            d = np.array(pa["p"], float) - np.array(p0, float)
            if not d.any(): continue
            for f in ("marks", "faceMarks"):
                if isinstance(q.extra.get(f), list): q.extra[f] = [rnd(np.array(m, float) + d) for m in q.extra[f]]


def finish(A, name, used, cams, fit=(), eye=()):
    """used: {번호: "부품 개수, …"}, cams: {번호: (theta, phi)}, fit: 카메라를 계산한 번호, eye: 계산을 못 해 책에서 읽은 방향으로 정한 번호(판단과정에 "⚠ 카메라: 시도 …") — 사용 부품 줄·카메라를 붙이고 저장 파일을 쓴다."""
    for i, u in used.items():
        pp = A.steps[i - 1].note.split("\n▣ 사용 부품:")
        tail = ("\n" + pp[1].split("\n", 1)[1]) if len(pp) > 1 and "\n" in pp[1] else ""
        A.steps[i - 1].note = pp[0] + "\n▣ 사용 부품: " + u + tail
    cur = None
    for k, s in enumerate(A.steps, 1):
        cur = cams.get(k, cur); s.cam = (cur[0], cur[1], False, cur[2] if len(cur) > 2 else None, None, None); s.camSrc = "fit" if k in fit else ("eye" if k in eye else "guess")   # 계산 안 한 번호는 짐작으로 남긴다(EQ/규칙/3_번호하나.md 4단계 — 눈대중 금지)
    follow_pose_marks(A)
    import stepchecks_sky as stepchecks; stepchecks.apply(A, name)
    A.save_links(); A.check_fixes()
    A.report = lambda: [print("경고:", w) for w in A.warn]
    if A.main:
        steps = export_steps(A)
        json.dump({"steps": steps}, open(name + "_asm.json", "w", encoding="utf-8"), ensure_ascii=False)
        open(name + "_entry.js", "w", encoding="utf-8").write(js_entry(A))
        print(len(steps), "단계,", len(A.parts), "부품", "경고", len(A.warn))


def R_cols(x, y):
    """로컬 x·y 축이 향할 세계 방향으로 회전행렬을 만든다."""
    x, y = np.array(x, float), np.array(y, float)
    return np.stack([x, y, np.cross(x, y)], axis=1)
