# EQ로봇 조립도 공통(키즈·교실 — 이름 접두어 eqk/eqc 로 교재·브랜드·id 를 고른다): 차시마다 같은 일(교재 받기·번호 그림 자르기·스크립트 마무리)만 모았다. 조립은 asmlib 그대로 쓴다.
#   python eqlib.py prep <이름> <차시 index> <번호 수>   → 강사용 조립도 PDF 를 받아 쪽 그림(임시폴더/<이름>1_p00N.jpg)과 refs/<이름>/NN.jpg 를 만든다
#   (조립도 PDF 모양: 키즈 2쪽·교실 1쪽부터 4칸 배치, 첫 칸 = 완성품 사진, 그다음 칸이 1, 2, … 번호)
import json, os, sys, tempfile, urllib.request
import asmpath
from asmlib import *

EQ = {"eqk": ("59a69907-411c-462f-bc3b-96039e414de1", "EQ로봇 키즈", "eqkids-1-", 2),    # 접두어 → (교재 행, 브랜드, id 앞부분, 4칸 배치가 시작하는 쪽)
      "eqc": ("e8a67051-7f3c-472b-a4af-ce6149f6182e", "EQ로봇교실", "eqclass-1-", 1)}   # 교실 조립도는 1쪽부터 4칸(첫 칸 = 완성 사진)
BOOK = EQ["eqk"][0]   # 예전 이름(키즈 1권)
CELLS = [(0, 0, 712, 534), (718, 0, 1430, 534), (0, 540, 712, 1046), (718, 540, 1430, 1046)]


def prep(name, chapter, steps):
    import pymupdf, refs_make
    env = dict(l.strip().split("=", 1) for l in open(os.path.join(asmpath.TOOLS, "..", "..", ".env.local"), encoding="utf-8") if "=" in l and not l.startswith("#"))
    u, k = env["SUPABASE_URL"].strip('"'), env["SUPABASE_SERVICE_ROLE_KEY"].strip('"')
    req = urllib.request.Request(u + "/rest/v1/ivs_textbooks?select=data&id=eq." + EQ[name[:3]][0], headers={"apikey": k, "Authorization": "Bearer " + k})
    ch = json.load(urllib.request.urlopen(req))[0]["data"]["chapters"][chapter]
    pdf = next(f for f in ch["files"] if "조립도.pdf" in f["name"] and "출력용" not in f["name"])
    doc = pymupdf.open(stream=urllib.request.urlopen(pdf["url"]).read(), filetype="pdf")
    for i, p in enumerate(doc):
        p.get_pixmap(matrix=pymupdf.Matrix(2524 / p.rect.width, 2524 / p.rect.width)).pil_save(os.path.join(tempfile.gettempdir(), "%s1_p%03d.jpg" % (name, i + 1)))
    pages = {}
    for n in range(steps + 1):
        pages.setdefault(EQ[name[:3]][3] + n // 4, []).append((n, CELLS[n % 4], "교재 완성품 사진 — " + ch["title"] if n == 0 else ""))
    refs_make.BOOKS[name] = {"volume": 1, "prefix": name, "pages": pages, "extra": []}
    sys.argv = ["refs_make.py", name]; refs_make.main()
    print(chapter, ch["title"], pdf["name"], len(doc), "쪽")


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
    import stepchecks; stepchecks.apply(A, name)
    A.save_links(); A.check_fixes()
    A.report = lambda: [print("경고:", w) for w in A.warn]
    if A.main:
        steps = export_steps(A)
        json.dump({"steps": steps}, open(name + "_asm.json", "w", encoding="utf-8"), ensure_ascii=False)
        open(name + "_entry.js", "w", encoding="utf-8").write(js_entry(A))
        print(len(steps), "단계,", len(A.parts), "부품", "경고", len(A.warn))


def start(name, chapter_title, book, camera, main):
    book_id, brand, pre, _ = EQ[name[:3]]
    A = Asm(pre + name, chapter_title, book, camera=camera, brand=brand, listNote="", guideMode="mates")
    A.main = main
    if "--relock" not in sys.argv: A.load_fixes(name + "_fixes.json")
    A.load_links(name + "_links.json", relock="--relock" in sys.argv)
    return A


def R_cols(x, y):
    """로컬 x·y 축이 향할 세계 방향으로 회전행렬을 만든다."""
    x, y = np.array(x, float), np.array(y, float)
    return np.stack([x, y, np.cross(x, y)], axis=1)


def swing(part, pivot, other, away, deg=25):
    """끼우고 돌리기: 서로 직각인 두 결합을 가진 부품. pivot=(받는 부품, 구멍/돌기 id) 를 먼저 곧게 끼우고(부품의 dir), 그 축을 중심으로 돌려
    other=(받는 부품, 구멍/돌기 id) 자리에 내려놓는다. away = 돌리기 전에 other 에서 떨어져 있어야 하는 방향."""
    conn = lambda hp, i: next(c for c in hp.conn["pegs"] + hp.conn["holes"] if c["id"] == i)
    P, O = conn(pivot[0], pivot[1]), conn(other[0], other[1])
    pv = pivot[0].p + pivot[0].R @ np.array(P["pos"], float); ax = pivot[0].R @ np.array(P["dir"], float); ax /= np.linalg.norm(ax)
    op = other[0].p + other[0].R @ np.array(O["pos"], float)
    d = float(deg) * (1 if float(np.cross(ax, op - pv) @ np.array(away, float)) > 0 else -1)
    K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]]); a = np.radians(d)
    Q = np.eye(3) + np.sin(a) * K + (1 - np.cos(a)) * K @ K
    part.extra["swing"] = {"pivot": rnd(pv), "axis": rnd(ax), "deg": d, "p": rnd(pv + Q @ (part.p - pv)), "r": R_to_euler(Q @ part.R)}


if __name__ == "__main__" and sys.argv[1] == "prep":
    prep(sys.argv[2], int(sys.argv[3]), int(sys.argv[4]))
