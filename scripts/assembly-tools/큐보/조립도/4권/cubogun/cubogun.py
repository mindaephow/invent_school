# 큐보 4권 큐보 건(교재 48~56쪽) — 조립 프로그램(asmlib)으로 만든다.
# 순서대로 만든다: 1단계 → 확인 → 2단계 → 확인 …  (뒤에서부터 만들거나 중간부터 시작하지 않는다)
# 각 단계: 교재 그림을 왼쪽→오른쪽, 위→아래로 읽고(부품·초록 원·화살표), get_step_context 로 직전 상태(쓴 부품·남은 부품·빈 구멍)를 본 뒤 적는다.
# 교재 LIST(부품 목록, 30개 종류):
#   2단블록 15
#   3단블록 14
#   15프레임 4
#   17프레임 2
#   19프레임 7
#   115프레임 2
#   25프레임 1
#   35프레임 4
#   37프레임 5
#   39프레임 4
#   315프레임 3
#   59프레임 1
#   515프레임 2
#   713프레임 2
#   90도 프레임 1
#   135도 프레임 2
#   리벳 60
#   메인보드 1
#   고무밴드 2
#   IR센서 1
#   3P 케이블 3
#   너트 9
#   8볼트 4
#   12볼트 6
#   터치센서 1
#   서보모터 1
#   서보고정볼트 2
#   둥근서보혼 1
#   리튬인산철 SET 1
#   3P 연장핀 1
import os as _o, sys as _s  # asmpath bootstrap: 조립도 폴더에서 도구 폴더를 찾는다
_d = _o.path.dirname(_o.path.abspath(__file__))
while not _o.path.exists(_o.path.join(_d, "asmlib.py")) and _o.path.dirname(_d) != _d: _d = _o.path.dirname(_d)
_s.path.insert(0, _d)
import json, sys
import numpy as np
from asmlib import *

A = Asm("cubo-4-cubogun", "큐보 건", "교재 48~56쪽 · 큐보 건 (1~48단계)", camera={"target": [0, 100, 0], "radius": 640, "theta": 0.9, "phi": 1.1},
        listNote="만드는 중 — 단계가 끝나기 전까지 LIST 개수는 안 맞는 것이 정상", guideMode="mates")   # 연결점은 부품에 붙어 있고 결합할 자리일 때만 보인다(맞물림 방식, 사용자 지시 2026-10-04)
RELOCK = "--relock" in sys.argv   # 잠금 기록을 새로 만들 때(수정 지시는 이번 빌드에서 무시한다)
if not RELOCK: A.load_fixes("cubogun_fixes.json")   # 관리자 수정 지시(앞 단계 수정 → 뒤 단계가 따라온다). 파일이 없으면 아무 일도 안 한다
A.load_links("cubogun_links.json", relock=RELOCK)   # 좌표로 쓴 결합·절대 좌표로 놓은 판을 이름으로 잠가 두는 기록
UP = (0, 1, 0)

