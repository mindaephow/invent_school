# 큐보 3권 미니덤프(교재 51~58쪽) — 조립 프로그램(asmlib)으로 만든다.
# 순서대로 만든다: 1단계 → 확인 → 2단계 → 확인 …  (뒤에서부터 만들거나 중간부터 시작하지 않는다)
# 각 단계: 교재 그림을 왼쪽→오른쪽, 위→아래로 읽고(부품·초록 원·화살표), get_step_context 로 직전 상태(쓴 부품·남은 부품·빈 구멍)를 본 뒤 적는다.
# 교재 LIST(부품 목록, 26개 종류):
#   2단블록 4
#   3단블록 17
#   15프레임 5
#   17프레임 3
#   25프레임 3
#   27프레임 2
#   35프레임 4
#   37프레임 4
#   39프레임 4
#   315프레임 2
#   59프레임 2
#   713프레임 3
#   리벳 25
#   부시 10
#   축 4
#   눈블록 2
#   DC모터 2
#   메인보드 1
#   리모컨 1
#   중간바퀴 2
#   캐터필러 28
#   스프라켓 2
#   8볼트 1
#   서보모터 1
#   서보고정볼트 2
#   서보혼 1
import os as _o, sys as _s  # asmpath bootstrap: 조립도 폴더에서 도구 폴더를 찾는다
_d = _o.path.dirname(_o.path.abspath(__file__))
while not _o.path.exists(_o.path.join(_d, "asmlib.py")) and _o.path.dirname(_d) != _d: _d = _o.path.dirname(_d)
_s.path.insert(0, _d)
import json, sys
import numpy as np
from asmlib import *

A = Asm("cubo-3-minidump", "미니덤프", "교재 51~58쪽 · 미니덤프 (1~41단계)", camera={"target": [60, 20, 0], "radius": 380, "theta": 0.9, "phi": 1.0},
        listNote="만드는 중 — 단계가 끝나기 전까지 LIST 개수는 안 맞는 것이 정상", guideMode="mates")   # 연결점은 부품에 붙어 있고 결합할 자리일 때만 보인다(맞물림 방식, 사용자 지시 2026-10-04)
RELOCK = "--relock" in sys.argv   # 잠금 기록을 새로 만들 때(수정 지시는 이번 빌드에서 무시한다)
if not RELOCK: A.load_fixes("minidump_fixes.json")   # 관리자 수정 지시(앞 단계 수정 → 뒤 단계가 따라온다). 파일이 없으면 아무 일도 안 한다
A.load_links("minidump_links.json", relock=RELOCK)   # 좌표로 쓴 결합·절대 좌표로 놓은 판을 이름으로 잠가 두는 기록
UP = (0, 1, 0)

# ── 1 ── (교재 1: 첫 부품은 pt/place 로 직접 놓고, 나머지는 이름으로 결합한다)
# 예)  s1 = A.step("[교재 1] ...")
#      base = s1.place("315프레임", orient("315프레임", {"홀면 +y": "위"}), (75, 2.5, 0))
#      blk  = s1.attach("3단블록", orient("3단블록", {"돌기면 +z": "아래", "홀면 +y": "+Z"}), {"돌기면 +z 1": ("315프레임 1번", "홀면 +y 열14·줄1"), "돌기면 +z 3": ("315프레임 1번", "홀면 +y 열15·줄1")}, hover=45)
# 구멍·돌기는 이름(면 +축, 열·줄)으로 말한다(안내서 3-1절). 번호를 모르면 get_part_faces / get_step_context 로 본다.

