# 메타 1권 축구로봇 스트라이커(교재 61~67쪽) — 조립 프로그램(asmlib)으로 만든다.  ← 쪽 번호를 채운다 (교재 PDF 쪽 번호 = 교재 쪽 번호)
# 순서대로 만든다: 1단계 → 확인 → 2단계 → 확인 …  (뒤에서부터 만들거나 중간부터 시작하지 않는다)
# 각 단계: 교재 그림을 왼쪽→오른쪽, 위→아래로 읽고(부품·초록 원·화살표), get_step_context 로 직전 상태(쓴 부품·남은 부품·빈 구멍)를 본 뒤 적는다.
# 교재 LIST(부품 목록, 19개 종류):
#   23브라켓 2
#   17프레임 2
#   8볼트 28
#   너트 34
#   메인프레임 1
#   10서포트 8
#   22브라켓 4
#   5볼트 24
#   20서포트 4
#   115프레임 1
#   30서포트 2
#   DC모터 2
#   135브라켓 4
#   315프레임 4
#   39브라켓 2
#   작은바퀴 2
#   메인보드1 1
#   건전지 케이스 1
#   리모컨 1
import os as _o, sys as _s  # asmpath bootstrap: 조립도 폴더에서 도구 폴더를 찾는다
_d = _o.path.dirname(_o.path.abspath(__file__))
while not _o.path.exists(_o.path.join(_d, "asmlib_meta.py")) and _o.path.dirname(_d) != _d: _d = _o.path.dirname(_d)
_s.path.insert(0, _d)
import json, sys
import numpy as np
from asmlib_meta import *

A = Asm("met-1-met05", "축구로봇 스트라이커", "교재 61~67쪽 · 축구로봇 스트라이커 (1~18단계)", camera={"target": [0, 45, -20], "radius": 420, "theta": -2.55, "phi": 1.0},
        listNote="리모컨은 조립하지 않는 부품이에요.", guideMode="mates")   # 연결점은 부품에 붙어 있고 결합할 자리일 때만 보인다(맞물림 방식, 사용자 지시 2026-10-04)
RELOCK = "--relock" in sys.argv   # 잠금 기록을 새로 만들 때(수정 지시는 이번 빌드에서 무시한다)
if not RELOCK: A.load_fixes("met05_fixes.json")   # 관리자 수정 지시(앞 단계 수정 → 뒤 단계가 따라온다). 파일이 없으면 아무 일도 안 한다
A.load_links("met05_links.json", relock=RELOCK)   # 좌표로 쓴 결합·절대 좌표로 놓은 판을 이름으로 잠가 두는 기록
UP = (0, 1, 0)

# ── 1 ── (교재 1: 첫 부품은 pt/place 로 직접 놓고, 나머지는 이름으로 결합한다)
# 예)  s1 = A.step("[교재 1] ...")
#      base = s1.place("315프레임", orient("315프레임", {"홀면 +y": "위"}), (75, 2.5, 0))
#      blk  = s1.attach("3단블록", orient("3단블록", {"돌기면 +z": "아래", "홀면 +y": "+Z"}), {"돌기면 +z 1": ("315프레임 1번", "홀면 +y 열14·줄1"), "돌기면 +z 3": ("315프레임 1번", "홀면 +y 열15·줄1")}, hover=45)
# 구멍·돌기는 이름(면 +축, 열·줄)으로 말한다(안내서 3-1절). 번호를 모르면 get_part_faces / get_step_context 로 본다.


# ── 번호 뼈대(01) + 부품·창고 정리 1차(03·04) — 책 그림에서 센 값 ──
_PAGE = {1: 61, 2: 61, 3: 61, 4: 62, 5: 62, 6: 62, 7: 63, 8: 63, 9: 63, 10: 64, 11: 64, 12: 64, 13: 65, 14: 65, 15: 65, 16: 66, 17: 66, 18: 67}
_USED = {1: '23브라켓 2, 17프레임 2, 8볼트 4, 너트 4', 2: '메인프레임 1, 8볼트 4, 너트 4', 3: '10서포트 8, 22브라켓 4', 4: '5볼트 8', 5: '20서포트 4, 너트 4', 6: '115프레임 1, 30서포트 2, 너트 2', 7: '5볼트 2', 8: 'DC모터 1, 5볼트 2', 9: 'DC모터 1, 5볼트 2', 10: '135브라켓 2, 8볼트 4, 너트 4', 11: '135브라켓 2, 8볼트 4, 너트 4', 12: '315프레임 2, 39브라켓 2, 5볼트 4', 13: '8볼트 4, 너트 4', 14: '315프레임 2, 8볼트 4, 너트 4', 15: '작은바퀴 2, 5볼트 2', 16: '메인보드1 1, 8볼트 4, 너트 4', 17: '건전지 케이스 1, 5볼트 4', 18: '없음(합치는 단계·선 연결)'}
_SLOT = {1: 1, 2: 1, 3: 2, 4: 1, 5: 1, 6: 3, 7: 1, 8: 1, 9: 1, 10: 1, 11: 1, 12: 4, 13: 1, 14: 1, 15: 1, 16: 1, 17: 1, 18: 1}
_HIST = {3: '새 묶음이라 창고 2에서 만들어요', 4: '창고 2의 브라켓을 창고 1의 프레임에 합쳐요', 6: '새 묶음이라 창고 3에서 만들어요', 7: '창고 3의 묶음을 창고 1에 합쳐요', 12: '새 묶음이라 창고 4에서 만들어요', 13: '창고 4의 팔 2개를 창고 1에 합쳐요'}
for _n in range(1, 19):
    _s = A.step("[교재 %d] (작성 전) 교재 %d쪽 — 번호만 등록한 뼈대." % (_n, _PAGE[_n]), noPart=True)
    _s.cam = (-0.79, 0.95, False, None, None, None); _s.camSrc = "guess"
    _s.kw["slot"] = _SLOT[_n]
    if _n in _HIST: _s.kw["history"] = _HIST[_n]
    elif _n > 1 and _SLOT[_n] != _SLOT[_n - 1]: _s.kw["history"] = "창고 %d에서 조립" % _SLOT[_n]
# ── 창고 정리 — 책 그림에서 번호마다 다른 창고 부품을 숨기거나(hideMade) 합쳐 보인다(showMade) ──
A.steps[2].kw["hideMade"] = {"1": "창고 1", "2": "창고 1"}                                        # 3: 새 창고 2(서포트·22브라켓)만
A.steps[3].kw["showMade"] = ["3"]                                                                  # 4: 창고 2 묶음이 메인프레임에 합쳐진다
A.steps[5].kw["hideMade"] = {str(j): "창고 1" for j in range(1, 6)}                                # 6: 새 창고 3(115프레임·30서포트)만
A.steps[6].kw["showMade"] = ["6"]                                                                  # 7: 창고 3 묶음이 메인프레임에 합쳐진다
A.steps[11].kw["hideMade"] = {str(j): "창고 1" for j in range(1, 12)}                             # 12: 새 창고 4(315프레임 팔 2개)만
A.steps[12].kw["showMade"] = ["12"]                                                                # 13: 창고 4 팔이 메인프레임에 합쳐진다