# ── 01 번호 뼈대: 쪽 표 = 48쪽 완성품·LIST·1~2 / 49~55쪽 6칸씩 3~44 / 56쪽 45~48 + 완성 (57쪽 작동방법, 58쪽 동작 프로그램)
_PAGE = {1: 48, 2: 48, **{n: 49 + (n - 3) // 6 for n in range(3, 45)}, **{n: 56 for n in range(45, 49)}}
SKEL = [A.step("[교재 %d] (작성 전) 교재 %d쪽 — 번호만 등록한 뼈대. 번호 작업 때 채운다." % (_n, _PAGE[_n]), noPart=True) for _n in range(1, 49)]
for _k in range(48): A.steps[_k].cam = (-0.79, 0.95, False, None, None, None); A.steps[_k].camSrc = "guess"

import moves as mv
# 좌표: 앞(총구) +Z, 뒤(서보·손잡이) -Z, 책에서 보는 쪽 = -Z·-X. 315 판(3줄)은 z=-130(칸1)~+10(칸15), 515 판(5줄)은 z=+20(칸1)부터 끝에 이어진다.
_R315 = Ry(90)   # 판 길이 방향(로컬 x) -> 세계 -Z
_RF = orient("3단블록", {"돌기면 +z": "+Y", "홀면 +y": "+Z"})        # 폭 방향(가로) 3단블록: 돌기 위·아래, 구멍 앞뒤
_RL = orient("3단블록", {"돌기면 +z": "+Y", "돌기면 +x": "+Z"})      # 길이 방향 3단블록
_R2 = orient("2단블록", {"돌기면 +z": "+Y", "홀면 +y": "+Z"})

# ── 1 ── 교재 48쪽 1번: 가로 3단블록 양 끝 칸 옆 구멍에 길이 방향 3단블록 2개의 끝 돌기, 먼 끝 돌기를 2단블록 2개 안쪽 칸 옆 구멍에
s1 = SKEL[0]; s1.kw.pop("noPart", None)
s1.note = "[교재 1] 길게 놓은 블록의 앞 끝 돌기를 가로 블록 양 끝 옆 구멍에 끼우고, 뒤 끝 돌기에 2단블록을 끼워 네모 틀을 만들어요."
fr1 = s1.place("3단블록", _RF, (0, 10, 0))                                  # 새 창고 첫 부품(원점, 높이 = 돌기 포함 상자 절반)
ln1 = s1.attach("3단블록", _RL, {"p2": (fr1, "h1")})                         # +X 쪽
rn1 = s1.attach("3단블록", _RL, {"p2": (fr1, "h3")})                         # -X 쪽
tl1 = s1.recv("2단블록", _R2, {"h2": (ln1, "p1")}, hover=130)                # +X 쪽 2단: 안쪽 칸 구멍 (짝보다 20mm 더 띄움 — 같은 부품 붙음 ⑦)
tr1 = s1.recv("2단블록", _R2, {"h1": (rn1, "p1")})
for _q in (tl1, tr1): _q.extra["joinOrder"] = 2     # 길이 블록(떠 있음) 다음에 끼운다

# ── 2 ── 교재 48쪽 2번: 1번 틀을 315 판(뒤, 3줄) 끝과 515 판(앞, 5줄) 위에 내려 끼움. 두 판은 겹치지 않고 끝을 맞대 잇는다(블록이 두 판을 잡는다)
s2 = SKEL[1]; s2.kw.pop("noPart", None)
s2.note = "[교재 2] 315프레임과 515프레임을 끝끼리 맞대 놓고 1번 틀을 내려 끼워요. 515프레임은 끝에서 3칸까지 틀이 덮어요."
g2 = s2.recv("315프레임", _R315, {"h4": (fr1, "p7"), "h6": (fr1, "p8"), "h3": (ln1, "p8"), "h1": (rn1, "p8")})
k2 = s2.recv("515프레임", _R315, {"h60": (ln1, "p6"), "h30": (rn1, "p6"), "h59": (ln1, "p7"), "h29": (rn1, "p7")})
for _q in (g2, k2): _q.extra.pop("dir", None); _q.extra.pop("marks", None)   # 바탕 판: 띄우지 않는다(화살표는 내려오는 틀이 맡는다)
_G1 = Group("1번 틀", list(s1.parts))
_mk2 = {id(_q): [m for m in join_marks(_q, [g2, k2]) if not (_q is fr1 and abs(m[0]) < 0.1)] for _q in s1.parts}   # 가운데 돌기 링은 책에 없다
s2.move_made(_G1, np.eye(3), pivot=np.zeros(3), dir=[0, 1, 0], group="1번 틀", marks=_mk2)

# ── 3 ── 교재 49쪽 3번: 315 판 뒤 끝 칸4 바깥 두 줄에 리벳 2 + 그 위에 눕힌 3단블록, 가운데 12볼트(위)·너트(아래). 맨 끝(칸1)에 가로 3단블록
s3 = SKEL[2]; s3.kw.pop("noPart", None)
s3.note = "[교재 3] 뒤 끝에서 4번째 칸에 리벳을 꽂고 블록을 얹어 12볼트·너트로 조여요. 맨 끝 칸에도 가로 블록을 끼워요."
rv3 = mv.rivets(s3, g2, ["h34", "h36"])
bk3 = mv.plate_on_rivets(s3, "3단블록", orient("3단블록", {"홀면 +y": "+Y", "돌기면 +z": "+Z"}), rv3, ["h1", "h3"], faceFromHole=True)
bo3 = s3.attach("12볼트", np.eye(3), {"p1": (bk3, "h2")}); bo3.extra["joinOrder"] = 3; bo3.extra["pegDepth"] = bo3.conn["pegs"][0]["len"]
nu3 = s3.recv("너트", np.eye(3), {"h1": (bo3, "p1")}); nu3.extra["joinOrder"] = 4
en3 = s3.attach("3단블록", _RF, {"p7": (g2, "h43"), "p8": (g2, "h45")})

# ── 4 ── 교재 49쪽 4번: 길이 방향 3단블록 2개를 바깥 두 줄 칸6~8에 1·3번째 아래 돌기로
s4 = SKEL[3]; s4.kw.pop("noPart", None)
s4.note = "[교재 4] 3단블록 2개를 판 길이 방향으로 바깥 두 줄에 나란히 끼워요."
a4 = s4.attach("3단블록", _RL, {"p8": (g2, "h28"), "p7": (g2, "h22")})
b4 = s4.attach("3단블록", _RL, {"p8": (g2, "h30"), "p7": (g2, "h24")})

# ── 5 ── 교재 49쪽 5번: 19프레임 2장을 총 길이 방향으로 ±X 바깥에 세워 붙임. 뒤 끝 구멍(h1) = 4번 길이 블록 옆 구멍 리벳, 앞 끝 구멍(h9) = 1번 틀 가로 블록 옆 끝 돌기
s5 = SKEL[4]; s5.kw.pop("noPart", None)
s5.note = "[교재 5] 리벳으로 프레임의 뒤 끝을 길이 블록에, 앞 끝 구멍은 가로 블록 옆 돌기에 끼워 양쪽에 19프레임을 붙여요."
_R19 = orient("19프레임", {"홀면 +y": "+X", "축 +x": "+Z"})   # 구멍 축 X, 긴 방향 Z
rv5a = mv.rivets(s5, a4, ["h1"], R=Rz(90))[0]     # -X 쪽(책 앞쪽): 리벳이 블록에 먼저 들어간 모양
rv5b = mv.rivets(s5, b4, ["h1"], R=Rz(-90))[0]    # +X 쪽(책 뒤쪽): 책이 리벳을 프레임에 꽂은 채 함께 들임
f5a = s5.recv("19프레임", _R19, {"h1": (rv5a, "p2"), "h9": (fr1, "p1")}, faceFromHole=True)
f5b = s5.recv("19프레임", _R19, {"h1": (rv5b, "p2"), "h9": (fr1, "p2")}, faceFromHole=True)
f5a.extra["joinOrder"] = 2; f5b.extra["joinOrder"] = 2
s5.parts.remove(rv5b); s5.parts.insert(s5.parts.index(f5b) + 1, rv5b)   # 재생: 프레임 → 프레임에 꽂힌 리벳(noGuide 가 바로 앞 부품에 실려 함께 온다)

# ── 6 ── 교재 49쪽 6번(새 창고 2): 315 판 뒤 끝 칸2·4 바깥 두 줄에 리벳 4 + 35프레임(뒤 끝 칸1~5 겹침), 칸4 가운데 줄에 8볼트(위)·너트(315 밑)
# 칸은 뒤 끝(-Z)에서 센다: 315 로컬 열 = 16-칸, 35 로컬 열 = 6-칸 (7번 책: 35 와 315 의 뒤 끝이 나란)
s6 = SKEL[5]; s6.kw.pop("noPart", None)
s6.note = "[교재 6] 315프레임 뒤 끝에 리벳 4개를 꽂고 35프레임을 끼운 뒤, 8볼트를 위에서 넣고 밑에서 너트로 조여요."
s6.kw["hideMade"] = {str(_j): "다른 창고 조립품" for _j in range(1, 6)}   # auto_hover·검사 전에 창고 1 조립품을 숨긴다(아래 04 블록이 같은 값을 다시 넣는다)
g6 = s6.place("315프레임", _R315, (0, 2.5, 0))
rv6 = mv.rivets(s6, g6, ["h40", "h42", "h34", "h36"])
p6 = mv.plate_on_rivets(s6, "35프레임", _R315, rv6, ["h10", "h12", "h4", "h6"], faceFromHole=True)
bo6 = s6.attach("8볼트", np.eye(3), {"p1": (p6, "h5")}); bo6.extra["joinOrder"] = 3; bo6.extra["pegDepth"] = bo6.conn["pegs"][0]["len"]
nu6 = s6.recv("너트", np.eye(3), {"h1": (bo6, "p1")}); nu6.extra["joinOrder"] = 4

# ── 7 ── 교재 49쪽 7번(5번 + 6번): 창고 2 묶음(315+35)을 뒤집지 않고 그대로 본체 위에 내려 끼움. 뒤 끝(-Z)이 맞아 묶음 315 아래 구멍이 뒤 끝 가로 블록·4번 길이 블록·1번 틀 윗돌기를 받는다(책 초록 링 10곳)
s7 = SKEL[6]; s7.kw["madeNoPart"] = True
s7.note = "[교재 7] 6번에서 만든 묶음을 그대로 총 본체 위에 내려 끼워요. 뒤 끝을 맞춰요."
_G6 = Group("35 묶음", list(s6.parts))
_sh7 = en3.peg("p3")["pos"] - g6.hole("h43")["pos"]   # 뒤 끝 가로 블록 윗돌기 -> 묶음 315 뒤 끝 아래 구멍(결합에서 계산)
s7.move_made(_G6, np.eye(3), pivot=np.zeros(3), shift=_sh7, dir=[0, 1, 0], group="35 묶음", marks="auto", recv=(g6,))
_mid = [_h.peg("p4")["pos"] for _h in (fr1, en3, a4, b4, ln1, rn1)]   # 3칸 블록 가운데 돌기 — 책에 링이 없어 안내 안 함(1번과 같음)
for _e in s7.kw["moveMade"].values():
    if "marks" in _e: _e.update(marks=[m for m in _e["marks"] if not any(abs(m[0] - c[0]) < 0.1 and abs(m[2] - c[2]) < 0.1 for c in _mid)])
s7.kw["moveMade"]["6:%d" % s6.parts.index(nu6)].update(noGuide=True, marks=[])
nu6.extra["skipMates"] = ["12볼트.p1"]   # 7번: 묶음 너트와 본체 12볼트의 주황 연결선은 책에 없다   # 묶음 밑 너트는 본체 12볼트 머리 위에 닿기만 한다(결합 아님, 책에 화살표 없음)

# ── 8 ── 교재 49쪽 8번: 2단블록 4개를 검은 515 위에 폭 방향으로 눕혀 바깥 두 줄씩(가운데 줄 비움) 내려 끼움. 515 칸은 겹친 끝(-Z)에서 센다: 칸15 = 앞 끝, 칸9 = 앞 끝에서 7칸(책 괄호)
# 515 구멍: h1~15 = x -20 줄(칸15→1), h16~30 = -10, h46~60 = +10, h61~75 = +20
s8 = SKEL[7]; s8.kw.pop("noPart", None)
s8.note = "[교재 8] 2단블록 4개를 검은 515프레임의 앞 끝과 앞 끝에서 7번째 칸에 두 개씩 끼워요. 가운데 한 줄은 비워요."
for _hl, _hr, _hv in (("h7", "h22", 40), ("h52", "h67", 70), ("h1", "h16", 40), ("h46", "h61", 70)):   # +X 쪽 짝을 30mm 더 띄운다(같은 부품 붙음 ⑦)
    s8.attach("2단블록", _R2, {"p5": (k2, _hl), "p6": (k2, _hr)}, hover=_hv)

# ── 9 ── 교재 50쪽 9번: 새 검은 515 한 장을 2번 515(k2)와 같은 방향·같은 발자국으로 위에서 내려 덮음. 책 링 16곳(칸1·2 안쪽 두 줄 = 길이 블록 윗돌기, 칸3·9·15 바깥 두 줄씩 = tl1·tr1·8번 2단블록)
s9 = SKEL[8]; s9.kw.pop("noPart", None)
s9.note = "[교재 9] 검은 515프레임을 2단블록들과 길이 블록의 윗돌기에 맞춰 위에서 눌러 덮어요. 아래 515프레임과 같은 자리예요."
_b3, _b4, _b5, _b6 = s8.parts   # 8번 2단블록: 칸9 -X·+X, 칸15 -X·+X
top9 = s9.recv("515프레임", _R315, {
    "h13": (tr1, "p4"), "h7": (_b3, "p4"), "h1": (_b5, "p4"),
    "h30": (rn1, "p4"), "h29": (rn1, "p3"), "h28": (tr1, "p3"), "h22": (_b3, "p3"), "h16": (_b5, "p3"),
    "h60": (ln1, "p4"), "h59": (ln1, "p3"), "h58": (tl1, "p4"), "h52": (_b4, "p4"), "h46": (_b6, "p4"),
    "h73": (tl1, "p3"), "h67": (_b4, "p3"), "h61": (_b6, "p3")})

# ── 10 ── 교재 50쪽 10번: 9번 515 윗면 바깥 두 줄(x ±20)의 칸 2·5·8·11·14(뒤 -Z 끝 = 1)에 리벳 10개. 10번 책 링 10곳 = 그 번호 격자(10_U) 확인
s10 = SKEL[9]; s10.kw.pop("noPart", None)
s10.note = "[교재 10] 검은 515프레임의 바깥 두 줄에 리벳 10개를 3칸 간격으로 꽂아요."
rv10 = mv.rivets(s10, top9, ["h14", "h11", "h8", "h5", "h2", "h74", "h71", "h68", "h65", "h62"])

# ── 11 ── 교재 50쪽 11번(새 창고 2): 흰 115프레임 2장을 눕혀(구멍 위아래, 긴 방향 Z) 나란히, +Z 끝 구멍(h15)에 노란 고무밴드 1개씩. 간격 = 10번 리벳의 바깥 두 줄 간격(12번에서 그 위에 끼움)
import rubberband
s11 = SKEL[10]; s11.kw.pop("noPart", None)
s11.note = "[교재 11] 흰 115프레임 2장을 나란히 놓고, 앞 끝 구멍에 노란 고무밴드를 하나씩 걸어요."
s11.kw["hideMade"] = {str(_j): "다른 창고 조립품" for _j in range(1, 11)}   # 새 창고 2: 앞 부품을 호스트로 읽지 않게 먼저 숨긴다
_R115 = Ry(-90)   # 로컬 x(긴 방향) -> +Z, h15 = +Z(총구) 끝
_d11 = float(top9.hole("h74")["pos"][0] - top9.hole("h14")["pos"][0])   # 10번 리벳 두 줄의 간격
f11a = s11.place("115프레임", _R115, (-_d11 / 2, 2.5, 0))              # 새 창고 첫 부품(원점 중심, 바닥 위)
f11b = s11.place_next("115프레임", _R115, "h15", f11a, "h15", offset=(_d11, 0, 0))


def _band11(f, key):
    """끝 구멍에 건 고무밴드 1개: 구멍 위에서 나와 끝면에서 두 가닥이 만나 긴 고리(rubberband.loop 를 눕힘)를 그리고 다른 쪽에서 구멍으로 들어간다."""
    h = f.hole("h15"); x, z = float(h["pos"][0]), float(h["pos"][2]); end = z + 5.0; top = float(h["pos"][1]) + h["len"] / 2
    knot = (x, top - 3.5, end + 1.0); tip = end + 62.0
    lp = rubberband.loop((knot[1], 0.0, knot[2]), (knot[1], 0.0, tip), 8.0, knot[1])   # loop 는 y-z 평면 -> y(=가로 x) 와 바꿔 눕힌다
    flat = [(x + float(q[1]), knot[1], float(q[2])) for q in lp]
    pts = [(x + 3.0, top - 2.0, z), (x + 3.0, top + 0.6, z + 1.0), (x + 2.5, top + 0.4, end), *flat, (x - 2.5, top + 0.4, end), (x - 3.0, top + 0.6, z + 1.0), (x - 3.0, top - 2.0, z)]
    return {"pts": [rnd(q) for q in pts], "color": 0xfacc15, "r": 0.6, "follow": key}


s11.kw["bands"] = [_band11(f11a, "11:0"), _band11(f11b, "11:1")]

# ── 12 ── 교재 50쪽 12번(창고 2 → 본체): 11번 프레임 2장을 그대로 10번 리벳 위에 내려 끼움. 리벳 5개씩이 프레임 구멍 1·4·7·10·13 에 듦(책 링 10곳), 밴드 구멍 h15 는 +Z 로 판 끝 밖(책 괄호 3칸)
s12 = SKEL[11]; s12.kw["madeNoPart"] = True
s12.note = "[교재 12] 11번에서 만든 프레임 2개를 리벳 10개 위에 내려 끼워요. 고무밴드를 건 끝이 앞으로, 끝 3칸이 남아요."
_G11 = Group("115 프레임", list(s11.parts))
_sh12 = -merge_shift(rv10[0], "p2", f11a, "h1")   # 뒤 끝 리벳(515 h14, 칸2) 윗돌기 ↔ 프레임 뒤 끝 구멍 h1 — 결합에서 계산
s12.move_made(_G11, np.eye(3), pivot=np.zeros(3), shift=_sh12, dir=[0, 1, 0], group="115 프레임", marks="auto", recv=(f11a, f11b))
s12.kw["bands"] = [_band11(f11a, "11:0"), _band11(f11b, "11:1")]   # 옮긴 자리에서 다시 계산(follow 는 결합 전 띄움만 따라간다)

# ── 13 ── 교재 50쪽 13번(새 창고 2): 회색 35(긴 방향 Z) 뒤 끝 칸(col1)의 양옆 줄에 리벳 2 + 그 위에 검은 25(긴 방향 X, 2줄 = 회색 끝 2칸) 아랫면 2·4칸. 검은 뒤(안쪽) 줄 2·4칸에 리벳 2, 가운데 칸에 8볼트(위)·너트(회색 밑)
# 회색 로컬 x=+20 = 세계 -Z 끝(col1), 검은 로컬 z=-5 = -Z 끝 줄, z=+5 = 안쪽 줄
s13 = SKEL[12]; s13.kw.pop("noPart", None)
s13.note = "[교재 13] 35프레임 끝에 리벳을 2개, 검은 25프레임에 2개 모두 리벳 4개를 꽂고 검은 판을 가로로 얹은 뒤, 8볼트를 위에서 넣어 너트로 조여요."
s13.kw["hideMade"] = {str(_j): "다른 창고 조립품" for _j in range(1, 13)}   # auto_hover·검사 전에 앞 조립품을 숨긴다
g13 = s13.place("35프레임", _R315, (0, 2.5, 0))
rv13 = mv.rivets(s13, g13, ["h13", "h15"])
k13 = mv.plate_on_rivets(s13, "25프레임", np.eye(3), rv13, ["h3", "h7"], faceFromHole=True)
rv13t = mv.rivets(s13, k13, ["h4", "h8"])
for _r in rv13t: _r.extra["joinOrder"] = 2; _r.extra["openEnd"] = True   # 검은 판에 꽂힌 채 함께 내려온다(G1), 윗돌기는 뒤 번호에서 받는다(이 번호에선 한쪽 끝만)
bo13 = s13.attach("8볼트", np.eye(3), {"p1": (k13, "h6")}); bo13.extra["joinOrder"] = 3; bo13.extra["pegDepth"] = bo13.conn["pegs"][0]["len"]
nu13 = s13.recv("너트", np.eye(3), {"h1": (bo13, "p1")}); nu13.extra["joinOrder"] = 4

# ── 14 ── 교재 50쪽 14번(창고 2 이어서): 검은 25 양 끝 칸(x=±20) 아랫면에 빨간 15프레임 2장(긴 방향 Z, 회색 35 양옆 같은 층). 빨간 판 -Z 끝 구멍 1·2번 리벳(윗돌기) → 검은 판 아랫면, 판은 +Z 로 뻗는다(14·15.jpg)
s14 = SKEL[13]; s14.kw.pop("noPart", None)
s14.note = "[교재 14] 빨간 15프레임 2개의 끝 구멍에 리벳을 2개씩 꽂고, 아래에서 검은 판 양 끝 구멍에 끼워요."
s14.kw["hideMade"] = dict(s13.kw["hideMade"])
_R15 = orient("15프레임", {"홀면 +y": "+Y", "축 +x": "+Z"})
_f14 = []
for _h in (["h1", "h2"], ["h9", "h10"]):
    _rv = mv.rivets(s14, k13, _h, face="-y", R=Rz(180))
    _f = s14.recv("15프레임", _R15, {"h1": (_rv[0], "p2"), "h2": (_rv[1], "p2")}, faceFromHole=True)
    _f.extra["joinOrder"] = 1; _f14.append((_f, _rv))
    _i = s14.parts.index(_rv[0]); s14.parts.remove(_f); s14.parts.insert(_i, _f)   # 재생: 빨간 판 → 그 판에 꽂힌 리벳(noGuide 가 바로 앞 부품에 실려 함께 움직인다)

# ── 15 ── 교재 51쪽 15번(창고 2 → 본체): 115 프레임 2장의 +Z 쪽 h12·h14(10번 리벳 h13 양옆)에 리벳 4, 그 위에 13·14번 묶음을 통째로 내려 끼움. 빨간 15프레임 -Z 끝에서 3·5번 구멍(h3·h5, 1·2번은 검은 판 리벳)이 그 리벳을 받는다(책 링: 리벳 4 + 빨간 판 4)
s15 = SKEL[14]; s15.kw.pop("noPart", None)
s15.note = "[교재 15] 흰 프레임 앞쪽에 리벳을 4개 꽂고, 따로 만든 검은·회색·빨간 판 묶음을 통째로 그 위에 내려 끼워요."
rv15a = mv.rivets(s15, f11a, ["h12", "h14"], hostPose=True)
rv15b = mv.rivets(s15, f11b, ["h12", "h14"], hostPose=True)
for _r in rv15a + rv15b: _r.extra["joinOrder"] = 0.5   # 재생: 새 리벳이 먼저 115 에 꽂히고(묶음 순서 1 앞) → 묶음이 함께 내려온다. settleOrder 를 쓰면 13·14번 부품 데이터가 바뀌어 그 번호 증거가 낡는다
_red = [_f for _f, _ in _f14]
_redA, _redB = sorted(_red, key=lambda q: q.p[0])   # -X 쪽, +X 쪽
_h12, _h3 = f11a.hole("h12"), _redA.hole("h3")
_sh15 = _h12["pos"] - _h12["dir"] * (_h12["len"] + _h3["len"]) / 2 - _h3["pos"]   # 115 h12 위에 빨간 h3 가 판끼리 맞닿음(리벳 p2 가 h3 에 든다) — 구멍 연결점에서 계산
_G15 = Group("검은·빨간 판 묶음", list(s13.parts) + list(s14.parts))
s15.move_made(_G15, np.eye(3), pivot=np.zeros(3), shift=_sh15, dir=[0, 1, 0], group="검은·빨간 판 묶음", marks="auto", recv=tuple(_red))

# ── 16 ── 교재 51쪽 16번(새 창고 2): 흰 19프레임 2장을 눕혀(구멍 위아래, 긴 방향 X) 겹침. 아래 프레임 h1·h9 리벳 2 → 위 프레임 양 끝 구멍, 위 프레임 h3·h7 에 리벳 2(윗돌기는 뒤 번호)
s16 = SKEL[15]; s16.kw.pop("noPart", None)
s16.note = "[교재 16] 리벳 4개를 꽂아요. 19프레임 양 끝에 꽂은 리벳 위에, 리벳을 꽂은 19프레임을 겹쳐 내려 끼워요."
s16.kw["hideMade"] = {str(_j): "다른 창고 조립품" for _j in range(1, 16)}   # auto_hover·검사 전에 앞 조립품을 숨긴다
_R19f = orient("19프레임", {"홀면 +y": "+Y", "축 +x": "+X"})
lo16 = s16.place("19프레임", _R19f, (0, 2.5, 0))
rv16 = mv.rivets(s16, lo16, ["h1", "h9"])
up16 = mv.plate_on_rivets(s16, "19프레임", _R19f, rv16, ["h1", "h9"], faceFromHole=True)
rv16t = mv.rivets(s16, up16, ["h3", "h7"])
for _r in rv16t: _r.extra["joinOrder"] = 2; _r.extra["openEnd"] = True   # 위 프레임에 꽂힌 채 함께 내려온다(G1), 윗돌기는 뒤 번호에서 받는다

# ── 17 ── 교재 51쪽 17번(창고 2 이어서): 16번 흰 프레임 2장 묶음을 회색 37(3x7, 긴 방향 Z)의 -Z 끝 줄(h19·h20·h21) 위에 직각으로. 가운데 h20 리벳 -> 프레임 h5, 양 바깥 h19·h21 <-> 프레임 h4·h6 12볼트 2(위)·너트 2(아래)
s17 = SKEL[16]; s17.kw.pop("noPart", None)
s17.note = "[교재 17] 37프레임 끝 가운데 구멍에 리벳을 꽂고, 16번에서 만든 흰 프레임 묶음을 가로로 얹은 뒤 12볼트 2개를 위에서 넣어 너트로 조여요."
s17.kw["hideMade"] = {str(_j): "다른 창고 조립품" for _j in range(1, 16)}   # auto_hover·검사 전에 앞 조립품을 숨긴다
pl17 = s17.place_next("37프레임", Ry(90), "h20", lo16, "h5", seated=True)           # 바탕 판: 16번 아래 프레임 h5 자리에 h20 (-Z 끝 가운데). 프레임 묶음이 판 두께만큼 올라간다
rv17 = mv.rivets(s17, pl17, ["h20"])
for _r in rv17: _r.extra["joinOrder"] = 0.5   # 재생: 판의 리벳 -> 프레임 묶음 -> 볼트 -> 너트
_h20, _h5 = pl17.hole("h20"), lo16.hole("h5")
_sh17 = _h20["pos"] - _h20["dir"] * (_h20["len"] + _h5["len"]) / 2 - _h5["pos"]   # 37 h20 위에 아래 프레임 h5 가 판끼리 맞닿음(리벳 p2 가 h5 에 든다) — 구멍 연결점에서 계산
_G17 = Group("흰 19프레임 묶음", list(s16.parts))
s17.move_made(_G17, np.eye(3), pivot=np.zeros(3), shift=_sh17, dir=[0, 1, 0], group="흰 19프레임 묶음", marks="auto", recv=(lo16,))
bo17, nu17 = [], []
for _h in ("h4", "h6"):
    _b = s17.attach("12볼트", np.eye(3), {"p1": (up16, _h)}, hostPose=True); _b.extra["joinOrder"] = 3; _b.extra["pegDepth"] = _b.conn["pegs"][0]["len"]
    _n = s17.recv("너트", np.eye(3), {"h1": (_b, "p1")}); _n.extra["joinOrder"] = 4
    bo17.append(_b); nu17.append(_n)

# ── 18 ── 교재 51쪽 18번(창고 2 이어서): 37 +Z 끝에 35(3x5, 긴 방향 X)를 맞대고, 리벳 3(37 가운데 줄 -Z 끝에서 2·5번째 줄, 35 정가운데) 위에 흰 19프레임(긴 방향 Z, 가로 프레임과 직각) h1·h4·h8
s18 = SKEL[17]; s18.kw.pop("noPart", None)
s18.note = "[교재 18] 35프레임을 37프레임 끝에 맞대어 놓고, 리벳 3개를 꽂은 뒤 19프레임을 길게 얹어 끼워요."
s18.kw["hideMade"] = {str(_j): "다른 창고 조립품" for _j in range(1, 16)}   # auto_hover·검사 전에 앞 조립품을 숨긴다
_row18 = pl17.hole("h2")["pos"] - pl17.hole("h5")["pos"]   # 37 판의 +Z 방향 구멍 한 줄(결합 연결점에서 계산)
p18 = s18.place_next("35프레임", np.eye(3), "h8", pl17, "h2", offset=tuple(2 * _row18), seated=True)   # 정가운데 h8 = 37 끝 줄 h2 에서 두 줄 더 +Z (두 판 끝 맞댐)
rv18 = mv.rivets(s18, pl17, ["h17", "h8"]) + mv.rivets(s18, p18, ["h8"])
f18 = mv.plate_on_rivets(s18, "19프레임", orient("19프레임", {"홀면 +y": "+Y", "축 +x": "+Z"}), rv18, ["h1", "h4", "h8"], faceFromHole=True)

# ── 19 ── 교재 51쪽 19번(창고 2 이어서): 흰 19프레임(긴 방향 Z) 윗면에 빨간 17프레임을 같은 방향으로. 리벳 2(흰 h5·h9 → 빨간 h1·h5), 12볼트 2(빨간 h2·h3 → 흰 h6·h7 → 37 끝줄·35 판 관통, 밑에 너트 2). 빨간 끝 2구멍은 흰 프레임 밖
s19 = SKEL[18]; s19.kw.pop("noPart", None)
s19.note = "[교재 19] 흰 19프레임에 리벳 2개를 꽂고 빨간 17프레임을 겹쳐 끼운 뒤, 12볼트 2개를 위에서 넣어 밑에서 너트로 조여요."
s19.kw["hideMade"] = {str(_j): "다른 창고 조립품" for _j in range(1, 16)}   # auto_hover·검사 전에 앞 조립품을 숨긴다
rv19 = mv.rivets(s19, f18, ["h5", "h9"])
r19 = mv.plate_on_rivets(s19, "17프레임", orient("17프레임", {"홀면 +y": "+Y", "축 +x": "+Z"}), rv19, ["h1", "h5"], faceFromHole=True)
bo19 = []
for _h in ("h2", "h3"):
    _b = s19.attach("12볼트", np.eye(3), {"p1": (r19, _h)}); _b.extra["joinOrder"] = 3; _b.extra["pegDepth"] = _b.conn["pegs"][0]["len"]
    _n = s19.recv("너트", np.eye(3), {"h1": (_b, "p1")}); _n.extra["joinOrder"] = 4
    bo19.append(_b)

# ── 20 ── 교재 52쪽 20번(19 뒤집기): 19번 조립품 전체를 긴 방향(Z) 축으로 뒤집고, 새 윗면(37·35 판)에 35프레임(37 -Z 끝 칸1~5)·315프레임(칸6부터 멀리)을 리벳 8 위에 얹음
# 리벳: 35 = 37 칸2·5 바깥 두 줄 4, 315 = 37 칸6 바깥 두 줄 2 + 35판(p18) +Z 줄 2(315 칸1·5)
s20 = SKEL[19]; s20.kw.pop("noPart", None)
s20.note = "[교재 20] 19번에서 만든 것을 뒤집어요. 리벳 8개를 꽂고 35프레임과 315프레임을 올려 끼워요."
s20.kw["hideMade"] = {str(_j): "다른 창고 조립품" for _j in range(1, 16)}   # auto_hover·검사 전에 앞 조립품을 숨긴다
s20.kw["bookMark"] = {"type": "flip", "label": "19 뒤집기"}
_G20 = Group("19번 조립품", list(s16.parts) + list(s17.parts) + list(s18.parts) + list(s19.parts))
_top20 = max(float(q.p[1] + (np.abs(q.R) @ (np.array(q.conn["size"], float) / 2))[1]) for q in _G20.parts)   # 뒤집은 뒤 가장 낮은 곳이 바닥(y=0)이 되게: 지금 가장 높은 곳의 절반을 축으로
s20.move_made(_G20, Rz(180), pivot=np.array([0.0, _top20 / 2, 0.0]), hover=0.01, group="19번 조립품", noGuide=True)
rv20a = mv.rivets(s20, pl17, ["h16", "h18", "h7", "h9"])
a20 = mv.plate_on_rivets(s20, "35프레임", _R315, rv20a, ["h12", "h10", "h3", "h1"], faceFromHole=True)
rv20b = mv.rivets(s20, pl17, ["h4", "h6"]) + mv.rivets(s20, p18, ["h6", "h12"])
b20 = mv.plate_on_rivets(s20, "315프레임", _R315, rv20b, ["h45", "h43", "h33", "h31"], faceFromHole=True)
b20.extra["joinOrder"] = 3   # 재생: 35프레임 다음에 315프레임

# ── 21 ── 교재 52쪽 21번(20 뒤집기): 16~20번 묶음을 긴 방향(Z) 축으로 되뒤집어(빨간 프레임이 윗면) 빨간 17프레임 끝 구멍 h6·h7 에 2단블록(긴 방향 = 프레임 방향)
s21 = SKEL[20]; s21.kw.pop("noPart", None)
s21.note = "[교재 21] 20번에서 만든 것을 다시 뒤집어요. 빨간 17프레임 끝 두 구멍에 2단블록을 끼워요."
s21.kw["hideMade"] = {str(_j): "다른 창고 조립품" for _j in range(1, 16)}
s21.kw["bookMark"] = {"type": "flip", "label": "20 뒤집기"}
_G21 = Group("20번 조립품", list(s16.parts) + list(s17.parts) + list(s18.parts) + list(s19.parts) + list(s20.parts))
_top21 = max(float(q.p[1] + (np.abs(q.R) @ (np.array(q.conn["size"], float) / 2))[1]) for q in _G21.parts)   # 뒤집은 뒤 가장 낮은 곳이 바닥(y=0)
s21.move_made(_G21, Rz(180), pivot=np.array([0.0, _top21 / 2, 0.0]), hover=0.01, group="20번 조립품", noGuide=True)
bk21 = s21.attach("2단블록", orient("2단블록", {"돌기면 +z": "+Y", "홀면 +y": "+X"}), {"p5": (r19, "h7"), "p6": (r19, "h6")}, hostPose=True)

# ── 22 ── 교재 52쪽 22번(창고 2 → 본체): 16~21번 묶음을 본체 115 레일 사이 515 윗면에 긴 방향(Z)으로 밀어 넣음. 옆 위치 = 레일 사이(x 0), 높이 = 515 윗면, 끝 = 35프레임(18번) 끝이 본체 다리(13번 35프레임)에 닿는 곳(23.jpg 카메라 풀이 +20~30 과 일치)
s22 = SKEL[21]; s22.kw.pop("noPart", None); s22.kw["madeNoPart"] = True
s22.note = "[교재 22] ※ 15번에 21번을 끼워 넣기\n21번에서 만든 것을 15번 본체의 흰 레일 사이에 뒤에서 앞으로 밀어 넣어요."
s22.kw["bookMark"] = {"type": "push", "label": "※ 15번에 21번을 끼워 넣기"}
_G22 = Group("21번 조립품", list(_G21.parts) + [bk21])
_y22 = float(f11a.p[1] - (np.abs(f11a.R) @ (np.array(f11a.conn["size"], float) / 2))[1])   # 115 레일 밑면과 같은 높이(515 위 리벳 틈 1mm)
_z22 = float(g13.p[2] - (np.abs(g13.R) @ (np.array(g13.conn["size"], float) / 2))[2]) \
     - float(p18.p[2] + (np.abs(p18.R) @ (np.array(p18.conn["size"], float) / 2))[2])   # 다리 앞면 - 18번 35프레임 끝면
_back22 = float(a20.p[2] - (np.abs(a20.R) @ (np.array(a20.conn["size"], float) / 2))[2]) + _z22 \
          - float(p6.p[2] + (np.abs(p6.R) @ (np.array(p6.conn["size"], float) / 2))[2])   # 밀기 전 = 묶음 맨 뒤 35프레임이 본체 뒤 끝 35프레임(6번) 앞면을 막 지난 자리(그보다 뒤는 뚫고 지나감). 책 22번 카메라 풀이 100~120mm 와 같은 범위
s22.move_made(_G22, np.eye(3), pivot=np.zeros(3), shift=np.array([0.0, _y22, _z22]), dir=[0, 0, -1], hover=_back22, group="21번 조립품", noGuide=True)

# ── 23 ── 교재 52쪽 23번: 11번의 노란 고무밴드 2개를 115 먼 끝 구멍(h15)에서 가로 흰 프레임(16번) 양쪽에 걸어 팽팽하게(rubberband.loop, 감는 면 y-z)
s23 = SKEL[22]; s23.kw["noPart"] = True; s23.kw["madeNoPart"] = True   # 부품 없이 밴드만 거는 번호: noPart 가 없으면 뒤 번호 빌드가 "부품이 하나도 없음"으로 막힌다
s23.note = "[교재 23] 프레임 끝의 고무밴드 2개를 가로 흰 프레임 양쪽까지 잡아당겨 걸어요."


def _band23(f):
    """115 먼 끝 구멍(h15) → 끝면을 돌아 위로 → 가로 흰 프레임 뒤쪽을 감고 돌아옴(두 가닥, 색은 11번 밴드와 같음)."""
    h = f.hole("h15"); x, z = float(h["pos"][0]), float(h["pos"][2]); top = float(h["pos"][1]) + h["len"] / 2
    lo = lambda q: float((np.abs(q.R) @ (np.array(q.conn["size"], float) / 2))[2])
    thi = max(float(q.p[1] + (np.abs(q.R) @ (np.array(q.conn["size"], float) / 2))[1]) for q in (lo16, up16))   # 가로 프레임 윗면
    back = float(lo16.p[2]) - lo(lo16)                                            # 가로 프레임 뒤 끝면(-Z)
    front = float(lo16.p[2]) + lo(lo16)
    y_t, y_m = thi + 0.6, thi - 5.0                                               # 0.6 = 밴드 굵기
    over = max(float(r.p[1] + (np.abs(r.R) @ (np.array(r.conn["size"], float) / 2))[1]) for _, rs in _f14 for r in rs) + 1.0   # 14번 리벳(끝 레일 위 가장 높은 곳) 위로 넘긴다
    def side(dx): return [(x + dx, top + 0.6, z + 5.0), (x + dx, over, z), (x + dx, y_t, front), (x + dx, y_t, back - 0.6), (x + dx, y_m, back - 0.6)]
    a, b = side(3.0), side(-3.0)
    pts = [(x + 3.0, top - 2.0, z)] + a + b[::-1] + [(x - 3.0, top - 2.0, z)]
    dense = [pts[0]]
    for p0, p1 in zip(pts, pts[1:]):   # 점 간격을 고르게(rubberband.loop 와 같은 4mm) — 곧은 가닥이 휘지 않는다
        p0, p1 = np.array(p0, float), np.array(p1, float); m = max(2, int(np.linalg.norm(p1 - p0) / 4.0) + 1)
        dense += [tuple(p0 + (p1 - p0) * k / m) for k in range(1, m + 1)]
    return {"pts": [rnd(q) for q in dense], "color": 0xfacc15, "r": 0.6}


s23.kw["bands"] = [_band23(f11a), _band23(f11b)]


# ── 24 ── 교재 52쪽 24번(새 창고 2): 검은 39프레임(3x9, 긴 방향 Z, 칸1 = -Z 끝) 위 칸1 가로 3단블록 A, 칸4~5 바깥 두 줄 긴 방향 2단블록 2, 칸7·9 가로 3단블록 B·C(25번 책 링 10곳). 양옆 15프레임 = h1 ← A 옆 돌기, h5 ← 리벳 ← 2단블록 칸5 옆 구멍
# 39 구멍(Ry90): 칸 k 의 열 = 10-k, 줄 -X = 3c-2 · 가운데 3c-1 · +X 3c. 책 카메라 쪽 = -X(앞)
s24 = SKEL[23]; s24.kw.pop("noPart", None)
s24.note = "[교재 24] 39프레임에 3단블록과 2단블록을 끼워요. 리벳 2개와 15프레임 2개로 양옆을 이어요."
s24.kw["hideMade"] = {str(_j): "다른 창고 조립품" for _j in range(1, 24)}   # auto_hover·검사 전에 앞 조립품을 숨긴다
g24 = s24.place("39프레임", _R315, (0, 2.5, 0))
a24, b24, c24 = [s24.attach("3단블록", _RF, {"p7": (g24, "h%d" % _h), "p6": (g24, "h%d" % (_h + 1)), "p8": (g24, "h%d" % (_h + 2))}) for _h in (25, 7, 1)]
for _q in (a24, b24, c24): _q.extra["skipMates"] = ["3단블록.p6"]   # 가운데 돌기는 책에 링이 없다(1번과 같음)
_R2s = orient("2단블록", {"돌기면 +z": "+Y", "홀면 +y": "+X"})   # 긴 방향 Z, 옆 구멍 X (h1 = 칸4, h2 = 칸5)
n24 = s24.attach("2단블록", _R2s, {"p6": (g24, "h16"), "p5": (g24, "h13")})   # -X(책 앞쪽)
f24 = s24.attach("2단블록", _R2s, {"p6": (g24, "h18"), "p5": (g24, "h15")})   # +X(책 뒤쪽)
rv24n = mv.rivets(s24, n24, ["h2"], R=Rz(90))[0]; rv24n.extra["joinOrder"] = 2     # 앞쪽: 리벳이 블록에 먼저 들어간 모양
rv24f = mv.rivets(s24, f24, ["h2"], R=Rz(-90))[0]                                   # 뒤쪽: 책이 리벳을 프레임에 꽂은 채 함께 들임
_R15 = orient("15프레임", {"홀면 +y": "+X", "축 +x": "+Z"})
for _q in (a24, n24, f24): _q.extra["seated"] = True   # 책: A 블록·2단블록 2개는 판에 앉은 모습 — 화살표는 B·C 와 빨간 프레임 몫만
rv24n.extra["noGuide"] = True; rv24n.extra["hover"] = 0.01   # 책: 앞쪽 리벳은 2단블록 옆 구멍에 이미 꽂힌 모습(띄우지 않음, G19 0.01)
p24n = s24.recv("15프레임", _R15, {"h1": (a24, "p1"), "h5": (rv24n, "p2")}, faceFromHole=True)
p24f = s24.recv("15프레임", _R15, {"h1": (a24, "p2"), "h5": (rv24f, "p2")}, faceFromHole=True)
p24n.extra["joinOrder"] = 3; p24f.extra["joinOrder"] = 3
s24.parts.remove(rv24f); s24.parts.insert(s24.parts.index(p24f) + 1, rv24f)   # 재생: 프레임 → 프레임에 꽂힌 리벳(5번과 같음)

# ── 25 ── 교재 52쪽 25번(창고 2 이어서): 검은 39프레임(3x9, 24번 판과 같은 방향)을 블록 윗돌기 10개 위에 내려 덮음. 책 초록 링 10곳 = 칸1 바깥 2(A) · 2단블록 윗돌기 4(칸4~5) · 칸7·9 바깥 4(B·C)
s25 = SKEL[24]; s25.kw.pop("noPart", None)
s25.note = "[교재 25] 블록 윗돌기 위에 39프레임을 덮어 끼워요."
top25 = s25.recv("39프레임", _R315, {"h25": (a24, "p3"), "h27": (a24, "p5"), "h7": (b24, "p3"), "h9": (b24, "p5"), "h1": (c24, "p3"), "h3": (c24, "p5"),
                                   "h16": (n24, "p3"), "h13": (n24, "p4"), "h18": (f24, "p3"), "h15": (f24, "p4")}, faceFromHole=True)
top25.extra["skipMates"] = ["3단블록.p4"]   # 가운데 돌기는 책에 링이 없다(24번과 같음)
top25.extra["hover"] = mv.plate_hover()   # 책: 판이 블록 윗돌기에서 크게 떨어져 링 10곳이 다 보인다(카메라 풀이 약 51) — 기본 최소 30 이면 판이 돌기를 가려 판 띄움 식(G12)을 쓴다


# ── 26 ── 교재 52쪽 26번(창고 2 → 본체): 25번 묶음 옆 돌기(칸7·9)에 135도 프레임 아랫팔(h1·h3)을 끼운 채, 윗팔 h5·h8 을 본체 뒤 끝 블록의 -X 옆 돌기 2개(en3·bk3)에 끼움(책 링 2쌍). 25번 묶음은 아래로 135도 꺾임(윗판 +Y 가 뒤 위를 봄)
s26 = SKEL[25]; s26.kw.pop("noPart", None)
s26.note = "[교재 26] 25번에서 만든 것에 135도 프레임을 끼운 채, 프레임 구멍을 총 뒤쪽 블록의 옆 돌기 2개에 끼워요."
_R25 = Rx(-45)   # 긴 방향(-Z, 칸1 쪽)이 아랫팔 방향(아래·뒤 45도)
# 프레임은 25번 묶음 아랫팔(h1 ← b24 칸7, h3 ← c24 칸9)에 먼저 끼운 상태(seated) — 묶음과 같은 이동(moveGroup)으로 함께 온다. 자세 = 본체에 끼운 최종 자세를 묶음 회전만큼 되돌린 값
fr26 = s26.recv("135도 프레임", _R25.T @ orient("135도 프레임", {"홀면 +y": "+X", "축 +x": "+Z"}), {"h1": (b24, "p1"), "h3": (c24, "p1")}, faceFromHole=True)
fr26.extra.update({"seated": True, "moveGuide": True, "marks": []}); fr26.extra.pop("faceMarks", None); fr26.extra.pop("dir", None)
_G25 = Group("25번 조립품", list(s24.parts) + list(s25.parts) + [fr26])
_sh25 = en3.peg("p1")["pos"] - _R25 @ fr26.hole("h5")["pos"]   # 윗팔 h5 ← 본체 뒤 끝 블록 옆 돌기(h8 ← bk3.p2 는 같은 간격) — 결합에서 계산
s26.move_made(_G25, _R25, pivot=np.zeros(3), shift=_sh25, dir=[-1, 0, 0], hover=mv.plate_hover(), group="25번 조립품", marks="auto", recv=(fr26,))
for _k, _e in s26.kw["moveMade"].items():
    if _k != "26:0": _e["noGuide"] = True   # 25번 묶음은 화살표 없음 — 링·화살표는 프레임 윗팔 2곳(책)

# ── 27 ── 교재 53쪽 27번(26번의 거울 짝): 135도 프레임 1장을 +X 옆면에 끼움. 윗팔 h5·h8 ← 본체 뒤 끝 블록 +X 옆 돌기 2(en3.p2·bk3.p1), 아랫팔 h1·h3 ← 25번 묶음 칸7·9 블록 +X 옆 돌기(b24.p2·c24.p2). 책 링 4곳
s27 = SKEL[26]; s27.kw.pop("noPart", None)
s27.note = "[교재 27] 반대쪽에도 135도 프레임을 끼워 총 본체와 25번에서 만든 것을 이어요."
fr27 = s27.recv("135도 프레임", orient("135도 프레임", {"홀면 +y": "+X", "축 +x": "+Z"}), {"h5": (en3, "p2"), "h8": (bk3, "p1"), "h1": (b24, "p2"), "h3": (c24, "p2")}, dir=[1, 0, 0], faceFromHole=True)
fr27.extra["hover"] = mv.plate_hover()

# ── 28 ── 교재 53쪽 28번: 본체 뒤 끝 윗면(6번 35프레임) 바깥 두 줄 칸1·3·5(뒤 끝에서)에 가로 3단블록 3개를 위에서 내려 끼움. 책 초록 링 6곳 = 블록마다 2(가운데 돌기는 링 없음, 24번과 같음). 35 구멍(Ry90): 로컬 열 c = 6-칸, -X = 3c-2 · 가운데 3c-1 · +X 3c
s28 = SKEL[27]; s28.kw.pop("noPart", None)
s28.note = "[교재 28] 총 뒤쪽 윗면에 3단블록 3개를 한 칸씩 띄워 내려 끼워요."
a28, b28, c28 = [s28.attach("3단블록", _RF, {"p7": (p6, "h%d" % (3 * _c - 2)), "p6": (p6, "h%d" % (3 * _c - 1)), "p8": (p6, "h%d" % (3 * _c))}, hostPose=True) for _c in (5, 3, 1)]
for _q in (a28, b28, c28): _q.extra["skipMates"] = ["3단블록.p6"]

# ── 29 ── 교재 53쪽 29번: IR센서를 28번 블록 중 센서 쪽(앞, c28 칸5) 블록 +Z 옆 구멍 h1·h3 에 꽂음(가운데 p2 도 h2 에 들어가지만 책 링은 2곳). 렌즈 끝(모델 -z)은 +X(책 뒤쪽), 글자 'IR' 끝(+z)은 -X(책 앞쪽)
s29 = SKEL[28]; s29.kw.pop("noPart", None)
s29.note = "[교재 29] 적외선 센서를 앞쪽 3단블록 옆 구멍에 끼워요. 'IR' 글자 쪽이 책처럼 앞을 봐요."
ir29 = s29.attach("IR센서", orient("IR센서", {"돌기면 -y": "-Z", "축 +z": "-X"}), {"p1": (c28, "h1"), "p3": (c28, "h3")}, dir=[0, 0, 1])
ir29.extra["skipMates"] = ["IR센서.p2"]

# ── 30 ── 교재 53쪽 30번: 37프레임 2장(거울 짝, 세로로 세움, 긴 방향 Z)을 28번 블록 3개의 옆 돌기(±X)에 양옆에서 끼움. 책 초록 링 6곳 = 판 가운데 줄 칸3·5·7(뒤 -Z 끝 = 1) — 판은 뒤 블록보다 2칸 더 뒤로 나온다(34.jpg)
s30 = SKEL[29]; s30.kw.pop("noPart", None)
s30.note = "[교재 30] 3단블록 양옆 돌기에 37프레임 2장을 끼워요. 판은 뒤쪽으로 2칸 더 나와요."
_pl30 = [s30.recv("37프레임", orient("37프레임", {"홀면 +y": _f, "축 +x": "+Z"}), {"h8": (a28, _p), "h14": (b28, _p), "h20": (c28, _p)}, dir=_d, faceFromHole=True)
         for _f, _p, _d in (("-X", "p1", [-1, 0, 0]), ("+X", "p2", [1, 0, 0]))]
for _q in _pl30: _q.extra["hover"] = mv.plate_hover()

# ── 31 ── 교재 53쪽 31번(새 창고 2, 조립 아님): 서보모터 영점 잡기 안내. 왼쪽 메인보드(OUTPUT 먼 쪽), 오른쪽 서보모터(축 위, 선 나오는 끝 = 먼 쪽 -Z). 선은 OUT3(4권 7차시 1번과 같은 방식)
import cubo_finish as _cf
s31 = SKEL[30]; s31.kw.pop("noPart", None); s31.kw["guideOnly"] = True
s31.kw["hideMade"] = {str(_j): "다른 창고 조립품" for _j in range(1, 31)}
s31.note = "[교재 31] ※ 서보모터 영점 잡기\n- 케이블의 검정색 선이 화살표 방향에 위치하도록 연결\n- 메인보드 OUT3에 서보모터를 연결한 다음 전원 켜기\n- 영점 조절이 끝나면 메인보드와 분리한 다음 조립 진행"
mb31 = s31.place("메인보드", np.eye(3), (-30, 21.1, 0))
sv31 = s31.place("서보모터", orient("서보모터", {"축 +y": "+Y", "축 +z": "-Z"}), (36, 24.25, 4))
for _q in (mb31, sv31): _q.extra["loose"] = True; _q.extra["noMarkCheck"] = True   # 조립하지 않는 안내 그림: 구멍 없음·안내점 없음
s31.kw["bands"] = _cf.board_cables((np.array(mb31.p, float), np.array(mb31.R, float)), (np.array(sv31.p, float), np.array(sv31.R, float)), [], port="3")
s31.kw["bookMark"] = {"type": "caution", "label": "케이블의 검정색 선이 화살표 방향에 위치하도록 연결 · 메인보드 OUT3에 서보모터를 연결한 다음 전원 켜기 · 영점 조절이 끝나면 메인보드와 분리한 다음 조립 진행"}

# ── 32 ── 교재 53쪽 32번(창고 2): 37프레임(눕힘, 긴 방향 Z, 7칸×3줄) 위에 31번 서보를 눕혀 얹고(축 -X 책 쪽, 선 +Z), 서보고정볼트 2개를 판 가운데 줄 칸2·7(뒤 -Z 끝 = 1) 아래에서 서보 아랫면 s13·s14 에
s32 = SKEL[31]; s32.kw.pop("noPart", None)
s32.note = "[교재 32] ※ 서보모터 방향 주의\n서보모터를 37프레임 위에 얹고, 서보고정볼트 2개를 아래에서 넣어 조여요. 출력축은 옆(책에서 보는 쪽), 선은 앞(총구 쪽)이에요."
s32.kw["bookMark"] = {"type": "caution", "label": "서보모터 방향 주의"}
_R37 = orient("37프레임", {"홀면 +y": "+Y", "축 +x": "+Z"}); _R32 = orient("서보모터", {"축 +y": "-X", "축 +z": "+Z"})
_tp = Part("37프레임", _R37, (0, partlib.get("37프레임")["size"][1] / 2, 0), s32)   # 계산용 판 자리(부품으로 더하지 않는다), 바닥 위
_off = sv31.p - s32._rest_pos("서보모터", _R32, "s13", _tp, "h5", (0, 1, 0))[0]; _off[1] = 0   # 서보는 31번 자리에서 그대로 눕혀 내린다(31번 메인보드 자리를 피함) — 판은 그 밑
_tp = Part("37프레임", _R37, _tp.p + _off, s32)
_pos32 = s32._rest_pos("서보모터", _R32, "s13", _tp, "h5", (0, 1, 0))[0]   # 서보 아랫면이 판에 닿고 나사 구멍 s13 이 h5 위
_plate_top = [rnd(_tp.hole(_h)["pos"] + np.array([0, _tp.hole(_h)["len"] / 2, 0])) for _h in ("h5", "h20")]
s32.move_made(Group("서보", [sv31]), _R32 @ sv31.R.T, pivot=sv31.p, shift=_pos32 - sv31.p, dir=[0, 1, 0], hover=2 * mv.plate_hover(), marks={id(sv31): _plate_top})   # 책처럼 서보가 판 위에 눈에 띄게 뜨게(도구 값의 두 배)
p32 = s32.place_rest("37프레임", _R37, "h5", sv31, "s13", (0, -1, 0))   # 판 = 서보 아랫면 나사 구멍 s13 밑에 닿음(결합에서 계산)
p32.extra["noGuide"] = True   # 판은 움직이지 않는 바탕(서보가 내려오고 볼트가 올라온다) — 책에 판 화살표 없음
bo32 = [s32.attach("서보고정볼트", Rx(180), {"p1": (p32, _h)}) for _h in ("h5", "h20")]
for _q in bo32: _q.extra["hover"] = 2 * mv.plate_hover()   # 책처럼 볼트가 판 아래로 눈에 띄게 떨어져 보이게

# ── 33 ── 교재 54쪽 33번(창고 2): 32번 묶음을 새 아래 37프레임(같은 방향·x·z)에 리벳 4(아래 판 바깥 두 줄 칸1·칸6, 칸1 = -Z 끝)로 얹고, 가운데 줄 칸1 에 8볼트(위 판 위에서)·너트(아래 판 밑)
s33 = SKEL[32]; s33.kw.pop("noPart", None)
s33.note = "[교재 33] 새 37프레임에 리벳 4개를 꽂고 32번에서 만든 것을 내려 끼운 뒤, 서보가 비워 둔 끝 칸에 8볼트를 위에서 넣고 밑에서 너트로 조여요."
low33 = s33.place_rest("37프레임", _R37, "h5", p32, "h5", (0, -1, 0))   # 아래 판 윗면 = 위 판(32번 판) 밑면
low33.extra["noGuide"] = True   # 아래 판은 움직이지 않는 바탕
rv33 = mv.rivets(s33, low33, ["h1", "h3", "h16", "h18"])
for _r in rv33: _r.extra["hover"] = 0.01; _r.extra["carriedByHost"] = True; _r.extra["noGuide"] = True   # 아래 판에 꽂힌 채 함께 온다(G1)
s33.move_made(Group("서보 묶음", [sv31, p32] + bo32), np.eye(3), pivot=np.zeros(3), dir=[0, 1, 0], hover=mv.plate_hover(), group="서보 묶음", marks={id(p32): join_marks(p32, rv33)}, recv=(p32,))
bo33 = s33.attach("8볼트", np.eye(3), {"p1": (p32, "h2")}); bo33.extra["joinOrder"] = 3; bo33.extra["pegDepth"] = bo33.conn["pegs"][0]["len"]; bo33.extra["hover"] = 2 * mv.plate_hover()
nu33 = s33.recv("너트", np.eye(3), {"h1": (bo33, "p1")}); nu33.extra["joinOrder"] = 4; nu33.extra["hover"] = mv.plate_hover()

# ── 34 ── 교재 54쪽 34번(30 + 33): 33번 서보 묶음을 회전 없이 옮겨 28번 블록 3개의 윗돌기 바깥 두 줄(p3·p5)에 아래 37프레임 칸3·5·7(칸1 = -Z 끝) 구멍을 끼움 — 30번 옆판 칸3·5·7 과 같은 Z. 책 링 6 = 블록 돌기(가운데 p4 는 링 없음)
s34 = SKEL[33]; s34.kw.pop("noPart", None)
s34.note = "[교재 34] 33번에서 만든 서보 묶음을 30번 총 본체의 3단블록 윗돌기 위에 내려 끼워요. 판은 뒤로 2칸 더 나와요."
_G33 = [sv31, p32, *bo32, low33, *rv33, bo33, nu33]
s34.move_made(Group("서보 묶음", _G33), np.eye(3), pivot=np.zeros(3), shift=a28.peg("p5")["pos"] - low33.hole("h7")["pos"], dir=[0, 1, 0], hover=1.5 * mv.plate_hover(), group="서보 묶음", recv=(low33,))   # 구멍으로 받으며 움직이는 판(G23a). 띄움 = 책 비율(돌기 끝 ↔ 판 밑 약 55mm)
s34.kw["moveMade"]["%d:%d" % (low33.step.index, low33.step.parts.index(low33))]["marks"] = [_m for _m in join_marks(low33, [a28, b28, c28]) if abs(_m[0]) > 1]

# ── 35 ── 교재 54쪽 35번(새 창고 2): 눕힌 17프레임(긴 방향 X, 칸1 = -X = 혼에서 먼 끝) 칸5·칸7 에 리벳 2, 그 위에 둥근서보혼을 내려 h1·h3 로 받음(혼 중심 = 칸6, h2·h4 비움). 육각 구멍 면 위, 육각 평평한 면 = 프레임 긴 방향(책 '면이 12시')
s35 = SKEL[34]; s35.kw.pop("noPart", None)
s35.kw["hideMade"] = {str(_j): "다른 창고 조립품" for _j in range(1, 35)}
s35.note = "[교재 35] ※ 육각면 방향 주의\n17프레임 끝 칸과 그 두 칸 앞에 리벳 2개를 꽂고 둥근서보혼을 내려 끼워요. 육각 구멍의 평평한 면이 12시(프레임이 뻗는 쪽)를 보게 해요."
s35.kw["bookMark"] = {"type": "caution", "label": "육각면 방향 주의"}
fr35 = s35.place("17프레임", np.eye(3), (0, partlib.get("17프레임")["size"][1] / 2, 0))   # 새 창고 첫 부품
rv35 = mv.rivets(s35, fr35, ["h5", "h7"])
for _r in rv35: _r.extra["hover"] = 0.01; _r.extra["noGuide"] = True   # 책 35번: 리벳은 이미 판에 꽂혀 있고 화살표는 혼 → 리벳뿐
horn35 = mv.plate_on_rivets(s35, "둥근서보혼", np.eye(3), rv35, ["h3", "h1"], faceFromHole=True)

# ── 36 ── 교재 54쪽 36번(창고 2 이어서): 35번 17프레임 칸1·칸3 에 리벳 2, 그 위에 회색 90도 프레임(모서리 = 칸1 위, 3구멍 팔은 칸1·2·3, 다른 팔은 칸1에서 +Z), 칸2 위에서 8볼트·밑에 너트
s36 = SKEL[35]; s36.kw.pop("noPart", None)
s36.kw["hideMade"] = {str(_j): "다른 창고 조립품" for _j in range(1, 35)}
s36.note = "[교재 36] 17프레임 끝 칸과 그 두 칸 옆에 리벳 2개를 꽂고 90도 프레임을 내려 끼워요. 꺾인 팔은 책 그림처럼 왼쪽 아래로 뻗게 하고, 가운데 칸에 8볼트를 위에서 넣고 밑에서 너트로 조여요."
rv36 = mv.rivets(s36, fr35, ["h1", "h3"])
for _r in rv36: _r.extra["hover"] = 0.01; _r.extra["noGuide"] = True   # 책 36번: 리벳은 이미 판에 꽂혀 있고 화살표는 90도 프레임 → 리벳
f36 = mv.plate_on_rivets(s36, "90도 프레임", np.eye(3), rv36, ["h1", "h5"], faceFromHole=True)
bo36 = s36.attach("8볼트", np.eye(3), {"p1": (f36, "h4")}); bo36.extra["joinOrder"] = 3; bo36.extra["pegDepth"] = bo36.conn["pegs"][0]["len"]; bo36.extra["hover"] = 2 * mv.plate_hover()
nu36 = s36.recv("너트", np.eye(3), {"h1": (bo36, "p1")}); nu36.extra["joinOrder"] = 4; nu36.extra["hover"] = mv.plate_hover()

# ── 37 ── 교재 54쪽 37번(34 + 36): 36번 팔 묶음을 돌려 혼 열린 면이 +X(서보 쪽), 빨간 17프레임이 바깥(-X), 팔(혼 → 칸1)이 총구(+Z) 쪽 위 45°(책 우상단 옆모습)가 되게 육각 구멍 hex 를 서보 출력축 p1 에 끼우고, 칸6 에 -X 에서 12볼트
s37 = SKEL[36]; s37.kw.pop("noPart", None)
s37.note = "[교재 37] ※ 조립 각도 주의\n36번에서 만든 팔을 서보모터 출력축에 끼우고 12볼트로 조여요. 빨간 팔은 총구 쪽 위로 비스듬히(45°) 뻗게 해요."
s37.kw["bookMark"] = {"type": "caution", "label": "조립 각도 주의"}
_R37a = Rx(-45) @ orient("17프레임", {"홀면 +y": "+X", "축 +x": "-Z"})   # 혼 육각 면 +X, 팔(프레임 -X 끝) +Z → 45° 위(책 옆모습)
_hex = horn35.hole("hex")["pos"].copy()
s37.move_made(Group("팔 묶음", [fr35, *rv35, horn35, *rv36, f36, bo36, nu36]), _R37a, pivot=_hex, shift=sv31.peg("p1")["pos"] - _hex, dir=[-1, 0, 0], hover=1.5 * mv.plate_hover(), group="팔 묶음", recv=(horn35,))   # 육각 구멍 = 출력축 p1(hex·p1 길이 같음 → 중심이 겹침)
s37.kw["moveMade"]["%d:%d" % (horn35.step.index, horn35.step.parts.index(horn35))]["marks"] = join_marks(horn35, [sv31])
bo37 = s37.attach("12볼트", orient("12볼트", {"축 +y": "-X"}), {"p1": (fr35, "h6")}); bo37.extra["joinOrder"] = 2; bo37.extra["pegDepth"] = bo37.conn["pegs"][0]["len"]; bo37.extra["hover"] = 4 * mv.plate_hover()

# ── 38 ── 교재 54쪽 38번: 터치센서를 손잡이 검은 39프레임(24번 g24, 방아쇠 쪽 바깥면)의 가운데 줄에 끼움. 책 초록 링 2 = 자유 끝에서 4·6번째 칸(h17·h11), 가운데 돌기 p2 는 칸5(h14, 링 없음). 'TOUCH' 면은 바깥, 모델의 둥근 검은 점은 본체 쪽·작은 점 2개는 자유 끝 쪽(책과 같음)
s38 = SKEL[37]; s38.kw.pop("noPart", None)
s38.note = "[교재 38] 터치센서를 손잡이의 검은 판 가운데 줄에 끼워요. 'TOUCH' 면이 바깥을 봐요."
import stepchecks as _sc
_Rg38 = _sc.pose_at(A, g24, 37)[1]   # 26번에서 45° 꺾인 판의 지금 자세
ts38 = s38.attach("터치센서", _Rg38 @ _R315.T @ Rx(180), {"p1": (g24, "h11"), "p3": (g24, "h17")}, hostPose=True)
ts38.extra["skipMates"] = ["터치센서.p2"]
# 책 38번은 총을 옆으로 눕혀(서보 쪽 -X 가 위, 손잡이 아랫면이 보임) 그렸다 — 부품은 옮기지 않고 그 번호 화면만 총 긴 방향(Z) 축으로 눕히고(xform), 책 구도의 기울기(카메라 풀이 roll -6.6°)만큼 보는 축 둘레로 더 기울인다(m = 315 아랫면 10점 PnP 로 계산). 39번부터 원래 자세
A.meta["xform"] = [{"at": 38, "m": [[0.028217, 0.996926, 0.073093], [-0.993377, 0.019819, 0.113176], [0.11138, -0.075803, 0.990883]], "t": [0, 0, 0]}, {"at": 39, "m": [[1, 0, 0], [0, 1, 0], [0, 0, 1]], "t": [0, 0, 0]}, {"at": 41, "m": [[0.076517, 0.98666, -0.143691], [-0.99634, 0.070155, -0.048836], [-0.038104, 0.146902, 0.988417]], "t": [-3.61, -83.12, -0.54]}, {"at": 42, "m": [[1, 0, 0], [0, 1, 0], [0, 0, 1]], "t": [0, 0, 0]}]

# ── 39 ── 교재 55쪽 39번(새 창고 2): 검은 39프레임(3x9, 긴 방향 Z, 24번과 같은 방향) 칸1~2 바깥 두 줄에 긴 방향 2단블록 2, 칸9에 가로 3단블록. 양옆 19프레임 = h1 ← 리벳 ← 2단블록 칸1 옆 구멍, h9 ← 3단블록 옆 끝 돌기
s39 = SKEL[38]; s39.kw.pop("noPart", None)
s39.note = "[교재 39] 39프레임에 2단블록 2개와 3단블록을 끼워요. 리벳 2개와 19프레임 2개로 양옆을 이어요."
s39.kw["hideMade"] = {str(_j): "다른 창고 조립품" for _j in range(1, 39)}   # auto_hover·검사 전에 앞 조립품을 숨긴다
g39 = s39.place("39프레임", _R315, (0, 2.5, 0))
n39 = s39.attach("2단블록", _R2s, {"p6": (g39, "h25"), "p5": (g39, "h22")})   # -X(책 앞쪽) 칸1~2
f39 = s39.attach("2단블록", _R2s, {"p6": (g39, "h27"), "p5": (g39, "h24")})   # +X(책 뒤쪽)
c39 = s39.attach("3단블록", _RF, {"p7": (g39, "h1"), "p6": (g39, "h2"), "p8": (g39, "h3")})   # 칸9 가로
c39.extra["skipMates"] = ["3단블록.p6"]
for _q in (n39, f39, c39): _q.extra["seated"] = True   # 책: 블록 3개는 판에 앉은 모습 — 화살표는 흰 프레임 몫만
rv39n = mv.rivets(s39, n39, ["h1"], R=Rz(90))[0]; rv39n.extra["joinOrder"] = 2     # 앞쪽: 리벳이 블록에 먼저 들어간 모양
rv39f = mv.rivets(s39, f39, ["h1"], R=Rz(-90))[0]                                   # 뒤쪽: 책이 리벳을 프레임에 꽂은 채 함께 들임
_R19 = orient("19프레임", {"홀면 +y": "+X", "축 +x": "+Z"})
rv39n.extra["noGuide"] = True; rv39n.extra["hover"] = 0.01   # 책: 앞쪽 리벳은 블록에 이미 꽂힌 모습(G19 0.01)
p39n = s39.recv("19프레임", _R19, {"h1": (rv39n, "p2"), "h9": (c39, "p1")}, faceFromHole=True)
p39f = s39.recv("19프레임", _R19, {"h1": (rv39f, "p2"), "h9": (c39, "p2")}, faceFromHole=True)
p39n.extra["joinOrder"] = 3; p39f.extra["joinOrder"] = 3
s39.parts.remove(rv39f); s39.parts.insert(s39.parts.index(p39f) + 1, rv39f)   # 재생: 프레임 → 프레임에 꽂힌 리벳(24번과 같음)

# ── 40 ── 교재 55쪽 40번(창고 2 이어서): 검은 39프레임(39번 판과 같은 방향)을 블록 윗돌기 위에 내려 덮음. 책 초록 링 6 = 2단블록 윗돌기 4(칸1·2) + 3단블록 바깥 2(칸9, 가운데는 링 없음)
s40 = SKEL[39]; s40.kw.pop("noPart", None)
s40.note = "[교재 40] 블록 윗돌기 위에 39프레임을 덮어 끼워요."
top40 = s40.recv("39프레임", _R315, {"h25": (n39, "p3"), "h22": (n39, "p4"), "h27": (f39, "p3"), "h24": (f39, "p4"), "h1": (c39, "p3"), "h3": (c39, "p5")}, faceFromHole=True)
top40.extra["skipMates"] = ["3단블록.p4"]   # 가운데 돌기는 책에 링이 없다
top40.extra["hover"] = mv.plate_hover()   # 25번과 같음: 판이 블록 윗돌기에서 크게 떨어져 링이 다 보인다

# ── 41 ── 교재 55쪽 41번(창고 2 → 본체): 39+40번 묶음을 세워 칸1 끝(2단블록 끝 돌기 2)을 총 밑 515(2번) 가운데 줄에 아래에서 끼움. 총구 쪽 끝에서 6번째(h36)·8번째(h38) 칸(책 '6칸', 링 2)
s41 = SKEL[40]; s41.kw.pop("noPart", None); s41.kw["madeNoPart"] = True
s41.note = "[교재 41] 39번에서 만든 묶음을 세워, 2단블록 끝 돌기 2개를 총 밑 검은 판 가운데 줄(총구 쪽에서 6번째·8번째 칸)에 아래에서 끼워요."
_R41 = np.array([[0.0, -1.0, 0.0], [0.0, 0.0, -1.0], [1.0, 0.0, 0.0]])   # 묶음 칸1 끝(-Z) -> 위, 묶음 폭(X: 2단블록 2개) -> 총 길이 방향
_sh41 = k2.hole("h38")["pos"] - _R41 @ n39.peg("p2")["pos"]   # n39 끝 돌기 -> h38, f39 끝 돌기 -> h36(같은 간격 20)
_G39 = Group("39번 묶음", list(s39.parts) + list(s40.parts))
s41.move_made(_G39, _R41, pivot=np.zeros(3), shift=_sh41, dir=[0, -1, 0], hover=mv.plate_hover(), group="39번 묶음")
for _q in (n39, f39): s41.kw["moveMade"]["%d:%d" % (_q.step.index, _q.step.parts.index(_q))]["marks"] = join_marks(_q, [k2])

# ── 42 ── 교재 55쪽 42번(새 창고 2): 검은 713프레임 2장(눕힘, 긴 방향 Z, 거울 배치)의 바깥 긴 가장자리 두 줄에 2단블록 2개씩(칸2·칸10 = 총구 쪽 끝에서 4번째). 43번에서 세워 총 옆에 붙이면 블록이 위 끝에 온다. 책 초록 링 8
s42 = SKEL[41]; s42.kw.pop("noPart", None)
s42.note = "[교재 42] 713프레임 2장의 바깥쪽 두 줄에 2단블록을 2개씩 끼워요. 한쪽 블록은 끝에서 4번째 칸이에요."
s42.kw["hideMade"] = {str(_j): "다른 창고 조립품" for _j in range(1, 42)}   # 새 창고 2: 앞 조립품을 호스트·띄움 장애물로 읽지 않게 먼저 숨긴다
_B42 = orient("2단블록", {"돌기면 +z": "아래", "홀면 +y": "+Z"})   # 긴 방향 X(판 폭), 옆 돌기 ±X, 옆 구멍 ±Z
_gap42 = 100   # 두 판 중심 거리 = 판 폭 70 + 3칸 틈(결합 아님, 책처럼 나란히 떨어져 보이게)
r42 = s42.place("713프레임", _R315, (-_gap42 / 2, 2.5, 0))               # -X 판(책 오른쪽 아래). 새 창고 첫 부품
l42 = s42.place_next("713프레임", _R315, "h1", r42, "h1", offset=(_gap42, 0, 0))   # +X 판(책 왼쪽 위)
for _pl, _a, _b in ((r42, "h12", "h25"), (r42, "h4", "h17"), (l42, "h77", "h90"), (l42, "h69", "h82")):   # -X 판 = 바깥 -X 두 줄, +X 판 = 바깥 +X 두 줄
    s42.attach("2단블록", _B42, {"p3": (_pl, _a), "p4": (_pl, _b)})

# ── 43 ── 교재 55쪽 43번(창고 2 → 본체): 42번의 713프레임 2장(2단블록 달린 채)을 세워 본체 양옆에 붙임. 받는 돌기 = 본체 옆 돌기 6(1번 2단블록 z=40, 8번 2단블록 z=100·160), 판 아래 줄 칸1·7·13 구멍. 블록은 위·안쪽
s43 = SKEL[42]; s43.kw.pop("noPart", None); s43.kw["madeNoPart"] = True
s43.note = "[교재 43] 42번에서 만든 검은 판 2장을 블록이 위·안쪽이 되게 세워, 총 양옆의 블록 옆 돌기 3개씩에 판 아래 줄 구멍(1·7·13번째 칸)을 끼워요."
_side43 = [q for q in s1.parts if q.n == "2단블록"]
_blk43 = [b for b in s42.parts if b.n == "2단블록"]
for _plate, _R43, _hole, _peg, _sx, _bl, _nm in ((r42, Rz(-90), "h85", "p1", -1, _blk43[:2], "오른쪽 판 묶음"), (l42, Rz(90), "h7", "p2", 1, _blk43[2:], "왼쪽 판 묶음")):
    _host43 = min(_side43, key=lambda q: -_sx * q.peg(_peg)["pos"][0])
    _at43 = next(q for q in (_b3, _b4) if _sx * q.p[0] > 0).peg(_peg)["pos"]   # 판 가운데 칸(칸7)이 받는 8번 2단블록(z=100) 옆 돌기
    _G43 = Group(_nm, [_plate] + _bl)
    s43.move_made(_G43, _R43, pivot=np.zeros(3), shift=_at43 - _R43 @ _plate.hole(_hole)["pos"], dir=[_sx, 0, 0], hover=2 * mv.plate_hover(), group=_nm, marks="auto", recv=(_plate,))

import stepchecks
# ── 44 ── 교재 55쪽 44번(본체): 43번에서 세운 713프레임 안쪽 2단블록 윗돌기 4개 위에 59프레임(긴 방향 Z, 5칸 폭 X)을 눕혀 네 모서리 구멍으로 끼움. 책 초록 링 4
s44 = SKEL[43]; s44.kw.pop("noPart", None)
s44.note = "[교재 44] 검은 판 사이 블록 윗돌기 4개에 59프레임의 네 모서리 구멍을 내려 끼워요."
_up44 = lambda b: next(k for k in ("p1", "p2") if stepchecks.pose_at(A, b, 44)[1][1] @ (b.R.T @ b.peg(k)["dir"]) > 0.9)   # 블록의 위를 보는 돌기
_b44 = [(b, _up44(b)) for b in _blk43]   # [-X z50, -X z130, +X z50, +X z130]
top44 = s44.recv("59프레임", _R315, {"h1": _b44[1], "h5": _b44[3], "h41": _b44[0], "h45": _b44[2]}, faceFromHole=True, hostPose=True)
top44.extra["hover"] = mv.plate_hover()   # 40번과 같음: 판이 블록 윗돌기에서 떨어져 링이 다 보인다

# ── 45 ── 교재 56쪽 45번(본체): 31번에서 쓴 메인보드를 44번 59프레임 위에 얹음. OUTPUT 단자가 총구(+Z) 쪽(Y 180°). 아래 돌기 p1·p2 = 가운데 줄 뒤(-Z) 끝에서 4번째·2번째 구멍(h28·h38). 책 초록 링 2
s45 = SKEL[44]; s45.kw.pop("noPart", None); s45.kw["madeNoPart"] = True
s45.note = "[교재 45] 영점 잡기 때 쓴 메인보드를 흰 판 위에 올려, 아래 돌기 2개를 가운데 줄의 뒤에서 2번째·4번째 구멍에 끼워요. 단자 쪽이 총구를 봐요."
_R45 = Ry(180)
_sh45 = top44.hole("h28")["pos"] - (_R45 @ (mb31.peg("p1")["pos"] - mb31.p) + mb31.p)   # 돌기 길이 = 판 두께라 중심이 겹친다(돌기 ↔ 구멍 결합에서 계산)
s45.move_made(Group("메인보드", [mb31]), _R45, pivot=mb31.p, shift=_sh45, dir=[0, 1, 0], hover=2 * mv.plate_hover())
s45.kw["moveMade"]["%d:%d" % (mb31.step.index, mb31.step.parts.index(mb31))]["marks"] = join_marks(mb31, [top44])

# ── 46 ── 교재 56쪽 46번(창고 2, 조립 아님): 3P 케이블 2개를 3P 연장핀으로 잇는 안내 그림. 연장핀은 연결점·치수가 없고 케이블은 선 끝만 보이면 되므로(5_부품사전 3P 케이블) 부품 없이 줄(bands)로 그린다. 검정 선은 두 쪽 모두 같은 가장자리(+Z, 책의 아래쪽)
def _line46(pts, color, r): return {"pts": [list(q) for q in pts], "closed": False, "r": r, "color": color}
def _end46(x0, x1, z, contacts):   # 케이블 한쪽 끝: 3핀 잭(x0 = 선 쪽, x1 = 핀 쪽) + 선 3줄(흰·흰·검). contacts = 금속 창이 보이는 면
    out, d = [], 1 if x1 > x0 else -1
    for dz, c in ((-4.0, 0xe8dfc4), (0.0, 0xe8dfc4), (4.0, 0x111111)):
        out += [_line46([(x0 - d * 36, 3, z + dz), (x0, 3, z + dz)], c, 0.9), _line46([(x0, 3, z + dz), (x1, 3, z + dz)], 0x1f1f1f, 2.3)]
        if contacts: out.append(_line46([(x1 - d * 8, 5.4, z + dz), (x1 - d * 4, 5.4, z + dz)], 0xd9e2b0, 1.0))
    return out
def _pin46(x, z):   # 3P 연장핀: 회색 몸 + 양쪽으로 나온 핀 3개
    return ([_line46([(x + dx, 3, z - 6), (x + dx, 3, z + 6)], 0x9ca3af, 1.7) for dx in (-2.4, 0.0, 2.4)]
            + [_line46([(x - 11, 3, z + dz), (x + 11, 3, z + dz)], 0xd1d5db, 0.9) for dz in (-4.0, 0.0, 4.0)])
s46 = SKEL[45]; s46.kw["guideOnly"] = True; s46.kw["madeNoPart"] = True   # 부품 없는 번호 = noPart 그대로(검사 "부품이 하나도 없음" 통과)
s46.note = "[교재 46] ※ 검정색 선 방향 주의\n3P 케이블 2개를 3P 연장핀으로 이어요. 두 케이블의 검정 선이 같은 쪽에 오게 끼워요."
s46.kw["bookMark"] = {"type": "caution", "label": "검정색 선 방향 주의"}
def _slide46(lines, dx): return [dict(l, slide=[dx, 0.0, 0.0]) for l in lines]   # 화면에서 연장핀 쪽으로 끼워지는 움직임
s46.kw["bands"] = (_slide46(_end46(-44, -22, 0, False), 18.0) + _pin46(0, 0) + _slide46(_end46(44, 22, 0, True), -18.0))   # 끼우기 전(책 아래 그림): 선-연장핀-선 한 줄. 끼우면 책 위 작은 그림 모습

# 카메라: 1번 = 판이 없어 눈(책 구도), 2~4번 = 그 번호 판 격자 axes_fit, 7번 = 링 끝점 mkfit3d
# ── 47 ── 교재 56쪽 47번(본체, 선 연결): 46번에서 연장핀으로 이은 터치센서 선 끝을 메인보드 INPUT A 에 꽂음. 중간 선은 그리지 않고 센서 끝·단자 잭만(5_부품사전 3P 케이블), 23번 고무밴드는 그대로
import copy as _copy, cubo_finish as _cfn
s47 = SKEL[46]; s47.kw["madeNoPart"] = True   # 부품 없는 선 연결 번호(noPart 그대로)
s47.note = "[교재 47] ※ 터치센서 : INPUT A\n46번에서 길게 이은 터치센서 선을 메인보드의 INPUT A 에 꽂아요."
s47.kw["bands"] = _copy.deepcopy(SKEL[22].kw["bands"]) + _cfn.sensor_cable(_sc.pose_at(A, mb31, 47), _sc.pose_at(A, ts38, 47), "A", _cfn.GREEN)

# ── 48 ── 교재 56쪽 48번(본체, 선 연결): 적외선 센서 → 메인보드 INPUT B, 서보모터 선 → OUTPUT 3. 47번 터치센서 INPUT A 선과 고무밴드는 그대로. 서보 쪽 선은 부품에 있고 중간 선은 그리지 않음(5_부품사전 3P 케이블)
_sv = next(q for q in A.parts if q.n == "서보모터")
s48 = SKEL[47]; s48.kw["madeNoPart"] = True   # 부품 없는 선 연결 번호(noPart 그대로)
s48.note = "[교재 48] ※ 적외선 센서 : INPUT B · 서보모터 : OUTPUT 3\n적외선 센서 선은 메인보드의 INPUT B 에, 서보모터 선은 OUTPUT 3 에 꽂아요."
s48.kw["bands"] = (_copy.deepcopy(s47.kw["bands"]) + _cfn.board_cables(_sc.pose_at(A, mb31, 48), _sc.pose_at(A, _sv, 48), [], port="3")
                   + _cfn.sensor_cable(_sc.pose_at(A, mb31, 48), _sc.pose_at(A, ir29, 48), "B", 0xa855f7, name="IR센서"))

for _n, _th, _ph, _src in ((1, -2.55, 0.85, "eye"), (2, -2.42, 0.83, "fit"), (3, -2.24, 0.85, "fit"), (4, -2.17, 0.69, "fit"), (5, -2.05, 1.03, "fit"), (6, -2.33, 0.78, "fit"), (7, -1.95, 0.77, "fit"), (8, -2.18, 0.72, "fit"), (9, -2.08, 0.89, "fit"), (10, -2.27, 0.82, "fit"), (11, -0.35, 1.15, "fit"), (12, -2.23, 0.85, "fit"), (13, -2.08, 0.70, "fit"), (14, -2.43, 0.90, "fit"), (15, -0.76, 0.87, "fit"), (16, -0.68, 0.79, "fit"), (17, -0.86, 0.72, "fit"), (18, -0.92, 0.63, "fit"), (19, -1.28, 0.52, "fit"), (20, -1.79, 0.69, "fit"), (21, -1.82, 0.74, "fit"), (22, -2.41, 0.85, "fit"), (23, -2.36, 0.75, "fit"), (24, -2.26, 0.82, "fit"), (25, -2.17, 0.67, "fit"), (26, -1.94, 1.15, "fit"), (27, 2.12, 1.12, "fit"), (28, 2.09, 0.80, "fit"), (29, -0.85, 0.96, "fit"), (30, -2.01, 0.97, "fit"), (31, 0.0, 0.45, "eye"), (32, -2.16, 0.66, "fit"), (33, -2.33, 0.80, "fit"), (34, -1.97, 0.57, "fit"), (35, 0.94, 0.81, "fit"), (36, 0.73, 0.38, "fit"), (37, -1.97, 1.02, "fit"), (38, -1.36, 1.0, "fit"), (39, -1.21, 0.94, "fit"), (40, -1.19, 0.70, "fit"), (41, -1.15, 1.06, "fit"), (42, -2.22, 0.70, "fit"), (43, -1.13, 0.98, "fit"), (44, -1.25, 0.90, "fit"), (45, -1.17, 0.73, "fit"), (46, 0.0, 0.35, "eye"), (47, -0.77, 0.82, "fit"), (48, -0.92, 0.61, "fit")):
    A.steps[_n - 1].cam = (_th, _ph, False, None, None, None); A.steps[_n - 1].camSrc = _src

# 11·31·46번: 줄·놓인 부품이 첫 화면에 다 들어오게 focus(화면 가운데에 맞출 점)를 준다
for _n in (11, 31, 46):
    _st = A.steps[_n - 1]
    _fp = [list(q) for _b in _st.kw["bands"] for q in _b["pts"]] + [[float(v) for v in _q.p] for _q in _st.parts]
    _st.cam = (_st.cam[0], _st.cam[1], False, _fp, None, None)

mv.auto_hover(A)   # 기본 셋팅: 결합 전 띄움 거리
b20.extra["hover"] = a20.extra["hover"] + mv.plate_hover()   # 20번: 315프레임은 35프레임보다 리벳 받는 판 띄움 한 번만큼 더 높이(책에서 두 판이 떨어져 보임)
rv5b.extra["hover"] = f5b.extra["hover"]; rv5b.extra["carriedByHost"] = True; rv5b.extra["noGuide"] = True; rv5b.extra["joinOrder"] = 2   # 5번: 리벳이 프레임에 꽂힌 채 함께 온다(G1)
for _r in rv13t: _r.extra["hover"] = k13.extra["hover"]; _r.extra["carriedByHost"] = True; _r.extra["noGuide"] = True   # 13번: 검은 판 위 리벳은 판에 꽂힌 채 함께 온다(G1). noGuide = 재생에서 바로 앞 부품(검은 판, 같은 joinOrder)에 실려 동시에 움직인다
for _f, _rv in _f14:   # 14번: 리벳은 빨간 판에 꽂힌 채 함께 온다(G1)
    for _r in _rv: _r.extra["hover"] = _f.extra["hover"]; _r.extra["carriedByHost"] = True; _r.extra["noGuide"] = True
for _r in rv16t: _r.extra["hover"] = up16.extra["hover"]; _r.extra["carriedByHost"] = True; _r.extra["noGuide"] = True   # 16번: 위 프레임 리벳은 프레임에 꽂힌 채 함께 온다(G1, 13번과 같음)
rv24f.extra["hover"] = p24f.extra["hover"]; rv24f.extra["carriedByHost"] = True; rv24f.extra["noGuide"] = True; rv24f.extra["joinOrder"] = 3   # 24번: 뒤쪽 리벳은 프레임에 꽂힌 채 함께 온다(G1)
rv39f.extra["hover"] = p39f.extra["hover"]; rv39f.extra["carriedByHost"] = True; rv39f.extra["noGuide"] = True; rv39f.extra["joinOrder"] = 3   # 39번: 24번과 같음
import asmlib; asmlib.floor_lift_all(A)   # 기본 셋팅: 모든 번호 바닥 위로(G24)
if (A.meta.get("lift") or {}).get("48"): A.meta["lift"]["49"] = A.meta["lift"]["48"]   # 완성 화면(49)도 48번만큼 올린다 — floor_lift_all 은 큐보 완성 lift 를 안 넣는다
import stepchecks; stepchecks.apply(A, "cubogun")
# ── 완성 화면(49) ── 책 00.jpg: 48번까지 꽂은 선 전부 + 5번 모드(1번+4번 불, 교재 57쪽). 분홍 안내 카드·3D 리모컨 없음
import cable3 as _cb
A.meta["finalBands"] = _copy.deepcopy(s48.kw["bands"])
for _m in (1, 4): A.meta["finalBands"] += _cb.mode_mark(*_sc.pose_at(A, mb31, 48), _m)
A.meta["finalSlot"] = 0

# ── 03 부품 정리(1차, 책 그림에서 읽음). 합계가 LIST 와 맞음(리튬인산철 SET 만 조립하지 않는 부품)
_NONE = "없음(합치는 단계)"
USED = {1: "3단블록 3, 2단블록 2", 2: "315프레임 1, 515프레임 1", 3: "3단블록 2, 리벳 2, 12볼트 1, 너트 1", 4: "3단블록 2", 5: "19프레임 2, 리벳 2",
        6: "315프레임 1, 35프레임 1, 리벳 4, 8볼트 1, 너트 1", 7: _NONE, 8: "2단블록 4", 9: "515프레임 1", 10: "리벳 10",
        11: "115프레임 2, 고무밴드 2", 12: _NONE, 13: "25프레임 1, 35프레임 1, 리벳 4, 8볼트 1, 너트 1", 14: "15프레임 2, 리벳 4", 15: "리벳 4",
        16: "19프레임 2, 리벳 4", 17: "37프레임 1, 리벳 1, 12볼트 2, 너트 2", 18: "19프레임 1, 35프레임 1, 리벳 3", 19: "17프레임 1, 리벳 2, 12볼트 2, 너트 2",
        20: "315프레임 1, 35프레임 1, 리벳 8", 21: "2단블록 1", 22: _NONE, 23: "없음(11번 고무밴드 걸기)", 24: "39프레임 1, 15프레임 2, 3단블록 3, 2단블록 2, 리벳 2",
        25: "39프레임 1", 26: "135도 프레임 1", 27: "135도 프레임 1", 28: "3단블록 3", 29: "IR센서 1", 30: "37프레임 2",
        31: "서보모터 1, 메인보드 1 (영점 잡기 안내, 조립 아님 — 32번·45번에서 이 부품을 쓴다)", 32: "서보고정볼트 2, 37프레임 1",
        33: "37프레임 1, 리벳 4, 8볼트 1, 너트 1", 34: _NONE, 35: "둥근서보혼 1, 17프레임 1, 리벳 2", 36: "90도 프레임 1, 리벳 2, 8볼트 1, 너트 1",
        37: "12볼트 1", 38: "터치센서 1", 39: "39프레임 1, 19프레임 2, 3단블록 1, 2단블록 2, 리벳 2", 40: "39프레임 1", 41: _NONE, 42: "713프레임 2, 2단블록 4",
        43: _NONE, 44: "59프레임 1", 45: "없음(31번 메인보드를 얹기)", 46: "3P 케이블 2, 3P 연장핀 1", 47: "없음(46번 선 연결)", 48: "3P 케이블 1"}
for _i, _u in USED.items():
    A.steps[_i - 1].note += "\n▣ 사용 부품: " + _u

# ── 04 창고 정리(1차): 창고 1 = 총 본체, 창고 2 = 따로 만들어 본체에 합치는 묶음(합친 뒤 비면 다시 씀)
_SIDE = {6: (), 11: (), 13: (), 14: (13,), 16: (), 17: (16,), 18: (16, 17), 19: (16, 17, 18), 20: (16, 17, 18, 19), 21: (16, 17, 18, 19, 20),
         24: (), 25: (24,), 31: (), 32: (31,), 33: (31, 32), 35: (), 36: (35,), 39: (), 40: (39,), 42: (), 46: ()}   # 창고 2 번호 → 그 화면에 보이는 앞 번호
_SLOT = {i: (2 if i in _SIDE else 1) for i in range(1, 49)}
for _i, _sl in _SLOT.items(): A.steps[_i - 1].kw["slot"] = _sl
_HIST = {1: "창고 1에서 시작 → 그룹 1", 6: "창고 2에서 새로 조립", 7: "창고 2에서 불러와서 5번 + 6번 합침", 8: "창고 1에서 이어서 조립",
         11: "창고 2에서 새로 조립(고무밴드 프레임)", 12: "창고 2에서 불러와서 본체에 합침", 13: "창고 2에서 새로 조립", 15: "창고 2에서 불러와서 본체에 합침",
         16: "창고 2에서 새로 조립", 22: "창고 2에서 불러와서 15번 + 21번 합침", 24: "창고 2에서 새로 조립", 26: "창고 2에서 불러와서 23번 + 25번 합침",
         31: "창고 2에서 서보모터 영점 잡기", 34: "창고 2에서 불러와서 30번 + 33번 합침", 35: "창고 2에서 새로 조립", 37: "창고 2에서 불러와서 34번 + 36번 합침",
         38: "창고 1에서 이어서 조립", 39: "창고 2에서 새로 조립", 41: "창고 2에서 불러와서 본체에 합침", 42: "창고 2에서 새로 조립",
         43: "창고 2에서 불러와서 본체에 합침", 46: "창고 2에서 선 연결 준비", 47: "창고 2에서 불러와서 본체에 연결"}
for _i, _h in _HIST.items(): A.steps[_i - 1].kw["history"] = _h
for _k in range(1, 49):
    _v = set(_SIDE[_k]) if _k in _SIDE else set(range(1, _k))
    _hd = {str(_j): "다른 창고 조립품" for _j in range(1, _k) if _j not in _v}
    if 32 <= _k <= 44: _hd["31:%d" % SKEL[30].parts.index(mb31)] = "영점 잡기 후 분리한 메인보드"   # 45번에서 다시 쓴다
    if _hd: A.steps[_k - 1].kw["hideMade"] = _hd
    _sm = [_j for _j in sorted(_v) if _SLOT[_j] != _SLOT[_k]]
    if _sm: A.steps[_k - 1].kw["showMade"] = _sm

SKEL[11].kw["bandsHideAt"] = [_k for _k in _SIDE if _k > 12]   # 창고 2 화면(본체 없음)에는 12번 밴드를 숨긴다
SKEL[22].kw["bandsHideAt"] = [_k for _k in _SIDE if _k > 23]   # 23번 새 밴드도 창고 2 화면에는 숨긴다
A.save_links()                                    # 이번 빌드의 잠금 기록 저장(수정 지시가 있는 빌드는 갱신하지 않는다)
A.check_fixes()                                   # 적용되지 않은 수정 지시가 있으면 경고(번호가 밀렸거나 오타)
A.report = lambda: [print("경고:", w) for w in A.warn]
if __name__ == "__main__":
    steps = export_steps(A)
    json.dump({"steps": steps}, open("cubogun_asm.json", "w", encoding="utf-8"), ensure_ascii=False)
    open("cubogun_entry.js", "w", encoding="utf-8").write(js_entry(A))
    print(len(steps), "단계,", len(A.parts), "부품", "경고", len(A.warn))