# ── 01 번호 등록(뼈대) ── 쪽 표: 51쪽 완성품·LIST·1~2 / 52쪽 3~8 / 53쪽 9~14 / 54쪽 15~20 / 55쪽 21~26 / 56쪽 27~32 / 57쪽 33~38 / 58쪽 39~41+완성
_PAGE = {1: 51, 2: 51, **{n: 52 + (n - 3) // 6 for n in range(3, 39)}, 39: 58, 40: 58, 41: 58}
SKEL = [A.step("[교재 %d] (작성 전) 교재 %d쪽 — 번호만 등록한 뼈대. 번호 작업 때 채운다." % (_n, _PAGE[_n]), noPart=True) for _n in range(1, 42)]
for _s in SKEL: _s.cam = (-0.79, 0.95, False, None, None, None); _s.camSrc = "guess"

import moves as mv

# ── 1 ── 교재 51쪽 1번: 713프레임(긴 13칸=X, 7줄=Z, 앞=+Z)에 DC모터 2개. 링 = 2·12칸의 2·4줄(격자 P 로 셈)
s1 = SKEL[0]; s1.kw.pop("noPart", None)
s1.note = "[교재 1] 713프레임 위에 DC모터 2개를 꽂는다. 십자 소켓 면은 바깥, 케이블은 뒤."
base = s1.place("713프레임", np.eye(3), (0, 2.5, 0))   # 창고 1 첫 부품(A4)
R_mR = orient("DC모터", {"홀면 +y": "+X", "돌기면 -x": "아래"})   # +X 쪽 모터: 로컬 z → −Z
R_mL = orient("DC모터", {"홀면 +y": "-X", "돌기면 +x": "아래"})   # −X 쪽 모터
mR = s1.attach("DC모터", R_mR, {"p5": (base, "홀면 +y 열12·줄2"), "p6": (base, "홀면 +y 열12·줄4")})
mL = s1.attach("DC모터", R_mL, {"p3": (base, "홀면 +y 열2·줄2"), "p4": (base, "홀면 +y 열2·줄4")})
s1.cam = (-0.01, 0.53, False, None, None, None); s1.camSrc = "fit"

# ── 2 ── 교재 51쪽 2번: 회색 37프레임 2장을 각 모터 바깥 면 돌기 p1·p2 에. 7칸=Z, 3줄=세로, 가운데 줄 칸1·칸5(뒤에서)
s2 = SKEL[1]; s2.kw.pop("noPart", None)
s2.note = "[교재 2] 37프레임 2장을 DC모터 바깥 면의 돌기에 끼운다(가운데 줄, 뒤에서 1·5칸)."
R_fR = np.array([[0, 1, 0], [0, 0, 1], [1, 0, 0]], float)    # 열: 로컬 x→+Z, y→+X, z→+Y
R_fL = np.array([[0, -1, 0], [0, 0, -1], [1, 0, 0]], float)  # 로컬 x→+Z, y→−X, z→−Y
s2.recv("37프레임", R_fR, {"h2": (mR, "p1"), "h14": (mR, "p2")})
s2.recv("37프레임", R_fL, {"h2": (mL, "p1"), "h14": (mL, "p2")})
s2.cam = (-1.02, 1.08, False, None, None, None); s2.camSrc = "fit"

# ── 3 ── 교재 52쪽 3번: 315프레임 2장(15칸=X, 3줄=Z)에 3단블록 2개씩. 링 = 왼쪽 끝 칸1·칸5 의 줄1·줄3(격자 U·P). 둘째 장은 −Z 90(격자 U 평면으로 P 를 옮겨 잰 값 0, −90.4)
s3 = SKEL[2]; s3.kw.pop("noPart", None)
s3.note = "[교재 3] 315프레임 2장에 3단블록을 2개씩 꽂는다. 블록은 폭 3줄을 가로질러 왼쪽 끝에서 칸1·칸5."
f1 = s3.place("315프레임", np.eye(3), (0, 2.5, 0))   # 창고 2 첫 부품(A4)
f2 = s3.place_next("315프레임", np.eye(3), "홀면 +y 열1·줄1", f1, "홀면 +y 열1·줄1", (0, 0, -90))
R_b3 = orient("3단블록", {"돌기면 +z": "아래", "홀면 +y": "+X"})   # 블록 길이 = 프레임 폭(Z), 옆돌기가 아래
for _f in (f1, f2):
    for _c in (1, 5):   # p3·p5 = 바깥 돌기(책의 링 2개), 가운데 p4 는 줄2 에 같이 들어간다
        s3.attach("3단블록", R_b3, {"p3": (_f, "홀면 +y 열%d·줄1" % _c), "p5": (_f, "홀면 +y 열%d·줄3" % _c)})
for _q in s3.parts[2:]: _q.extra["skipMates"] = ["3단블록.p4"]   # 책은 블록마다 화살표 2개(8번과 같다)
s3.cam = (0.44, 0.61, False, None, None, None); s3.camSrc = "fit"

# ── 4 ── 교재 52쪽 4번: 3번의 두 묶음을 세워 713 에 끼운다. 프레임 15칸 = 앞뒤(Z), 3줄 = 세로, 블록은 안쪽. 링 4개 = 713 칸5·칸9 의 줄3·줄7(04.jpg 구멍 격자로 셈)
s4 = SKEL[3]; s4.kw.pop("noPart", None)
s4.note = "[교재 4] 3번에서 만든 두 개를 세워 713프레임에 끼운다. 블록의 아래 돌기가 713 구멍에 들어간다."
for _k, (_R, _pg, _col) in enumerate((([[0, 1, 0], [0, 0, 1], [1, 0, 0]], "p1", 5), ([[0, -1, 0], [0, 0, -1], [1, 0, 0]], "p2", 9))):
    _R = np.array(_R, float); _g = Group("3번 묶음 %d" % (_k + 1), [s3.parts[_k], s3.parts[2 + 2 * _k], s3.parts[3 + 2 * _k]])
    _b = _g.parts[1]   # 칸1(뒤) 블록의 아래 돌기 → 713 칸·줄3
    _sh = merge_shift(Part(_b.n, _R @ _b.R, _R @ _b.p, s4), _pg, base, base.hole(__import__("asmlib")._item(base, "홀면 +y 열%d·줄3" % _col, "홀")[0])["id"])
    s4.move_made(_g, _R, pivot=(0, 0, 0), shift=_sh, marks="auto")
s4.cam = (-0.51, 0.62, False, None, None, None); s4.camSrc = "fit"

# ── 5 ── 교재 52쪽 5번: 39프레임(9칸x3줄) 2장을 315 두 장의 바깥면(로컬 −y)에 리벳 4개씩. 315 칸1 = 모터 쪽, 링 = 315 칸7·칸14 = 39 칸1·칸8 의 줄1·줄3(05.jpg 구멍 격자 P·U 로 셈)
s5 = SKEL[4]; s5.kw.pop("noPart", None)
s5.note = "[교재 5] 315프레임 바깥면에 리벳을 4개씩 꽂고 39프레임을 끼운다. 39프레임의 끝은 315프레임의 뒤쪽 끝(모터 반대쪽)과 맞춘다."
_holes = [(7, 1), (7, 3), (14, 1), (14, 3)]
for _f, _Rr in ((s3.parts[0], [[0, -1, 0], [1, 0, 0], [0, 0, 1]]), (s3.parts[1], [[0, 1, 0], [-1, 0, 0], [0, 0, 1]])):   # 리벳 축(y) = 315 바깥쪽
    _rv = mv.rivets(s5, _f, _holes, face="-y", R=np.array(_Rr, float), hostPose=True)
    mv.plate_on_rivets(s5, "39프레임", _f.R, _rv, [(1, 1), (1, 3), (8, 1), (8, 3)], face="+y")
s5.cam = (-1.58, 0.90, False, None, None, None); s5.camSrc = "fit"

# ── 6 ── 교재 52쪽 6번(창고 2): 713프레임(13칸=X) 위에 서보모터를 눕혀 놓고(20폭이 세로·길이 58=Z) 판 아래에서 서보고정볼트 2개. 링 = 713 칸7 의 줄1·줄6(06.jpg 격자 P, cellmap) = 서보 아래 나사 면의 가운데 구멍 s12·s11(y=-4, z=±25)
s6 = SKEL[5]; s6.kw.pop("noPart", None)
s6.note = "[교재 6] 713프레임 위에 서보모터를 눕혀 놓고, 판 아래에서 서보고정볼트 2개를 올려 조여요. 황동 축은 왼쪽, 케이블은 뒤쪽이에요."
PL6 = s6.place("713프레임", np.eye(3), (0, 2.5, 0))   # 창고 2 첫 부품(A4)
R_SV6 = np.column_stack([[0, -1, 0], [-1, 0, 0], [0, 0, -1]]).astype(float)   # 서보 로컬 x(나사 면)→아래·y(출력축)→-X·z(케이블)→-Z
SV6 = s6.place_rest("서보모터", R_SV6, "s12", PL6, "홀면 +y 열7·줄1", (0, 1, 0), dir=[0, 1, 0])   # 서보는 판에 꽂는 돌기가 없어 marks 를 주지 않는다
for _r in (1, 6):
    s6.attach("서보고정볼트", np.diag([1.0, -1.0, -1.0]), {"p1": (PL6, "홀면 -y 열7·줄%d" % _r)}, dir=[0, -1, 0], joinOrder=2)
s6.cam = (-0.60, 0.75, False, None, None, None); s6.camSrc = "fit"

# ── 7 ── 교재 52쪽 7번: 6번(713+서보+볼트)을 그대로(돌리지 않고) 창고 1 본체 위에. 링 8곳 = DC모터 윗돌기 4 + 3단블록 윗돌기 4 → 713 아랫면 구멍(모터 p3 → 713 칸12·줄2)
s7 = SKEL[6]; s7.kw.pop("noPart", None)
s7.note = "[교재 7] 6번에서 만든 서보 판을 본체 위에 올려요. DC모터와 3단블록의 윗돌기 8개가 판 구멍에 들어가요."
_g7 = Group("6번 묶음", list(s6.parts))
_sh7 = -merge_shift(mR, "p3", PL6, PL6.hole(__import__("asmlib")._item(PL6, "홀면 +y 열12·줄2", "홀")[0])["id"])
s7.move_made(_g7, np.eye(3), pivot=(0, 0, 0), shift=_sh7, marks="auto", recv=(PL6,))
s7.cam = (-0.33, 0.85, False, None, None, None); s7.camSrc = "fit"

# ── 8 ── 교재 52쪽 8번(창고 2): 37프레임(7칸=X, 3줄=Z)의 양 끝 칸1·칸7 에 3단블록 2개, 블록은 폭 3줄을 가로지른다. 링 4개 = 네 모서리(칸1·7 × 줄1·3). 블록 자세·돌기는 3번과 같다
s8 = SKEL[7]; s8.kw.pop("noPart", None)
s8.note = "[교재 8] 37프레임 양 끝에 3단블록을 1개씩 꽂아요. 십자 홈 돌기는 위쪽이에요."
f8 = s8.place("37프레임", np.eye(3), (0, 2.5, 0))   # 창고 2 새 조립 첫 부품(A4)
for _c in (1, 7):
    s8.attach("3단블록", R_b3, {"p3": (f8, "홀면 +y 열%d·줄1" % _c), "p5": (f8, "홀면 +y 열%d·줄3" % _c)})
for _q in s8.parts[1:]: _q.extra["skipMates"] = ["3단블록.p4"]   # 책은 블록마다 바깥 돌기 2개만 화살표(가운데 p4 는 말없이 들어간다)
s8.cam = (-0.64, 0.71, False, None, None, None); s8.camSrc = "fit"

# ── 9 ── 교재 53쪽 9번: 8번(창고 2)을 X축 −90° 로 세워(프레임이 앞 +Z, 7칸=X) 창고 1 의 713 윗면에. 링 2개 = 713 칸4·칸10 의 줄6(mkfit3d P 1.39px, cellmap) = 블록 아래 끝 돌기 p1
s9 = SKEL[8]; s9.kw.pop("noPart", None)
s9.note = "[교재 9] 8번에서 만든 것을 세워 서보모터 앞의 713프레임에 꽂아요. 블록의 아래 끝 돌기 2개가 판 구멍에 들어가요."
_R9 = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float)   # X축 −90°
_b9 = s8.parts[1]   # 왼쪽(칸1) 블록
_sh9 = merge_shift(Part(_b9.n, _R9 @ _b9.R, _R9 @ _b9.p, s9), "p1", PL6, PL6.hole(__import__("asmlib")._item(PL6, "홀면 +y 열4·줄6", "홀")[0])["id"])
s9.move_made(Group("8번 묶음", list(s8.parts)), _R9, pivot=(0, 0, 0), shift=_sh9, marks="auto", recv=(PL6,))
s9.cam = (-0.56, 1.01, False, None, None, None); s9.camSrc = "fit"

# ── 10 ── 교재 53쪽 10번(창고 2): 35프레임(5칸=X, 3줄=Z) 양 끝 칸1·칸5 에 3단블록 2개, 8번과 같은 방식. 같은 것 2벌(책에 둘 다). 링 벌마다 4개 = 칸1·5 × 줄1·3(mkfit3d P 0.81px). 둘째 벌은 뒤·오른쪽(−Z 64, 격자 P 평면에서 잰 값 64.0~64.6)
s10 = SKEL[9]; s10.kw.pop("noPart", None)
s10.note = "[교재 10] 35프레임 양 끝에 3단블록을 1개씩 꽂아요. 똑같은 것을 2개 만들어요. 십자 홈 돌기는 위쪽이에요."
for _k in (1, 2):   # 벌마다 [35프레임, 블록, 블록] 순서 — 11번에서 s10.parts[0:3]·[3:6] 로 묶는다
    f10 = s10.place("35프레임", np.eye(3), (0, 2.5, 0)) if _k == 1 else s10.place_next("35프레임", np.eye(3), "홀면 +y 열1·줄1", f10, "홀면 +y 열1·줄1", (0, 0, -64))
    for _c in (1, 5):
        s10.attach("3단블록", R_b3, {"p3": (f10, "홀면 +y 열%d·줄1" % _c), "p5": (f10, "홀면 +y 열%d·줄3" % _c)}).extra["skipMates"] = ["3단블록.p4"]
s10.cam = (1.03, 0.51, False, None, None, None); s10.camSrc = "fit"

# ── 11 ── 교재 53쪽 11번: 10번의 두 묶음을 세워 팔(315+39) 바깥면에. 35프레임 5칸=Z·3줄=세로·바깥, 블록 윗돌기 p7·p8 → 39 칸5·칸9 의 줄1·줄3(mkfit3d 16점 1.14px). 화살표 벌마다 4개
s11 = SKEL[10]; s11.kw.pop("noPart", None)
s11.note = "[교재 11] 10번에서 만든 두 개를 세워 양쪽 팔 바깥면에 꽂아요. 블록의 십자 홈 돌기가 39프레임 구멍에 들어가요."
for _k, (_R, _col, _row, _dir) in enumerate((([[0, 1, 0], [0, 0, 1], [1, 0, 0]], 5, 1, -1), ([[0, -1, 0], [0, 0, 1], [-1, 0, 0]], 9, 3, 1))):   # -X 팔, +X 팔
    _R = np.array(_R, float); _g = Group("10번 묶음 %d" % (_k + 1), s10.parts[3 * _k:3 * _k + 3])
    _h39 = [q for q in s5.parts if q.n == "39프레임"][_k]
    _b = _g.parts[1]   # 칸1 블록: -X 팔에서는 39 칸5, +X 팔에서는 칸9 로 간다
    _sh = merge_shift(Part(_b.n, _R @ _b.R, _R @ _b.p, s11), "p7", _h39, _h39.hole(__import__("asmlib")._item(_h39, "홀면 +y 열%d·줄%d" % (_col, _row), "홀")[0])["id"])
    s11.move_made(_g, _R, pivot=(0, 0, 0), shift=_sh, dir=[_dir, 0, 0], marks="auto")
    for _q in _g.parts[1:]:   # 가운데 p6 은 말없이 들어간다(화살표는 블록마다 2개). 10번 부품 extra 는 건드리지 않는다(10번 증거가 바뀐다)
        _e = s11.kw["moveMade"]["%d:%d" % (_q.step.index, _q.step.parts.index(_q))]
        _e["marks"] = [m for m in _e["marks"] if abs(m[1] - _q.peg("p6")["pos"][1]) > 1]
s11.cam = (-1.12, 1.00, False, None, None, None); s11.camSrc = "fit"

# ── 12 ── 교재 53쪽 12번: 59프레임(9칸=X, 5줄=Z)을 양 팔 10번 묶음의 블록 윗끝 돌기 4개에 얹는다. 링 4개 = 네 모서리(칸1·9 × 줄1·5, pegprobe 위돌기 간격 80×40)
s12 = SKEL[11]; s12.kw.pop("noPart", None)
s12.note = "[교재 12] 59프레임을 양쪽 팔의 블록 위 돌기 4개에 올려 끼워요."
_b = s10.parts   # 11번에서 옮긴 자리: [35, 블록(z90), 블록(z130), 35, 블록(z130), 블록(z90)]
s12.recv("59프레임", np.eye(3), {"홀면 -y 열1·줄1": (_b[1], "p2"), "홀면 -y 열1·줄5": (_b[2], "p2"), "홀면 -y 열9·줄5": (_b[4], "p2"), "홀면 -y 열9·줄1": (_b[5], "p2")})
s12.cam = (-0.99, 0.75, False, None, None, None); s12.camSrc = "fit"

# ── 13 ── 교재 53쪽 13번(창고 2): 37프레임(7칸=X, 3줄=Z)의 칸1·4·7 에 3단블록 3개. 링 6개 = 칸1·4·7 × 줄1·3(mkfit3d P 0.56px). 블록 자세·돌기는 8번과 같다
s13 = SKEL[12]; s13.kw.pop("noPart", None)
s13.note = "[교재 13] 37프레임의 양 끝과 가운데에 3단블록을 1개씩 꽂아요. 십자 홈 돌기는 위쪽이에요."
f13 = s13.place("37프레임", np.eye(3), (0, 2.5, 0))   # 창고 2 새 조립 첫 부품(A4)
for _c in (1, 4, 7):
    s13.attach("3단블록", R_b3, {"p3": (f13, "홀면 +y 열%d·줄1" % _c), "p5": (f13, "홀면 +y 열%d·줄3" % _c)}).extra["skipMates"] = ["3단블록.p4"]   # 책은 블록마다 화살표 2개
s13.cam = (-0.57, 0.70, False, None, None, None); s13.camSrc = "fit"

# ── 14 ── 교재 53쪽 14번: 13번 묶음(창고 2)을 X축 +90° 로 세워 59프레임 팔 끝 줄5 에. 37 7칸=X, 프레임이 안쪽(−Z), 블록이 바깥(+Z), 링 3개 = 59 칸2·5·8 의 줄5(mkfit3d P 1.26px, θ −2.13). 블록의 아래 끝 돌기 = p2
s14 = SKEL[13]; s14.kw.pop("noPart", None)
s14.note = "[교재 14] 13번에서 만든 것을 세워 59프레임 끝 줄에 꽂아요. 블록의 아래 끝 돌기 3개가 판 구멍에 들어가요."
_R14 = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float)   # X축 +90°
_b14 = s13.parts[1]   # 칸1(x=−30) 블록 → 59 칸2
_h59 = s12.parts[0]
_sh14 = merge_shift(Part(_b14.n, _R14 @ _b14.R, _R14 @ _b14.p, s14), "p2", _h59, _h59.hole(__import__("asmlib")._item(_h59, "홀면 +y 열2·줄5", "홀")[0])["id"])
s14.move_made(Group("13번 묶음", list(s13.parts)), _R14, pivot=(0, 0, 0), shift=_sh14, marks="auto")
s14.cam = (-2.13, 0.88, False, None, None, None); s14.camSrc = "fit"