# ── 1 ── 교재 61쪽 1번: 17프레임 2개의 5·7번 칸 위에 23브라켓 3구 날개의 양끝 구멍(가운데 비움)을 얹고 8볼트 4(위)·너트 4(밑). 2구 날개는 +X 끝(7번 칸 쪽)에서 위로
X, Y, Z = np.eye(3)
def cols(a, b, c): return np.column_stack([a, b, c])
import moves_meta as mv
s1 = A.steps[0]; s1.kw.pop("noPart", None)
s1.note = "[교재 1] 17프레임 2개의 5번·7번 칸 위에 23브라켓의 구멍 3개 쪽 양끝 구멍을 얹고(가운데 구멍은 비움), 8볼트를 위에서 넣어 밑에서 너트(넓은 면 위)로 조여요. 브라켓의 구멍 2개 쪽은 7번 칸 끝에서 위로 세워요. 같은 모양 2개를 만들어요."
R_br = cols(-Y, -X, -Z)        # 3구 날개 h3 = 7번 칸(+X)·h5 = 5번 칸, 2구 날개는 +X 끝에서 위로
R_nup = cols(X, -Y, -Z)        # 너트 넓은 면 위(프레임 밑면에 닿게)
_y0 = (partlib.get("8볼트")["pegs"][0]["len"] - partlib.get("23브라켓")["holes"][2]["len"]
       - partlib.get("17프레임")["holes"][0]["len"] / 2)          # 작업대 높이: 아래로 나온 8볼트 끝이 바닥(y=0)에 닿는 프레임 가운데
for _z in (-17.5, 17.5):       # 책 그림의 위(뒤)·아래(앞) 두 벌 — 같은 모양 나란히
    fr = s1.place("17프레임", np.eye(3), (0, _y0, _z))
    _dz = (fr.hole("h7")["len"] + partlib.get("23브라켓")["holes"][2]["len"]) / 2   # 3구 날개 밑면 = 프레임 윗면
    br = s1.place_next("23브라켓", R_br, "h3", fr, "h7", offset=tuple(float(v) for v in Y * _dz), dir=[0, 1, 0], joinOrder=1)
    for _bh in ("h3", "h5"):
        bt = s1.attach("8볼트", np.eye(3), {"p1": (br, _bh)}, joinOrder=2)
        s1.recv("너트", R_nup, {"h1": (bt, "p1")}, joinOrder=3)
s1.cam = (-0.06, 0.82, False, None, None, None); s1.camSrc = "fit"   # mkfit3d 01_P: 점 10개 평균 1.6px

# ── 2 ── 교재 61쪽 2번: 1번 두 벌을 세워(17프레임 위로·브라켓 2구 날개가 아래에서 앞으로) 메인프레임 3열·10열의 뒤에서 2·3번째 줄에 8볼트 4(위)·너트 4(밑)
s2 = A.steps[1]; s2.kw.pop("noPart", None)
s2.note = "[교재 2] 1번에서 만든 2개를 17프레임이 위로 서게 돌려, 브라켓의 구멍 2개 날개를 메인프레임 3번·10번 열의 뒤에서 2·3번째 줄에 얹어요. 8볼트를 위에서 넣고 밑에서 너트(넓은 면 위)로 조여요."
_ym = (partlib.get("8볼트")["pegs"][0]["len"] - partlib.get("23브라켓")["holes"][0]["len"]
       - partlib.get("메인프레임")["holes"][0]["len"] / 2)          # 작업대 높이: 아래로 나온 8볼트 끝이 바닥
G2 = cols(-Y, Z, -X)          # 1번 자세 → 세우기: 프레임 h1 이 위, 8볼트 머리(윗면)가 앞(+Z), 2구 날개가 아래에서 앞으로
_mfh = {h["id"]: np.array(h["pos"], float) for h in partlib.get("메인프레임")["holes"]}   # 메인프레임 구멍(부품 연결점)
_dz = (partlib.get("메인프레임")["holes"][0]["len"] + partlib.get("23브라켓")["holes"][0]["len"]) / 2   # 2구 날개 밑면 = 판 윗면
_sets = [[q for q in s1.parts if (q.p[2] > 0) == _front] for _front in (True, False)]   # 옮기기 전에 두 벌을 나눈다
_brs = []
for _parts, _holes, _nm in zip(_sets, (("h94", "h81"), ("h102", "h89")), ("왼쪽 기둥", "오른쪽 기둥")):
    _br = next(q for q in _parts if q.n == "23브라켓"); _brs.append(_br)
    _tops = [_mfh[h] + Y * (_ym + partlib.get("메인프레임")["holes"][0]["len"] / 2) for h in _holes]
    _piv = _br.hole("h1")["pos"].copy()
    s2.move_made(Group(_nm, _parts), G2, pivot=_piv, shift=tuple(float(v) for v in (_mfh[_holes[0]] + Y * (_ym + _dz) - _piv)), dir=[0, 1, 0], group=_nm,
                 marks={id(_br): [[float(v) for v in t] for t in _tops]})
mf = s2.place_next("메인프레임", np.eye(3), "h94", _brs[0], "h1", offset=tuple(float(v) for v in -Y * _dz), seated=True)   # 판은 작업대 밑판(책에서 제자리, 기둥이 내려온다)
for _br, _holes, _nm in zip(_brs, (("h94", "h81"), ("h102", "h89")), ("왼쪽 기둥", "오른쪽 기둥")):
    for _bh in ("h1", "h2"):
        _b = s2.attach("8볼트", np.eye(3), {"p1": (_br, _bh)}, hostPose=True, joinOrder=1)
        s2.recv("너트", R_nup, {"h1": (_b, "p1")}, joinOrder=2)
    print("2번", _nm, "h2 ↔", _holes[1], "어긋남", float(np.linalg.norm((_br.hole("h2")["pos"] - mf.hole(_holes[1])["pos"])[[0, 2]])))
s2.cam = (-0.03, 0.77, False, None, None, None); s2.camSrc = "fit"   # mkfit3d 02_P: 점 10개 평균 2.4px

# ── 3 ── 교재 61쪽 3번(창고 2): 22브라켓 4개의 2구 날개에 위에서 10서포트 2개씩(나사가 아래로 나옴) — 책에 4벌이 모두 그려져 있다
s3 = A.steps[2]; s3.kw.pop("noPart", None)
s3.note = "[교재 3] 22브라켓 4개를 다른 날개가 아래로 가게 놓고, 위쪽 날개 구멍 2곳에 10서포트를 위에서 꽂아요. 같은 모양 4개를 만들어요."
R22 = np.diag([-1.0, -1.0, 1.0])          # 구멍 날개(h1·h2) 위, 다른 날개(h3·h4)는 -X 끝에서 아래로
_sz = partlib.get("22브라켓")["size"]
_br0 = s3.place("22브라켓", R22, (0, _sz[1] / 2, 0))          # 새 창고 첫 부품: 아래 날개 끝이 바닥
_brs3 = [_br0]
_a, _b3 = np.array([20.4, 0, 17.1]), np.array([-22.2, 0, 37.8])   # 책 03 의 2×2 간격 — 서포트 윗면 8점·브라켓 구멍 8점을 카메라와 함께 풀어 얻은 값
for _d in (_a, _b3, _a + _b3):
    _brs3.append(s3.place_next("22브라켓", R22, "h1", _br0, "h1", offset=tuple(float(v) for v in _d)))
