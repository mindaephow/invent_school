# EQ로봇 키즈 1권 "의자 (18년8월~)"(조립도 PDF 4쪽: 2·3쪽 1~6단계, 4쪽 사용부품 목록) — 큐보 조립 도구(asmlib)를 EQ 브랜드로 쓴 첫 조립도.
# EQ 결합: 브릭 돌기(r2, 길이 3.5)가 판 구멍(두께 3.5)·브릭 관통 구멍(r2.1)에 들어간다. 리벳 없음.
# 교재 LIST: 2×5 프레임 2, 3단브릭 2, 4단브릭 4, 5단브릭 1, 2×3 T자 프레임 2
# 1~4번은 의자를 눕혀서(판이 바닥) 만들고, 5번에서 둘째 벌(창고 2)을 뒤집어 얹은 뒤 통째로 세운다(위 = 눕힌 좌표 −z).
import os as _o, sys as _s  # asmpath bootstrap: 조립도 폴더에서 도구 폴더를 찾는다
_d = _o.path.dirname(_o.path.abspath(__file__))
while not _o.path.exists(_o.path.join(_d, 'asmlib.py')) and _o.path.dirname(_d) != _d: _d = _o.path.dirname(_d)
_s.path.insert(0, _d)
import json, sys
import numpy as np
from asmlib import *

A = Asm("eqkids-1-eqkchair", "의자 (18년8월~)", "의자 조립도 PDF 2~3쪽 · 의자 (1~6단계)", camera={"target": [0, 28, 0], "radius": 240, "theta": 0.49, "phi": 1.05},
        brand="EQ로봇 키즈", listNote="", guideMode="mates")
RELOCK = "--relock" in sys.argv
if not RELOCK: A.load_fixes("eqkchair_fixes.json")
A.load_links("eqkchair_links.json", relock=RELOCK)
I = np.eye(3)
BOOK_LIE = (-0.59, 1.06, False, None, None, None)     # 1~4번 책 사진 시점(눕힌 판): 사진 모서리 기울기로 계산한 추정
BOOK_STAND = (0.49, 1.05, False, None, None, None)    # 5·6번 책 사진 시점(세운 의자): 같은 방법, 추정

def side(step, base_slot_plate):
    """판 + 3단브릭(뒤쪽 줄) — 1번과 4번이 같은 모양"""
    PL = step.place("2×5 프레임", I, (0, 1.75, 0))
    B3 = step.attach("3단브릭", I, {"p4": (PL, "h2"), "p5": (PL, "h3"), "p6": (PL, "h4")}, hover=30)
    return PL, B3

def arms(step, PL):
    """4단브릭 2개를 판 양 끝에 앞(+z)으로 뻗게 — 돌기 2개씩 판 구멍에"""
    L = step.attach("4단브릭", Ry(90), {"p8": (PL, "h1"), "p7": (PL, "h6")}, hover=30)
    R = step.attach("4단브릭", Ry(90), {"p8": (PL, "h5"), "p7": (PL, "h10")}, hover=30)
    return L, R

# ── 1 ──
s1 = A.step("[교재 1] 파랑 판 뒤쪽 줄 가운데에 3단브릭의 돌기 3개를 끼웁니다.")
s1.kw["slot"] = 1; s1.kw["history"] = "창고 1에서 조립 → 그룹 1"
PA, B3A = side(s1, None)

# ── 2 ──
s2 = A.step("[교재 2] 4단브릭 2개를 판 양 끝에 앞으로 뻗게 끼웁니다.")
s2.kw["slot"] = 1
L4A, R4A = arms(s2, PA)

# ── 3 ──
s3 = A.step("[교재 3] 5단브릭을 구멍이 위아래로 가게 돌려, 아래 브릭들의 돌기 5개에 얹습니다.")
s3.kw["slot"] = 1
B5 = s3.recv("5단브릭", Rx(90), {"h1": (L4A, "p4"), "h3": (B3A, "p1"), "h5": (B3A, "p2"), "h7": (B3A, "p3"), "h9": (R4A, "p4")}, hover=35)

# ── 4 ──
s4 = A.step("[교재 4] 새 파랑 판에 3단브릭과 4단브릭 2개를 같은 모양으로 한 벌 더 만듭니다.")
s4.kw["slot"] = 2; s4.kw["history"] = "창고 2에서 조립 → 그룹 2"
s4.kw["hideMade"] = {"1": "그룹 1", "2": "그룹 1", "3": "그룹 1"}
PB, B3B = side(s4, None)
L4B, R4B = arms(s4, PB)

# ── 5 ──
s5 = A.step("[교재 5] 둘째 벌을 뒤집어 5단브릭 구멍에 돌기를 맞춰 덮고, 다리가 아래로 가게 세웁니다.")
s5.kw["slot"] = 1; s5.kw["history"] = "창고 2에서 불러와서 그룹 1에 합침"
STAND, S = Rx(90), np.array([0.0, 38.9, -22.65])     # 38.9 = 4단브릭 다리 끝, 22.65 = 두 판 사이 가운데
FLIP = Rz(180)
s5.move_made(A.group("그룹 1", [PA, B3A, L4A, R4A, B5]), STAND, pivot=(0, 0, 0), shift=S, hover=0.01, group="그룹 1", noGuide=True)
s5.move_made(A.group("그룹 2", [PB, B3B, L4B, R4B]), STAND @ FLIP, pivot=(0, 0, 0), shift=STAND @ np.array([0.0, 45.4, 0.0]) + S, dir=(0, 0, 1), hover=40, group="그룹 2", marks="auto")   # 45.4 = 뒤집은 판이 5단브릭 위층에 앉는 높이(판 1.75 + 12.8×3 + 1.75×3)

# ── 6 ──
s6 = A.step("[교재 6] 2×3 T자 프레임 2개를 윗면 양쪽에 얹어 5단브릭 돌기에 끼웁니다.")
s6.kw["slot"] = 1
TL = s6.recv("2×3 T자 프레임", Ry(-90), {"h5": (B5, "p6"), "h2": (B5, "p7")}, hover=30)
TR = s6.recv("2×3 T자 프레임", Ry(90), {"h5": (B5, "p10"), "h2": (B5, "p9")}, hover=30)

import stepchecks; stepchecks.apply(A, "eqkchair")
USED = {1: "2×5 프레임 1, 3단브릭 1", 2: "4단브릭 2", 3: "5단브릭 1", 4: "2×5 프레임 1, 3단브릭 1, 4단브릭 2", 5: "없음(합치는 단계)", 6: "2×3 T자 프레임 2"}
for _i, _u in USED.items():
    _pp = A.steps[_i - 1].note.split("\n▣ 사용 부품:")
    _tail = ("\n" + _pp[1].split("\n", 1)[1]) if len(_pp) > 1 and "\n" in _pp[1] else ""
    A.steps[_i - 1].note = _pp[0] + "\n▣ 사용 부품: " + _u + _tail
for _k, _s in enumerate(A.steps, 1): _s.cam = BOOK_LIE if _k <= 4 else BOOK_STAND; _s.camSrc = "eye"

A.save_links()
A.check_fixes()
A.report = lambda: [print("경고:", w) for w in A.warn]
if __name__ == "__main__":
    steps = export_steps(A)
    json.dump({"steps": steps}, open("eqkchair_asm.json", "w", encoding="utf-8"), ensure_ascii=False)
    open("eqkchair_entry.js", "w", encoding="utf-8").write(js_entry(A))
    print(len(steps), "단계,", len(A.parts), "부품", "경고", len(A.warn))
