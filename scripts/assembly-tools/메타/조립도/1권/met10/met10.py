# 메타 1권 집게로봇 캐치(교재 129~137쪽) — 조립 프로그램(asmlib)으로 만든다.  ← 쪽 번호를 채운다 (교재 PDF 쪽 번호 = 교재 쪽 번호)
# 순서대로 만든다: 1단계 → 확인 → 2단계 → 확인 …  (뒤에서부터 만들거나 중간부터 시작하지 않는다)
# 각 단계: 교재 그림을 왼쪽→오른쪽, 위→아래로 읽고(부품·초록 원·화살표), get_step_context 로 직전 상태(쓴 부품·남은 부품·빈 구멍)를 본 뒤 적는다.
# 교재 LIST(부품 목록, 22개 종류):
#   315프레임 4
#   22브라켓 3
#   5볼트 32
#   17프레임 2
#   10서포트 6
#   너트 38
#   데코바퀴 2
#   메인프레임 1
#   8볼트 24
#   39브라켓 2
#   DC모터 2
#   30서포트 6
#   모터 혼 1
#   111프레임 1
#   115프레임 6
#   135브라켓 2
#   20서포트 6
#   23브라켓 2
#   작은바퀴 1
#   건전지 케이스 1
#   메인보드1 1
#   리모컨 1
import os as _o, sys as _s  # asmpath bootstrap: 조립도 폴더에서 도구 폴더를 찾는다
_d = _o.path.dirname(_o.path.abspath(__file__))
while not _o.path.exists(_o.path.join(_d, "asmlib_meta.py")) and _o.path.dirname(_d) != _d: _d = _o.path.dirname(_d)
_s.path.insert(0, _d)
import json, sys
import numpy as np
import asmlib_meta
import moves_meta as mv
from asmlib_meta import *

A = Asm("met-1-met10", "집게로봇 캐치", "교재 129~137쪽 · 집게로봇 캐치 (1~26단계)", camera={"target": [0, 75, 20], "radius": 470, "theta": 1.95, "phi": 0.7},
        listNote="리모컨은 조립하지 않는 부품이에요. 번호 조립은 아직 시작 전이에요.", guideMode="mates")   # 연결점은 부품에 붙어 있고 결합할 자리일 때만 보인다(맞물림 방식, 사용자 지시 2026-10-04)
RELOCK = "--relock" in sys.argv   # 잠금 기록을 새로 만들 때(수정 지시는 이번 빌드에서 무시한다)
if not RELOCK: A.load_fixes("met10_fixes.json")   # 관리자 수정 지시(앞 단계 수정 → 뒤 단계가 따라온다). 파일이 없으면 아무 일도 안 한다
A.load_links("met10_links.json", relock=RELOCK)   # 좌표로 쓴 결합·절대 좌표로 놓은 판을 이름으로 잠가 두는 기록
UP = (0, 1, 0)

# ── 1 ── (교재 1: 첫 부품은 pt/place 로 직접 놓고, 나머지는 이름으로 결합한다)
# 예)  s1 = A.step("[교재 1] ...")
#      base = s1.place("315프레임", orient("315프레임", {"홀면 +y": "위"}), (75, 2.5, 0))
#      blk  = s1.attach("3단블록", orient("3단블록", {"돌기면 +z": "아래", "홀면 +y": "+Z"}), {"돌기면 +z 1": ("315프레임 1번", "홀면 +y 열14·줄1"), "돌기면 +z 3": ("315프레임 1번", "홀면 +y 열15·줄1")}, hover=45)
# 구멍·돌기는 이름(면 +축, 열·줄)으로 말한다(안내서 3-1절). 번호를 모르면 get_part_faces / get_step_context 로 본다.


# ── 번호 뼈대(01) + 부품·창고 정리 1차(03·04) — 책 그림에서 센 값 ──
_PAGE = {1: 129, 2: 129, 3: 129, 4: 130, 5: 130, 6: 130, 7: 131, 8: 131, 9: 131, 10: 132, 11: 132, 12: 132, 13: 133, 14: 133, 15: 133, 16: 134, 17: 134, 18: 134, 19: 135, 20: 135, 21: 135, 22: 136, 23: 136, 24: 136, 25: 137, 26: 137}
_USED = {1: '315프레임 2, 22브라켓 2, 5볼트 4', 2: '17프레임 2, 10서포트 2, 5볼트 4, 너트 2', 3: '데코바퀴 2, 5볼트 2', 4: '메인프레임 1, 8볼트 4, 너트 4', 5: '39브라켓 1, 8볼트 2', 6: 'DC모터 1, 22브라켓 1, 30서포트 1, 5볼트 1', 7: '30서포트 1, 너트 1', 8: '모터 혼 1, 111프레임 1, 8볼트 1, 너트 1', 9: '8볼트 1', 10: '315프레임 1, 39브라켓 1, 8볼트 2, 너트 2', 11: '115프레임 2, 8볼트 4, 너트 4', 12: '115프레임 1, 30서포트 2, 5볼트 2, 너트 2', 13: '5볼트 2', 14: '315프레임 1, 115프레임 2, 135브라켓 2, 8볼트 8, 너트 8', 15: '30서포트 2, 115프레임 1, 5볼트 2, 너트 2', 16: '5볼트 2', 17: '5볼트 2', 18: '10서포트 4, 너트 4', 19: '20서포트 4, 23브라켓 2, 너트 4', 20: 'DC모터 1, 8볼트 2, 너트 2', 21: '5볼트 4', 22: '작은바퀴 1, 5볼트 1', 23: '건전지 케이스 1, 20서포트 2, 너트 2', 24: '5볼트 4', 25: '메인보드1 1, 5볼트 2', 26: '없음(합치는 단계·선 연결)'}
_SLOT = {1: 1, 2: 1, 3: 1, 4: 1, 5: 1, 6: 2, 7: 2, 8: 3, 9: 2, 10: 4, 11: 4, 12: 4, 13: 2, 14: 5, 15: 5, 16: 2, 17: 1, 18: 1, 19: 6, 20: 6, 21: 1, 22: 1, 23: 7, 24: 1, 25: 1, 26: 1}
_HIST = {6: '새 묶음(모터)이라 창고 2에서 시작해요', 8: '새 묶음(팔 연결대)이라 창고 3에서 시작해요', 9: '창고 3을 창고 2 모터에 합쳐요', 10: '새 묶음(집게)이라 창고 4에서 시작해요', 13: '창고 4의 집게를 창고 2 모터에 합쳐요', 14: '새 묶음(반대쪽 집게)이라 창고 5에서 시작해요', 16: '창고 5를 창고 2에 합쳐요', 17: '창고 2를 창고 1 몸체에 합쳐요', 19: '새 묶음(뒤 모터 받침)이라 창고 6에서 시작해요', 21: '창고 6을 창고 1에 합쳐요', 23: '새 묶음(건전지 케이스)이라 창고 7에서 시작해요', 24: '창고 7을 창고 1에 합쳐요'}
# 04 창고 정리: 번호마다 책 그림(refs/met10/NN.jpg)에 안 보이는 앞 창고 번호(숨김), 합쳐서 보이는 다른 창고 번호(보임)
_HIDE = {6: range(1, 6), 7: range(1, 6), 8: range(1, 8), 9: range(1, 6), 10: range(1, 10), 11: range(1, 10), 12: range(1, 10), 13: range(1, 6), 14: range(1, 14), 15: range(1, 14), 16: range(1, 6), 19: range(1, 19), 20: range(1, 19), 23: range(1, 23)}
_SHOW = {9: [8], 13: [10, 11, 12], 16: [14, 15], 17: list(range(6, 17)), 21: [19, 20], 24: [23]}
for _n in range(1, 27):
    _s = A.step("[교재 %d] (작성 전) 교재 %d쪽 — 번호만 등록한 뼈대." % (_n, _PAGE[_n]), noPart=True)
    _s.cam = (-0.79, 0.95, False, None, None, None); _s.camSrc = "guess"
    _s.kw["slot"] = _SLOT[_n]
    if _n in _HIDE: _s.kw["hideMade"] = {str(_k): "창고 %d" % _SLOT[_k] for _k in _HIDE[_n]}
    if _n in _SHOW: _s.kw["showMade"] = _SHOW[_n]
    if _n in _HIST: _s.kw["history"] = _HIST[_n]
    elif _n > 1 and _SLOT[_n] != _SLOT[_n - 1]: _s.kw["history"] = "창고 %d에서 조립" % _SLOT[_n]