for _br in _brs3:
    for _h in ("h1", "h2"): s3.attach("10서포트", np.eye(3), {"p1": (_br, _h)}, joinOrder=1)
s3.cam = (-0.68, 0.91, False, None, None, None); s3.camSrc = "eye"

# ── 4 ── 교재 62쪽 4번(창고 1): 1·2번 묶음을 앞뒤 축(Z)으로 뒤집고(너트 위·기둥 밑, 책에 뒤집기 화살표 없음 — 5번 "04번 뒤집기"), 3번 4벌을 뒤집어 10서포트 밑면을 메인프레임 4·5열/8·9열 C·H줄에 앉혀 판 밑에서 5볼트 8
s4 = A.steps[3]; s4.kw.pop("noPart", None)
s4.note = "[교재 4] 1·2번에서 만든 것을 뒤집어 너트가 위로 오게 놓아요. 3번의 4개도 뒤집어 10서포트가 아래, 22브라켓이 위가 되게 해서 메인프레임의 4·5번, 8·9번 열의 C줄과 H줄에 올리고, 판 밑에서 5볼트 8개로 조여요."
_boxh = lambda q: (np.abs(q.R) @ (np.array(q.conn.get("size") or partlib.get(q.n)["size"], float) / 2))
_FZ, _FX = np.diag([-1.0, -1.0, 1.0]), np.diag([1.0, -1.0, -1.0])
_body = s1.parts + s2.parts
_piv = mf.p.copy()
_ylo = min(float((_FZ @ (q.p - _piv))[1] + _piv[1] - _boxh(q)[1]) for q in _body)   # 뒤집었을 때 가장 낮은 면(기둥 끝) → 바닥 y=0
s4.move_made(Group("1·2번 묶음", _body), _FZ, pivot=_piv, shift=(0, -_ylo, 0), group="몸판", noGuide=True, hover=0.01)   # 몸판은 뜨지 않는다(책 왼쪽 그림: 3번 4벌만 판 위에 떠 있음)
_top = float(mf.p[1] + mf.hole("h1")["len"] / 2)
_brs4 = s3.parts[:4]; _sups = [s3.parts[4 + 2 * i:6 + 2 * i] for i in range(4)]
_bolt4 = []
for _br, _sp, _F, (_x, _x2, _z), _nm in zip(_brs4, _sups, (_FX, _FZ, _FX, _FZ),
        ((-25, -15, -15), (25, 15, -15), (-25, -15, 35), (25, 15, 35)), ("뒤 왼쪽", "뒤 오른쪽", "앞 왼쪽", "앞 오른쪽")):
    _pv = np.array(_br.hole("h1")["pos"], float)
    _low = min(float((_F @ (q.p - _pv))[1] + _pv[1] - _boxh(q)[1]) for q in _sp)
    _sh = np.array([mf.p[0] + _x - _pv[0], _top - _low, mf.p[2] + _z - _pv[2]])
    s4.move_made(Group(_nm, [_br] + _sp), _F, pivot=_pv, shift=tuple(float(v) for v in _sh), dir=[0, 1, 0], group=_nm,
                 marks={id(q): [[float(mf.p[0] + xx), _top, float(mf.p[2] + _z)]] for q, xx in zip(_sp, (_x, _x2))})
    for _q, _xx in zip(_sp, (_x, _x2)):
        _hid = min((h["id"] for h in mf.conn["holes"]), key=lambda i: float(np.linalg.norm((mf.hole(i)["pos"] - mf.p - np.array([_xx, 0, _z]))[[0, 2]])))
        _b = s4.attach("5볼트", _FX, {"p1": (mf, _hid)}, hostPose=True, joinOrder=2)
        print("4번", _nm, _hid, "서포트 xz 어긋남", float(np.linalg.norm((_q.p - _b.p)[[0, 2]])), "서포트 밑 y", float(_q.p[1] - _boxh(_q)[1]), "판 위", _top, "볼트 끝", float(_b.peg("p1")["pos"][1] + _b.peg("p1")["len"] / 2))
s4.cam = (-0.47, 0.85, False, None, None, None); s4.camSrc = "fit"   # mkfit3d 04_P: 판 링 8점 평균 0.5px

# ── 5 ── 교재 62쪽 5번(창고 1): 04번 뒤집기(4번까지 몸판을 앞뒤 축 Z 로 다시 뒤집어 2번 자세 — A줄 뒤·1번 열 왼쪽, 책 왼쪽 아래 'H 1' 글자) 뒤 20서포트 4를 판 위에서 D·H줄 3·10열에 꽂고 밑에서 너트 4
s5 = A.steps[4]; s5.kw.pop("noPart", None)
s5.note = "[교재 5] 4번까지 만든 것을 뒤집어 1·2번 기둥이 위로 서게 해요. 20서포트 4개를 메인프레임 3번·10번 열의 D줄과 H줄에 위에서 꽂고, 판 밑에서 너트(넓은 면이 판 쪽)로 조여요."
_body4 = s1.parts + s2.parts + s3.parts + s4.parts
_piv5 = mf.p.copy()
_ylo5 = min(float((_FZ @ (q.p - _piv5))[1] + _piv5[1] - (np.abs(_FZ @ q.R) @ (np.array(q.conn.get("size") or partlib.get(q.n)["size"], float) / 2))[1]) for q in _body4)   # 뒤집었을 때 가장 낮은 면(22브라켓 다리) → 바닥
s5.move_made(Group("4번까지 몸판", _body4), _FZ, pivot=_piv5, shift=(0, -_ylo5, 0), group="몸판 뒤집기", noGuide=True, hover=0.01)
s5.kw["bookMark"] = {"type": "flip", "label": "4 뒤집기"}
for _hid in ("h68", "h76", "h3", "h11"):   # 책 분홍 링 4곳: (3열, D줄)·(10열, D줄)·(3열, H줄)·(10열, H줄)
    _sp5 = s5.attach("20서포트", np.eye(3), {"p1": (mf, _hid)}, hostPose=True, joinOrder=1)
    s5.place_rest("너트", R_nup, "h1", mf, _hid, toward=(0, -1, 0), via=(_sp5, "p1"), dir=[0, -1, 0], recv=True, joinOrder=2)   # 너트는 판 밑면에 — 면 규칙으로 계산(recv 는 서포트 돌기 뿌리(판 속)에 앉힌다)
s5.cam = (-0.76, 1.02, False, None, None, None); s5.camSrc = "fit"   # mkfit3d 05_P: 점 10개 평균 1.9px