# ── 15 ── 교재 54쪽 15번: 검은 713프레임(13칸=Z, 7칸=X)을 9번·14번 블록의 윗돌기 5개에. 칸1 = 서보 쪽(−Z) → 링 = 칸2(9번 x=±30) 와 칸13(14번 x=−30,0,30). mkfit3d P 1.78px θ −2.15, 판 모서리 투영이 칸1 z=10 과 2px 안에서 맞음
s15 = SKEL[14]; s15.kw.pop("noPart", None)
s15.note = "[교재 15] 713프레임을 서보 앞 블록 2개와 팔 끝 블록 3개의 위 돌기에 올려 끼워요."
_R15 = np.array([[0, 0, -1], [0, 1, 0], [1, 0, 0]], float)   # Y축: 로컬 x(긴 13칸)→+Z, 줄1→+X
s15.recv("713프레임", _R15, {"홀면 -y 열2·줄1": (s8.parts[2], "p2"), "홀면 -y 열2·줄7": (s8.parts[1], "p2"),   # 9번이 세운 8번 블록(윗돌기 p2)
                             "홀면 -y 열13·줄7": (s13.parts[1], "p1"), "홀면 -y 열13·줄4": (s13.parts[2], "p1"), "홀면 -y 열13·줄1": (s13.parts[3], "p1")})   # 14번이 세운 13번 블록(윗돌기 p1)
s15.cam = (-2.15, 0.84, False, None, None, None); s15.camSrc = "fit"

# ── 16 ── 교재 54쪽 16번: 713 윗면 서보 쪽(−Z) 칸3·4 × 양 끝 줄1·줄7 에 리벳 4개, 27프레임(7칸=X, 2줄=Z)을 얹는다. 링 4곳 = 블록 윗돌기(칸2·13 × 줄1·7)로 푼 호모그래피에서 (3.11,0.87)(4.07,0.89)(3.06,6.97)(4.11,6.88)
s16 = SKEL[15]; s16.kw.pop("noPart", None)
s16.note = "[교재 16] 713프레임 위에 리벳 4개를 꽂고 27프레임을 끼워요. 서보 쪽 끝에서 3·4번째 칸의 양 옆 구멍이에요."
_f16 = s15.parts[0]
_rv16 = mv.rivets(s16, _f16, [(3, 1), (4, 1), (3, 7), (4, 7)], face="+y")
mv.plate_on_rivets(s16, "27프레임", np.eye(3), _rv16, [(7, 1), (7, 2), (1, 1), (1, 2)])   # 713 줄1(+X) ↔ 27 칸7, 칸3·4 ↔ 27 줄1·2
s16.cam = (-2.2, 0.86, False, None, None, None); s16.camSrc = "fit"

# ── 17 ── 교재 54쪽 17번: 13·14번 3단블록 3개(x=−30·0·30)의 바깥(+Z) 옆 돌기에. 27프레임(7칸=X, 2줄) = 위(p7)·가운데(p6) 돌기, 빨간 17프레임(7칸 1줄) = 아래(p8) 돌기. 링 9곳 = 칸1·4·7(mkfit3d P 1.64px)
s17 = SKEL[16]; s17.kw.pop("noPart", None)
s17.note = "[교재 17] 팔 끝 블록 3개의 바깥 돌기에 27프레임(위 두 줄)과 빨간 17프레임(아래 한 줄)을 꽂아요."
_bk = s13.parts[1:4]   # 칸1·4·7 블록
_R17 = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float)   # X축 +90°: 프레임 윗면(+y)이 바깥(+Z), 7칸=X
mv.plate_on(s17, "27프레임", _R17, [(b, p, (c, r)) for b, c in zip(_bk, (1, 4, 7)) for p, r in (("p7", 1), ("p6", 2))])
mv.plate_on(s17, "17프레임", _R17, [(b, "p8", "홀면 -y %d" % c) for b, c in zip(_bk, (1, 4, 7))])   # 한 줄 판의 구멍 이름은 칸 번호만
s17.cam = (-0.46, 1.15, False, None, None, None); s17.camSrc = "fit"

# ── 18 ── 교재 54쪽 18번: 눈블록 2개를 17번 27프레임 바깥면(+Z) 윗줄(y 65) 칸3·칸5 에. 17번 돌기가 든 칸1·4·7 사이 빈 구멍. 원판이 바깥(mkfit3d P 2.58px)
s18 = SKEL[17]; s18.kw.pop("noPart", None)
s18.note = "[교재 18] 27프레임 바깥 윗줄의 3번째·5번째 구멍에 눈블록을 1개씩 꽂아요. 동그란 면이 바깥이에요."
_f27 = s17.parts[0]
_R18 = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float)   # 돌기(+y)가 −Z(판 안)로, 원판이 바깥
for _c in (3, 5):
    s18.attach("눈블록", _R18, {"p1": (_f27, "홀면 +y 열%d·줄1" % _c)})
s18.cam = (-0.42, 1.14, False, None, None, None); s18.camSrc = "fit"

# ── 19 ── 교재 54쪽 19번(창고 2 새 조립): 바퀴 2개를 따로 만든다(화살표·링·합치기 없음). 바퀴 1개 = 스프라켓 1 + 캐터필러 14(기본 조립세트 sprocket_wheel, 돌기 밖).
#   두 바퀴 모두 살 면·십자 구멍이 카메라 쪽(+Z), 허브 관은 뒤(−Z) → 세트를 Y축 180°. 오른쪽 바퀴는 조금(0.15rad) 돌아 왼쪽 옆이 보인다. 20·21번: 허브 관이 몸통 쪽.
s19 = SKEL[18]; s19.kw.pop("noPart", None)
s19.note = "[교재 19] 스프라켓 둘레에 캐터필러를 돌기가 밖을 향하게 14개씩 빙 둘러 끼워 바퀴를 2개 만들어요."
for _x, _a in ((-43.0, np.pi), (43.0, np.pi + 0.15)):
    _c = np.array((_x, 40.0, 0.0)); _sp, _lk = s19.sprocket_wheel(_c)
    _Rw = np.array([[np.cos(_a), 0.0, np.sin(_a)], [0.0, 1.0, 0.0], [-np.sin(_a), 0.0, np.cos(_a)]])
    _Rw = np.array([[np.cos(0.12), -np.sin(0.12), 0.0], [np.sin(0.12), np.cos(0.12), 0.0], [0.0, 0.0, 1.0]]) @ _Rw   # 책의 링크·십자 구멍 위상(바퀴 축 둘레 약 7°)
    for _q in [_sp] + _lk: _q.p = _Rw @ (_q.p - _c) + _c; _q.R = _Rw @ _q.R