# ── 1 ── 교재 129쪽: 315프레임(글자면 위)의 b줄 8·10칸(h23·h25)에 22브라켓 긴 면(h2·h1)을 대고 5볼트 2개를 315프레임 아래(브라켓 반대쪽)에서(책 5·17번: 315 면에 십자 머리, 1번 오른쪽 그림 브라켓 위 돌기 = 나사 끝). 세운 날개 오른쪽 끝(+X). 브라켓 나사산 → 너트 없음.
#   책 "1번부터 3번까지 한번 더 만들기" — 한 벌만 만들고 둘째 벌은 3번에서 복사한다.
s1 = A.steps[0]; s1.kw.pop("noPart", None)
s1.note = "[교재 1] 315프레임 가운데 줄 8칸·10칸에 22브라켓을 대고 5볼트 2개를 아래에서 넣어 조여요. 세운 날개는 오른쪽이에요."
_t = lambda n, h: [x for x in partlib.get(n)["holes"] if x["id"] == h][0]["len"]
_fr = s1.place("315프레임", np.eye(3), (0, partlib.get("315프레임")["size"][1] / 2, 0))
_br = s1.place_next("22브라켓", np.eye(3), "h2", _fr, "h23", offset=(0, (_t("315프레임", "h23") + _t("22브라켓", "h2")) / 2, 0), dir=[0, 1, 0], joinOrder=1)
_bot = np.diag([1, -1, -1])   # 볼트 머리가 아래
for _h in ("h23", "h25"): s1.attach("5볼트", _bot, {"p1": (_fr, _h)}, joinOrder=2)   # 315 밑에서 넣어 22브라켓(나사산)에 박는다
s1.cam = (-0.13, 0.70, False, None, None, None); s1.camSrc = "fit"

# ── 2 ── 교재 129쪽: 17프레임(세움)을 22브라켓 세운 날개의 +X 면에 대고(h1·h3 ↔ 브라켓 h3·h4) 5볼트 2개를 +X 쪽에서. 17프레임 맨 위 h7 에 10서포트(+X 쪽, 나사 끝이 -X), -X 면에서 너트.
X, Y, Z = np.eye(3)
_cols = lambda a, b, c: np.column_stack([a, b, c])   # 부품 로컬 x·y·z 가 향하는 세계 방향
s2 = A.steps[1]; s2.kw.pop("noPart", None)
s2.note = "[교재 2] 17프레임을 22브라켓 세운 날개에 5볼트 2개로 세워 조여요. 맨 위 구멍에 10서포트를 끼우고 반대쪽에서 너트로 조여요."
_f17 = s2.place_next("17프레임", _cols(Y, X, -Z), "h1", _br, "h3", offset=tuple(float(v) for v in X * (_t("17프레임", "h1") + _t("22브라켓", "h3")) / 2), dir=[1, 0, 0], joinOrder=1)
for _h in ("h1", "h3"): s2.attach("5볼트", _cols(-Y, X, Z), {"p1": (_f17, _h)}, joinOrder=2)
_sp = s2.attach("10서포트", _cols(-Y, X, Z), {"p1": (_f17, "h7")}, joinOrder=2)
s2.place_rest("너트", _cols(Y, -X, Z), "h1", _f17, "h7", toward=(-1, 0, 0), via=(_sp, "p1"), dir=[-1, 0, 0], recv=True, joinOrder=3)
s2.cam = (-0.70, 0.96, False, None, None, None); s2.camSrc = "fit"

# ── 3 ── 교재 129쪽: 데코바퀴(육각 홈 쪽 -X)를 10서포트에 +X 쪽에서 끼워 17프레임 h7 면에 닿게 하고 5볼트 1개를 서포트 암나사에 조인다.
#   책 오른쪽 그림에 같은 묶음 2개("1번부터 3번까지 한번 더 만들기") → 복사해 화면 오른쪽에 바로 보이게 둔다(until=3 = 숨김 없음).
s3 = A.steps[2]; s3.kw.pop("noPart", None)
s3.note = "[교재 3] 10서포트에 데코바퀴를 끼우고 5볼트로 조여요. 1번부터 3번까지 한번 더 만들어 똑같은 것을 2개 준비해요."
_bt3 = s3.attach("5볼트", _cols(-Y, X, Z), {"p1": (_sp, "h1")}, joinOrder=2)
s3.recv("데코바퀴", _cols(-Y, X, Z), {"h1": (_bt3, "p1")}, dir=[1, 0, 0], against=(_f17, "h7"), holeThick=True, joinOrder=1)
_th3 = -0.72   # 책 시점 theta — 둘째 벌은 그 화면의 오른쪽(cos, 0, -sin)으로 바퀴 지름의 1.85배(책 3번 오른쪽 두 바퀴 간격 265px : 지름 145px)
_gap3 = 1.85 * partlib.get("데코바퀴")["size"][0] * np.array([np.cos(_th3), 0.0, -np.sin(_th3)])
_copy3 = s3.copy_to_slot(Group("1~3번 한 벌", list(s1.parts) + list(s2.parts) + list(s3.parts)), 1, "앞바퀴 묶음 둘째 벌", until=3, shift=tuple(float(v) for v in _gap3))
s3.kw["bookMark"] = {"type": "twice", "label": "1~3번까지 2개 만들기"}
_box3 = [[-45.0, 0.0, -25.0], [float(40 + _gap3[0]), 0.0, float(25 + _gap3[2])], [float(25 + _gap3[0]), 62.0, float(_gap3[2])]]   # 두 벌이 화면에 다 담기게
s3.cam = (_th3, 0.89, False, _box3, None, None); s3.camSrc = "fit"   # mkfit3d(3번 왼쪽 칸 가운데를 렌즈 중심으로)

# ── 4 ── 교재 130쪽: 메인프레임(긴 쪽이 앞뒤) 가까운 끝 둘째 줄(긴 방향 2번째 칸, 양옆 1·2번째 구멍)에 두 앞바퀴 묶음의 315프레임 먼 줄(안쪽 끝에서 3·5번째 구멍)을 위에 겹친다.
#   왼쪽 묶음 = 1~3번 원본을 Y축 180도(바퀴 -X), 오른쪽 = 복사본 그대로(바퀴 +X). 8볼트 4개는 밑에서, 너트 4개는 315프레임 위에서(책 오른쪽 그림 너트가 위, 5번 그림은 뒤집어 볼트 머리가 보임).
s4 = A.steps[3]; s4.kw.pop("noPart", None)
s4.note = "[교재 4] 두 바퀴 묶음을 바퀴가 바깥쪽을 보게 메인프레임 끝 양옆에 겹쳐요. 8볼트 4개를 밑에서 넣고 위에서 너트 4개로 조여요."
_up = partlib.get("메인프레임")["size"][1]   # 메인프레임 두께 — 두 묶음은 이만큼 올라가 판 위에 얹힌다
_fr2 = _copy3.parts[0]
_orig = list(s1.parts) + list(s2.parts) + list(s3.parts[:len(s3.parts) - len(_copy3.parts)])
s4.move_made(Group("왼쪽 앞바퀴", _orig), np.diag([-1, 1, -1]), pivot=(0, 0, 0), shift=(-50, _up, 50), dir=[0, 1, 0], hover=20, group="왼쪽 앞바퀴", recv=[_fr])
_to = np.array([50.0, partlib.get("315프레임")["size"][1] / 2 + _up, 50.0]) - _fr2.p
s4.move_made(Group("오른쪽 앞바퀴", list(_copy3.parts)), np.eye(3), pivot=(0, 0, 0), shift=tuple(float(v) for v in _to), dir=[0, 1, 0], hover=20, group="오른쪽 앞바퀴", recv=[_fr2])
# 메인프레임은 좌표로 놓지 않고 왼쪽 315프레임 h5 밑면에 h12 를 맞춘다
_pl = s4.place_next("메인프레임", _cols(Z, Y, -X), "h12", _fr, "h5", offset=(0, -(_up + partlib.get("315프레임")["size"][1]) / 2, 0), dir=[0, -1, 0], hover=0.01, joinOrder=1)
_bt4 = [s4.attach("8볼트", _cols(X, -Y, -Z), {"p1": (_pl, _h)}, joinOrder=2) for _h in ("h12", "h25", "h103", "h116")]   # 세계 X = -35·-25·25·35, Z = 45
for _q, _hs in ((_fr, ("h12", "h25")), (_fr2, ("h103", "h116"))):   # 안내점 = 그 315프레임이 얹히는 메인프레임 구멍 윗면(화살표가 판을 뚫고 볼트까지 가지 않게)
    s4.kw["moveMade"]["%d:%d" % (_q.step.index, _q.step.parts.index(_q))]["marks"] = [[float(v) for v in _pl.hole(_h)["pos"] + Y * _up / 2] for _h in _hs]