# ── 6 ── 교재 62쪽 6번(창고 3): 115프레임(1·A 가 왼쪽, META 오른쪽) 3번·13번 구멍에 30서포트 2를 위에서 꽂고 밑에서 너트 2 (책 왼쪽 분홍 링 2곳)
s6 = A.steps[5]; s6.kw.pop("noPart", None)
s6.note = "[교재 6] 115프레임의 3번·13번 구멍에 30서포트 2개를 위에서 꽂고, 프레임 밑에서 너트(넓은 면이 프레임 쪽)로 조여요."
_y6 = partlib.get("30서포트")["pegs"][0]["len"] - partlib.get("115프레임")["holes"][0]["len"] / 2   # 작업대 높이: 아래로 나온 서포트 나사 끝이 바닥
fr6 = s6.place("115프레임", np.eye(3), (0, _y6, 0))          # 새 창고 첫 부품
for _hid in ("h3", "h13"):
    _sp6 = s6.attach("30서포트", np.eye(3), {"p1": (fr6, _hid)}, joinOrder=1)
    s6.place_rest("너트", R_nup, "h1", fr6, _hid, toward=(0, -1, 0), via=(_sp6, "p1"), dir=[0, -1, 0], recv=True, joinOrder=2)
s6.cam = (-0.02, 0.84, False, None, None, None); s6.camSrc = "fit"   # mkfit3d 06_P: 점 11개 평균 1.85px

# ── 7 ── 교재 63쪽 7번(창고 1): 6번 묶음(115프레임이 아래)을 메인프레임 밑 A줄 4열·9열(h108·h114)로 올려 30서포트 윗구멍에 위에서 5볼트 2 (책 분홍 링 판 2·서포트 윗면 2, 시점은 A줄 쪽)
s7 = A.steps[6]; s7.kw.pop("noPart", None)
s7.note = "[교재 7] 6번에서 만든 것을 메인프레임 밑, A줄 4번·9번 열에 맞춰 대요. 판 위에서 5볼트 2개를 서포트 윗구멍에 조여요."
_sup6 = [q for q in s6.parts if q.n == "30서포트"]
_top6 = max(float(q.p[1] + _boxh(q)[1]) for q in _sup6)                        # 서포트 윗면
_lift7 = _top6 - float(mf.p[1] - mf.hole("h1")["len"] / 2)                      # 6번 묶음(너트가 바닥)은 그대로 두고 몸판 밑면이 서포트 윗면에 오게 올린다
s7.move_made(Group("5번까지 몸판", _body4 + s5.parts), np.eye(3), pivot=mf.p.copy(), shift=(0, _lift7, 0), group="몸판", noGuide=True, hover=0.01)
_under = float(mf.p[1] - mf.hole("h1")["len"] / 2)
_to = mf.hole("h108")["pos"] - _sup6[0].p                                        # h3 서포트(-X) → A줄 4열
s7.move_made(Group("6번 묶음", s6.parts), np.eye(3), pivot=fr6.p.copy(), shift=(float(_to[0]), 0, float(_to[2])), dir=[0, -1, 0], group="6번 묶음",
             marks={id(q): [[float(mf.hole(h)["pos"][0]), _under, float(mf.hole(h)["pos"][2])]] for q, h in zip(_sup6, ("h108", "h114"))})
for _q, _hid in zip(_sup6, ("h108", "h114")):
    _b7 = s7.attach("5볼트", np.eye(3), {"p1": (mf, _hid)}, hostPose=True, joinOrder=2)
    print("7번", _hid, "서포트 xz 어긋남", float(np.linalg.norm((_q.p - _b7.p)[[0, 2]])), "서포트 윗면", float(_q.p[1] + _boxh(_q)[1]), "판 밑", _under)
s7.cam = (3.14, 0.77, False, None, None, None); s7.camSrc = "fit"   # mkfit3d 07_P: 점 10개 평균 0.94px

# ── 8 ── 교재 63쪽 8번(창고 1): DC모터 1개를 -X 쪽 22브라켓 2개의 아래 다리 바깥면에 플랜지를 대고 5볼트 2(머리 바깥). 육각 축 -X, 축이 치우친 쪽·케이블 +Z, 라벨 면 -X
s8 = A.steps[7]; s8.kw.pop("noPart", None)
s8.note = "[교재 8] DC모터의 육각 축이 바깥을 보고 축이 치우친 쪽이 H줄 쪽이 되게 해서, 양쪽 귀의 윗구멍을 22브라켓 2개의 아래 구멍에 대고 5볼트 2개로 고정해요. DC모터 방향에 주의해요."
_br8 = sorted((q for q in s3.parts if q.n == "22브라켓" and float(q.p[0]) < 0), key=lambda q: float(q.p[2]))   # -X 쪽 두 브라켓(-Z, +Z 순)
R_m8 = cols(Z, -X, -Y)                      # 모터 로컬: 긴 축 +x → +Z(축 치우침·케이블), 육각 축 +y → -X, 귀 가운데 줄 +z → 아래
R_b8 = cols(Y, -X, Z)                       # 5볼트: 머리(+y) -X 바깥
_ear8 = next(h for h in partlib.get("DC모터")["holes"] if h["id"] == "h3")["len"]
_h3 = np.array(next(h for h in partlib.get("DC모터")["holes"] if h["id"] == "h3")["pos"], float)
_low8 = float(_br8[0].hole("h4")["pos"][1] - (R_m8 @ _h3)[1] - (np.abs(R_m8)[1] @ np.array(partlib.get("DC모터")["size"], float)) / 2)   # 달았을 때 모터 밑면 높이
_up8 = max(0.0, -_low8)                      # 모터가 가장 낮은 부품이 되므로 7번까지 만든 것을 그만큼 올린다(바닥 y=0)
s8.move_made(Group("7번까지 몸", _body4 + s5.parts + s6.parts + s7.parts), np.eye(3), pivot=mf.p.copy(), shift=(0, _up8, 0), group="몸판", noGuide=True, hover=0.01)
_hb = _br8[0].hole("h4")                    # 다리 아래 구멍
mo8 = s8.place_next("DC모터", R_m8, "h3", _br8[0], "h4", offset=tuple(float(v) for v in -X * (_hb["len"] + _ear8) / 2), dir=[-1, 0, 0], joinOrder=1)
for _mh in ("h3", "h5"):   # 플랜지 윗줄 구멍(-Z, +Z)
    s8.attach("5볼트", R_b8, {"p1": (mo8, _mh)}, joinOrder=2)
s8.cam = (-1.57, 1.32, False, None, None, None); s8.camSrc = "eye"

# ── 9 ── 교재 63쪽 9번(창고 1): 8번의 거울 자리 — +X 쪽 22브라켓 2개의 아래 다리 바깥면에 DC모터 플랜지를 대고 5볼트 2(머리 +X 바깥). 육각 축 +X, 축이 치우친 쪽·케이블 +Z, 라벨 면 +X
s9 = A.steps[8]; s9.kw.pop("noPart", None)
s9.note = "[교재 9] 다른 DC모터도 육각 축이 바깥을 보고 축이 치우친 쪽이 H줄 쪽이 되게 해서, 양쪽 귀의 윗구멍을 반대쪽 22브라켓 2개의 아래 구멍에 대고 5볼트 2개로 고정해요. DC모터 방향에 주의해요."
_br9 = sorted((q for q in s3.parts if q.n == "22브라켓" and float(q.p[0]) > 0), key=lambda q: float(q.p[2]))   # +X 쪽 두 브라켓(-Z, +Z 순)
R_m9 = cols(Z, X, Y)                        # 모터 로컬: 긴 축 +x → +Z, 육각 축 +y → +X, 로컬 +z → 위(8번과 반대라 윗줄 구멍은 h2·h4)
R_b9 = cols(-Y, X, Z)                       # 5볼트: 머리(+y) +X 바깥
_ear9 = next(h for h in partlib.get("DC모터")["holes"] if h["id"] == "h2")["len"]
_hb9 = _br9[0].hole("h4")                   # 다리 아래 구멍
mo9 = s9.place_next("DC모터", R_m9, "h2", _br9[0], "h4", offset=tuple(float(v) for v in X * (_hb9["len"] + _ear9) / 2), dir=[1, 0, 0], joinOrder=1)
for _mh in ("h2", "h4"):   # 플랜지 윗줄 구멍(-Z, +Z)
    s9.attach("5볼트", R_b9, {"p1": (mo9, _mh)}, joinOrder=2)
