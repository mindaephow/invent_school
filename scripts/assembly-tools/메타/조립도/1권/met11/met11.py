# 메타 1권 배틀로봇 맨티스(교재 144~151쪽) — 조립 프로그램(asmlib)으로 만든다.  ← 쪽 번호를 채운다 (교재 PDF 쪽 번호 = 교재 쪽 번호)
# 순서대로 만든다: 1단계 → 확인 → 2단계 → 확인 …  (뒤에서부터 만들거나 중간부터 시작하지 않는다)
# 각 단계: 교재 그림을 왼쪽→오른쪽, 위→아래로 읽고(부품·초록 원·화살표), get_step_context 로 직전 상태(쓴 부품·남은 부품·빈 구멍)를 본 뒤 적는다.
# 교재 LIST(부품 목록, 25개 종류):
#   메인프레임 1
#   DC모터 2
#   22브라켓 4
#   5볼트 26
#   23브라켓 4
#   8볼트 20
#   너트 34
#   20서포트 6
#   작은기어 2
#   링크너트 2
#   39브라켓 2
#   큰기어 2
#   15서포트 4
#   10서포트 6
#   작은바퀴 2
#   서포트 와셔 2
#   315프레임 2
#   115프레임 6
#   17프레임 2
#   링크볼트 6
#   데코바퀴 2
#   135브라켓 2
#   건전지 케이스 1
#   메인보드1 1
#   리모컨 1
import os as _o, sys as _s  # asmpath bootstrap: 조립도 폴더에서 도구 폴더를 찾는다
_d = _o.path.dirname(_o.path.abspath(__file__))
while not _o.path.exists(_o.path.join(_d, "asmlib_meta.py")) and _o.path.dirname(_d) != _d: _d = _o.path.dirname(_d)
_s.path.insert(0, _d)
import json, sys
import numpy as np
from asmlib_meta import *

A = Asm("met-1-met11", "배틀로봇 맨티스", "교재 144~151쪽 · 배틀로봇 맨티스 (1~22단계)", camera={"target": [60, 20, 0], "radius": 380, "theta": 0.9, "phi": 1.0},
        listNote="리모컨은 조립하지 않는 부품이에요.", guideMode="mates")   # 연결점은 부품에 붙어 있고 결합할 자리일 때만 보인다(맞물림 방식, 사용자 지시 2026-10-04)
RELOCK = "--relock" in sys.argv   # 잠금 기록을 새로 만들 때(수정 지시는 이번 빌드에서 무시한다)
if not RELOCK: A.load_fixes("met11_fixes.json")   # 관리자 수정 지시(앞 단계 수정 → 뒤 단계가 따라온다). 파일이 없으면 아무 일도 안 한다
A.load_links("met11_links.json", relock=RELOCK)   # 좌표로 쓴 결합·절대 좌표로 놓은 판을 이름으로 잠가 두는 기록
UP = (0, 1, 0)

# ── 1 ── (교재 1: 첫 부품은 pt/place 로 직접 놓고, 나머지는 이름으로 결합한다)
# 예)  s1 = A.step("[교재 1] ...")
#      base = s1.place("315프레임", orient("315프레임", {"홀면 +y": "위"}), (75, 2.5, 0))
#      blk  = s1.attach("3단블록", orient("3단블록", {"돌기면 +z": "아래", "홀면 +y": "+Z"}), {"돌기면 +z 1": ("315프레임 1번", "홀면 +y 열14·줄1"), "돌기면 +z 3": ("315프레임 1번", "홀면 +y 열15·줄1")}, hover=45)
# 구멍·돌기는 이름(면 +축, 열·줄)으로 말한다(안내서 3-1절). 번호를 모르면 get_part_faces / get_step_context 로 본다.