s19.cam = (0.0, 1.3, False, None, None, None); s19.camSrc = "eye"

# ── 20 ── 교재 54쪽 20번: 18번까지 몸을 긴 축(Z) 둘레 180° 뒤집고(책 "18 뒤집기" — 눈블록은 앞 오른쪽, 빨간 17프레임이 위), 19번 바퀴 1개를 +X 팔 바깥에 축으로 단다.
#   축 구멍 = 앞 끝 리벳 두 개 사이 가운데 줄: 315 칸14·줄2 = 39 칸8·줄2 = 35 칸4·줄2 (세 판이 한 줄). 부시 = 바퀴 바깥 1개 + 315 안쪽 1개.
s20 = SKEL[19]; s20.kw.pop("noPart", None)
s20.note = "[교재 20] 18번까지 만든 몸을 뒤집어요. 축을 팔의 바깥에서 구멍에 끼우고, 바퀴를 축에 끼운 다음 바퀴 바깥과 팔 안쪽에서 부시를 1개씩 끼워요."
_g20 = Group("18번까지", [q for q in A.parts if q.step.index <= 18])
_R20 = np.diag([-1.0, -1.0, 1.0])   # Z축 둘레 180°
s20.move_made(_g20, _R20, pivot=(0, 0, 0), shift=(0, -Group("t", [Part(q.n, _R20 @ q.R, _R20 @ q.p, s20) for q in _g20.parts]).lowest(), 0), hover=0.01, noGuide=True)
s20.kw["bookMark"] = {"type": "flip", "label": "18 뒤집기"}
def _arm_wheel(st, sx, w35, w315, wheel, Rw):   # 팔 하나에 축·바퀴·부시 2개. sx = 팔 방향(+1 = +X, −1 = −X), Rw = 바퀴 세트 회전(허브 관 → 팔 쪽)
    X = np.array([float(sx), 0, 0])
    z = w315.p[2] + 60   # 315 칸14 (가운데 칸8 에서 6칸 앞) = 39 칸8 = 35 칸4
    h35 = w35.hole([h["id"] for h in w35.conn["holes"] if np.allclose(w35.hole(h["id"])["pos"][[1, 2]], (w35.p[1], z), atol=0.6)][0])   # 팔 가운데 줄(y)
    face = h35["pos"] + X * h35["len"] / 2   # 35 바깥 면의 구멍 입구
    sp = wheel[0]; c = face + X * 10.0   # G6: 바퀴 가운데 = 옆판 바깥면 + 10(허브 관 끝 3.5 들어가고 캐터필러 안쪽 끝이 면에 닿음)
    axle = st.attach("축", np.array([[0, -sx, 0], [sx, 0, 0], [0, 0, 1]], float), {"p1": (w35, h35["id"])}, dir=[float(sx), 0, 0], hostPose=True, joinOrder=0.5)   # 재생: 옮긴 19번 바퀴(순서 1)보다 축이 먼저
    out = lambda q: sx * q.p[0] + float(np.abs(q.R)[0] @ np.array(__import__("partlib").get(q.n)["size"], float)) / 2   # 부품의 바깥 끝(팔 방향 좌표)
    st.move_made(Group("19번 바퀴", wheel), Rw, pivot=sp.p.copy(), shift=c - sp.p, dir=[float(sx), 0, 0], recv=(sp,), group="바퀴")
    mv.slide_end(axle, X, out(sp) + 5.5)   # G21: 축 바깥 끝 = 바퀴 바깥 부시(길이 5.5)의 바깥 면
    st.recv("부시", mv.bush_R(-X), {"h1": (axle, "p1")}, dir=[float(-sx), 0, 0], against=w315, joinOrder=2)   # 팔 안쪽
    bout = st.recv("부시", mv.bush_R(X), {"h1": (axle, "p1")}, dir=[float(sx), 0, 0], against=sp, joinOrder=3)   # 바퀴 바깥
    # 결합 전 모습(전부 떨어져 뜬다): 축 안쪽 끝이 35 면에서 10, 바퀴 허브가 축 끝에서 10, 바깥 부시는 캐터필러에서 바퀴 지름만큼
    a, f = sx * axle.p[0], sx * face[0]
    hax = f + 10 - (a - 32.5)
    hwh = hax + (a + 32.5) - (sx * c[0] - 13.5) + 10
    axle.extra["hover"] = float(hax); axle.extra["pegDepth"] = float(f - (a - 32.5))   # 긴 축: 화살표 꼬리 = 안쪽 끝(G21)
    bout.extra["hover"] = float(max(map(out, wheel)) + hwh + __import__("partlib").get("스프라켓")["size"][0] - (sx * bout.p[0] - 2.75))   # 바퀴 뒤에 가려지지 않게 바퀴 지름만큼 바깥
    mm = st.kw["moveMade"]
    for q in wheel:
        e = mm["%d:%d" % (q.step.index, q.step.parts.index(q))]; e["hover"] = float(hwh)
        if q is sp: e["marks"] = [[float(v) for v in (sp.p + X * 2.5)]]   # 받는 쪽 링 = marks − 두께(5)/2 = 바퀴 구멍 중심

_Rw20 = np.array([[0, 0, 1], [0, 1, 0], [-1, 0, 0]], float)   # Y축 +90°: 허브 관이 −X(팔 쪽)
_arm_wheel(s20, 1, s10.parts[0], s3.parts[0], s19.parts[0:15], _Rw20)   # +X 팔의 바깥 판(35)과 안쪽 판(315)

s20.cam = (-0.68, 1.07, False, None, None, None); s20.camSrc = "fit"

# ── 21 ── 교재 55쪽 21번: 20번의 거울쌍. 19번 둘째 바퀴를 −X 팔 바깥에 축으로 단다(축 구멍·부시 자리는 20번과 같음, 몸 자세 그대로).
s21 = SKEL[20]; s21.kw.pop("noPart", None)
s21.note = "[교재 21] 반대쪽 팔에도 축을 바깥에서 끼우고, 남은 바퀴를 축에 끼운 다음 바퀴 바깥과 팔 안쪽에서 부시를 1개씩 끼워요."
# 둘째 바퀴의 19번 비스듬함을 첫 바퀴 19번 자세에 맞춘 뒤 Y축 −90°(허브 관이 +X)
_Rw21 = _Rw20.T @ mv._pose(s19.parts[0])[1] @ s19.parts[15].R.T
_arm_wheel(s21, -1, s10.parts[3], s3.parts[1], s19.parts[15:], _Rw21)
s21.cam = (0.71, 1.19, False, None, None, None); s21.camSrc = "fit"

# ── 22 ── 교재 55쪽 22번: 21번까지 몸을 긴 축(Z) 둘레 180° 뒤집고(책 "21 뒤집기" — 서보모터가 화면 왼쪽) 메인보드를 위 713(15번) 구멍 2곳에 위에서 꽂는다.
#   구멍 = 713 가운데 줄(x=0)의 z 80·100(책 22 초록 링 2, 23·27번 메인보드 모서리). 방향: 버튼 긴 줄(로컬 +z)이 서보모터 쪽(−Z), 핀 소켓·케이블 쪽이 반대(+Z) → Y축 180°
s22 = SKEL[21]; s22.kw.pop("noPart", None)
s22.note = "[교재 22] 21번까지 만든 몸을 뒤집고, 메인보드의 돌기 2개를 위 검은 판 구멍에 꽂아요. 노란 버튼이 서보모터 쪽이에요."
_g22 = Group("21번까지", [q for q in A.parts if q.step.index <= 21])
s22.move_made(_g22, _R20, pivot=(0, 0, 0), shift=(0, -Group("t", [Part(q.n, _R20 @ q.R, _R20 @ q.p, s22) for q in _g22.parts]).lowest(), 0), hover=0.01, noGuide=True)
s22.kw["bookMark"] = {"type": "flip", "label": "21 뒤집기"}
_p713 = s15.parts[0]
def _top(z):   # 위 713 가운데 줄(x=0)의 세로 z 구멍(세계 좌표로 고른다)
    return [h["id"] for h in _p713.conn["holes"] if np.allclose(_p713.hole(h["id"])["pos"][[0, 2]], (0, z), atol=0.6)][0]
s22.attach("메인보드", np.diag([-1.0, 1.0, -1.0]), {"p1": (_p713, _top(100)), "p2": (_p713, _top(80))}, hostPose=True)
s22.cam = (-1.6, 0.71, False, None, None, None); s22.camSrc = "fit"

# ── 23 ── 교재 55쪽 23번: 새 부품 없음. 22번 자세 그대로, 분홍 글 "서보모터 케이블 OUT3에 연결한 다음 전원을 켠다"(케이블은 3D 모델이 없어 만들지 않는다)
s23 = SKEL[22]   # noPart 는 그대로 둔다(부품 없는 번호 = madeNoPart, 검사 "부품이 하나도 없음" 통과)
s23.note = "[교재 23] 서보모터 케이블을 메인보드의 OUT3 에 연결한 다음 전원을 켜요."
s23.kw["madeNoPart"] = True
s23.cam = (-1.6, 0.71, False, None, None, None); s23.camSrc = "fit"