s9.cam = (1.57, 1.32, False, None, None, None); s9.camSrc = "eye"

# ── 10·11 ── 교재 64쪽: 135브라켓 2구 날개를 메인프레임 밑 1·12열 모서리의 가장자리 쪽 두 줄에 대고 8볼트(머리 밑)·너트(프레임 위). 3구 날개는 가장자리 밖·아래 45도
#    10 = A·B줄(-Z, z -35·-25, h105·h92·h117·h104) / 11 = 반대쪽 H·I줄(+Z, z 35·25, h1·h14·h13·h26). 1열 = x -55, 12열 = x +55
_br135 = partlib.get("135브라켓")["holes"]
_dz135 = (mf.hole("h1")["len"] + _br135[0]["len"]) / 2                           # 2구 날개 가운데 = 판 밑면 바로 아래
_R_under = cols(X, -Y, -Z)                                                       # 8볼트 머리 밑(나사 위로)
for _n10, _sg, _pairs, _who in ((10, -1, (("h105", "h92"), ("h117", "h104")), "A·B"), (11, 1, (("h1", "h14"), ("h13", "h26")), "H·I")):
    _s10 = A.steps[_n10 - 1]; _s10.kw.pop("noPart", None)
    _R135 = cols(-_sg * Z, -Y, np.cross(-_sg * Z, -Y))   # 3구 날개가 가장자리 밖(sg 쪽)·아래
    for _outer, _inner in _pairs:
        _k = _s10.place_next("135브라켓", _R135, "h1", mf, _outer, offset=(0, -_dz135, 0), dir=[0, -1, 0], joinOrder=1)
        for _bh, _mh in (("h1", _outer), ("h2", _inner)):
            _b = _s10.attach("8볼트", _R_under, {"p1": (_k, _bh)}, joinOrder=2)
            _s10.place_rest("너트", np.eye(3), "h1", mf, _mh, toward=(0, 1, 0), via=(_b, "p1"), dir=[0, 1, 0], recv=True, joinOrder=3)
            print("%d번" % _n10, _mh, "브라켓 구멍 xz 어긋남", float(np.linalg.norm((_k.hole(_bh)["pos"] - mf.hole(_mh)["pos"])[[0, 2]])), "볼트 끝", float(_b.peg("p1")["pos"][1] + _b.peg("p1")["len"] / 2), "판", float(mf.p[1]))
A.steps[9].note = "[교재 10] 135브라켓 2개의 구멍 2개 쪽을 메인프레임 밑, 1번·12번 열의 A줄과 B줄에 대요. 8볼트 4개를 밑에서 넣고 프레임 위에서 너트(넓은 면이 판 쪽)로 조여요. 너트가 위로 와요."
A.steps[10].note = "[교재 11] 다른 135브라켓 2개를 반대쪽 가장자리, 1번·12번 열의 H줄과 I줄에 같은 방법으로 조립해요. 너트가 위로 와요."

A.steps[9].cam = (3.14, 0.64, False, None, None, None); A.steps[9].camSrc = "fit"     # mkfit3d 10_P: 점 10개 평균 0.87px (-Z 쪽)
A.steps[10].cam = (-0.02, 0.69, False, None, None, None); A.steps[10].camSrc = "fit"   # mkfit3d 11_P: 점 8개 평균 1.07px (+Z 쪽)

# ── 12 ── 교재 64쪽 12번(창고 4): 315프레임 2벌(뒤·앞)의 15번 열 A·C줄 밑에 39브라켓 3구 날개의 양끝 구멍(가운데 비움)을 대고 위에서 5볼트 2씩(날개 구멍은 나사산 - 너트 없음). 9구 면은 프레임 끝 바깥에서 위로
s12 = A.steps[11]; s12.kw.pop("noPart", None)
s12.note = "[교재 12] 315프레임 2개를 눕혀 놓고, 15번 열 밑에 39브라켓의 구멍 3개 날개를 대요. 5볼트 4개를 위에서 넣어 벌마다 A줄과 C줄을 조여요(가운데 구멍은 비움, 너트 없음). 브라켓의 넓은 면은 프레임 끝 바깥에서 위로 세워요. 같은 모양 2개를 만들어요."
R39 = cols(-Y, -X, -Z)      # 3구 날개(h10~h12)가 프레임 밑에 평평, 9구 면은 +X 끝 바깥에서 위로
_y12 = partlib.get("5볼트")["pegs"][0]["len"] - partlib.get("315프레임")["holes"][0]["len"] / 2   # 작업대 높이: 아래로 나온 5볼트 끝이 바닥
_dz39 = (partlib.get("315프레임")["holes"][0]["len"] + next(h for h in partlib.get("39브라켓")["holes"] if h["id"] == "h10")["len"]) / 2   # 날개 윗면 = 프레임 밑면
_fr0 = s12.place("315프레임", np.eye(3), (0, _y12, -20))     # 새 창고 첫 부품(뒤). 두 벌 간격 40 은 책 그림에서 읽은 값
_fr1 = s12.place_next("315프레임", np.eye(3), "h1", _fr0, "h1", offset=(0, 0, 40), seated=True)
for _fr in (_fr0, _fr1):
    _k12 = s12.place_next("39브라켓", R39, "h10", _fr, "h45", offset=(0, -_dz39, 0), dir=[1, 0, 0], joinOrder=1)   # h10 = -Z(C·A 중 h45), h12 = h15
    for _fh in ("h45", "h15"):
        _b = s12.attach("5볼트", np.eye(3), {"p1": (_fr, _fh)}, joinOrder=2)
    for _bh, _fh in (("h10", "h45"), ("h12", "h15")):
        print("12번", _bh, _fh, "어긋남", float(np.linalg.norm(_k12.hole(_bh)["pos"][[0, 2]] - _fr.hole(_fh)["pos"][[0, 2]])))
s12.cam = (0.25, 0.56, False, [[x, y, z] for x in (-75, 75) for y in (0, 15) for z in (-30, 30)], None, None); s12.camSrc = "fit"   # holefit 12_P 45점 1.17px

# ── 13·14 ── 교재 65쪽: 315프레임 팔의 1번 열 쪽 바깥 줄(A 또는 C) 구멍 1·3열을 135브라켓 3구 날개 1·3번째 구멍(h3·h5) 위에 45도로 얹고 8볼트(날개 밑)·너트(팔 위). 13 = -Z(A·B줄 쪽, 창고 4 팔 2개를 옮김), 14 = +Z(H·I줄 쪽, 새 315프레임 2개)
_S = float(np.sqrt(0.5))
def _arm(sg):   # sg = -1(-Z 쪽)·+1(+Z 쪽): n = 날개 윗면(바깥·위), d = 팔이 뻗는 쪽(바깥·아래) → 프레임 로컬 x = d, y = n
    n = np.array([0.0, _S, sg * _S]); d = np.array([0.0, -_S, sg * _S])
    return n, d, cols(d, n, np.cross(d, n))