for _b, _f, _h in zip(_bt4, (_fr, _fr, _fr2, _fr2), ("h5", "h3", "h33", "h35")):
    s4.recv("너트", np.eye(3), {"h1": (_b, "p1")}, dir=[0, 1, 0], against=(_f, _h), holeThick=True, joinOrder=3)
s4.cam = (0.01, 0.65, False, None, None, None); s4.camSrc = "fit"   # mkfit3d(오른쪽 칸 가운데를 렌즈 중심으로)

# ── 5 ── 교재 130쪽: 4번 조립을 뒤집어(밑면이 위, 바퀴는 +Z 그대로 = 좌우 뒤집기) 메인프레임 끝 줄(Z=55, 4번 볼트 Z=45 다음 구멍 줄)에
#   39브라켓의 3구 날개 바깥 두 구멍(h10·h12, 간격 10)을 315프레임 아래에 대고 8볼트 2개를 위에서 조여요. 3구 날개는 나사산 → 너트 없음. 9구 면은 판 끝(Z=60)에서 아래로.
#   책 그림(뒤집힌 화면) 오른쪽 = 뒤집은 뒤 +X (뒤집기 전 -X). 4번 오른쪽 볼트 쌍과 같은 X = ±25·±35 중 +쪽.
s5 = A.steps[4]; s5.kw.pop("noPart", None)
s5.note = "[교재 5] 뒤집어서 메인프레임 끝에 39브라켓의 3구 날개를 대고 8볼트 2개로 조여요. 3구 날개에는 나사산이 있어 너트가 없어요."
_F = np.diag([-1, -1, 1])
_g5 = Group("1~4번 조립", [q for st in A.steps[:4] for q in st.parts])
_top = max(float(q.p[1] + np.abs(q.R[1]) @ (np.array(q.conn["size"], float) / 2)) for q in _g5.parts)   # 뒤집으면 가장 높던 점(바퀴)이 가장 낮아진다 → 그만큼 올려 바닥(y=0) 위에 놓는다
s5.move_made(_g5, _F, pivot=(0, 0, 0), shift=(0, _top, 0), dir=[0, 1, 0], hover=0.01, group="4번 조립 뒤집기", noGuide=True)
s5.kw["bookMark"] = {"type": "flip", "label": "4 뒤집기"}
_bt5 = [s5.attach("8볼트", _F @ _cols(X, -Y, -Z), {"p1": (_pl, _h)}, joinOrder=2) for _h in ("h26", "h13")]
s5.recv("39브라켓", _cols(Y, -Z, -X), {"h10": (_bt5[0], "p1")}, dir=[0, -1, 0], against=(_fr, "h33"), holeThick=True, joinOrder=1)
s5.cam = (0.07, 0.65, False, None, None, None); s5.camSrc = "fit"   # mkfit3d(오른쪽 칸 가운데를 렌즈 중심)

def _room(th, c, half):   # 처음 화면: 왼쪽 부품 패널이 가리므로 화면 왼쪽으로 상자를 늘려 모델을 오른쪽에 둔다
    c = np.array(c, float); left = np.array([-np.cos(th), 0.0, np.sin(th)])
    return [[float(v) for v in p] for p in (c - left * half - Y * half, c + left * half * 4.5, c + Y * half)]

# ── 6 ── 교재 130쪽: 새 묶음(창고 2). DC모터(축 +Y·귀 긴 방향 X)의 +x 끝 날개(케이블·축 가까운 쪽) 밑에 22브라켓(세운 벽은 -z 옆으로 아래로)을 대고
#   h5(z=-5)에 5볼트 1개를 위에서(브라켓 나사산 → 너트 없음), h4(z=+5)에는 30서포트 수나사를 아래에서 브라켓 h2 → 날개로 끼운다(너트 없음).
s6 = A.steps[5]; s6.kw.pop("noPart", None)
s6.note = "[교재 6] 모터 케이블 쪽 날개 밑에 22브라켓을 대고 5볼트 1개를 위에서 조여요. 옆 구멍에는 30서포트를 밑에서 끼워요."
_flip = np.diag([1, -1, -1])
_mo = s6.place("DC모터", np.eye(3), (0, 25.5, 0))
_br6 = s6.place_next("22브라켓", _cols(-Z, -Y, -X), "h1", _mo, "h5", offset=(0, -(_mo.hole("h5")["len"] + _t("22브라켓", "h1")) / 2, 0), dir=[0, -1, 0], joinOrder=1)
_sp6 = s6.attach("30서포트", _flip, {"p1": (_br6, "h2")}, joinOrder=2)
s6.attach("5볼트", np.eye(3), {"p1": (_mo, "h5")}, joinOrder=2)

s6.cam = (2.23, 0.74, False, _room(2.23, (0, 25, 0), 30), None, None); s6.camSrc = "fit"   # mkfit3d(오른쪽 칸 가운데를 렌즈 중심)

# ── 7 ── 교재 131쪽: 반대쪽(-x) 끝 날개 h3(z=-5)에 30서포트 수나사를 아래에서 끼우고 위에서 너트 1(넓은 면이 날개 쪽).
s7 = A.steps[6]; s7.kw.pop("noPart", None)
s7.note = "[교재 7] 반대쪽 날개 구멍에 30서포트를 밑에서 끼우고 위에서 너트로 조여요."
_sp7 = s7.attach("30서포트", _flip, {"p1": (_mo, "h3")}, joinOrder=1)
_g7 = _sp7.peg("p1")   # 도구한계: place_rest 는 모터의 몸통 상자(출력축 끝)를 면으로 읽어 너트가 뜬다 → 귀 구멍 면에서 place_next, 안내점은 수나사 끝(place_rest via 와 같은 식)
s7.place_next("너트", np.eye(3), "h1", _mo, "h3", offset=(0, (_mo.hole("h3")["len"] + _t("너트", "h1")) / 2, 0), dir=[0, 1, 0], recv=True, thick=_t("너트", "h1"),
              marks=[[float(v) for v in _g7["pos"] + _g7["dir"] * _g7["len"] / 2]], joinOrder=2)

s7.cam = (-2.62, 0.55, False, _room(-2.62, (0, 25, 0), 30), None, None); s7.camSrc = "fit"   # mkfit3d(오른쪽 칸 가운데를 렌즈 중심)

# ── 8 ── 교재 131쪽: 새 묶음(창고 3). 모터 혼(육각 보스 아래, h1 = 보스에서 먼 끝) 위에 111프레임(글자 11번 끝이 -x = 보스 쪽)의 9번 칸(h9)을 h1 에 얹고
#   8볼트 1개를 위에서, 혼 아래에서 너트 1(넓은 면이 혼 쪽). 11번 칸(h11)은 혼의 축 쪽 구멍 h2/h3 위 — 9번에서 8볼트가 지나 축에 들어간다.
s8 = A.steps[7]; s8.kw.pop("noPart", None)
s8.note = "[교재 8] 모터 혼 위에 111프레임 9번 칸을 얹고 8볼트를 위에서 넣어 밑에서 너트로 조여요."
_horn = s8.place("모터 혼", np.diag([-1, -1, 1]), (0, partlib.get("모터 혼")["size"][1] / 2, 0))
_f111 = s8.place_next("111프레임", np.diag([-1, 1, -1]), "h9", _horn, "h1", offset=(0, (_horn.hole("h1")["len"] + _t("111프레임", "h9")) / 2, 0), dir=[0, 1, 0], joinOrder=1)
_bt8 = s8.attach("8볼트", np.eye(3), {"p1": (_f111, "h9")}, joinOrder=2)
s8.recv("너트", _flip, {"h1": (_bt8, "p1")}, dir=[0, -1, 0], against=(_horn, "h1"), holeThick=True, joinOrder=3)

s8.cam = (0.10, 0.89, False, _room(0.10, (19, 5, 0), 30), None, None); s8.camSrc = "fit"   # mkfit3d(오른쪽 칸 가운데를 렌즈 중심)

# ── 9 ── 교재 131쪽: 8번 팔(창고 3)을 모터 출력축(육각 보스)에 혼 주머니로 내려 끼우고, 8볼트 1개를 111프레임 11번 칸에서 위→아래로 모터 축 나사 구멍에 조여요.
#   책 9번: 팔은 모터 긴 축과 나란히 선 쪽(+x)으로 뻗는다 — 8번 자세 그대로 옮기기만 한다(돌리지 않음).
s9 = A.steps[8]; s9.kw.pop("noPart", None)
s9.note = "[교재 9] 팔을 모터 축에 끼우고, 8볼트 1개를 111프레임 11번 칸에서 위에서 조여요. 팔은 선이 있는 쪽으로 뻗어요."
_shift9 = _mo.peg("p1")["pos"] - _horn.hole("h3")["pos"]   # 혼 육각 주머니 가운데 = 모터 출력축 돌기 가운데(연결점에서 계산)
s9.move_made(Group("팔", list(s8.parts)), np.eye(3), pivot=(0, 0, 0), shift=tuple(float(v) for v in _shift9), dir=[0, 1, 0],
             hover=mv._len_along(_horn, np.array(UP, float)) + mv.auto_hover.__defaults__[0], group="팔", marks="auto", recv=[_horn])