# ── 24 ── 교재 55쪽 24번(창고 2 새 조립): 서보혼 끝 칸1(h1, 둥근 끝의 반대)에 리벳, 17프레임 칸3(h3) ← 리벳, 칸5·6(h5·h6) ← 서보혼 돌기 p3·p4(책 링 3, 화살표 3). 서보혼은 돌기가 위(X축 180°)
s24 = SKEL[23]; s24.kw.pop("noPart", None)
s24.kw["hideMade"] = {str(_j): "앞 창고 부품(책 24번 그림에 없음)" for _j in range(1, 24)}   # 띄움(auto_hover)이 앞 창고 부품을 장애물로 읽지 않게 먼저 숨긴다
s24.note = "[교재 24] 서보혼의 끝 구멍에 리벳을 꽂고, 빨간 17프레임을 리벳과 서보혼 돌기 2개에 위에서 끼워요."
HN24 = s24.place("서보혼", np.diag([1.0, -1.0, -1.0]), (0, 5, 0))   # 창고 2 새 조립 첫 부품(A4)
RV24 = s24.attach("리벳", np.eye(3), {"p1": (HN24, "h1")}, rivet=True, joinOrder=1)
s24.recv("17프레임", np.eye(3), {"h3": (RV24, "p2"), "h5": (HN24, "p3"), "h6": (HN24, "p4")}, joinOrder=2, faceFromHole=True)
s24.cam = (-0.42, 0.75, False, None, None, None); s24.camSrc = "fit"

# ── 25 ── 교재 55쪽 25번(창고 3 새 조립): 검은 25프레임(5칸=X·2줄=Z) 칸1·2 와 칸4·5 에 2단블록 4개를 위에서 꽂는다(책 링 8·화살표 8, 칸3 은 빔).
#   블록은 긴축 X 로 눕혀 아랫돌기 2개가 칸에, 윗돌기 2개가 위, 옆구멍이 ±Z. 가운데 가로 돌기끼리는 끝만 맞닿음(돌기↔돌기, 결합 아님)
s25 = SKEL[24]; s25.kw.pop("noPart", None)
s25.kw["hideMade"] = {str(_j): "앞 창고 부품(책 25번 그림에 없음)" for _j in range(1, 25)}
s25.note = "[교재 25] 검은 25프레임의 양쪽 두 칸에 2단블록 4개를 위에서 끼워요. 가운데 한 칸은 비워 둬요."
FR25 = s25.place("25프레임", np.eye(3), (0, 2.5, 0))   # 창고 3 새 조립 첫 부품(A4)
_R25 = np.array([[1.0, 0, 0], [0, 0, 1], [0, -1, 0]])   # X축 −90°: 돌기면 ±z → ±y
for _a, _b in (("h1", "h3"), ("h2", "h4"), ("h7", "h9"), ("h8", "h10")):
    s25.attach("2단블록", _R25, {"p6": (FR25, _a), "p5": (FR25, _b)})
s25.cam = (-0.41, 0.65, False, None, None, None); s25.camSrc = "fit"

# ── 26 ── 교재 55쪽 26번(창고 2): 25번 묶음에 24번 팔(17프레임+서보혼+리벳)을 옆에서 끼운다. 블록 +X 끝 가로 돌기 2개(앞·뒤 줄) → 17프레임 칸1·칸2.
#   팔 자세: 17 긴축 → 세계 −Z, 서보혼 면(로컬 −y) → 블록 쪽(−X). 책 링 2 + 돌기 링 2, 화살표 2(팔이 +X 에서 다가감)
s26 = SKEL[25]; s26.kw.pop("noPart", None)
s26.note = "[교재 26] 24번에서 만든 팔을 옆에서 끼워요. 블록의 끝 돌기 2개가 빨간 17프레임의 끝 두 구멍에 들어가요."
s26.kw["madeNoPart"] = True
_R26 = np.array([[0.0, 1, 0], [0, 0, -1], [-1, 0, 0]])   # 17 긴축 x → −Z, 로컬 −y → −X
_fr26 = s24.parts[2]
_pg26 = (s25.parts[4], s25.parts[3])   # +X 블록: z=+5, z=−5
_sh26 = -merge_shift(_pg26[0], "p1", Part(_fr26.n, _R26 @ _fr26.R, _R26 @ _fr26.p, s26), "h1")
_tips26 = [[float(v) for v in (g["pos"] + g["dir"] * g["len"] / 2)] for g in (b.peg("p1") for b in _pg26)]   # 안내점 = 받는 돌기 끝(G21)
s26.move_made(Group("24번 팔", list(s24.parts)), _R26, pivot=(0, 0, 0), shift=_sh26, dir=[1, 0, 0], marks={id(_fr26): _tips26}, recv=(_fr26,))
s26.cam = (1.15, 1.05, False, None, None, None); s26.camSrc = "fit"

# ── 27 ── 교재 56쪽 27번(23+26): 26번 팔 묶음을 창고 1 본체의 서보 출력축에 옮기고 8볼트를 바깥(−X)에서 17프레임 끝 구멍(h7)을 지나 서보혼·출력축에 조인다(책 노란 선 1줄).
#   팔 자세: 서보혼(블록 쪽)이 서보 쪽(+X), 17 h7 = 혼 hex = 출력축, 블록 쪽이 뒤(−Z)·위. 올림 40° = 27.jpg 팔 구멍 h1·h2·h7 3점을 몸 5점 카메라(mkfit3d 0.46px)로 푼 값(40~43°)
s27 = SKEL[26]; s27.kw.pop("noPart", None)
s27.note = "[교재 27] 팔의 끝 구멍을 서보모터 축에 맞추고 8볼트를 바깥에서 조여요. 블록이 위쪽으로 비스듬히 올라가게 각도를 맞춰요."
_fr27, _hn27 = s24.parts[2], s24.parts[0]
_R27 = __import__("linkage").rot((1, 0, 0), np.radians(40)) @ np.diag([-1.0, 1.0, -1.0])
_sh27 = -merge_shift(SV6, "p1", Part(_hn27.n, _R27 @ _hn27.R, _R27 @ _hn27.p, s27), "hex")
_g27 = SV6.peg("p1"); _tip27 = [float(v) for v in (_g27["pos"] + _g27["dir"] * _g27["len"] / 2)]   # 안내점 = 출력축 끝(G21)
_h27 = Part(_fr27.n, _R27 @ _fr27.R, _R27 @ _fr27.p + _sh27, s27).hole("h7")
_face27 = _h27["pos"] + np.array((-1.0, 0, 0)) * _h27["len"] / 2   # 17 바깥 면의 h7 입구 — 출력축 끝은 혼 안이라 판 안내점은 따로 잡는다
s27.move_made(Group("26번 팔", list(s24.parts) + list(s25.parts)), _R27, pivot=(0, 0, 0), shift=_sh27, dir=[-1, 0, 0], marks={id(_fr27): [[float(v) for v in _face27]], id(_hn27): [_tip27]}, recv=(_fr27, _hn27))
_bt27 = s27.attach("8볼트", np.array([[0.0, -1, 0], [1, 0, 0], [0, 0, 1]]), {"p1": (_fr27, "h7")}, dir=[-1, 0, 0], joinOrder=2, hostPose=True)   # 돌기(−y) → +X
_pb27 = _bt27.peg("p1")
_bt27.extra["pegDepth"] = float(np.dot(_face27 - _pb27["pos"] - _pb27["dir"] * _pb27["len"] / 2, (-1.0, 0, 0)))   # 긴 볼트: 화살표 꼬리 = 떠 있는 끝(G21)
s27.cam = (-1.63, 0.82, False, None, None, None); s27.camSrc = "fit"

# ── 28 ── 교재 56쪽 28번(창고 2 새 조립): 아래 15프레임(5칸=X 1줄) 칸2·칸5 에 리벳 2개, 위 17프레임(7칸=X 1줄) 칸2·칸5 를 그 리벳에(링·화살표 2). 두 프레임의 칸1 이 같은 쪽(−X, 책의 가까운 끝)
s28 = SKEL[27]; s28.kw.pop("noPart", None)
s28.kw["hideMade"] = {str(_j): "앞 창고 부품(책 28번 그림에 없음)" for _j in range(1, 28)}
s28.note = "[교재 28] 빨간 15프레임의 둘째·다섯째 구멍에 리벳 2개를 꽂고, 빨간 17프레임의 둘째·다섯째 구멍을 그 위에 끼워요."
FR28 = s28.place("15프레임", np.eye(3), (0, 2.5, 0))   # 창고 2 새 조립 첫 부품(A4)
mv.rivet_join(s28, FR28, ["h2", "h5"], "17프레임", np.eye(3), ["h2", "h5"], faceFromHole=True)
s28.cam = (-0.61, 0.81, False, None, None, None); s28.camSrc = "fit"

# ── 29 ── 교재 56쪽 29번(창고 1 + 창고 2 의 28번): 28번 묶음을 +X 쪽에서 가져와 27번 팔의 반대쪽에 단다. 링 3 = 15프레임 칸1 ← 서보 반대편 돌기 p2(출력축 선 위), 17프레임 칸6·칸7 ← 팔 끝 2단블록 2개의 +X 돌기 p2.
#   자세: 묶음 긴축 → 팔 쪽(−Z 에서 위로 40°, 27번 팔과 같은 각), 로컬 +y(17 이 위) → +X(바깥). 15 가 서보 쪽, 17 이 바깥(책: 15 끝이 칸5 에서 끝나는 단이 17 보다 안쪽)
s29 = SKEL[28]; s29.kw.pop("noPart", None)
s29.note = "[교재 29] 28번에서 만든 빨간 막대를 서보모터 반대쪽 축 끝과 팔 끝 블록의 돌기 2개에 끼워요."
s29.kw["madeNoPart"] = True
_fr15, _fr17 = s28.parts[0], s28.parts[3]
_R29 = __import__("linkage").rot((1, 0, 0), np.radians(40)) @ np.array([[0.0, 1, 0], [0, 0, -1], [-1, 0, 0]])   # 긴축 x → (0,sin40,−cos40), 로컬 y → +X
_sh29 = -merge_shift(s25.parts[1], "p2", Part(_fr17.n, _R29 @ _fr17.R, _R29 @ _fr17.p, s29), "h6")   # 블록 돌기가 17 칸6 에 정확히 들어가는 자리(서보 p2 는 15 칸1 에 끝까지 들어가고 끝이 17 입구 면에 닿기만 한다 — join_marks 가 닿기만 한 경계는 안내점으로 치지 않는다)
s29.move_made(Group("28번 묶음", list(s28.parts)), _R29, pivot=(0, 0, 0), shift=_sh29, dir=[1, 0, 0], marks="auto", recv=(_fr15, _fr17))
s29.cam = (1.80, 0.73, False, None, None, None); s29.camSrc = "fit"