_aw = float(partlib.get("315프레임")["size"][2])   # 결합 전에는 팔 폭만큼 몸 안쪽으로 띄운다(책 그림처럼 브라켓 링 2곳이 보이게)
def _outer(R, sx):   # 로봇 바깥쪽 줄의 1열·3열 구멍
    return ("h1", "h3") if float(R[0, 2]) * sx > 0 else ("h31", "h33")
_DROP = round(float(partlib.get("135브라켓")["size"][0] + partlib.get("315프레임")["size"][2]), 1)   # 팔은 위(+Y)에서 곧게 내려온다(사용자 지시 2026-12-30). 띄움 = 브라켓 길이 + 팔 폭: 비스듬히 봐도 떨어져 보인다
def _arm_bolts(st, k, n):   # 8볼트 머리 날개 밑, 너트는 팔 위(넓은 면이 팔 쪽). 너트는 내려오는 팔보다 높이(n 방향 세로 성분이 _DROP 보다 크게) 띄운다
    for _wh in ("h3", "h5"):
        _b = st.attach("8볼트", cols(X, -n, np.cross(X, -n)), {"p1": (k, _wh)}, joinOrder=2,
                       skipMates=["315프레임.%s" % h for h in ("h1", "h3", "h31", "h33")])   # 뜬 팔 구멍으로 가는 화살표는 길게 가로질러 뺀다(볼트→너트 화살표는 남는다)
        st.recv("너트", cols(X, n, np.cross(X, n)), {"h1": (_b, "p1")}, joinOrder=3, hover=round(_DROP / _S + 22, 1))
def _brk(no, sx): return next(q for q in A.steps[no - 1].parts if q.n == "135브라켓" and float(q.p[0]) * sx > 0)
def _chk(tag, fr, hs, k):
    for _ah, _wh in zip(hs, ("h3", "h5")):
        _v = fr.hole(_ah)["pos"] - k.hole(_wh)["pos"]; _ax = k.hole(_wh)["dir"]
        print(tag, _ah, "↔", _wh, "축 어긋남", round(float(np.linalg.norm(_v - np.dot(_v, _ax) * _ax)), 3), "구멍 가운데 간격", round(float(np.linalg.norm(_v)), 3))

s13 = A.steps[12]; s13.kw.pop("noPart", None)
s13.note = "[교재 13] 12번에서 만든 팔 2개의 1번 열 쪽을 A줄 쪽 135브라켓의 구멍 3개 날개 위에 45도로 얹어요. 팔의 바깥쪽 줄 1번·3번 열을 날개의 첫째·셋째 구멍에 맞추고, 8볼트 4개를 날개 밑에서 넣어 팔 위에서 너트(넓은 면이 팔 쪽)로 조여요. 39브라켓은 아래 끝에 남아요."
_n, _d, _R = _arm(-1)
_arms = [[q for q in s12.parts if (q.p[2] < 0) == _b] for _b in (True, False)]   # 옮기기 전에 두 팔을 나눈다
for _parts, _sx, _nm in zip(_arms, (-1, 1), ("팔 하나", "팔 둘")):
    _fr = next(q for q in _parts if q.n == "315프레임"); _k = _brk(10, _sx); _hs = _outer(_R, _sx)
    _pv = np.array(_fr.hole(_hs[0])["pos"], float)
    _to = _k.hole("h3")["pos"] + _n * (_k.hole("h3")["len"] + _fr.hole(_hs[0])["len"]) / 2
    s13.move_made(Group(_nm, _parts), _R, pivot=_pv, shift=tuple(float(v) for v in _to - _pv), dir=[0, 1, 0], hover=_DROP, group=_nm,
                  marks={id(_fr): [[float(v) for v in _k.hole(h)["pos"]] for h in ("h3", "h5")]})
    _chk("13번", _fr, _hs, _k)
    for _q in _parts: s13.kw["moveMade"]["%d:%d" % (_q.step.index, _q.step.parts.index(_q))]["order"] = 1   # 팔(프레임·39브라켓·5볼트)이 한 번에 내려온다
    _arm_bolts(s13, _k, _n)
s13.cam = (3.13, 0.77, False, None, None, None); s13.camSrc = "fit"

s14 = A.steps[13]; s14.kw.pop("noPart", None)
s14.note = "[교재 14] 새 315프레임 2개를 반대쪽(H·I줄 쪽) 135브라켓에 13번과 같은 방법으로 조립해요. 바깥쪽 줄 1번·3번 열을 날개의 첫째·셋째 구멍에 맞추고, 8볼트 4개를 날개 밑에서 넣어 팔 위에서 너트로 조여요. 이 팔에는 39브라켓이 없어요."
_n, _d, _R = _arm(1)
for _sx in (-1, 1):
    _k = _brk(11, _sx); _hs = _outer(_R, _sx)
    _fr = s14.place_next("315프레임", _R, _hs[0], _k, "h3", offset=tuple(float(v) for v in _n * (_k.hole("h3")["len"] + partlib.get("315프레임")["holes"][0]["len"]) / 2),
                         dir=[0.0, 1.0, 0.0], hover=_DROP, joinOrder=1)
    _chk("14번", _fr, _hs, _k)
    _arm_bolts(s14, _k, _n)
s14.cam = (0.03, 0.78, False, None, None, None); s14.camSrc = "fit"

# ── 15 ── 교재 65쪽 15번(창고 1): 작은바퀴 2개를 8·9번 DC모터의 육각 축에 바깥에서 끼우고(허브 보스가 모터 쪽) 5볼트 2 를 바깥에서 축에 조인다
s15 = A.steps[14]; s15.kw.pop("noPart", None)
s15.note = "[교재 15] 작은바퀴 2개를 튀어나온 가운데가 모터 쪽이 되게 해서 양쪽 DC모터의 육각 축에 끼우고, 바깥에서 5볼트 2개를 하나씩 넣어 조여요."
for _mo in (mo8, mo9):
    _out = _mo.R @ Y                                  # 축이 뻗는 바깥 방향(8번 -X, 9번 +X)
    _g = _mo.peg("p1"); _face = _g["pos"] - _out * _g["len"] / 2      # 모터 몸통의 축 쪽 면
    _w = s15.recv("작은바퀴", _mo.R, {"h1": (_mo, "p1")}, dir=[float(v) for v in _out], hostPose=False, joinOrder=1)   # 육각 꼭짓점 방향 = 모터 긴 축(같은 자세)
    _h = {x["id"]: x for x in partlib.get("작은바퀴")["holes"]}
    _boss = _h["h2"]["pos"][1] - _h["h1"]["len"]       # 허브 보스 끝(로컬 y) = 원판 가운데 − 축 구멍 길이. 도구한계: h1 연결점 가운데가 보스 가운데보다 바깥이라 recv 자리는 보스가 모터 몸통에 파고든다
    _w.p = _face - _out * _boss
    _b15 = s15.attach("5볼트", _mo.R, {"p1": (_w, "h1")}, joinOrder=2)
    _hw = float(partlib.get("작은바퀴")["size"][0] + partlib.get("315프레임")["size"][2]) if _out[0] < 0 else float(partlib.get("메인프레임")["size"][0])   # 먼 쪽(+X)은 메인프레임 길이만큼(72 로는 아직 팔·몸에 겹쳐 보임)   # 먼 쪽 바퀴가 팔·몸과 겹쳐 보이지 않게: 띄움 = 바퀴 지름 + 팔 폭
    _w.extra["hover"] = round(_hw, 1); _b15.extra["hover"] = round(_hw + _boss * -1 + float(partlib.get("5볼트")["size"][1]) * 2, 1)   # 5볼트는 바퀴보다 보스 길이 + 볼트 두 개 길이만큼 더 바깥
    print("15번 바퀴 가운데", [round(float(v), 2) for v in _w.p], "모터 면", [round(float(v), 2) for v in _face], "보스 끝", round(float(_boss), 2))