# ── 번호 뼈대(01) + 부품·창고 정리 1차(03·04) — 책 그림에서 센 값 ──
_PAGE = {1: 144, 2: 144, 3: 144, 4: 145, 5: 145, 6: 145, 7: 146, 8: 146, 9: 146, 10: 147, 11: 147, 12: 147, 13: 148, 14: 148, 15: 148, 16: 149, 17: 149, 18: 149, 19: 150, 20: 150, 21: 150, 22: 151}
_USED = {1: '메인프레임 1, DC모터 2, 22브라켓 4, 5볼트 16', 2: '23브라켓 2, 8볼트 2, 너트 2', 3: '23브라켓 2, 8볼트 4, 너트 4', 4: '20서포트 2, 너트 2', 5: '작은기어 2', 6: '링크너트 2, 39브라켓 2, 큰기어 2, 15서포트 2', 7: '5볼트 4', 8: '10서포트 2, 작은바퀴 2, 너트 2', 9: '서포트 와셔 2, 5볼트 2', 10: '315프레임 1, 115프레임 1, 17프레임 1, 15서포트 1, 8볼트 4, 너트 5', 11: '링크볼트 1', 12: '115프레임 2, 링크볼트 2', 13: '315프레임 1, 115프레임 1, 17프레임 1, 15서포트 1, 8볼트 4, 너트 5', 14: '링크볼트 1', 15: '115프레임 2, 링크볼트 2', 16: '10서포트 2, 너트 2', 17: '데코바퀴 2, 5볼트 2', 18: '135브라켓 2, 8볼트 4, 너트 4', 19: '건전지 케이스 1, 20서포트 2, 8볼트 2, 너트 4', 20: '20서포트 2, 10서포트 2, 5볼트 2', 21: '메인보드1 1, 너트 4', 22: '없음(합치는 단계·선 연결)'}
_SLOT = {1: 1, 2: 1, 3: 1, 4: 1, 5: 1, 6: 2, 7: 1, 8: 3, 9: 1, 10: 4, 11: 1, 12: 1, 13: 5, 14: 1, 15: 1, 16: 1, 17: 1, 18: 1, 19: 1, 20: 1, 21: 1, 22: 1}
_HIST = {6: '새 묶음(큰기어)이라 창고 2에서 시작해요', 7: '창고 2를 창고 1에 합쳐요', 8: '새 묶음(바퀴)이라 창고 3에서 시작해요', 9: '창고 3의 바퀴를 창고 1에 합쳐요', 10: '새 묶음(앞다리)이라 창고 4에서 시작해요', 11: '창고 4를 창고 1에 합쳐요', 13: '새 묶음(반대쪽 앞다리)이라 창고 5에서 시작해요', 14: '창고 5를 창고 1에 합쳐요'}
for _n in range(1, 23):
    _s = A.step("[교재 %d] (작성 전) 교재 %d쪽 — 번호만 등록한 뼈대." % (_n, _PAGE[_n]), noPart=True)
    _s.cam = (-0.79, 0.95, False, None, None, None); _s.camSrc = "guess"
    _s.kw["slot"] = _SLOT[_n]
    if _n in _HIST: _s.kw["history"] = _HIST[_n]
    elif _n > 1 and _SLOT[_n] != _SLOT[_n - 1]: _s.kw["history"] = "창고 %d에서 조립" % _SLOT[_n]
# 04 창고 정리: 새 창고를 여는 번호는 앞 번호를 모두 숨기고, 합치는 번호는 가져오는 번호를 showMade 에 적는다(책 그림 기준)
for _n, _name in {6: "창고 1 본체", 8: "창고 1 본체", 10: "창고 1 본체", 13: "창고 1 본체"}.items():
    A.steps[_n - 1].kw["hideMade"] = {str(_j): _name for _j in range(1, _n)}
for _n, _j in {7: 6, 9: 8, 11: 10, 14: 13}.items(): A.steps[_n - 1].kw["showMade"] = [_j]

# 완성품 앞 = +Z, 왼쪽 = +X, 위 = +Y. 책 1번 시점은 -X 쪽(화면 오른쪽 = +Z, 먼 쪽 = +X). 메인프레임 긴 방향(로컬 x) = Z.
def cols(x, y, z): return np.column_stack([x, y, z]).astype(float)
X, Y, Z = np.eye(3)
import partlib_meta as partlib
_hlnut = next(h for h in partlib.get("너트")["holes"] if h["id"] == "h1")["len"]
_hl23 = next(h for h in partlib.get("23브라켓")["holes"] if h["id"] == "h1")["len"]
# ── 1 ── 교재 144쪽 1번: 메인프레임에 22브라켓 4개(5볼트 8, 밑에서), DC모터 2개를 브라켓 바깥에 대고 5볼트 8개.
#        책 링 = 프레임 열 x -15·35(모터 귀 간격 50), 깊이 ±15·±25 / 귀 구멍 위·아래 ↔ 브라켓 세운 날개 h3·h4. 육각 축은 앞뒤(-X·+X), 선은 둘 다 -Z.
s1 = A.steps[0]; s1.kw.pop("noPart", None)
s1.note = "[교재 1] 메인프레임에 22브라켓 4개를 세우고 DC모터 2개를 브라켓 바깥쪽에 대요. 브라켓의 모든 구멍에 5볼트를 조여요(프레임 밑에서 8개, 모터 귀에서 8개). 모터 선은 둘 다 같은 쪽으로 나가요."
pl = s1.place("메인프레임", cols(Z, -Y, X), (0, 1, 0))
R_up = cols(X, -Y, -Z)                                        # 볼트 머리 아래(프레임 밑), 나사 위
br = {}
for s, holes in ((-X, ("h96", "h83", "h102", "h89")), (X, ("h18", "h31", "h24", "h37"))):   # (바깥 ±25, 안 ±15) x2
    R_b = cols(s, Y, np.cross(s, Y))                          # 22브라켓: 세운 날개가 바깥(s)
    for k, (o_, i_) in enumerate(((holes[0], holes[1]), (holes[2], holes[3]))):
        b_o = s1.attach("5볼트", R_up, {"p1": (pl, o_)}, joinOrder=2); b_i = s1.attach("5볼트", R_up, {"p1": (pl, i_)}, joinOrder=2)
        br[(float(s[0]), k)] = s1.recv("22브라켓", R_b, {"h1": (b_o, "p1"), "h2": (b_i, "p1")}, dir=[0, 1, 0], against=(pl, o_), holeThick=True, joinOrder=1)