s9.attach("8볼트", np.eye(3), {"p1": (_f111, "h11")}, hostPose=True, joinOrder=2)
s9.cam = (-0.01, 0.62, False, _room(-0.01, (25, 40, 0), 30), None, None); s9.camSrc = "fit"   # mkfit3d(오른쪽 칸 가운데를 렌즈 중심)

# ── 10 ── 교재 132쪽: 새 묶음(창고 4). 315프레임(글자면 위, A줄 = 먼 쪽)의 13번 칸 A·C 구멍 아래에 39브라켓 9구 면의 바깥 세로줄 두 구멍(h7·h9)을 대고
#   8볼트 2개를 아래에서, 너트 2개를 위에서. 3구 날개는 315프레임 오른쪽 끝(+x) 바깥에서 아래로. 9구 면은 나사산 없음 → 너트.
s10 = A.steps[9]; s10.kw.pop("noPart", None)
s10.note = "[교재 10] 315프레임 13번 칸 A·C 구멍 아래에 39브라켓 9구 면을 대고 8볼트 2개를 아래에서 넣어 위에서 너트로 조여요. 3구 날개는 오른쪽 끝에서 아래를 향해요."
_fr10 = s10.place("315프레임", np.eye(3), (0, partlib.get("315프레임")["size"][1] / 2, 0))
_down = np.diag([1, -1, -1])   # 39브라켓: 9구 면이 위, 3구 날개(+x)가 아래 / 8볼트: 머리가 아래
_br10 = s10.place_next("39브라켓", _down, "h7", _fr10, "h43", offset=(0, -(_t("315프레임", "h43") + _t("39브라켓", "h7")) / 2, 0), dir=[0, -1, 0], joinOrder=1)
_bt10 = [s10.attach("8볼트", _down, {"p1": (_br10, _h)}, joinOrder=2) for _h in ("h7", "h9")]
for _b, _h in zip(_bt10, ("h43", "h13")):
    s10.recv("너트", np.eye(3), {"h1": (_b, "p1")}, dir=[0, 1, 0], against=(_fr10, _h), holeThick=True, joinOrder=3)
s10.cam = (0.01, 0.68, False, _room(0.01, (3, 5, 0), 35), None, None); s10.camSrc = "fit"   # mkfit3d(오른쪽 칸 가운데를 렌즈 중심)

# ── 11 ── 교재 132쪽: 115프레임 2개를 315프레임 양 끝(1번·15번 칸) 위에 직각으로 얹어 먼 쪽(-z, 책 그림 위)으로 뻗게. 115의 15번·13번 칸(h15·h13) ↔ 315의 C줄·A줄.
#   8볼트 4개는 315프레임 아래에서, 너트 4개는 115프레임 위에서.
s11 = A.steps[10]; s11.kw.pop("noPart", None)
s11.note = "[교재 11] 115프레임 2개를 315프레임 양 끝 위에 직각으로 얹어요. 115의 13번·15번 칸을 315의 A·C 구멍에 맞추고 8볼트 4개를 아래에서 넣어 위에서 너트로 조여요."
_t115 = lambda f, h: (_t("315프레임", f) + _t("115프레임", h)) / 2
_f115 = [s11.place_next("115프레임", _cols(Z, Y, -X), "h15", _fr10, _h, offset=(0, _t115(_h, "h15"), 0), dir=[0, 1, 0], joinOrder=1) for _h in ("h1", "h15")]   # 왼쪽·오른쪽
# 오른쪽(15번 칸)은 10번의 39브라켓 9구 면(h1·h3 = x 35 세로줄)이 315프레임 밑에 겹쳐 있어 볼트가 브라켓까지 지난다 → 볼트 머리는 브라켓 밑면(8볼트 = 브라켓 1 + 315 2 + 115 2 + 너트 2).
for _f, _bs, _ms in ((_f115[0], ((_fr10, "h1"), (_fr10, "h31")), ("h15", "h13")), (_f115[1], ((_br10, "h3"), (_br10, "h1")), ("h15", "h13"))):
    for _host9, _m in zip(_bs, _ms):
        _b = s11.attach("8볼트", _bot, {"p1": _host9}, joinOrder=2)
        s11.recv("너트", np.eye(3), {"h1": (_b, "p1")}, dir=[0, 1, 0], against=(_f, _m), holeThick=True, joinOrder=3)
s11.cam = (0.0, 0.71, False, _room(0.0, (0, 5, -30), 45), None, None); s11.camSrc = "fit"   # mkfit3d(오른쪽 칸 가운데를 렌즈 중심)

# ── 12 ── 교재 132쪽: 30서포트 2개를 두 115프레임 먼 끝(1번 칸 = h1) 구멍에 위에서 끼우고 밑에서 너트 2(넓은 면이 프레임 쪽). 서포트 위에 115프레임 1개를 가로로 얹고 5볼트 2.
s12 = A.steps[11]; s12.kw.pop("noPart", None)
s12.note = "[교재 12] 두 115프레임 끝 구멍에 30서포트를 세우고 밑에서 너트로 조여요. 서포트 위에 115프레임을 가로로 얹고 5볼트 2개로 조여요."
_sp12 = [s12.attach("30서포트", np.eye(3), {"p1": (_f, "h1")}, joinOrder=1) for _f in _f115]
for _f, _q in zip(_f115, _sp12):
    s12.place_rest("너트", _bot, "h1", _f, "h1", toward=(0, -1, 0), via=(_q, "p1"), dir=[0, -1, 0], recv=True, joinOrder=2)
_top12 = s12.place_next("115프레임", np.eye(3), "h1", _sp12[0], "h1", offset=(0, (_sp12[0].hole("h1")["len"] + _t("115프레임", "h1")) / 2, 0), dir=[0, 1, 0], joinOrder=3)
for _h in ("h1", "h15"): s12.attach("5볼트", np.eye(3), {"p1": (_top12, _h)}, joinOrder=4)
s12.cam = (0.0, 0.70, False, _room(0.0, (0, 20, -30), 45), None, None); s12.camSrc = "fit"   # mkfit3d(오른쪽 칸 가운데를 렌즈 중심)

# ── 13 ── 교재 133쪽: 집게(창고 4)를 팔(창고 2)에 얹는다. 모터·팔 묶음은 축이 앞(+Z)을 보게 눕히고(책 시점, 화살표 없음),
#   집게는 115프레임이 +X 로 뻗게 돌려 39브라켓 3구 날개(h10·h12, 간격 10)를 111프레임 먼 끝 h1·h3 뒤(-Z)에 대고 5볼트 2개를 앞(+Z)에서. 날개 나사산 → 너트 없음. 창고 4 → 창고 2.
s13 = A.steps[12]; s13.kw.pop("noPart", None)
s13.note = "[교재 13] 집게의 39브라켓 날개를 팔의 111프레임 끝 뒤에 대고 5볼트 2개를 앞에서 조여요. 날개에는 나사산이 있어 너트가 없어요."
_Rm = _cols(X, Z, -Y)   # 모터·팔: 출력축 +Y → +Z(카메라 쪽)
_mg = Group("모터와 팔", [q for st in A.steps[5:9] for q in st.parts])
_low = min(float((_Rm @ q.p)[1] - np.abs((_Rm @ q.R)[1]) @ (np.array(q.conn["size"], float) / 2)) for q in _mg.parts)   # 눕힌 뒤 바닥(y=0) 위로
s13.move_made(_mg, _Rm, pivot=(0, 0, 0), shift=(0, -_low, 0), dir=[0, 1, 0], hover=0.01, group="모터와 팔", noGuide=True)
_Rc = _cols(Z, Y, -X)   # 집게: 115프레임 -Z → +X, 3구 날개 +X 끝 → 앞(+Z)
_cg = Group("집게", [q for st in A.steps[9:12] for q in st.parts])
_hw = [_br10.hole(h)["pos"] for h in ("h10", "h12")]; _hf = [_f111.hole(h)["pos"] for h in ("h1", "h3")]
_back = Z * (_f111.hole("h1")["len"] + _br10.hole("h10")["len"]) / 2   # 날개 = 111프레임 뒷면에 닿게
_sh13 = np.mean(_hf, axis=0) - _back - _Rc @ np.mean(_hw, axis=0)
s13.move_made(_cg, _Rc, pivot=(0, 0, 0), shift=tuple(float(v) for v in _sh13), dir=[0, 1, 0],
              hover=mv._len_along(_f111, Y) + mv._len_along(_br10, Y), group="집게", noGuide=True)