s15.cam = (-1.10, 0.88, False, None, None, None); s15.camSrc = "fit"   # mkfit3d 15_P: 점 9개 평균 2.6px

# ── 16 ── 교재 66쪽 16번(창고 1): 메인보드1 을 세워 2번 기둥 두 개의 앞(-Z, A줄 쪽) 면에 대고(보드 양옆 구멍 줄의 맨 아래·세 번째 칸 ↔ 기둥 위 1·3번 칸) 8볼트 4(머리 앞)·너트 4(기둥 뒤). 메인보드는 앞에서 뒤로 들어온다
s16 = A.steps[15]; s16.kw.pop("noPart", None)
s16.note = "[교재 16] 메인보드를 세워 버튼이 아래, 단자 면이 A줄 쪽 바깥을 보게 하고 두 기둥 앞에서 뒤로 곧게 밀어 대요. 보드 양옆 구멍의 맨 아래 칸과 세 번째 칸을 기둥의 1번·3번 칸에 맞추고, 8볼트 4개를 앞에서 넣어 뒤에서 너트(넓은 면이 기둥 쪽)로 조여요."
R_mb = cols(-X, -Z, -Y)                      # 보드 로컬: +y(단자·버튼 면) → -Z, +z(버튼 쪽) → 아래
_pil = {sx: next(q for q in s1.parts if q.n == "17프레임" and float(q.p[0]) * sx > 0) for sx in (-1, 1)}
_dmb = (partlib.get("17프레임")["holes"][0]["len"] + partlib.get("메인보드1")["holes"][0]["len"]) / 2
mb = s16.place_next("메인보드1", R_mb, "h14", _pil[-1], "h3", offset=(0, 0, -_dmb), dir=[0, 0, -1], joinOrder=1, hover=float(partlib.get("17프레임")["size"][0]))   # 앞(-Z)에서 뒤(+Z)로 곧게 들어온다(사용자 지시 2026-12-30). 띄움 = 기둥 길이
for _sx, _hs in ((-1, ("h14", "h16")), (1, ("h1", "h3"))):
    for _bh, _ph in zip(_hs, ("h3", "h1")):
        _v = mb.hole(_bh)["pos"] - _pil[_sx].hole(_ph)["pos"]; print("16번", _bh, "↔ 기둥", _sx, _ph, "xy 어긋남", round(float(np.linalg.norm(_v[[0, 1]])), 3))
        _b = s16.attach("8볼트", R_mb, {"p1": (mb, _bh)}, joinOrder=2)
        s16.recv("너트", cols(X, Z, -Y), {"h1": (_b, "p1")}, joinOrder=3)
_on = lambda q, x, y, z: [round(float(v), 2) for v in q.p + q.R @ np.array([x, y, z], float)]
mode2 = {"pts": [_on(mb, -5.5 + d, 6.3, -15.5) for d in (-1.6, 1.6)], "closed": False, "r": 1.45, "color": 0x29a9e0}   # 리모컨 모드 2번 칸(5_부품사전 메인보드 연결·모드 3)
s16.kw["bands"] = [dict(mode2, follow="16:0")]
A.meta["finalBands"] = [mode2]               # 18번·완성 작업 때 케이블을 더한다
s16.cam = (3.12, 1.35, False, None, None, None); s16.camSrc = "fit"   # mkfit3d 16_P: 점 10개 평균 0.66px

# ── 17 ── 교재 66쪽 17번(창고 1): 건전지 케이스를 20서포트 4개(5번, 3·10열 D·H줄) 윗면에 위에서 내려놓고(귀 구멍 = 책 분홍 링: 보드 쪽에서 5번째·13번째) 5볼트 4 를 위에서 조인다(너트 없음). 전원선 면은 뒤(+Z)
s17 = A.steps[16]; s17.kw.pop("noPart", None)
s17.note = "[교재 17] 건전지 케이스를 메인보드 뒤에서 20서포트 4개 위에 곧게 내려 놓아요. 전원선이 나오는 쪽은 뒤를 향해요. 케이스 양옆 구멍의 5번째·13번째를 서포트 윗구멍에 맞추고 5볼트 4개를 위에서 넣어 조여요."
_sup = sorted((q for q in s5.parts if q.n == "20서포트"), key=lambda q: (float(q.p[0]), float(q.p[2])))   # -X 앞(D)·뒤(H), +X 앞·뒤
_cl = {h["id"]: h for h in partlib.get("건전지 케이스")["holes"]}
_dcase = (partlib.get("20서포트")["holes"][0]["len"] + _cl["h1"]["len"]) / 2       # 귀 밑면 = 서포트 윗면
bc = s17.place_next("건전지 케이스", np.eye(3), "h1", _sup[1], "h1", offset=(0, _dcase, 0), dir=[0, 1, 0], joinOrder=1)
for _ch, _sp in zip(("h9", "h1", "h22", "h14"), _sup):
    _v = bc.hole(_ch)["pos"] - _sp.hole("h1")["pos"]
    print("17번", _ch, "↔ 서포트 xz 어긋남", round(float(np.linalg.norm(_v[[0, 2]])), 3), "틈", round(float(_v[1]) - _dcase, 3))
    s17.attach("5볼트", np.eye(3), {"p1": (bc, _ch)}, joinOrder=2)
s17.cam = (-0.81, 0.76, False, None, None, None); s17.camSrc = "fit"   # mkfit3d 17_P: 점 7개 평균 1.87px

# ── 18 ── 교재 66쪽 18번: 새 부품 없이 케이블만. 양 끝 잭 + 짧은 선(긴 중간 선은 그리지 않는다), 같은 짝은 같은 색. 보드 면은 -Z(앞)이라 화면 왼쪽 = +X = L(왼쪽 모터 mo9), 오른쪽 = -X = R(mo8). 검정 선이 아래
import cubo_finish_meta as fin
_line = lambda P, r, c: {"pts": [[round(float(v), 2) for v in p] for p in P], "closed": False, "r": r, "color": c}
_segs = lambda P, r, c: [_line([a, b], r, c) for a, b in zip(P, P[1:])]
def _round(P, n=6):                                                # 꺾은 점을 부드럽게
    Q = [P[0]] + P + [P[-1]]
    return [0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)
            for a, b, c, d in zip(Q, Q[1:], Q[2:], Q[3:]) for t in np.linspace(0, 1, n, endpoint=False)] + [P[-1]]