# ── 30 ── 교재 56쪽 30번(창고 2 새 조립): 10번과 같은 그림 — 35프레임(5칸=X, 3줄=Z) 양 끝 칸1·칸5 에 3단블록 2개씩, 같은 것 2벌(책에 둘 다, 복사 아님). 링 벌마다 4개 = 칸1·5 × 줄1·3(10번 P 격자와 같은 그림, mkfit3d 0.81px). 둘째 벌은 뒤·오른쪽(−Z 64)
s30 = SKEL[29]; s30.kw.pop("noPart", None)
s30.kw["hideMade"] = {str(_j): "앞 창고 부품(책 30번 그림에 없음)" for _j in range(1, 30)}
s30.note = "[교재 30] 회색 35프레임 양 끝에 3단블록을 1개씩 꽂아요. 똑같은 것을 2개 만들어요. 십자 홈 돌기는 위쪽이에요."
for _k in (1, 2):   # 벌마다 [35프레임, 블록, 블록] 순서 — 31번에서 s30.parts[0:3]·[3:6] 로 묶는다
    f30 = s30.place("35프레임", np.eye(3), (0, 2.5, 0)) if _k == 1 else s30.place_next("35프레임", np.eye(3), "홀면 +y 열1·줄1", f30, "홀면 +y 열1·줄1", (0, 0, -64))
    for _c in (1, 5):
        s30.attach("3단블록", R_b3, {"p3": (f30, "홀면 +y 열%d·줄1" % _c), "p5": (f30, "홀면 +y 열%d·줄3" % _c)}).extra["skipMates"] = ["3단블록.p4"]
s30.cam = (1.03, 0.51, False, None, None, None); s30.camSrc = "fit"

# ── 31 ── 교재 56쪽 31번(창고 2, 앞 번호는 30번만): 30번 두 벌 위에 덮개를 얹는다. 덮개 = 검은 25프레임(5칸×2줄) + 빨간 15프레임(5칸×1줄)을 줄 이웃으로 붙인 5칸×3줄. 블록 윗돌기 6개(블록당 p6·p7·p8)가 덮개 칸1·5 의 줄1~3 구멍에 들어간다(링·화살표 벌마다 6).
#   빨간 줄: 책에서 격자 줄이 그림 왼쪽→오른쪽으로 줄3→줄1 이고(30번 cellmap), 왼쪽 벌은 오른쪽 끝(줄1)·오른쪽 벌은 왼쪽 끝(줄3)이 빨강 — 벌마다 반대쪽
s31 = SKEL[30]; s31.kw.pop("noPart", None)
s31.kw["hideMade"] = {str(_j): "앞 창고 부품(책 31번 그림에 없음)" for _j in range(1, 30)}
s31.note = "[교재 31] 검은 25프레임과 빨간 15프레임을 나란히 붙인 덮개를 블록 윗돌기 6개에 올려 끼워요. 두 벌 모두 똑같이 해요."
for _k, _red in ((0, 1), (1, 3)):   # 벌 번호, 빨강이 덮는 줄(블록 돌기 줄)
    _bk = s30.parts[3 * _k + 1:3 * _k + 3]   # 이 벌의 3단블록 2개(칸1·칸5)
    _pg = {}   # (칸쪽, 줄 순서) → (블록, 돌기 id) — 위돌기 p6·p7·p8 의 세계 위치로 칸·줄을 정한다
    for _b in _bk:
        for _pid in ("p6", "p7", "p8"):
            _pg[(0 if _b.peg(_pid)["pos"][0] < 0 else 1, round(float(_b.peg(_pid)["pos"][2]) * 0.1))] = (_b, _pid)
    _zs = sorted({_z for _, _z in _pg})   # 줄 3개(z 오름차순 = 줄1·2·3)
    _black = [_z for _i, _z in enumerate(_zs) if _i + 1 != _red]
    s31.recv("25프레임", np.eye(3), {"홀면 -y 열%d·줄%d" % (1 + 4 * _c, _r + 1): _pg[(_c, _black[_r])] for _c in (0, 1) for _r in (0, 1)})
    s31.recv("15프레임", np.eye(3), {"h%d" % (1 + 4 * _c): _pg[(_c, _zs[_red - 1])] for _c in (0, 1)})
s31.cam = (1.09, 0.75, False, None, None, None); s31.camSrc = "fit"

# ── 32 ── 교재 56쪽 32번(창고 2, 앞 번호는 30·31번): 59프레임(9칸=X·5줄=Z)이 바닥, 31번 두 벌을 세워 블록 아래 끝 돌기 2개씩 구멍에. 링 4 = 칸1 의 줄1·5(왼쪽 벌), 칸9 의 줄1·5(오른쪽 벌), 화살표 4
#   벌마다 덮개(25+15)가 바깥(−X/+X), 35프레임이 안쪽, 빨간 15프레임 줄이 아래(59 쪽). 왼쪽 벌 = 30번 첫 벌(빨강 줄1 = −z 끝 → p1 이 아래), 오른쪽 벌 = 둘째 벌(빨강 줄3 = +z 끝 → p2 가 아래)
s32 = SKEL[31]; s32.kw.pop("noPart", None)
s32.kw["hideMade"] = {str(_j): "앞 창고 부품(책 32번 그림에 없음)" for _j in range(1, 30)}
s32.note = "[교재 32] 두 덮개 묶음을 세워 59프레임에 꽂아요. 빨간 줄이 판 쪽, 덮개가 바깥쪽이에요. 블록의 아래 끝 돌기 2개씩이 판 구멍에 들어가요."
_Rw32 = [np.array([[0, -1, 0], [0, 0, 1], [-1, 0, 0]], float), np.array([[0, 1, 0], [0, 0, -1], [-1, 0, 0]], float)]   # 로컬 y(덮개 쪽) → 바깥(−X/+X), 빨강 쪽 블록 끝(p1 −z / p2 +z) → 아래, 로컬 x(칸) → −Z
_gw32 = [Group("31번 벌 %d" % (_k + 1), s30.parts[3 * _k:3 * _k + 3] + s31.parts[2 * _k:2 * _k + 2]) for _k in (0, 1)]
# 왼쪽 벌(30번 첫 벌)은 제자리에서 세우고, 59프레임이 그 블록 아래 끝 돌기 p1 두 개(칸1 의 줄1·5)를 받는다. 오른쪽 벌은 세운 뒤 59 칸9 로 옮겨 끼운다
s32.move_made(_gw32[0], _Rw32[0], pivot=(0, 0, 0), shift=(0, -Group("t", [Part(q.n, _Rw32[0] @ q.R, _Rw32[0] @ q.p, s32) for q in _gw32[0].parts]).lowest(), 0), marks="auto", noGuide=True)   # 세운 벌의 가장 낮은 점이 바닥(y=0)에
P59 = s32.recv("59프레임", np.eye(3), {"홀면 +y 열1·줄5": (s30.parts[1], "p1"), "홀면 +y 열1·줄1": (s30.parts[2], "p1")}, hostPose=True)   # 칸1 블록 → 줄5(x → −Z 라서 +Z 쪽), 칸5 블록 → 줄1
_b32 = s30.parts[4]   # 오른쪽 벌 칸1 블록 → 59 칸9 줄5
_sh32 = merge_shift(Part(_b32.n, _Rw32[1] @ _b32.R, _Rw32[1] @ _b32.p, s32), "p2", P59, P59.hole(__import__("asmlib")._item(P59, "홀면 +y 열9·줄5", "홀")[0])["id"])
s32.move_made(_gw32[1], _Rw32[1], pivot=(0, 0, 0), shift=_sh32, marks="auto")
s32.cam = (-0.59, 0.82, False, None, None, None); s32.camSrc = "fit"

# ── 33 ── 교재 57쪽 33번(창고 2, 앞 번호는 30~32번): 32번 두 벌의 윗돌기 2개씩(벌마다 블록 2개의 위 끝 돌기)에 빨간 15프레임을 위에서 수직으로 얹는다. 링 4 = 프레임 양 끝 구멍(h1·h5) ↔ 윗돌기 2개씩, 화살표 4
#   위 끝 돌기: 왼쪽 벌(30번 첫 벌) p2, 오른쪽 벌(둘째 벌) p1 (32번에서 반대 끝 p1/p2 가 아래). 프레임 긴축 = 두 블록을 잇는 방향(Z), 구멍면은 아래(-y)
s33 = SKEL[32]; s33.kw.pop("noPart", None)
s33.note = "[교재 33] 빨간 15프레임을 블록 윗돌기 2개에 위에서 끼워요. 두 벌 모두 똑같이 해요."
import violations as _vi
for _k, _pid in ((0, "p2"), (1, "p1")):
    _bs = s30.parts[3 * _k + 1:3 * _k + 3]
    _tp = []
    for _b in _bs:
        _pp, _rr = _vi._drawn_pose(A, _b, 32)
        _tp.append(Part(_b.n, _rr, _pp, s33).peg(_pid)["pos"])
    _d = np.array(_tp[1], float) - np.array(_tp[0], float); _d[1] = 0; _d /= np.linalg.norm(_d)
    _R33 = np.column_stack([_d, [0, 1, 0], np.cross(_d, [0, 1, 0])])
    s33.recv("15프레임", _R33, {"h1": (_bs[0], _pid), "h5": (_bs[1], _pid)}, hostPose=True)
s33.cam = (2.58, 0.70, False, None, None, None); s33.camSrc = "fit"