for _h in ("h1", "h3"): s13.attach("5볼트", _cols(X, Z, -Y), {"p1": (_f111, _h)}, joinOrder=2)
s13.cam = (0.06, 0.88, False, _room(0.06, (47, 25, 10), 55), None, None); s13.camSrc = "fit"   # mkfit3d(오른쪽 칸 가운데를 렌즈 중심, 1.69px)

# ── 14 ── 교재 133쪽: 새 묶음(창고 5, 위쪽 집게). 315프레임 양 끝(1번·15번 칸) 위에 115프레임 2개를 직각으로(먼 쪽 -Z), 가운데 9번·11번 칸 위에 135브라켓 2개를
#   평평한 두 구멍(h1·h2)이 A·C 줄에 오게, 꺾인 날개는 115 반대쪽(+Z)에서 위로. 8볼트 8개는 위에서, 너트 8개는 315프레임 아래에서. 135브라켓은 나사산 없음 → 너트.
#   책 14번 오른쪽 그림은 위에서 본 모습(화면 위 = -X, 왼쪽 = +Z).
s14 = A.steps[13]; s14.kw.pop("noPart", None)
s14.note = "[교재 14] 315프레임 양 끝에 115프레임 2개를 직각으로, 9번·11번 칸에 135브라켓 2개를 얹어요. 8볼트 8개를 위에서 넣고 아래에서 너트 8개로 조여요."
_fr14 = s14.place("315프레임", np.eye(3), (0, partlib.get("315프레임")["size"][1] / 2, 0))
_f115u = [s14.place_next("115프레임", _cols(Z, Y, -X), "h15", _fr14, _h, offset=(0, _t115(_h, "h15"), 0), dir=[0, 1, 0], joinOrder=1) for _h in ("h1", "h15")]   # 책 위(-X)·아래(+X)
_br14 = [s14.place_next("135브라켓", _cols(-Z, Y, X), "h1", _fr14, _h, offset=(0, (_t("315프레임", _h) + _t("135브라켓", "h1")) / 2, 0), dir=[0, 1, 0], joinOrder=1) for _h in ("h9", "h11")]
for _f, _ns in zip(_f115u, (("h1", "h31"), ("h15", "h45"))):
    for _m, _n9 in zip(("h15", "h13"), _ns):
        _b = s14.attach("8볼트", np.eye(3), {"p1": (_f, _m)}, joinOrder=2)
        s14.recv("너트", _bot, {"h1": (_b, "p1")}, dir=[0, -1, 0], against=(_fr14, _n9), holeThick=True, joinOrder=3)
for _q, _ns in zip(_br14, (("h9", "h39"), ("h11", "h41"))):
    for _m, _n9 in zip(("h1", "h2"), _ns):
        _b = s14.attach("8볼트", np.eye(3), {"p1": (_q, _m)}, joinOrder=2)
        s14.recv("너트", _bot, {"h1": (_b, "p1")}, dir=[0, -1, 0], against=(_fr14, _n9), holeThick=True, joinOrder=3)
s14.cam = (1.74, 0.21, False, _room(1.74, (0, 5, -20), 45), None, None); s14.camSrc = "fit"   # mkfit3d(오른쪽 칸 가운데를 렌즈 중심, 0.50px)

# ── 15 ── 교재 133쪽: 12번의 거울. 30서포트 2개의 수나사(위)를 두 115프레임 먼 끝(1번 칸 = h1)에 아래에서 끼우고 위에서 너트 2(넓은 면이 프레임 쪽).
#   서포트 아래(암나사)에 가로 115프레임(긴 방향 X)을 대고 5볼트 2개를 아래에서.
s15 = A.steps[14]; s15.kw.pop("noPart", None)
s15.note = "[교재 15] 30서포트 2개를 두 115프레임 끝 구멍에 아래에서 끼우고 위에서 너트로 조여요. 서포트 아래에 115프레임을 가로로 대고 5볼트 2개를 아래에서 조여요."
_sp15 = [s15.attach("30서포트", _bot, {"p1": (_f, "h1")}, joinOrder=1) for _f in _f115u]   # [x=-35, x=+35]
for _f, _q in zip(_f115u, _sp15):
    s15.place_rest("너트", np.eye(3), "h1", _f, "h1", toward=(0, 1, 0), via=(_q, "p1"), dir=[0, 1, 0], recv=True, joinOrder=2)
_low15 = s15.place_next("115프레임", np.eye(3), "h1", _sp15[0], "h1", offset=(0, -(_sp15[0].hole("h1")["len"] + _t("115프레임", "h1")) / 2, 0), dir=[0, -1, 0], joinOrder=3)
for _h in ("h1", "h15"): s15.attach("5볼트", _bot, {"p1": (_low15, _h)}, joinOrder=4)
s15.cam = (2.47, 0.79, False, _room(2.47, (0, 0, -30), 50), None, None); s15.camSrc = "fit"   # mkfit3d(오른쪽 칸 가운데를 렌즈 중심, 1.03px)

# ── 16 ── 교재 134쪽: 위 집게(창고 5)를 모터·팔 묶음 위에 얹는다. 135브라켓 날개 바깥 끝 구멍(h5)을 모터 위 22브라켓 윗면 구멍(h3·h4)에 겹쳐 5볼트 2개를 위에서(22브라켓 나사산 → 너트 없음).
#   회전: 135브라켓 날개(꺾인 쪽→끝)가 -X 로 평평하게, 평평한 면(315 위)의 법선이 왼쪽 위(135° 브라켓) → 집게가 +X 로 45° 들린다(책 16번). 손 좌표 없이 연결점에서 계산.
s16 = A.steps[15]; s16.kw.pop("noPart", None)
s16.note = "[교재 16] 위 집게의 135브라켓 날개를 모터 위 22브라켓에 겹치고 5볼트 2개를 위에서 조여요. 22브라켓에는 나사산이 있어 너트가 없어요."
_b16 = _br14[0]
_w = _b16.hole("h5")["pos"] - _b16.hole("h3")["pos"]; _w = _w / np.linalg.norm(_w)   # 날개 방향(꺾인 곳 → 끝)
_nf = _b16.R @ np.array([0.0, 1.0, 0.0])   # 평평한 면의 법선(315 위쪽)
def _frm(a, b): a = a / np.linalg.norm(a); c = np.cross(a, b); c = c / np.linalg.norm(c); return np.column_stack([a, np.cross(c, a), c])
_r2 = np.sqrt(0.5)
_R16 = _frm(-X, np.array([-_r2, _r2, 0.0])) @ _frm(_w, _nf).T
_g16 = Group("위 집게", [q for st in A.steps[13:15] for q in st.parts])
_tg16 = np.mean([_br6.hole(h)["pos"] for h in ("h3", "h4")], axis=0)
_my16 = np.mean([_R16 @ q.hole("h5")["pos"] for q in _br14], axis=0)
_off16 = Y * (_br6.hole("h3")["len"] + _b16.hole("h5")["len"]) / 2   # 날개 = 22브라켓 윗면에 닿게
s16.move_made(_g16, _R16, pivot=(0, 0, 0), shift=tuple(float(v) for v in _tg16 + _off16 - _my16), dir=[0, 1, 0], hover=25, group="위 집게", noGuide=True)
for _q in _br14: s16.attach("5볼트", np.eye(3), {"p1": (_q, "h5")}, joinOrder=2)
# 팔이 +X 로 나란하면 두 집게(끝 가로대 115프레임, 뿌리 볼트 끝·너트)가 겹친다(닫힌 자리보다 더 닫힘). 팔은 모터 축 관절이라 겹치는 것이 없어지는 각까지만 벌린다 — 모터 축(Z) 둘레.
def _boxes(q):   # 기울인 상자(가운데, 자세, 반 크기). 볼트는 돌기(나사)와 머리를 따로 — 상자 하나로 재면 머리 지름이 나사 끝까지 내려온다
    h = np.array(q.conn["size"], float) / 2
    if not q.n.endswith("볼트"): return [(q.p, q.R, h)]
    g = q.conn["pegs"][0]; neck = g["pos"][1] + g["len"] / 2
    return [(q.p + q.R @ np.array(g["pos"], float), q.R, np.array([g["r"], g["len"] / 2, g["r"]])), (q.p + q.R @ np.array([0, (neck + h[1]) / 2, 0]), q.R, np.array([h[0], (h[1] - neck) / 2, h[2]]))]