BLK, WHT, L_C, R_C, PW_C = 0x111214, 0xeee3c0, 0x22c55e, 0xf59e0b, 0xff2d75   # 짝 색: 왼쪽 모터 · 오른쪽 모터 · 전원
_v = lambda q, x, y, z: q.p + q.R @ np.array((x, y, z), float)
cables = [mode2]
for _lx, _mo, _col in ((-21.5, mo9, L_C), (21.5, mo8, R_C)):
    _s = 1 if _lx > 0 else -1                                      # 선은 보드 바깥쪽으로 휜다
    for _z, _c, _d in ((-6.4, BLK, 0.0), (-8.6, WHT, 2.0)):       # 로컬 +z = 아래 → 검정이 아래
        cables.append(_line(_round([_v(mb, _lx + _s * x, y, _z - dz) for x, y, dz in ((0, 11.5, 0), (5 + _d, 15.5 + _d, 0), (12 + _d, 16 + _d, 1), (18 + _d, 12 + _d, 4))]), 0.9, _c))
    cables.append(_line([_v(mb, _lx, 6.4, -7.5), _v(mb, _lx, 11.5, -7.5)], 2.4, BLK))   # 꽂힌 2핀 플러그
    cables += fin.ties([(tuple(_v(mb, _lx, 14, -7.5)), _col)])
    _c4 = [_v(mb, _lx + dx, 6.7, -7.5 + dz) for dx, dz in ((-3.4, -3), (3.4, -3), (3.4, 3), (-3.4, 3))]
    cables += _segs(_c4 + _c4[:1], 0.45, _col)                      # 단자 테두리
    _e = _v(_mo, 27.0, -14.0, 0.0)                                  # 모터 부품에 있는 선 토막 끝에 같은 색 띠
    cables.append(_line([_e + (0, -3, 0), _e + (0, 3, 0)], 1.7, _col))
for _q, _loc, _way in ((mb, (-16.5, 1.5, 35.5), ((0, 0), (4, 1), (6, 7), (6, 13))), (bc, (0, 0, 35.5), ((0, 0), (4, -1), (6, -6), (6, -11)))):   # 전원: 건전지 케이스 뒤 면 ↔ 메인보드 아래 BAT 잭
    _j = _v(_q, *_loc); _out = _q.R @ np.array((0.0, 0.0, 1.0)); _end = _j + _out * 6
    _P = [_end + _out * a + np.array((0.0, b, 0.0)) for a, b in _way]
    cables += [_line([_j, _end], 2.4, BLK), _line(_round(_P), 1.2, BLK)]
    cables += fin.ties([(tuple(_P[-1] - (_P[-1] - _P[-2]) * 0.6), PW_C)])
    _c4 = [_v(_q, _loc[0] + dx, _loc[1] + dy, _loc[2] + 0.2) for dx, dy in ((-2.8, -2.8), (2.8, -2.8), (2.8, 2.8), (-2.8, 2.8))]
    cables += _segs(_c4 + _c4[:1], 0.45, PW_C)
s18 = A.steps[17]                                                   # 새 부품이 없는 번호 — noPart 는 그대로 둔다
s18.note = "[교재 18] 전원 케이블을 연결하고, 왼쪽 DC모터 선은 메인보드 왼쪽(L), 오른쪽 선은 오른쪽(R) 커넥터에 검정색 선이 아래로 오게 꽂아요."
s18.kw["bands"] = cables; s18.kw["madeNoPart"] = True
s18.cam = (-2.62, 1.12, False, [[x, y, z] for x in (-42, 42) for y in (35, 140) for z in (-40, 30)], None, None); s18.camSrc = "eye"
A.meta["finalBands"] = list(cables)
A.meta["finalSlot"] = 0

mv.auto_hover(A)
floor_lift(A, 7)   # 6번 묶음을 띄운 자리(판 아래)가 바닥 아래 — 7번 화면 전체를 올린다
_a8 = floor_lift(A, 8); A.meta["lift"]["8"] = max(_a8, A.meta["lift"].get("7", 0) - _up8)   # 8번 화면 높이를 7번과 같게 이어받는다(몸을 _up8 만큼 올린 것을 뺀다)
_a9 = floor_lift(A, 9); A.meta["lift"]["9"] = max(_a9, A.meta["lift"]["8"])   # 몸은 그대로라 8번 화면 높이를 이어받는다

A.meta["lift"]["10"] = max(floor_lift(A, 10), A.meta["lift"]["9"])   # 몸은 그대로라 9번 화면 높이를 이어받는다
A.meta["lift"]["11"] = max(floor_lift(A, 11), A.meta["lift"]["10"])
A.meta["lift"]["13"] = max(floor_lift(A, 13), A.meta["lift"]["11"])   # 팔이 45도로 내려간다 — 화면 전체를 올린다
A.meta["lift"]["14"] = max(floor_lift(A, 14), A.meta["lift"]["13"])
_a15 = floor_lift(A, 15); A.meta["lift"]["15"] = max(_a15, A.meta["lift"]["14"]); print("lift 14", A.meta["lift"]["14"], "15 필요", _a15)   # 바퀴·팔 가운데 가장 낮은 것이 바닥
A.meta["lift"]["16"] = max(floor_lift(A, 16), A.meta["lift"]["15"])
A.meta["lift"]["17"] = max(floor_lift(A, 17), A.meta["lift"]["16"])
import asmlib_meta as _al
_low18 = _al._view_low(A, 18)[0]                     # 18번·완성 = 띄운 부품이 없으므로 다 붙은 로봇이 바닥에 서는 높이(보이는 부품 가운데 가장 낮은 점)
A.meta["lift"]["18"] = A.meta["lift"]["19"] = float(np.ceil(-_low18 - 1e-9))

import stepchecks_meta; stepchecks_meta.apply(A, "met05")
for _i, _u in _USED.items(): A.steps[_i - 1].note += "\n▣ 사용 부품: " + _u
_df = json.load(open(_o.path.join(_o.path.dirname(_o.path.abspath(__file__)), "met05_def.json"), encoding="utf-8"))
_df["lift"] = A.meta["lift"]; json.dump(_df, open(_o.path.join(_o.path.dirname(_o.path.abspath(__file__)), "met05_def.json"), "w", encoding="utf-8"), ensure_ascii=False)   # 검증(design-verify 바닥 기준)은 def.json 의 lift 를 읽는다

A.save_links()                                    # 이번 빌드의 잠금 기록 저장(수정 지시가 있는 빌드는 갱신하지 않는다)
A.check_fixes()                                   # 적용되지 않은 수정 지시가 있으면 경고(번호가 밀렸거나 오타)
A.report = lambda: [print("경고:", w) for w in A.warn]
if __name__ == "__main__":
    steps = export_steps(A)
    json.dump({"steps": steps}, open("met05_asm.json", "w", encoding="utf-8"), ensure_ascii=False)
    open("met05_entry.js", "w", encoding="utf-8").write(js_entry(A))
    print(len(steps), "단계,", len(A.parts), "부품", "경고", len(A.warn))