# ── 34 ── 교재 57쪽 34번(창고 2, 앞 번호는 30~33번): 카메라 쪽(−Z) 끝 블록(벌마다 s30.parts[3k+2]) 의 3줄 구멍 중 위·아래 h1·h3 에 리벳 2개씩(4개), 그 위에 검은 39프레임(9칸×3줄)을 앞에서 수직으로 맞대어 칸1·칸9 의 줄1·줄3 구멍 4개를 리벳 바깥 돌기에. 링 4, 화살표 4
s34 = SKEL[33]; s34.kw.pop("noPart", None)
s34.kw["hideMade"] = {str(_j): "앞 창고 부품(책 34번 그림에 없음)" for _j in range(1, 30)}   # 새 번호 시작이 아닌 이어짐이라 30~33번만 보인다(32번과 같은 방식)
s34.note = "[교재 34] 앞쪽 끝 블록의 구멍 위·아래에 리벳을 꽂고, 검은 39프레임을 앞에서 맞대어 끼워요."
_R34 = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float)   # 리벳 y(바깥 돌기) → −Z(카메라 쪽 바깥), 안쪽 돌기가 블록 구멍으로
_Rp34 = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float)   # 판 x(칸) → +X, y(홀면 -y 가 리벳 쪽 = +Z), z(줄) → +Y
_rv34 = []
for _b in (s30.parts[2], s30.parts[5]):
    _rv34 += mv.rivets(s34, _b, ["h1", "h3"], R=_R34, hostPose=True)
mv.plate_on_rivets(s34, "39프레임", _Rp34, _rv34, [(1, 3), (1, 1), (9, 1), (9, 3)], face="-y")
s34.cam = (2.66, 1.07, False, None, None, None); s34.camSrc = "fit"

# ── 35 ── 교재 57쪽 35번(창고 2, 앞 번호는 30~34번): 가까운 쪽(+Z) 끝 블록(벌마다 s30.parts[3k+1]) 의 3줄 구멍 h1·h2·h3 전부에 리벳 3개씩(6개), 그 위에 둘째 검은 39프레임을 맞대어 칸1·칸9 × 줄1~3 구멍 6개를 리벳 바깥 돌기에. 링 6, 화살표 6
s35 = SKEL[34]; s35.kw.pop("noPart", None)
s35.kw["hideMade"] = {str(_j): "앞 창고 부품(책 35번 그림에 없음)" for _j in range(1, 30)}   # 34번과 같은 방식(30~34번만 보인다)
s35.note = "[교재 35] 반대쪽(+Z) 끝 블록의 구멍 3개씩에 리벳을 꽂고, 검은 39프레임을 맞대어 끼워요."
_R35 = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float)   # 리벳 y(바깥 돌기) → +Z(가까운 쪽 바깥), 안쪽 돌기가 블록 구멍으로
_Rp35 = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float)   # 판 x(칸) → +X, y(홀면 -y 가 리벳 쪽 = −Z) → +Z, z(줄) → −Y
_rv35 = []
for _b in (s30.parts[1], s30.parts[4]):
    _rv35 += mv.rivets(s35, _b, ["h1", "h2", "h3"], R=_R35, hostPose=True)
mv.plate_on_rivets(s35, "39프레임", _Rp35, _rv35, [(1, 1), (1, 2), (1, 3), (9, 3), (9, 2), (9, 1)], face="-y")
s35.cam = (-0.69, 1.01, False, None, None, None); s35.camSrc = "fit"

# ── 36 ── 교재 57쪽 36번(29+35): 35번 상자(30~35번 묶음 전체)를 29번까지 만든 본체의 팔 끝에 합친다. 팔 끝 25프레임(칸1·2·4·5 × 2줄)의 2단블록 윗돌기 8개가 상자 둘째 39프레임(35번, 리벳 6개 쪽)
#   바깥면 칸3·4·6·7 × 줄1·2(열린 쪽 두 줄)의 구멍 8개에 들어간다(링 8·화살표 8). 상자 바깥면 법선 = 윗돌기 반대(−n), 칸 방향 = −X(책 36 은 열린 쪽이 보이고 37·38 은 회색 59프레임이 몸 쪽(+Z·아래)에서 보임)
s36 = SKEL[35]; s36.kw.pop("noPart", None)
s36.note = "[교재 36] 29번 본체의 팔 끝 블록 윗돌기 8개에 35번 상자의 검은 39프레임 구멍 8개를 끼워요."
s36.kw["madeNoPart"] = True
_bx36 = list(s30.parts) + list(s31.parts) + list(s32.parts) + list(s33.parts) + list(s34.parts) + list(s35.parts)
_f36 = s35.parts[-1]                      # 리벳 6개 쪽 둘째 39프레임
_armb36 = s25.parts[1:5]
_n36 = np.array(_armb36[0].peg("p3")["dir"], float)
_a36 = np.array([-1.0, 0, 0])
_Rd36 = np.column_stack([_a36, -_n36, np.cross(_a36, -_n36)])
_Rg36 = _Rd36 @ _f36.R.T
_hid = lambda c, r: __import__("asmlib")._item(_f36, "홀면 +y 열%d·줄%d" % (c, r), "홀")[0]
_c1, _r1 = 3, 2   # 윗블록 줄(팔 아래쪽) 돌기 p3(x=16.2) ↔ 칸3 줄2, 팔 위쪽 줄 ↔ 줄1
_sh36 = -merge_shift(_armb36[0], "p3", Part(_f36.n, _Rg36 @ _f36.R, _Rg36 @ _f36.p, s36), _hid(_c1, _r1))
s36.move_made(Group("35번 상자", _bx36), _Rg36, pivot=(0, 0, 0), shift=_sh36, dir=[float(v) for v in _n36], marks="auto", recv=(_f36,))
s36.cam = (2.78, 1.65, False, None, None, None); s36.camSrc = "fit"

# ── 37 ── 교재 57쪽 37번: +X 쪽 DC모터 바깥 37프레임(2번) 가운데 구멍 h11 로 축을 바깥에서 넣어 모터 십자 구멍에 물리고, 부시를 옆판 바깥면까지 민다. 링 1(h11 = 7칸의 칸4·3줄의 줄2), 화살표 선 1줄
#   축 깊이(G21): 38번까지 다 끼웠을 때 바깥 끝 = 마지막 부시 바깥 면 (옆판 면 + 부시 + 중간바퀴(안쪽 면 → 허브 오목 바닥) + 부시 2)
import partlib, asmlib
_bl = float(partlib.get("부시")["size"][1])
def _rear_axle(st, sx, fr, motor):   # 뒷바퀴 축 = 옆판 가운데 h11 로 바깥에서 모터 십자 구멍까지 + 부시. sx = 바깥 방향(+1 = +X). 39번 거울쌍에서 다시 쓴다
    X = np.array([float(sx), 0, 0]); h = fr.hole("h11")
    face = sx * float(h["pos"][0]) + float(h["len"]) / 2   # 이 아래 깊이 값들은 바깥 방향(X) 좌표
    end = face + _bl + float(partlib.get("중간바퀴")["size"][1]) / 2 + asmlib.RECESS_FLOOR_Y[("중간바퀴", "h1")] + 2 * _bl
    ax = st.attach("축", np.array([[0, -sx, 0], [sx, 0, 0], [0, 0, 1]], float), {"p1": (fr, "h11")}, dir=[float(sx), 0, 0], hostPose=True, joinOrder=1)
    mv.slide_end(ax, X, end)
    inner = end - float(partlib.get("축")["size"][1])   # 축 안쪽 끝 — 모터 십자 구멍 안(cross ~ cross_back 사이)이어야 물린다
    cr, cb = motor.hole("cross")["pos"], motor.hole("cross_back")["pos"]
    assert np.allclose(cr[[1, 2]], ax.p[[1, 2]], atol=0.1) and sx * cb[0] <= inner < sx * cr[0], (cr, cb, ax.p, inner)
    ax.extra["pegDepth"] = face - inner   # 옆판 바깥면에서 축 안쪽 끝까지(화살표 꼬리 = 안쪽 끝)
    bush = st.recv("부시", mv.bush_R(X), {"h1": (ax, "p1")}, dir=[float(sx), 0, 0], against=fr, hostPose=True, joinOrder=2)
    return ax, bush
s37 = SKEL[36]; s37.kw.pop("noPart", None)
s37.note = "[교재 37] 옆판의 가운데 구멍으로 축을 넣어 DC모터에 꽂고, 부시를 옆판에 닿게 끼워요."
_ax37, _bu37 = _rear_axle(s37, 1, s2.parts[0], s1.parts[1])
s37.cam = (1.03, 1.23, False, None, None, None); s37.camSrc = "fit"

# ── 38 ── 교재 57쪽 38번: 37번 +X 축에 중간바퀴(살 면 바깥, 37번 부시에 닿게) + 바깥 부시 2개(허브 오목 바닥부터). 링 3, 화살표 선 1줄
def _rear_wheel(st, sx, axle, bush):   # 뒷바퀴 = 축 끝에 바퀴 → 부시 → 부시. sx = 바깥 방향(+1 = +X). 40번 거울쌍에서 다시 쓴다
    X = np.array([float(sx), 0, 0])
    wh = mv.on_shaft(st, "중간바퀴", axle, X, R=mv.bush_R(-X), against=bush, hostPose=True, joinOrder=1)   # bush_R(-X): 모델 +y(살·오목 면) → 바깥
    _ws = partlib.get("중간바퀴")["size"]   # 띄움: 축 끝에서 바퀴 반지름만큼 더 바깥(책 38: 축 끝이 바퀴에 안 가려진다). auto_hover 의 최소값(높이+20)으로는 축 끝이 숨는다
    wh.extra["hover"] = float(sx * (axle.p[0] - wh.p[0]) + float(partlib.get("축")["size"][1]) / 2 + _ws[1] / 2 + _ws[0] / 2)
    b1 = mv.on_shaft(st, "부시", axle, X, against=(wh, "h1", "recess"), hostPose=True, joinOrder=2)
    b2 = mv.on_shaft(st, "부시", axle, X, against=b1, hostPose=True, joinOrder=3)
    assert abs(float(b2.p[0] - axle.p[0]) * sx + _bl / 2 - float(partlib.get("축")["size"][1]) / 2) < 0.1, (b2.p, axle.p)   # 바깥 부시 면 = 축 바깥 끝(G21)