for s in (-X, X):
    R_m = cols(-Z, s, np.cross(-Z, s))                        # DC모터: 육각 축 바깥(s), 선 -Z. 뒤 모터는 앞 모터를 위아래로 뒤집은 자세
    b35 = br[(float(s[0]), 1)]; b15 = br[(float(s[0]), 0)]    # holes[0..1] = x -15(k=0), holes[2..3] = x 35(k=1)
    low, up = ("h5", "h4") if s[0] < 0 else ("h4", "h5")      # k=0(Z -15, 로컬 +x 귀) 아래·위 구멍
    low2, up2 = ("h3", "h2") if s[0] < 0 else ("h2", "h3")    # k=1(Z +35, 로컬 -x 귀)
    ear = next(h for h in partlib.get("DC모터")["holes"] if h["id"] == "h2")["len"]
    mo = s1.place_next("DC모터", R_m, low, b15, "h3", offset=tuple(float(v) for v in s * (b15.hole("h3")["len"] + ear) / 2),
                       dir=[float(v) for v in s], joinOrder=3)
    R_h = cols(Z, s, np.cross(Z, s))                          # 볼트 머리 바깥
    for h in (low, up, low2, up2): s1.attach("5볼트", R_h, {"p1": (mo, h)}, joinOrder=4)
s1.cam = (-1.57, 0.69, False, None, None, None); s1.camSrc = "fit"
# ── 2 ── 교재 144쪽 2번: 23브라켓 2개를 +Z 끝 아랫면에 대고(세운 날개 끝 쪽·아래로), 8볼트 2개를 밑에서 → 윗면에서 너트(넓은 면 아래).
#        책 링 = 프레임 B·G 줄(X=∓25) 맨 끝 열(Z=55) ↔ 브라켓 평평한 날개의 날개 쪽 구멍 h1.
Y3 = np.array([0, 1.0, 0])
R_2u = cols(Z, -Y3, X)                                        # 평평한 날개가 판 아래, 세운 날개(+x) 는 +Z 끝에서 아래로
s2 = A.steps[1]; s2.kw.pop("noPart", None)
s2.note = "[교재 2] 메인프레임 앞쪽 끝 아랫면에 23브라켓 2개를 날개가 아래로 가게 대고, 밑에서 8볼트 2개를 넣어 윗면에서 너트(넓은 면이 프레임 쪽)로 조여요."
br2 = {}
for sd, hp in ((1, "h26"), (-1, "h104")):                     # 월드 X=+25 / -25, Z=55
    bk = s2.place_next("23브라켓", R_2u, "h1", pl, hp, offset=(0, -(pl.hole(hp)["len"] + _hl23) / 2, 0), dir=[0, -1, 0], joinOrder=1)
    bt2 = s2.attach("8볼트", R_up, {"p1": (bk, "h1")}, joinOrder=2)
    s2.recv("너트", np.eye(3), {"h1": (bt2, "p1")}, dir=[0, 1, 0], against=(pl, hp), holeThick=True, joinOrder=3)
    br2[sd] = bk