def _sep(a, b):   # 분리축 정리: 두 기울인 상자 사이 틈(음수 = 겹침)
    (p, R, h), (q, S, k) = a, b
    axes = [*R.T, *S.T, *(np.cross(u, v) for u in R.T for v in S.T)]
    return max(abs((q - p) @ n) - np.abs(n @ R) @ h - np.abs(n @ S) @ k for n in (x / np.linalg.norm(x) for x in axes if np.linalg.norm(x) > 1e-6))
_arm = [q for st in A.steps[7:13] for q in st.parts]
_low_b, _up_b = ([b for q in ps if "브라켓" not in q.n and q.n != "모터 혼" for b in _boxes(q)] for ps in (_arm, _g16.parts))   # ㄱ자 브라켓·혼은 상자로 못 잰다
_pv = _mo.peg("p1")["pos"]
def _rot(a): return np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1.0]])
def _hit(a):   # 아래 팔을 a 만큼 돌렸을 때 겹치는 것이 있나(0.05mm 까지는 맞닿음)
    R = _rot(a); moved = [(_pv + R @ (p - _pv), R @ S, h) for p, S, h in _low_b]
    return any(_sep(x, y) < -0.05 for x in moved for y in _up_b if np.linalg.norm(x[0] - y[0]) < np.linalg.norm(x[2]) + np.linalg.norm(y[2]))
_in, _out = 0.0, np.radians(-10.0)   # 겹치는 각 ↔ 벌어진 각 사이를 반씩 좁혀 맞닿는 각을 구한다
assert _hit(_in) and not _hit(_out), "16번: 두 집게가 맞닿는 각이 0~-10도 안에 없다"
for _ in range(20):
    _m = (_in + _out) / 2; _in, _out = (_m, _out) if _hit(_m) else (_in, _m)
_a16 = _out; print("16번 팔 벌림 %.2f도" % np.degrees(_a16)); _Ro = _rot(_a16)
s16.move_made(Group("팔과 아래 집게", _arm), _Ro, pivot=_mo.peg("p1")["pos"], shift=(0, 0, 0), dir=[0, 1, 0], hover=0.01, group="팔과 아래 집게", noGuide=True)
s16.cam = (-0.66, 0.94, False, _room(-0.66, (55, 45, 10), 32), None, None); s16.camSrc = "fit"   # mkfit3d(오른쪽 칸 가운데를 렌즈 중심, 2.04px)

# ── 17 ── 교재 134쪽: 모터·집게 묶음(창고 2)을 바탕(창고 1) 밑에. 30서포트 2개의 암나사 끝이 메인프레임 밑면 (-5,z=55)·(-15,z=5) 구멍에 닿고 5볼트 2개를 위에서.
#   회전: 지금의 집게 방향(+X) → +Z(바퀴 쪽 끝 바깥), 모터 출력축(+Z) → 아래. 두 서포트가 50mm 떨어져 책 17 오른쪽의 볼트 두 개(끝 줄 가운데 옆·6번째 줄) 자리와 맞는다.
s17 = A.steps[16]; s17.kw.pop("noPart", None)
s17.note = "[교재 17] 모터·집게 묶음을 메인프레임 밑에 대요. 30서포트 2개를 메인프레임 밑면에 맞추고 위에서 5볼트 2개로 조여요. 집게는 바퀴 쪽 끝 바깥으로 나가요."
_R17 = _cols(Z, -X, -Y)
_g17 = Group("모터와 집게", [q for st in A.steps[5:16] for q in st.parts])
def _fend(sp):   # 30서포트 암나사 끝면(메인프레임에 닿는 끝)
    h = sp.hole("h1"); return h["pos"] + h["dir"] * h["len"] / 2
def _near(part, pt):
    return min(part.conn["holes"], key=lambda h: np.linalg.norm(part.hole(h["id"])["pos"][[0, 2]] - np.array(pt)))["id"]
_h17 = [_near(_pl, (-5.0, 55.0)), _near(_pl, (-15.0, 5.0))]
_under = [_pl.hole(h)["pos"] - Y * _pl.hole(h)["len"] / 2 for h in _h17]
_fe = [_R17 @ _fend(q) for q in (_sp6, _sp7)]
# 6번 서포트는 22브라켓(1mm)을 끼워 7번보다 1mm 더 나온다 → 축대로 놓으면 한쪽이 1mm 뜬다. 볼트 둘로 조이면 모터가 그만큼(약 1.1도) 기울어 두 끝이 다 닿는다.
_v17 = _fe[0] - _fe[1]; _u17 = np.array([_v17[0], 0.0, _v17[2]])
_ax = np.cross(_v17, _u17); _sa = np.linalg.norm(_ax) / (np.linalg.norm(_v17) * np.linalg.norm(_u17)); _ax = _ax / np.linalg.norm(_ax)
_K = np.array([[0, -_ax[2], _ax[1]], [_ax[2], 0, -_ax[0]], [-_ax[1], _ax[0], 0]]); _T17 = np.eye(3) + _sa * _K + (1 - np.sqrt(1 - _sa ** 2)) * _K @ _K
_R17 = _T17 @ _R17; _fe = [_T17 @ f for f in _fe]
_d17 = [u - f for u, f in zip(_under, _fe)]
assert max(np.linalg.norm(d - np.mean(_d17, axis=0)) for d in _d17) < 0.1, "17번: 서포트 두 개가 메인프레임 구멍에 동시에 안 맞는다"
_sh17 = np.mean(_d17, axis=0)
s17.move_made(_g17, _R17, pivot=(0, 0, 0), shift=tuple(float(v) for v in _sh17), dir=[0, -1, 0], hover=30, group="모터와 집게", noGuide=True)
for _h in _h17: s17.attach("5볼트", np.eye(3), {"p1": (_pl, _h)}, joinOrder=2)
s17.cam = (3.04, 0.54, False, _room(3.04, (-10, 50, 45), 50), None, None); s17.camSrc = "fit"   # mkfit3d(오른쪽 칸 가운데를 렌즈 중심, 1.01px)

# ── 18 ── 교재 134쪽: 메인프레임 뒤쪽 절반(-Z) 양옆 바깥 구멍 4곳(X=±35, Z=-45·+5)에 10서포트를 위에서 끼우고 밑에서 너트 4(넓은 면이 프레임 쪽).
#   위에 세우는 근거: 책 21번에서 서포트가 메인프레임 윗면에 서 있고 24번에서 건전지 케이스가 그 위에 얹힌다.
s18 = A.steps[17]; s18.kw.pop("noPart", None)
s18.note = "[교재 18] 메인프레임 뒤쪽 절반의 양옆 구멍 4곳에 10서포트를 위에서 끼우고 밑에서 너트로 조여요."
_h18 = [_near(_pl, p) for p in ((-35.0, -45.0), (35.0, -45.0), (-35.0, 5.0), (35.0, 5.0))]
_sp18 = [s18.attach("10서포트", np.eye(3), {"p1": (_pl, _h)}, joinOrder=1) for _h in _h18]
for _h, _q in zip(_h18, _sp18):
    s18.place_rest("너트", _bot, "h1", _pl, _h, toward=(0, -1, 0), via=(_q, "p1"), dir=[0, -1, 0], recv=True, joinOrder=2)
s18.cam = (3.12, 0.65, False, _room(3.12, (0, 60, 0), 36), None, None); s18.camSrc = "fit"   # mkfit3d(왼쪽 칸 가운데를 렌즈 중심, 1.39px)