s38 = SKEL[37]; s38.kw.pop("noPart", None)
s38.note = "[교재 38] 바퀴를 축에 끼우고, 그 바깥에 부시를 2개 끼워 빠지지 않게 해요."
_rear_wheel(s38, 1, _ax37, _bu37)
s38.cam = (1.02, 1.18, False, None, None, None); s38.camSrc = "fit"

# ── 39 ── 교재 58쪽 39번: 37번의 거울쌍 — -X 쪽 DC모터 바깥 37프레임 h11 에 축과 부시. 링 1, 화살표 선 1줄
s39 = SKEL[38]; s39.kw.pop("noPart", None)
s39.note = "[교재 39] 반대쪽 옆판의 가운데 구멍에도 축을 넣어 DC모터에 꽂고, 부시를 옆판에 닿게 끼워요."
_ax39, _bu39 = _rear_axle(s39, -1, s2.parts[1], s1.parts[2])
s39.cam = (-0.99, 1.18, False, None, None, None); s39.camSrc = "fit"

# ── 40 ── 교재 58쪽 40번: 38번의 거울쌍 — 39번 -X 축에 중간바퀴 + 바깥 부시 2개
s40 = SKEL[39]; s40.kw.pop("noPart", None)
s40.note = "[교재 40] 반대쪽 축에도 바퀴를 끼우고, 그 바깥에 부시를 2개 끼워 빠지지 않게 해요."
_rear_wheel(s40, -1, _ax39, _bu39)
s40.cam = (-0.84, 1.32, False, None, None, None); s40.camSrc = "fit"

# ── 41 ── 교재 58쪽 41번: 새 부품 없음. 분홍 글 "메인보드 왼쪽 / 오른쪽에 DC모터 연결"(케이블은 3D 모델이 없어 만들지 않는다)
s41 = SKEL[40]   # noPart 는 그대로 둔다(23번과 같음)
s41.note = "[교재 41] DC모터 케이블을 메인보드의 왼쪽·오른쪽에 연결해요."
s41.kw["madeNoPart"] = True
s41.cam = (2.42, 0.81, False, None, None, None); s41.camSrc = "fit"

mv.auto_hover(A)   # 기본 셋팅: 결합 전 띄움 거리
import asmlib; asmlib.floor_lift_all(A)   # 기본 셋팅: 모든 번호 바닥 위로(G24)
if str(len(A.steps)) in (A.meta.get("lift") or {}): A.meta["lift"][str(len(A.steps) + 1)] = A.meta["lift"][str(len(A.steps))]   # 완성 화면은 floor_lift_all 이 안 넣는다 — 마지막 번호 값(A11, 38번 뒷바퀴가 바닥 아래 3.7)
A.meta["finalSlot"] = 0   # 완성 화면은 창고 번호를 붙이지 않는다(감독.md 완성 마무리 2)
# 완성 화면: 00.jpg 는 서보 팔이 곧게 서서 적재함이 수평이다(41번까지는 팔이 40° 올라간 자세) → 팔+적재함만 서보 축(27번 8볼트, X축) 둘레로 50° 더 세워 보여 준다
import stepchecks
_bolt = s27.parts[0]; _ax = stepchecks.pose_at(A, _bolt, len(A.steps))[0]; _Rf = asmlib.Rx(50)
for q in [q for q in A.parts if q.step.index in (24, 25, 28, 30, 31, 32, 33, 34, 35) or q is _bolt]:
    _p, _R = stepchecks.pose_at(A, q, len(A.steps))
    q.extra["poseAt"] = {**(q.extra.get("poseAt") or {}), str(len(A.steps) + 1): {"p": asmlib.rnd(_ax + _Rf @ (_p - _ax)), "r": asmlib.R_to_euler(_Rf @ _R)}}
assert abs(float((_Rf @ np.array([0, .6428, -.766]))[1]) - 1) < 1e-3   # 팔 방향(40° 올림)이 수직이 된다
import stepchecks; stepchecks.apply(A, "minidump")

# ── 03 부품 정리(1차) ── 번호별 새로 쓰는 부품(2026-12-13 책 1~41 그림). 합계 = LIST(리모컨 1은 조립에 안 씀)
_NONE = "없음(합치는 단계)"
USED = {1: "713프레임 1, DC모터 2", 2: "37프레임 2", 3: "315프레임 2, 3단블록 4", 4: _NONE, 5: "39프레임 2, 리벳 8",
        6: "713프레임 1, 서보모터 1, 서보고정볼트 2", 7: _NONE, 8: "37프레임 1, 3단블록 2", 9: _NONE, 10: "35프레임 2, 3단블록 4",
        11: _NONE, 12: "59프레임 1", 13: "37프레임 1, 3단블록 3", 14: _NONE, 15: "713프레임 1", 16: "27프레임 1, 리벳 4",
        17: "27프레임 1, 17프레임 1", 18: "눈블록 2", 19: "스프라켓 2, 캐터필러 28", 20: "축 1, 부시 2", 21: "축 1, 부시 2",
        22: "메인보드 1", 23: "없음(서보모터 케이블 OUT3 연결)", 24: "17프레임 1, 서보혼 1, 리벳 1", 25: "25프레임 1, 2단블록 4",
        26: _NONE, 27: "8볼트 1", 28: "17프레임 1, 15프레임 1, 리벳 2", 29: _NONE, 30: "35프레임 2, 3단블록 4",
        31: "25프레임 2, 15프레임 2", 32: "59프레임 1", 33: "15프레임 2", 34: "39프레임 1, 리벳 4", 35: "39프레임 1, 리벳 6",
        36: _NONE, 37: "축 1, 부시 1", 38: "중간바퀴 1, 부시 2", 39: "축 1, 부시 1", 40: "중간바퀴 1, 부시 2",
        41: "없음(메인보드 왼쪽·오른쪽에 DC모터 케이블 연결)"}
for _i, _u in USED.items():
    A.steps[_i - 1].note = A.steps[_i - 1].note.split("\n▣ 사용 부품:")[0] + "\n▣ 사용 부품: " + _u

# ── 04 창고 정리(1차) ── 번호별 창고, 그 번호 책 그림에 보이는 앞 번호
_R = lambda a, b: list(range(a, b + 1))
_SLOT = {**{n: 1 for n in _R(1, 41)}, 3: 2, 6: 2, 8: 2, 10: 2, 13: 2, 19: 2, 24: 2, 25: 3, 26: 2, 28: 2, **{n: 2 for n in _R(30, 35)}}
_HIST = {3: "창고 2에서 새로 조립", 4: "창고 2의 3번을 창고 1로 불러와 합침", 5: "창고 1에서 이어서 조립", 6: "창고 2에서 새로 조립",
         7: "창고 2의 6번을 창고 1로 불러와 합침", 8: "창고 2에서 새로 조립", 9: "창고 2의 8번을 창고 1로 불러와 합침",
         10: "창고 2에서 새로 조립(2개)", 11: "창고 2의 10번을 창고 1로 불러와 합침", 12: "창고 1에서 이어서 조립", 13: "창고 2에서 새로 조립",
         14: "창고 2의 13번을 창고 1로 불러와 합침", 15: "창고 1에서 이어서 조립", 19: "창고 2에서 새로 조립(바퀴 2개)", 20: "창고 1에서 18번을 불러와 뒤집어 조립",
         24: "창고 2에서 새로 조립", 25: "창고 3에서 새로 조립", 26: "창고 3의 25번을 창고 2로 불러와 24번과 합침",
         27: "창고 1의 23번에 창고 2의 26번을 불러와 합침", 28: "창고 2에서 새로 조립", 29: "창고 2의 28번을 창고 1로 불러와 합침",
         30: "창고 2에서 새로 조립(2개)", 36: "창고 1의 29번에 창고 2의 35번을 불러와 합침"}
_SEE = {**{n: _R(1, n - 1) for n in _R(1, 41)}, 3: [], 6: [], 8: [], 10: [], 13: [], 19: [], 24: [], 25: [], 26: [24, 25], 28: [],
        30: [], 31: [30], 32: [30, 31], 33: _R(30, 32), 34: _R(30, 33), 35: _R(30, 34)}
for _k, _s in enumerate(A.steps, 1):
    _s.kw["slot"] = _SLOT[_k]
    if _k in _HIST: _s.kw["history"] = _HIST[_k]
    _hide = {str(_j): "앞 창고 부품(책 %d번 그림에 없음)" % _k for _j in _R(1, _k - 1) if _j not in _SEE[_k]}
    if _hide: _s.kw["hideMade"] = _hide
    _show = [_j for _j in _SEE[_k] if _SLOT[_j] != _SLOT[_k]]
    if _show: _s.kw["showMade"] = _show

s20.kw["hideMade"] = {**s20.kw.get("hideMade", {}), **{"19:%d" % s19.parts.index(q): "둘째 바퀴(21번에서 씀)" for q in s19.parts[15:]}}

# ── 부품 체크 ── (_mates_table.py·_cellcmp.py 는 이 줄 앞까지만 실행한다)
# 케이블(교재 55쪽 23번 서보 → OUT3 · 58쪽 41번 DC모터 좌우)과 완성 화면 모드 불(59쪽 11번 모드 = 1·2·3번)
import cubo_finish as _cfn
_cfn.connect(A, {23: {"servo": "3"}, 41: {"servo": "3", "motors": True}}, (1, 2, 3))
A.save_links()                                    # 이번 빌드의 잠금 기록 저장(수정 지시가 있는 빌드는 갱신하지 않는다)
A.check_fixes()                                   # 적용되지 않은 수정 지시가 있으면 경고(번호가 밀렸거나 오타)
A.report = lambda: [print("경고:", w) for w in A.warn]
if __name__ == "__main__":
    steps = export_steps(A)
    json.dump({"steps": steps}, open("minidump_asm.json", "w", encoding="utf-8"), ensure_ascii=False)
    open("minidump_entry.js", "w", encoding="utf-8").write(js_entry(A))
    print(len(steps), "단계,", len(A.parts), "부품", "경고", len(A.warn))