s2.cam = (-0.26, 0.98, False, None, None, None); s2.camSrc = "fit"
# ── 3 ── 교재 144쪽 3번: 23브라켓 2개를 윗면에(평평한 날개가 X 방향, 세운 날개가 바깥 끝에서 위로), 8볼트 4개를 밑에서 → 위에서 너트 4.
#        Z=45 열: 바깥 구멍 X=±35(h1), 안 구멍 X=±25(h2) — 안 볼트는 2번 브라켓 h2 를 함께 지난다.
s3 = A.steps[2]; s3.kw.pop("noPart", None)
s3.note = "[교재 3] 메인프레임 앞쪽 윗면에 23브라켓 2개를 날개가 바깥에서 위로 서게 올리고, 밑에서 8볼트 4개를 넣어 위에서 너트(넓은 면이 브라켓 쪽)로 조여요."
br3 = {}
for sd, h_in, h_out in ((1, "h25", "h12"), (-1, "h103", "h116")):   # (안 X=±25, 바깥 ±35), Z=45
    R_3 = cols(sd * X, Y3, np.cross(sd * X, Y3))
    bk = s3.place_next("23브라켓", R_3, "h2", pl, h_in, offset=(0, (pl.hole(h_in)["len"] + _hl23) / 2, 0), dir=[0, 1, 0], joinOrder=1)
    b_i = s3.attach("8볼트", R_up, {"p1": (br2[sd], "h2")}, joinOrder=2)
    b_o = s3.attach("8볼트", R_up, {"p1": (pl, h_out)}, joinOrder=2)
    s3.recv("너트", np.eye(3), {"h1": (b_i, "p1")}, dir=[0, 1, 0], against=(bk, "h2"), holeThick=True, joinOrder=3)
    s3.recv("너트", np.eye(3), {"h1": (b_o, "p1")}, dir=[0, 1, 0], against=(bk, "h1"), holeThick=True, joinOrder=3)
    br3[sd] = bk
s3.cam = (-0.55, 0.9, False, None, None, None); s3.camSrc = "fit"
# ── 4 ── 교재 145쪽 4번: 3번 브라켓 세운 날개 맨 위 구멍(h5)에 20서포트를 바깥에서 끼우고(수나사 안쪽) 안쪽에서 너트(넓은 면이 브라켓 쪽).
s4 = A.steps[3]; s4.kw.pop("noPart", None)
import moves_meta as mv
s4.note = "[교재 4] 3번 브라켓의 맨 위 구멍에 20서포트 2개를 바깥에서 끼우고 안쪽에서 너트(넓은 면이 브라켓 쪽)로 조여요."
for sd in (1, -1):
    o = sd * X
    sp = s4.attach("20서포트", cols(Z, o, np.cross(Z, o)), {"p1": (br3[sd], "h5")}, joinOrder=1)
    hw, g = br3[sd].hole("h5"), sp.peg("p1")                 # 너트 자리: 날개 안쪽 면(두 두께의 절반), 안내점 = 서포트 수나사 끝 (recv 는 날개 속에 묻고 place_rest 는 L 브라켓 상자 면으로 밀어내서 place_next 로 계산)
    nt = s4.place_next("너트", cols(Z, -o, np.cross(Z, -o)), "h1", br3[sd], "h5", offset=tuple(float(v) for v in -o * (hw["len"] + _hlnut) / 2),
                  recv=True, dir=[float(v) for v in -o], marks=[[float(v) for v in g["pos"] + g["dir"] * g["len"] / 2]], thick=_hlnut, joinOrder=2)
    nt.extra["hover"] = _hlnut + mv.auto_hover.__defaults__[0]   # 띄움 = 자기 길이 + 규칙 간격: auto_hover 는 L 브라켓 상자를 '끼워질 축'으로 읽어 두 너트가 가운데(X=0)에서 맞붙는다
s4.cam = (-0.63, 1.01, False, None, None, None); s4.camSrc = "fit"
import stepchecks_meta; stepchecks_meta.apply(A, "met11")
for _i, _u in _USED.items(): A.steps[_i - 1].note += "\n▣ 사용 부품: " + _u

import moves_meta as mv; mv.auto_hover(A)   # 기본 셋팅: 결합 전 띄움 거리
import asmlib_meta as asmlib; asmlib.floor_lift_all(A)   # 기본 셋팅: 모든 번호 바닥 위로(G24)
A.save_links()                                    # 이번 빌드의 잠금 기록 저장(수정 지시가 있는 빌드는 갱신하지 않는다)
A.check_fixes()                                   # 적용되지 않은 수정 지시가 있으면 경고(번호가 밀렸거나 오타)
A.report = lambda: [print("경고:", w) for w in A.warn]
if __name__ == "__main__":
    steps = export_steps(A)
    json.dump({"steps": steps}, open("met11_asm.json", "w", encoding="utf-8"), ensure_ascii=False)
    open("met11_entry.js", "w", encoding="utf-8").write(js_entry(A))
    print(len(steps), "단계,", len(A.parts), "부품", "경고", len(A.warn))