# ── 19 ── 교재 135쪽: 새 묶음(창고 6, 뒤 모터 받침). 23브라켓 2개(두 구멍 날개가 위·수평, 세 구멍 날개가 앞 +Z 에서 아래로 — 책 19·20번에서 둘 다 같은 방향)의
#   윗날개 구멍에 20서포트 2개씩을 위에서 끼우고 밑에서 너트(넓은 면이 브라켓 쪽). 두 브라켓 사이는 20번 DC모터 귀 구멍 간격.
s19 = A.steps[18]; s19.kw.pop("noPart", None)
s19.note = "[교재 19] 23브라켓 2개에 20서포트를 2개씩 위에서 끼우고 밑에서 너트로 조여요. 구멍 3개 날개는 아래를 향해요."
_mh = {h["id"]: np.array(h["pos"], float) for h in partlib.get("DC모터")["holes"]}
_half19 = float(_mh["h5"][0] - _mh["h3"][0]) / 2
_R23 = _cols(Z, -Y, X)   # 3구 날개(로컬 +x) → 앞(+Z), 세 구멍이 아래로
_bk19 = [s19.place("23브라켓", _R23, (_x, partlib.get("23브라켓")["size"][1] / 2, 0)) for _x in (-_half19, _half19)]   # [왼쪽, 오른쪽]
_sp19 = [(_q, _h, s19.attach("20서포트", np.eye(3), {"p1": (_q, _h)}, joinOrder=1)) for _q in _bk19 for _h in ("h1", "h2")]
for _q, _h, _sq in _sp19:
    _g = _sq.peg("p1")   # 도구한계: place_rest 는 ㄱ자 브라켓의 몸통 상자(세운 날개 끝)를 면으로 읽는다 → 구멍 면에서 place_next(7번과 같음)
    s19.place_next("너트", _bot, "h1", _q, _h, offset=(0, -(_q.hole(_h)["len"] + _t("너트", "h1")) / 2, 0), dir=[0, -1, 0], recv=True, thick=_t("너트", "h1"),
                   marks=[[float(v) for v in _g["pos"] + _g["dir"] * _g["len"] / 2]], joinOrder=2)
s19.cam = (0.64, 0.73, False, _room(0.64, (0, 30, 0), 24), None, None); s19.camSrc = "fit"   # mkfit3d(왼쪽 칸, 2.89px — 책 그림은 두 브라켓을 25mm 간격으로 그림)

# ── 20 ── 교재 135쪽: DC모터(출력축 앞 +Z, 케이블 왼쪽, 글자 DC-300 오른쪽)의 귀 아래 구멍(h3·h5)을 두 브라켓 3구 날개의 아래 구멍(h5) 앞에 대고
#   8볼트 2개를 앞에서, 너트 2개를 뒤(브라켓 뒷면)에서. 23브라켓은 나사산 없음 → 너트.
s20 = A.steps[19]; s20.kw.pop("noPart", None)
s20.note = "[교재 20] 모터 귀의 아래 구멍을 두 브라켓의 아래 구멍에 대고 8볼트 2개를 앞에서 넣어 뒤에서 너트로 조여요. 모터 축은 앞, 선은 왼쪽이에요."
_mo2 = s20.place_next("DC모터", _cols(-X, Z, Y), "h3", _bk19[1], "h5", offset=(0, 0, (float(partlib.get("DC모터")["holes"][2]["len"]) + _bk19[1].hole("h5")["len"]) / 2), dir=[0, 0, 1], joinOrder=1)
for _h, _q in (("h3", _bk19[1]), ("h5", _bk19[0])):
    _b = s20.attach("8볼트", _cols(X, Z, -Y), {"p1": (_mo2, _h)}, joinOrder=2)
    s20.recv("너트", _cols(X, -Z, Y), {"h1": (_b, "p1")}, dir=[0, 0, -1], against=(_q, "h5"), holeThick=True, joinOrder=3)
s20.cam = (-0.02, 1.05, False, _room(-0.02, (0, 25, 15), 28), None, None); s20.camSrc = "fit"   # mkfit3d(왼쪽 칸 가운데를 렌즈 중심, 2.30px)

# ── 21 ── 교재 135쪽: 뒤 모터 받침(창고 6)을 메인프레임 뒤쪽 절반 밑면에. Y축 -90도(모터 출력축 -X, 케이블 뒤 -Z, 브라켓 두 개가 Z 50mm).
#   20서포트 4개의 암나사 끝이 밑면 X=+25·+35 × Z=-55·-5 구멍에 닿고 5볼트 4개를 위에서. 창고 6 → 창고 1.
s21 = A.steps[20]; s21.kw.pop("noPart", None)
s21.note = "[교재 21] 뒤 모터 받침을 메인프레임 뒤쪽 밑에 대고 위에서 5볼트 4개로 조여요. 모터 축 방향을 그림과 같게 놓아요."
_g21 = Group("뒤 모터 받침", [q for st in A.steps[18:20] for q in st.parts])
_R21 = _cols(Z, Y, -X)
_h21 = [_near(_pl, p) for p in ((25.0, -55.0), (35.0, -55.0), (25.0, -5.0), (35.0, -5.0))]
_under21 = np.array([_pl.hole(h)["pos"] - Y * _pl.hole(h)["len"] / 2 for h in _h21])
_fe21 = np.array([_R21 @ _fend(q) for _, _, q in _sp19])
_sh21 = _under21.mean(axis=0) - _fe21.mean(axis=0)
assert all(np.linalg.norm(_under21 - (f + _sh21), axis=1).min() < 0.1 for f in _fe21), "21번: 서포트 4개가 메인프레임 구멍에 동시에 안 맞는다"
s21.move_made(_g21, _R21, pivot=(0, 0, 0), shift=tuple(float(v) for v in _sh21), dir=[0, -1, 0], hover=mv._len_along(_sp19[0][2], Y) + mv.auto_hover.__defaults__[0], group="뒤 모터 받침", noGuide=True)
for _h in _h21: s21.attach("5볼트", np.eye(3), {"p1": (_pl, _h)}, joinOrder=2)
s21.cam = (1.79, 0.69, False, _room(1.79, (20, 55, -30), 45), None, None); s21.camSrc = "fit"   # mkfit3d(왼쪽 칸 가운데를 렌즈 중심, 1.18px)

# ── 22 ── 교재 135쪽: 작은바퀴(바깥 원판 구멍 쪽이 -X)를 뒤 모터 출력 육각축에 끼우고 5볼트 1개를 바퀴 가운데 구멍에서 축 나사 구멍에 조인다.
s22 = A.steps[21]; s22.kw.pop("noPart", None)
s22.note = "[교재 22] 작은바퀴를 모터 축에 끼우고 5볼트 1개로 조여요."
_R22w = _cols(Y, -X, Z)   # 바퀴 로컬 +y(작은 구멍 원판) → -X(바깥)
_g22 = _mo2.peg("p1")
_tip22 = _g22["pos"] + _g22["dir"] * _g22["len"] / 2   # 모터 육각 축 끝
_disc = next(h for h in partlib.get("작은바퀴")["holes"] if h["id"] == "h2")   # 작은 구멍 원판(볼트가 조이는 바닥)
_off22 = _tip22 - _R22w[:, 1] * float(_disc["pos"][1] - _disc["len"] / 2) - _mo2.hole("h1")["pos"]   # 원판 밑면이 축 끝에 닿게
_wh = s22.place_next("작은바퀴", _R22w, "h1", _mo2, "h1", offset=tuple(float(v) for v in _off22), dir=[-1, 0, 0], recv=True, thick=float(partlib.get("작은바퀴")["size"][1]),
                     marks=[[float(v) for v in _tip22]], joinOrder=1)   # 안내점 = 모터 육각 축 끝
s22.attach("5볼트", _cols(Y, -X, Z), {"p1": (_wh, "h1")}, joinOrder=2)
s22.cam = (-2.14, 1.20, False, _room(-2.14, (0, 40, -25), 45), None, None); s22.camSrc = "fit"   # mkfit3d(왼쪽 칸 가운데를 렌즈 중심, 1.67px)

# ── 23 ── 교재 136쪽: 새 묶음(창고 7). 건전지 케이스(글자면 위, 선이 뒤 -Z = Y축 180도)의 양옆 날개 구멍 가운데 칸(선에서 먼 끝부터 7번째 h7·h20)에
#   20서포트 2개를 위에서 끼우고 날개 밑에서 너트 2(넓은 면이 날개 쪽).
s23 = A.steps[22]; s23.kw.pop("noPart", None)
s23.note = "[교재 23] 건전지 케이스 양옆 날개의 가운데 구멍(끝에서 7번째)에 20서포트 2개를 세우고 날개 밑에서 너트로 조여요."
_Rb = np.diag([-1, 1, -1])   # 케이스·메인보드: 선·노란 버튼이 뒤(-Z)
_case = s23.place("건전지 케이스", _Rb, (0, partlib.get("건전지 케이스")["size"][1] / 2, 0))
_sp23 = [s23.attach("20서포트", np.eye(3), {"p1": (_case, _h)}, joinOrder=1) for _h in ("h20", "h7")]   # [x=-35, x=+35]
for _h, _q in zip(("h20", "h7"), _sp23):
    s23.place_rest("너트", _bot, "h1", _case, _h, toward=(0, -1, 0), via=(_q, "p1"), dir=[0, -1, 0], recv=True, joinOrder=2)
s23.cam = (-3.11, 0.36, False, _room(-3.11, (0, 8, 0), 40), None, None); s23.camSrc = "fit"   # mkfit3d(왼쪽 칸, 0.60px)

# ── 24 ── 교재 136쪽: 케이스 날개 구멍(선에서 먼 끝 1번·11번 칸)을 18번 10서포트 4개(X=±35, Z=-45·+5) 윗끝에 얹고 5볼트 4개를 위에서. 창고 7 → 1.
s24 = A.steps[23]; s24.kw.pop("noPart", None)
s24.note = "[교재 24] 건전지 케이스를 10서포트 4개 위에 얹고 위에서 5볼트 4개로 조여요. 선은 뒤쪽이에요."
_g24 = Group("건전지 케이스", list(s23.parts))
_h24 = ("h16", "h3", "h26", "h13")   # _sp18 순서 (-35,-45)·(35,-45)·(-35,5)·(35,5)
_d24 = [(q.hole("h1")["pos"] + q.hole("h1")["dir"] * q.hole("h1")["len"] / 2) - (_case.hole(h)["pos"] - Y * _case.hole(h)["len"] / 2) for q, h in zip(_sp18, _h24)]
_sh24 = np.mean(_d24, axis=0)
assert max(np.linalg.norm(d - _sh24) for d in _d24) < 0.1, "24번: 케이스 구멍 4곳이 10서포트에 동시에 안 맞는다"
s24.move_made(_g24, np.eye(3), pivot=(0, 0, 0), shift=tuple(float(v) for v in _sh24), dir=[0, 1, 0], hover=25, group="건전지 케이스", noGuide=True)
_bt24 = [s24.attach("5볼트", np.eye(3), {"p1": (_case, _h)}, joinOrder=2) for _h in _h24]
s24.cam = (2.40, 0.63, False, _room(2.40, (0, 75, -20), 45), None, None); s24.camSrc = "fit"   # mkfit3d(왼쪽 칸, 3.28px)

# ── 25 ── 교재 137쪽: 메인보드1(노란 버튼 4개가 뒤 -Z, 핀 커넥터 2개가 앞)의 날개 가운데 구멍(h20·h7)을 23번 20서포트 2개 윗끝에 얹고 5볼트 2개를 위에서.
s25 = A.steps[24]; s25.kw.pop("noPart", None)
s25.note = "[교재 25] 메인보드를 20서포트 2개 위에 얹고 5볼트 2개로 조여요. 노란 버튼이 뒤쪽이에요."
_mb = s25.place_next("메인보드1", _Rb, "h20", _sp23[0], "h1", offset=(0, (_sp23[0].hole("h1")["len"] + _t("메인보드1", "h20")) / 2, 0), dir=[0, 1, 0], joinOrder=1)
for _h in ("h20", "h7"): s25.attach("5볼트", np.eye(3), {"p1": (_mb, _h)}, joinOrder=2)
s25.cam = (2.25, 0.78, False, _room(2.25, (0, 95, -20), 48), None, None); s25.camSrc = "fit"   # mkfit3d(왼쪽 칸, 5.60px)

# ── 26 ── 교재 137쪽: 부품 없음 — 케이블 연결. 양 끝 잭(꽂힌 모습)과 짧은 선만(긴 중간 선 없음). 뒤 모터 = L(빨강, 로봇 왼쪽 +X), 팔 모터 = R(파랑)
#   근거: 완성 사진에서 가까운 쪽(+X) 커넥터의 선이 아래 뒤 모터로 간다(읽기 — 추정). 검정 선은 보드 아래쪽(버튼 쪽).
s26 = A.steps[25]; s26.kw.pop("noPart", None); s26.kw["madeNoPart"] = True
s26.note = "[교재 26] 전원 케이블을 연결해요. 왼쪽 DC모터 선은 왼쪽 커넥터에, 오른쪽 DC모터 선은 오른쪽 커넥터에 검정 선이 아래로 오게 연결해요."
_at = lambda q, v: [round(float(x), 2) for x in q.p + q.R @ np.array(v, float)]
_ln = lambda q, pts, r, c: {"pts": [_at(q, v) for v in pts], "closed": False, "r": r, "color": c}
_BLK, _WHT, _RED, _BLU = 0x111111, 0xffffff, 0xef4444, 0x38a3ff
_wire = []
for _m, _x, _c in ((_mo2, -21.5, _RED), (_mo, 21.5, _BLU)):   # 보드 로컬 L x=-21.5 · R x=+21.5
    _s = 1 if _x > 0 else -1
    for _dz, _wc in ((1.25, _BLK), (-1.25, _WHT)):   # 보드 쪽: 검정 = 로컬 +z(아래쪽)
        _wire.append(_ln(_mb, [(_x, 6.0, -7.5 + _dz), (_x, 9.5, -7.5 + _dz)], 1.2, _BLK))   # 잭
        _wire.append(_ln(_mb, [(_x, 9.5, -7.5 + _dz), (_x, 13.0, -7.5 + _dz), (_x + 5 * _s, 15.0, -7.5 + _dz)], 0.9, _wc))
    _wire.append(_ln(_mb, [(_x, 8.0, -10.0), (_x, 8.0, -5.0)], 1.5, _c))   # 색 띠(보드 잭 2핀)
    _wire.append(_ln(_m, [(29.0, -15.5, -2.4), (29.0, -15.5, 2.4)], 1.3, _c))   # 색 띠(모터 선 토막 2가닥)
_wire.append(_ln(_case, [(0.0, 0.0, 35.5), (0.0, 0.0, 41.0)], 2.2, _BLK))   # 전원 케이블: 케이스 뒤 끝
_wire.append(_ln(_case, [(0.0, 0.0, 41.0), (0.0, 0.0, 47.0)], 1.2, _BLK))
_wire.append(_ln(_mb, [(-16.5, 1.5, 35.5), (-16.5, 1.5, 41.0)], 2.2, _BLK))   # 전원 케이블: 보드 BAT 잭
_wire.append(_ln(_mb, [(-16.5, 1.5, 41.0), (-16.5, 1.5, 47.0)], 1.2, _BLK))
_mode4 = _ln(_mb, [(12.9, 6.3, -15.5), (16.1, 6.3, -15.5)], 1.45, 0x29a9e0)   # 리모컨 모드 4번 칸(칸 간격 10, 1번 x=-15.5 — 5_부품사전 메인보드 절)
_wire.append(_mode4)
s25.kw["bands"] = [dict(_mode4, follow="%d:%d" % (_mb.step.index, _mb.step.parts.index(_mb)))]   # 메인보드를 놓는 번호부터 모드 불
s26.kw["bands"] = _wire
A.meta["finalBands"] = _wire
A.meta["finalSlot"] = 0
s26.cam = (1.96, 0.78, False, _room(1.96, (0, 100, -25), 45), None, None); s26.camSrc = "fit"   # mkfit3d(보드 윗면, 5.76px)

import stepchecks_meta; stepchecks_meta.apply(A, "met10")
for _i, _u in _USED.items(): A.steps[_i - 1].note += "\n▣ 사용 부품: " + _u

import moves_meta as mv; mv.auto_hover(A)   # 기본 셋팅: 결합 전 띄움 거리
import hovercheck_meta as _hc   # 4번 너트는 내려오는 315프레임 묶음보다 위에서 시작한다(auto_hover 는 판 윗면에 닿기만 하는 너트를 비켜 주지 않는다)
_g4 = next(iter(s4.kw["moveMade"].values()))["hover"]
for _q in s4.parts:
    if _q.n == "너트": _q.extra["hover"] = round(_g4 + mv._len_along(_q, Y) + _hc.MIN_GAP, 1)
_g24h = next(iter(s24.kw["moveMade"].values()))["hover"]
for _q in _bt24: _q.extra["hover"] = round(_g24h + mv._len_along(_q, Y) + _hc.MIN_GAP, 1)
import asmlib_meta as asmlib; asmlib.floor_lift_all(A)   # 기본 셋팅: 모든 번호 바닥 위로(G24)
A.meta["lift"]["27"] = A.meta.get("lift", {}).get("26", 0.0)   # 완성 화면(마지막+1)
A.save_links()                                    # 이번 빌드의 잠금 기록 저장(수정 지시가 있는 빌드는 갱신하지 않는다)
A.check_fixes()                                   # 적용되지 않은 수정 지시가 있으면 경고(번호가 밀렸거나 오타)
A.report = lambda: [print("경고:", w) for w in A.warn]
if __name__ == "__main__":
    steps = export_steps(A)
    json.dump({"steps": steps}, open("met10_asm.json", "w", encoding="utf-8"), ensure_ascii=False)
    open("met10_entry.js", "w", encoding="utf-8").write(js_entry(A))
    print(len(steps), "단계,", len(A.parts), "부품", "경고", len(A.warn))
