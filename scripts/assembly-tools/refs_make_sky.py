# 스카이 로보 전용 사본 — refs_make.py 에서 갈라냈다(2026-12-20). 원본(큐보) 수정은 자동으로 들어오지 않는다.
# 분류 ② 결합 방식 의존 — 미적용(큐보 값·큐보 결합 방식 그대로라 스카이 판정으로 믿지 말 것): 교재 쪽 번호·자르기 표, 저장 경로 pages/cubo<권>, 임시 파일 prefix 'cubo' — 스카이 교재 표 없음.
# 교재 참고 그림 만들기: 조립도 한 차시의 교재 쪽에서 "완성품 사진"과 단계마다 그림 한 장씩을 잘라 refs/<이름>/ 에 저장한다.
#   python refs_make_sky.py kidknight          (교재 쪽 이미지는 tempfile 폴더의 cubo<권>_p<쪽>.jpg — textbook_view_sky.py 가 쓰는 것과 같은 이름, 없으면 PDF 에서 렌더하거나 서버에서 받는다)
# 만든 것: refs/<이름>/NN.jpg(단계 N 그림, 00 = 교재 맨 앞 완성품 사진), 단계에 따라 NN_k.jpg(돌리거나 확대해서 칸을 센 그림), refs/<이름>/index.json(단계·번호·설명).
# ※ 이 스크립트를 다시 돌리면 refs/<이름>/ 의 격자 그림(NN_2.jpg, refs_grid_sky.py 로 그린 것)과 index.json 의 그 줄이 사라진다 — 다시 돌린 뒤 refs_grid_sky.py 로 격자를 다시 그린다.
# 조립도를 만들 때 앞뒤·정면·뒷면이 헷갈리면 먼저 00.jpg(완성품)와 그 단계 그림을 다시 본다(관리자 지시 2026-10-06).
# 같은 그림을 화면(조립 순서 목록, 관리자 전용)에 올리는 것은 refs_upload_sky.js 설명 참고 — 표 ivs_assembly_refs(supabase/assembly_refs.sql).
import asmpath  # 조립도 파일 자리(스카이로보/조립도/<권>/<이름>/) 연결
import sys, os, json, tempfile, urllib.request
import cv2, numpy as np

K = 2524 / 1430.0   # 교재 쪽 그림(가로 2524px)과 눈으로 읽은 1430px 판의 비율
COL = {"L": (75, 705), "R": (720, 1355)}
ROW = {1: (200, 752), 2: (765, 1313), 3: (1328, 1880)}
def box(c, r): return (COL[c][0], ROW[r][0], COL[c][1], ROW[r][1])
COL3 = {"L": (98, 712), "R": (720, 1338)}; ROW3 = {1: (300, 786), 2: (830, 1316), 3: (1360, 1846)}   # 3권 조향자동차 쪽 틀(그림 6칸의 오렌지 테두리 안쪽, 번호가 잘리지 않게)
def box3(c, r): return (COL3[c][0], ROW3[r][0], COL3[c][1], ROW3[r][1])
def box5(c, r): x = {"L": (95, 716), "R": (716, 1340)}[c]; y = {1: (276, 762), 2: (805, 1292), 3: (1334, 1820)}[r]; return (x[0], y[0], x[1], y[1])   # 3권 미니덤프 쪽 틀
def sh(b, dy): return (b[0], b[1] + dy, b[2], b[3] + dy)
GRID = [("L", 1), ("R", 1), ("L", 2), ("R", 2), ("L", 3), ("R", 3)]   # 쪽마다 그림 6칸(왼쪽→오른쪽, 위→아래)

# 차시 정의: 쪽 → [(단계 번호(0=완성품, 99=완성), 상자(1430px 판 좌표), 설명)]
def box10(c, r): x = {"L": (100, 705), "R": (718, 1323)}[c]; y = {1: (278, 748), 2: (806, 1278), 3: (1335, 1807)}[r]; return (x[0], y[0], x[1], y[1])   # 3권 오토투석기 쪽 틀
def _dd(x0, y0, x1, y1): f = 1430 / 1684.0; return (x0 * f, y0 * f, x1 * f, y1 * f)   # 1684px 로 본 쪽 그림 좌표 → 1430px 판 좌표(스카이 1권 로봇)
def _skyrob(cols, rows, c, r): return _dd(cols[c][0], rows[r][0], cols[c][1], rows[r][1])
_R14 = ({"L": (185, 825), "R": (880, 1545)}, {1: (185, 755), 2: (825, 1415), 3: (1475, 2012)})
_R15 = ({"L": (165, 815), "R": (835, 1510)}, {1: (185, 765), 2: (830, 1395), 3: (1475, 2030)})
_R16 = ({"L": (185, 800), "R": (880, 1530)}, {1: (185, 745), 2: (830, 1370), 3: (1475, 2030)})
_R17 = ({"L": (160, 830), "R": (850, 1510)}, {1: (185, 745), 2: (830, 1390), 3: (1480, 2015)})
BOOKS = {
    "sky02horse": {   # 스카이 로보 1권 2차시 말 PDF 12쪽 — 한 쪽에 1~6번(2열×3줄). 완성품 사진이 따로 없어 0번 = 6번 그림의 모델 부분, 99(완성)는 없다
        "volume": 1, "prefix": "sky",
        "pages": {
            12: [(0, _dd(905, 1603, 1480, 2000), "교재 12쪽 6번 그림의 모델 부분(별도 완성품 사진 없음) — 말(왼쪽 위 노랑 머리·파랑 굴절 프레임 목·앞다리, 검정 3X7 몸통, 4단 블록 다리 넷), 앞뒤·방향은 여기서 확인"),
                 (1, _dd(190, 420, 830, 912), ""), (2, _dd(885, 420, 1487, 912), ""), (3, _dd(190, 970, 830, 1460), ""), (4, _dd(885, 970, 1487, 1460), ""), (5, _dd(190, 1520, 830, 2010), ""), (6, _dd(885, 1520, 1487, 2010), "")],
        },
        "extra": [],
    },
    "sky02robot": {   # 스카이 로보 1권 2차시 로봇 PDF 13~17쪽 — 13쪽 완성품 + 1·2번, 14~16쪽 6칸씩(3~20번), 17쪽 21~24번 + 25(완성)
        "volume": 1, "prefix": "sky",
        "pages": {
            13: [(0, _dd(460, 505, 1110, 1295), "교재 13쪽 완성품 사진 — 로봇(사람 모양: 머리 노랑 V, 파랑 1X13 두 팔 위로, 흰 2열 팔 둘 옆으로, 다리 둘·검정 발판), 앞뒤·방향은 여기서 확인"), (1, _dd(195, 1528, 802, 2010), ""), (2, _dd(890, 1528, 1495, 2010), "")],
            14: [(3 + i, _skyrob(*_R14, *g), "") for i, g in enumerate(GRID)],
            15: [(9 + i, _skyrob(*_R15, *g), "") for i, g in enumerate(GRID)],
            16: [(15 + i, _skyrob(*_R16, *g), "") for i, g in enumerate(GRID)],
            17: [(21, _skyrob(*_R17, "L", 1), ""), (22, _skyrob(*_R17, "R", 1), ""), (23, _skyrob(*_R17, "L", 2), ""), (24, _skyrob(*_R17, "R", 2), ""), (99, _skyrob(*_R17, "L", 3), "완성 (책 25번 ※ 완성)")],
        },
        "extra": [],
    },
    "sky05": {   # 스카이 로보 1권 5차시 로켓카 PDF 47~51쪽 — 47쪽 완성품 + 1·2번, 48~50쪽 6칸씩(3~20번), 51쪽 21~25번 + 26(리모컨 모드 안내, 99 로 둠 — 추정)
        "volume": 1, "prefix": "sky",
        "pages": {
            47: [(0, _dd(400, 520, 1200, 1290), "교재 47쪽 완성품 사진 — 로켓카(앞 검정 3X9 판·주황 둥근 프레임, 파랑 1X9 날개 둘, 큰 바퀴 둘, 가운데 메인보드·빨강 검정 전선), 앞뒤·방향은 여기서 확인"), (1, _dd(195, 1475, 800, 2010), ""), (2, _dd(890, 1475, 1495, 2010), "")],
            48: [(3 + i, _dd(*b), "") for i, b in enumerate([(185, 185, 800, 735), (880, 185, 1510, 735), (185, 825, 820, 1365), (880, 825, 1510, 1365), (185, 1480, 810, 2015), (880, 1480, 1550, 2015)])],
            49: [(9 + i, _dd(*b), "") for i, b in enumerate([(190, 185, 810, 735), (885, 185, 1500, 735), (190, 825, 810, 1415), (885, 825, 1515, 1380), (190, 1480, 830, 2030), (885, 1480, 1525, 2030)])],
            50: [(15 + i, _dd(*b), "") for i, b in enumerate([(165, 185, 800, 745), (865, 185, 1495, 745), (185, 825, 800, 1365), (880, 825, 1495, 1365), (185, 1480, 800, 2015), (880, 1480, 1510, 2015)])],
            51: [(21, _dd(190, 185, 820, 735), ""), (22, _dd(875, 185, 1500, 745), ""), (23, _dd(190, 825, 810, 1365), ""), (24, _dd(880, 825, 1515, 1385), ""), (25, _dd(190, 1480, 855, 2045), "교재 25번 ※ 완성(메인보드를 얹은 완성 그림)"), (99, _dd(880, 1480, 1500, 2015), "책 26번 리모컨 모드 — L-M·R-M 연결 안내(조립 단계 아님, 추정으로 99 에 둠)")],
        },
        "extra": [],
    },
    "autocatapult": {   # 3권 10차시 오토투석기 93~101쪽 — 93쪽 완성품 + 1·2번, 94~100쪽 6칸씩(3~44번), 101쪽 45~47 + 완성
        "volume": 3,
        "pages": {
            93: [(0, (95, 495, 868, 1325), "교재 93쪽 완성품 사진 — 오토투석기(투석 팔·메인보드·큰 바퀴 둘·앞/뒤 작은 바퀴), 앞뒤·위 방향은 여기서 확인"), (1, box10("L", 3), ""), (2, box10("R", 3), "")],
            **{94 + p: [(3 + 6 * p + i, box10(*g), "") for i, g in enumerate(GRID)] for p in range(7)},
            101: [(45, box10("L", 1), ""), (46, box10("R", 1), ""), (47, box10("L", 2), ""), (99, box10("R", 2), "완성")],
        },
        "extra": [],
    },
    "gripper": {   # 3권 9차시 집게로봇 83~90쪽 — 83쪽 완성품 + 1·2번, 84~89쪽 6칸씩(3~38번), 90쪽 39·40 + 완성
        "volume": 3,
        "pages": {
            83: [(0, (90, 640, 860, 1360), "교재 83쪽 완성품 사진 — 집게로봇(앞 두 팔 집게, 뒤 메인보드, 큰 바퀴), 앞뒤·위 방향은 여기서 확인"), (1, box5("L", 3), ""), (2, box5("R", 3), "")],
            **{84 + p: [(3 + 6 * p + i, box5(*g), "") for i, g in enumerate(GRID)] for p in range(6)},
            90: [(39, box5("L", 1), ""), (40, box5("R", 1), ""), (99, box5("L", 2), "완성")],
        },
        "extra": [],
    },
    "minidump": {   # 3권 5차시 미니덤프 51~58쪽 — 51쪽 완성품 + 1·2번, 52~57쪽 6칸씩(3~38번), 58쪽 39~41 + 완성
        "volume": 3,
        "pages": {
            51: [(0, (360, 540, 1330, 1290), "교재 51쪽 완성품 사진"), (1, box5("L", 3), ""), (2, box5("R", 3), "")],
            **{52 + p: [(3 + 6 * p + i, box5(*g), "") for i, g in enumerate(GRID)] for p in range(6)},
            58: [(39, box5("L", 1), ""), (40, box5("R", 1), ""), (41, box5("L", 2), ""), (99, box5("R", 2), "완성")],
        },
        "extra": [],
    },
    "bighand": {   # 3권 8차시 빅핸드 74~80쪽 — 74쪽 완성품 + 1·2번, 75~79쪽 6칸씩(3~32번), 80쪽 33~35 + 완성
        "volume": 3,
        "pages": {
            74: [(0, (370, 553, 1290, 1350), "교재 74쪽 완성품 사진 — 빅핸드(손가락 셋이 V자로 벌어진 쪽이 앞 추정, 메인보드·터치센서 쪽이 뒤 추정), 앞뒤·위 방향은 여기서 확인"), (1, box5("L", 3), ""), (2, box5("R", 3), "")],
            **{75 + p: [(3 + 6 * p + i, box5(*g), "") for i, g in enumerate(GRID)] for p in range(5)},
            80: [(33, box5("L", 1), ""), (34, box5("R", 1), ""), (35, box5("L", 2), ""), (99, box5("R", 2), "완성")],
        },
        "extra": [],
    },
    "crossbowbot": {   # 3권 7차시 석궁봇 62~70쪽 — 62쪽 완성품 + 1·2번, 63~69쪽 6칸씩(3~44번), 70쪽 45 + 완성
        "volume": 3,
        "pages": {
            62: [(0, (425, 540, 1200, 1320), "교재 62쪽 완성품 사진 — 석궁봇(뒤 메인보드·큰 바퀴 둘, 위 석궁 활과 고무줄, 앞 작은 바퀴), 앞뒤·위 방향은 여기서 확인"), (1, box5("L", 3), ""), (2, box5("R", 3), "")],
            **{63 + p: [(3 + 6 * p + i, box5(*g), "") for i, g in enumerate(GRID)] for p in range(6)},
            69: [(39 + i, sh(box5(*g), 20), "") for i, g in enumerate(GRID)],   # 69쪽 틀이 20px 아래
            70: [(45, sh(box5("L", 1), -12), ""), (99, sh(box5("R", 1), -12), "완성"), (46, sh(box5("L", 2), -12), "교재 70쪽 번호 없는 '발사체 만들기' 칸")],
        },
        "extra": [],
    },
    "formula1": {
        "volume": 1,
        "pages": {
            110: [(0, (130, 490, 1020, 1300), "교재 110쪽 맨 앞 완성품 사진 — 앞·뒤·바퀴·날개 방향은 여기서 확인"), (1, (78, 1324, 706, 1870), ""), (2, (721, 1324, 1355, 1870), "")],
            111: [(3 + i, box(*g), "") for i, g in enumerate(GRID)],
            112: [(9 + i, box(*g), "") for i, g in enumerate(GRID)],
            113: [(15 + i, box(*g), "") for i, g in enumerate(GRID)],
            114: [(21 + i, box(*g), "") for i, g in enumerate(GRID)],
            115: [(27 + i, box(*g), "") for i, g in enumerate(GRID)],
            116: [(33, box("L", 1), ""), (99, box("R", 1), "완성")],
        },
        "extra": [],
    },
    "autogun": {   # 1권 7차시 오토건 64~69쪽(1430px 판 좌표) — 64쪽 맨 앞 완성품 사진 + 1·2번, 65~69쪽 6칸씩(3~32번)
        "volume": 1,
        "pages": {
            64: [(0, (60, 640, 980, 1270), "교재 64쪽 맨 앞 완성품 사진 — 오토건(긴 총신이 왼쪽 앞, 받침 위 모터·기어, 위 큰 기어와 고무줄), 앞뒤·위 방향은 여기서 확인"), (1, (78, 1324, 706, 1870), ""), (2, (721, 1324, 1355, 1870), "")],
            65: [(3 + i, box(*g), "") for i, g in enumerate(GRID)],
            66: [(9 + i, box(*g), "") for i, g in enumerate(GRID)],
            67: [(15 + i, box(*g), "") for i, g in enumerate(GRID)],
            68: [(21 + i, box(*g), "") for i, g in enumerate(GRID)],
            69: [(27 + i, box(*g), "") for i, g in enumerate(GRID)],
        },
        "extra": [],
    },
    "speedbike": {
        "volume": 2,
        "pages": {
            13: [(0, (330, 500, 1290, 1300), "교재 13쪽 맨 앞 완성품 사진 — 앞(바퀴 1개 쪽이 앞, 캐터필러 쪽이 뒤), 메인보드·ㄷ자 손잡이 방향은 여기서 확인"), (1, (75, 1330, 705, 1888), ""), (2, (720, 1330, 1355, 1888), "")],
            14: [(3 + i, box(*g), "") for i, g in enumerate(GRID)],
            15: [(9 + i, box(*g), "") for i, g in enumerate(GRID)],
            16: [(15 + i, box(*g), "") for i, g in enumerate(GRID)],
            17: [(21 + i, box(*g), "") for i, g in enumerate(GRID)],
            18: [(27 + i, box(*g), "") for i, g in enumerate(GRID)],
            19: [(33, box("L", 1), ""), (34, box("R", 1), ""), (35, box("L", 2), ""), (36, box("R", 2), ""), (37, box("L", 3), ""), (99, box("R", 3), "완성")],
        },
        "extra": [],
    },
    "hammerbattle": {
        "volume": 3,
        "pages": {
            33: [(0, (215, 495, 970, 1335), "교재 33쪽 맨 앞 완성품 사진 — 해머 배틀로봇(앞 경사 판, 뒤 위 서보모터에 달린 긴 해머 팔과 큰 바퀴, 큰 바퀴 둘), 앞뒤·위 방향은 여기서 확인"), (1, (105, 1345, 712, 1812), ""), (2, (725, 1345, 1325, 1812), "")],
            34: [(3 + i, box3(*g), "") for i, g in enumerate(GRID)],
            35: [(9 + i, box3(*g), "") for i, g in enumerate(GRID)],
            36: [(15 + i, box3(*g), "") for i, g in enumerate(GRID)],
            37: [(21 + i, box3(*g), "") for i, g in enumerate(GRID)],
            38: [(27 + i, box3(*g), "") for i, g in enumerate(GRID)],
            39: [(33, box3("L", 1), ""), (34, box3("R", 1), ""), (35, box3("L", 2), ""), (36, box3("R", 2), ""), (37, box3("L", 3), ""), (99, box3("R", 3), "완성")],
        },
        "extra": [],
    },
    "steercar": {
        "volume": 3,
        "pages": {
            22: [(0, (95, 640, 945, 1340), "교재 22쪽 맨 앞 완성품 사진 — 앞뒤(LED센서 달린 앞 판이 앞, 큰 바퀴 넷, 뒤 위 메인보드), 기둥·프레임 방향은 여기서 확인"), (1, (105, 1350, 715, 1830), ""), (2, (725, 1350, 1340, 1830), "")],
            23: [(3 + i, box3(*g), "") for i, g in enumerate(GRID)],
            24: [(9 + i, box3(*g), "") for i, g in enumerate(GRID)],
            25: [(15 + i, box3(*g), "") for i, g in enumerate(GRID)],
            26: [(21 + i, box3(*g), "") for i, g in enumerate(GRID)],
            27: [(27 + i, box3(*g), "") for i, g in enumerate(GRID)],
            28: [(33 + i, box3(*g), "") for i, g in enumerate(GRID)],
            29: [(39 + i, box3(*g), "") for i, g in enumerate(GRID)],
            30: [(45, box3("L", 1), ""), (99, box3("R", 1), "완성")],
        },
        "extra": [],
    },
    "battlebike": {   # 3권 1차시 배틀바이크 13~19쪽 — 쪽마다 오렌지 그림 틀 위치가 조금씩 달라 쪽별로 상자를 잡는다(1430px 판 좌표, 틀 안쪽 5px)
        "volume": 3,
        "pages": {
            13: [(0, (415, 520, 1150, 1325), "교재 13쪽 맨 앞 완성품 사진 — 로봇 앞쪽·뒤쪽은 19쪽 완성 그림의 글자로 확인(앞 = 큰 기어·빨간 날개 쪽, 뒤 = 메인보드 쪽)"), (1, (118, 1348, 715, 1810), ""), (2, (740, 1348, 1337, 1810), "")],
            14: [(3 + i, (c0, r0, c1, r1), "") for i, (c0, r0, c1, r1) in enumerate(
                [(120, 290, 717, 750), (738, 290, 1335, 750), (120, 818, 717, 1278), (738, 818, 1335, 1278), (120, 1347, 717, 1807), (738, 1347, 1335, 1807)])],
            15: [(9 + i, (c0, r0, c1, r1), "") for i, (c0, r0, c1, r1) in enumerate(
                [(103, 297, 700, 760), (723, 297, 1317, 760), (103, 827, 700, 1287), (723, 827, 1317, 1287), (103, 1357, 700, 1817), (723, 1357, 1317, 1817)])],
            16: [(15 + i, (c0, r0, c1, r1), "") for i, (c0, r0, c1, r1) in enumerate(
                [(120, 316, 717, 775), (738, 316, 1335, 775), (120, 843, 717, 1300), (738, 843, 1335, 1300), (120, 1373, 717, 1830), (738, 1373, 1335, 1830)])],
            17: [(21 + i, (c0, r0, c1, r1), "") for i, (c0, r0, c1, r1) in enumerate(
                [(110, 308, 705, 770), (727, 308, 1325, 770), (110, 837, 705, 1298), (727, 837, 1325, 1298), (110, 1365, 705, 1827), (727, 1365, 1325, 1827)])],
            18: [(27 + i, (c0, r0, c1, r1), "") for i, (c0, r0, c1, r1) in enumerate(
                [(112, 302, 707, 763), (731, 302, 1327, 763), (112, 831, 707, 1293), (731, 831, 1327, 1293), (112, 1360, 707, 1820), (731, 1360, 1327, 1820)])],
            19: [(33, (110, 317, 703, 775), ""), (34, (727, 317, 1325, 775), ""), (35, (110, 845, 703, 1305), ""), (99, (727, 845, 1325, 1305), "완성")],
        },
        "extra": [],
    },
    "catapult": {
        "volume": 2,
        "pages": {
            22: [(0, (400, 505, 1170, 1310), "교재 22쪽 맨 앞 완성품 사진 — 앞뒤(받침대 쪽 판이 뒤, 큰 바퀴 둘), 기둥·프레임 방향은 여기서 확인"), (1, (75, 1330, 705, 1888), ""), (2, (720, 1330, 1355, 1888), "")],
            23: [(3 + i, box(*g), "") for i, g in enumerate(GRID)],
            24: [(9 + i, box(*g), "") for i, g in enumerate(GRID)],
            25: [(15 + i, box(*g), "") for i, g in enumerate(GRID)],
            26: [(21 + i, box(*g), "") for i, g in enumerate(GRID)],
            27: [(27 + i, box(*g), "") for i, g in enumerate(GRID)],
            28: [(33, box("L", 1), ""), (34, box("R", 1), ""), (35, box("L", 2), ""), (99, box("R", 2), "완성")],
        },
        "extra": [],
    },
    "dropchecker": {
        "volume": 2,
        "pages": {
            31: [(0, (360, 495, 1300, 1310), "교재 31쪽 맨 앞 완성품 사진 — 앞뒤·방향은 여기서 확인"), (1, (75, 1330, 705, 1888), ""), (2, (720, 1330, 1355, 1888), "")],
            32: [(3 + i, box(*g), "") for i, g in enumerate(GRID)],
            33: [(9 + i, box(*g), "") for i, g in enumerate(GRID)],
            34: [(15 + i, box(*g), "") for i, g in enumerate(GRID)],
            35: [(21 + i, box(*g), "") for i, g in enumerate(GRID)],
            36: [(27 + i, box(*g), "") for i, g in enumerate(GRID)],
            37: [(33, box("L", 1), ""), (34, box("R", 1), ""), (35, box("L", 2), ""), (99, box("R", 2), "완성")],
        },
        "extra": [],
    },
    "avoider": {
        "volume": 2,
        "pages": {
            50: [(0, (430, 455, 1000, 1320), "교재 50쪽 맨 앞 완성품 사진 — 앞뒤·방향(IR센서 둘이 앞, 바퀴 둘)은 여기서 확인"), (1, (75, 1330, 705, 1888), "※ 모터 방향 주의"), (2, (720, 1330, 1355, 1888), "")],
            51: [(3 + i, box(*g), "") for i, g in enumerate(GRID)],
            52: [(9 + i, box(*g), "") for i, g in enumerate(GRID)],
            53: [(15 + i, box(*g), "") for i, g in enumerate(GRID)],
            54: [(21 + i, box(*g), "") for i, g in enumerate(GRID)],
            55: [(27, box("L", 1), ""), (28, box("R", 1), "※ 메인보드 왼쪽 / 오른쪽에 DC모터 연결"), (29, box("L", 2), ""), (30, box("R", 2), "※ 센서 케이블 연결"), (99, box("L", 3), "완성")],
        },
        "extra": [],
    },
    "battlerobot2": {
        "volume": 2,
        "pages": {
            60: [(0, (350, 490, 1290, 1310), "교재 60쪽 맨 앞 완성품 사진 — 앞뒤·방향(메인보드 위, 바퀴 둘, 앞 큰 판 둘)은 여기서 확인"), (1, (75, 1330, 705, 1888), ""), (2, (720, 1330, 1355, 1888), "")],
            61: [(3 + i, box(*g), "") for i, g in enumerate(GRID)],
            62: [(9 + i, box(*g), "") for i, g in enumerate(GRID)],
            63: [(15 + i, box(*g), "") for i, g in enumerate(GRID)],
            64: [(21 + i, box(*g), "") for i, g in enumerate(GRID)],
            65: [(27 + i, box(*g), "") for i, g in enumerate(GRID)],
            66: [(33, box("L", 1), ""), (34, box("R", 1), ""), (35, box("L", 2), ""), (36, box("R", 2), ""), (37, box("L", 3), ""), (99, box("R", 3), "완성 — ※ 메인보드 왼쪽 / 오른쪽에 DC모터 연결")],
        },
        "extra": [],
    },
    "trailer": {
        "volume": 2,
        "pages": {
            90: [(0, (340, 600, 1290, 1190), "교재 90쪽 맨 앞 완성품 사진 — 앞뒤·방향(왼쪽 트럭 앞 큰 바퀴·캐터필러 바퀴·메인보드, 오른쪽 짐칸 트레일러)은 여기서 확인"), (1, (75, 1325, 705, 1880), ""), (2, (720, 1325, 1355, 1880), "")],
            91: [(3 + i, box(*g), "") for i, g in enumerate(GRID)],
            92: [(9 + i, box(*g), "") for i, g in enumerate(GRID)],
            93: [(15 + i, box(*g), "") for i, g in enumerate(GRID)],
            94: [(21 + i, box(*g), "") for i, g in enumerate(GRID)],
            95: [(27 + i, box(*g), "") for i, g in enumerate(GRID)],
            96: [(33 + i, box(*g), "") for i, g in enumerate(GRID)],
            97: [(39, box("L", 1), ""), (40, box("R", 1), ""), (41, (75, 765, 1355, 1313), "41 — 리모컨 (2)·완성 직전 전체"), (99, (75, 1328, 1355, 1880), "완성")],
        },
        "extra": [],
    },
    "bowling": {
        "volume": 2,
        "pages": {
            100: [(0, (370, 460, 1135, 1315), "교재 100쪽 맨 앞 완성품 사진 — 앞뒤·방향(위 큰 바퀴 둘+기어, 아래 흰 비탈 둘, 아래 검은 판·메인보드)은 여기서 확인"), (1, (75, 1325, 705, 1880), ""), (2, (720, 1325, 1355, 1880), "")],
            101: [(3 + i, box(*g), "") for i, g in enumerate(GRID)],
            102: [(9 + i, box(*g), "") for i, g in enumerate(GRID)],
            103: [(15 + i, box(*g), "") for i, g in enumerate(GRID)],
            104: [(21 + i, box(*g), "") for i, g in enumerate(GRID)],
            105: [(27 + i, box(*g), "") for i, g in enumerate(GRID)],
            106: [(33, box("L", 1), ""), (34, box("R", 1), ""), (35, box("L", 2), ""), (36, box("R", 2), ""), (37, box("L", 3), ""), (99, box("R", 3), "완성")],
        },
        "extra": [],
    },
    "viking": {
        "volume": 2,
        "pages": {
            81: [(0, (360, 500, 1285, 1300), "교재 81쪽 맨 앞 완성품 사진 — 앞뒤·방향(기둥 위 큰기어 둘, 앞 큰 바퀴, 왼쪽 빨간 바퀴, 오른쪽 메인보드)은 여기서 확인"), (1, (75, 1330, 705, 1888), ""), (2, (720, 1330, 1355, 1888), "")],
            82: [(3 + i, box(*g), "") for i, g in enumerate(GRID)],
            83: [(9 + i, box(*g), "") for i, g in enumerate(GRID)],
            84: [(15 + i, box(*g), "") for i, g in enumerate(GRID)],
            85: [(21 + i, box(*g), "") for i, g in enumerate(GRID)],
            86: [(27 + i, box(*g), "") for i, g in enumerate(GRID)],
            87: [(33, box("L", 1), ""), (34, box("R", 1), ""), (35, box("L", 2), ""), (36, box("R", 2), ""), (99, box("L", 3), "완성 — ※ 메인보드 왼쪽 / 오른쪽에 DC모터 연결")],
        },
        "extra": [],
    },
    "autotarget": {
        "volume": 2,
        "pages": {
            69: [(0, (340, 460, 1300, 1290), "교재 69쪽 맨 앞 완성품 사진 — 앞뒤·방향(수직 기둥 위 팔, 아래 긴 고무줄 총 막대, 메인보드·바퀴)은 여기서 확인"), (1, (75, 1330, 705, 1888), ""), (2, (720, 1330, 1355, 1888), "")],
            70: [(3 + i, box(*g), "") for i, g in enumerate(GRID)],
            71: [(9 + i, box(*g), "") for i, g in enumerate(GRID)],
            72: [(15 + i, box(*g), "") for i, g in enumerate(GRID)],
            73: [(21 + i, box(*g), "") for i, g in enumerate(GRID)],
            74: [(27 + i, box(*g), "") for i, g in enumerate(GRID)],
            75: [(33 + i, box(*g), "") for i, g in enumerate(GRID)],
            76: [(39 + i, box(*g), "") for i, g in enumerate(GRID)],
            77: [(45 + i, box(*g), "") for i, g in enumerate(GRID)],
            78: [(51, box("L", 1), ""), (52, box("R", 1), ""), (53, box("L", 2), ""), (54, box("R", 2), ""), (55, box("L", 3), ""), (99, box("R", 3), "완성 — INPUT A = IR센서, OUTPUT 1 = LED")],
        },
        "extra": [],
    },
    "mantis": {
        "volume": 2,
        "pages": {
            40: [(0, (350, 555, 1300, 1260), "교재 40쪽 맨 앞 완성품 사진 — 앞뒤·방향은 여기서 확인"), (1, (75, 1330, 705, 1888), ""), (2, (720, 1330, 1355, 1888), "")],
            41: [(3 + i, box(*g), "") for i, g in enumerate(GRID)],
            42: [(9 + i, box(*g), "") for i, g in enumerate(GRID)],
            43: [(15 + i, box(*g), "") for i, g in enumerate(GRID)],
            44: [(21 + i, box(*g), "") for i, g in enumerate(GRID)],
            45: [(27 + i, box(*g), "") for i, g in enumerate(GRID)],
            46: [(33 + i, box(*g), "") for i, g in enumerate(GRID)],
            47: [(39, box("L", 1), ""), (40, box("R", 1), ""), (99, box("L", 2), "완성")],
        },
        "extra": [],
    },
    "dog": {
        "volume": 1,
        "pages": {
            120: [(0, (130, 490, 1030, 1320), "교재 120쪽 맨 앞 완성품 사진 — 앞(머리·귀 쪽)·뒤(케이블)·다리 방향은 여기서 확인"), (1, (78, 1324, 706, 1870), ""), (2, (721, 1324, 1355, 1870), "")],
            121: [(3 + i, box(*g), "") for i, g in enumerate(GRID)],
            122: [(9 + i, box(*g), "") for i, g in enumerate(GRID)],
            123: [(15 + i, box(*g), "") for i, g in enumerate(GRID)],
            124: [(21 + i, box(*g), "") for i, g in enumerate(GRID)],
            125: [(27 + i, box(*g), "") for i, g in enumerate(GRID)],
            126: [(33 + i, box(*g), "") for i, g in enumerate(GRID)],
            127: [(39 + i, box(*g), "") for i, g in enumerate(GRID[:5])] + [(99, box("R", 3), "완성")],
        },
        "extra": [],
    },
    "kidknight": {
        "volume": 1,
        "pages": {
            100: [(0, (60, 515, 1075, 1290), "교재 100쪽 맨 앞 완성품 사진 — 앞(눈·입)과 팔·방패·칼이 어느 쪽인지 여기서 확인"), (1, (75, 1330, 705, 1888), ""), (2, (720, 1330, 1355, 1888), "")],
            101: [(3 + i, box(*g), "") for i, g in enumerate(GRID)],
            102: [(9 + i, box(*g), "") for i, g in enumerate(GRID)],
            103: [(15 + i, box(*g), "") for i, g in enumerate(GRID)],
            104: [(21 + i, box(*g), "") for i, g in enumerate(GRID)],
            105: [(27 + i, box(*g), "") for i, g in enumerate(GRID)],
            106: [(33, box("L", 1), ""), (34, box("R", 1), ""), (35, box("L", 2), ""), (36, box("R", 2), ""), (99, box("L", 3), "완성")],
        },
        # 돌리거나 확대해서 칸을 센 그림: (단계, 번호, 만드는 방법, 설명). level = 판의 긴 방향이 수평이 되게 돌린 각도(자동으로 잰 뒤 눈으로 확인한 값; 서 있는 로봇 16~19는 돌리지 않고 확대만)
        "extra": [(s, 1, {"level": a}, "단계 %d — 판의 긴 방향이 수평이 되게 %d° 돌린 그림(구멍 칸 세기용)" % (s, abs(a))) for s, a in
                  {1: 13, 2: 19, 3: 18, 4: 17, 5: 20, 6: 33, 7: 20, 8: 30, 9: 26, 10: -12, 11: -15, 12: -24, 13: 17, 15: -1, 20: -34}.items()] + [
            (16, 1, {"zoom": (0.40, 0.0, 0.73, 0.80), "scale": 1.6}, "단계 16 — 벽 확대: 리벳 4개는 벽 줄6·줄8(머리 쪽 끝이 줄1)의 바깥 두 칸(칸1·칸3). 37프레임은 오른쪽 끝 칸5·칸7 이 리벳에 끼워지고 왼쪽 4칸이 튀어나온다"),
            (17, 1, {"zoom": (0.18, 0.42, 0.95, 1.0), "scale": 1.4}, "단계 17 — 아래쪽 확대: 큰기어 위 구멍(벽 가운데 칸, 큰기어에서 3칸 위)에 작은기어+T축"),
            (18, 1, {"zoom": (0.18, 0.42, 0.95, 1.0), "scale": 1.4}, "단계 18 — 아래쪽 확대: 반대쪽 벽에도 같은 모양(리벳 4 + 37프레임)"),
            (19, 1, {"zoom": (0.12, 0.40, 0.92, 1.0), "scale": 1.4}, "단계 19 — 아래쪽 확대: 반대쪽 큰기어 위 구멍에 작은기어+T축"),
        ],    },
    "spinner": {   # 1권 4차시 로봇팽이 PDF 35~42쪽 — 책 번호 1~34 + 완성. 35쪽은 위에 완성품·LIST, 그림 1·2는 아래 줄. ▶ 로 이어지는 "전 그림"(번호 없는 칸)은 cells 로 NN_k 에 둔다
        "volume": 1,
        "pages": {
            35: [(0, (70, 595, 1062, 1218), "교재 35쪽 맨 앞 완성품 사진 — 로봇팽이: 메인보드·DC모터·큰기어 아래·팽이(작은바퀴) 방향은 여기서 확인"), (1, box("L", 3), ""), (2, box("R", 3), "")],
            36: [(3 + i, box(*g), "") for i, g in enumerate(GRID)],
            37: [(9 + i, box(*g), "") for i, g in enumerate(GRID)],
            38: [(15 + i, box(*g), "") for i, g in enumerate(GRID)],
            39: [(21, box("L", 1), ""), (22, box("R", 1), "팽이로봇 완성"), (23, box("R", 2), ""), (24, box("L", 3), ""), (25, box("R", 3), "")],
            40: [(26, box("R", 1), ""), (27, box("R", 2), "팽이완성"), (28, box("L", 3), ""), (29, box("R", 3), "")],
            41: [(30, box("L", 1), ""), (31, box("R", 1), ""), (32, (75, 765, 1355, 1313), "손잡이 완성"), (33, box("R", 3), "")],
            42: [(34, (720, 248, 1355, 786), ""), (99, (75, 807, 705, 1359), "완성")],
        },
        # ▶ 로 이어지는 전 그림: (단계, 번호k, 쪽, 칸, 설명) — NN_k.jpg
        "cells": [(23, 1, 39, box("L", 2), "단계 23 전 그림(▶) — 축을 바퀴 가운데에 끼움"), (26, 1, 40, box("L", 1), "단계 26 전 그림(▶) — 작은 기어를 축에 끼움"),
                  (27, 1, 40, box("L", 2), "단계 27 전 그림(▶) — 붉은 부시를 축에 끼움"), (33, 1, 41, box("L", 3), "단계 33 전 그림(▶) — 22번을 뒤집어 표시된 홀에 팽이를 끼운다"),
                  (34, 1, 42, (75, 248, 705, 786), "단계 34 전 그림(▶) — 32번 손잡이를 그림과 같이 끼워 넣는다")],
        "extra": [],
    },
    "rabbit": {   # 1권 1차시 토끼·양팔저울 중 토끼 13~16쪽 — 13쪽은 위에 완성품·LIST, 그림 4칸(1~4)은 아래 두 줄
        "volume": 1,
        "pages": {
            13: [(0, (262, 202, 986, 742), "교재 13쪽 맨 앞 완성품 사진 — 앞(눈 두 개·빨간 15프레임)·귀(빨간 세로 프레임 둘)·작은기어 방향은 여기서 확인"), (1, box("L", 2), ""), (2, box("R", 2), ""), (3, box("L", 3), ""), (4, box("R", 3), "")],
            14: [(5 + i, box(*g), "") for i, g in enumerate(GRID)],
            15: [(11 + i, box(*g), "") for i, g in enumerate(GRID)],
            16: [(17 + i, box(*g), "") for i, g in enumerate(GRID[:5])] + [(22, box("L", 3), "책 21번 그림 — 책 21번(리벳 2 + 2열브라켓 2)을 21·22번 둘로 나눠 만들었다"), (99, box("R", 3), "완성")],
        },
        "extra": [],
    },
    "balance": {   # 1권 2차시 양팔저울 17~23쪽 — 17쪽은 위에 완성품·LIST, 그림 4칸(1~4)은 아래 두 줄. 15·16·17번은 칸 둘을 쓰는 넓은 그림. 책 번호 1~32 + 완성
        "volume": 1,
        "pages": {
            17: [(0, (215, 198, 1052, 738), "교재 17쪽 맨 앞 완성품 사진 — 양팔저울: 가운데 기둥·위쪽 반원 프레임과 눈 블록 둘·양쪽 팔 끝 바구니 방향은 여기서 확인"), (1, box("L", 2), ""), (2, box("R", 2), ""), (3, box("L", 3), ""), (4, box("R", 3), "")],
            18: [(5 + i, box(*g), "") for i, g in enumerate(GRID)],
            19: [(11 + i, box(*g), "") for i, g in enumerate(GRID[:4])] + [(15, (75, 1328, 1355, 1880), "책 15번 — 한 줄로 넓은 그림")],
            20: [(16, (75, 200, 1355, 705), "책 16번 — 한 줄로 넓은 그림"), (17, (75, 742, 1355, 1283), "책 17번 — 한 줄로 넓은 그림"), (18, box("L", 3), ""), (19, box("R", 3), "")],
            21: [(20 + i, box(*g), "") for i, g in enumerate(GRID)],
            22: [(26 + i, box(*g), "") for i, g in enumerate(GRID)],
            23: [(32, box("L", 1), ""), (99, box("R", 1), "완성")],
        },
        "extra": [],
    },
    "trike": {   # 1권 5차시 3륜바이크 PDF 46~51쪽 — 책 번호 1~29 + 완성. 46쪽은 위에 완성품·LIST, 그림 1·2는 맨 아랫줄. 47~50쪽 6칸씩(3~26), 51쪽 27~29 + 완성(4칸)
        "volume": 1,
        "pages": {
            46: [(0, (225, 500, 1030, 1295), "교재 46쪽 맨 앞 완성품 사진 — 3륜바이크: 앞바퀴 2개(긴 팔 끝)·뒷바퀴 빨강 2개·메인보드·눈블록 머리 방향은 여기서 확인"), (1, box("L", 3), ""), (2, box("R", 3), "")],
            47: [(3 + i, box(*g), "") for i, g in enumerate(GRID)],
            48: [(9 + i, box(*g), "") for i, g in enumerate(GRID)],
            49: [(15 + i, box(*g), "") for i, g in enumerate(GRID)],
            50: [(21 + i, box(*g), "") for i, g in enumerate(GRID)],
            51: [(27 + i, box(*g), "") for i, g in enumerate(GRID[:3])] + [(99, box("R", 2), "완성")],
        },
        "extra": [],
    },
    "airplane": {   # 1권 8차시 조종형비행기 PDF 73~78쪽 — 책 번호 1~31 + 완성. 73쪽은 위에 완성품·LIST(오른쪽), 그림 1·2는 맨 아랫줄. 74~77쪽 6칸씩(3~26), 78쪽 27~31 + 완성(6칸)
        "volume": 1,
        "pages": {
            73: [(0, (110, 560, 1060, 1300), "교재 73쪽 맨 앞 완성품 사진 — 조종형비행기: 위 날개 2장·메인보드·큰 기어 막대·빨강 바퀴 방향은 여기서 확인"), (1, (85, 1335, 705, 1875), ""), (2, (730, 1335, 1350, 1875), "")],
            74: [(3 + i, box(*g), "") for i, g in enumerate(GRID)],
            75: [(9 + i, box(*g), "") for i, g in enumerate(GRID)],
            76: [(15 + i, box(*g), "") for i, g in enumerate(GRID)],
            77: [(21 + i, box(*g), "") for i, g in enumerate(GRID)],
            78: [(27 + i, box(*g), "") for i, g in enumerate(GRID[:5])] + [(99, box("R", 3), "완성")],
        },
        "extra": [],
    },
    "battlerobot": {   # 1권 10차시 배틀로봇 PDF 91~96쪽 — 책 번호 1~29 + 완성. 91쪽은 위에 완성품·LIST, 그림 1·2는 맨 아랫줄. 92~95쪽 6칸씩(3~26), 96쪽 27·28·29 + 완성(4칸)
        "volume": 1,
        "pages": {
            91: [(0, (180, 610, 1005, 1215), "교재 91쪽 맨 앞 완성품 사진 — 배틀로봇: 앞 긴 경사판·위 메인보드·양옆 빨강 바퀴 방향은 여기서 확인"), (1, box("L", 3), ""), (2, box("R", 3), "")],
            92: [(3 + i, box(*g), "") for i, g in enumerate(GRID)],
            93: [(9 + i, box(*g), "") for i, g in enumerate(GRID)],
            94: [(15 + i, box(*g), "") for i, g in enumerate(GRID)],
            95: [(21 + i, box(*g), "") for i, g in enumerate(GRID)],
            96: [(27 + i, box(*g), "") for i, g in enumerate(GRID[:3])] + [(99, box("R", 2), "완성")],
        },
        "extra": [],
    },
    "rollingbot": {   # 1권 9차시 롤링봇 PDF 82~87쪽 — 책 번호 1~31 + 완성. 82쪽은 위에 완성품·LIST, 그림 1·2는 맨 아랫줄. 83~86쪽 6칸씩(3~26), 87쪽 27~31 + 완성(6칸)
        "volume": 1,
        "pages": {
            82: [(0, (250, 480, 1010, 1300), "교재 82쪽 맨 앞 완성품 사진 — 롤링봇: 세운 몸체·위 큰기어·빨강 바퀴·긴 경사판 방향은 여기서 확인"), (1, (85, 1335, 705, 1875), ""), (2, (730, 1335, 1350, 1875), "")],
            83: [(3 + i, box(*g), "") for i, g in enumerate(GRID)],
            84: [(9 + i, box(*g), "") for i, g in enumerate(GRID)],
            85: [(15 + i, box(*g), "") for i, g in enumerate(GRID)],
            86: [(21 + i, box(*g), "") for i, g in enumerate(GRID)],
            87: [(27 + i, box(*g), "") for i, g in enumerate(GRID[:5])] + [(99, box("R", 3), "완성")],
        },
        "extra": [],
    },
    "soccer": {   # 1권 6차시 축구로봇 PDF 55~60쪽 — 책 번호 1~27 + 완성. 55쪽은 위에 완성품·LIST, 그림 1·2는 맨 아랫줄. 56~59쪽 6칸씩(3~26), 60쪽 27 + 완성(2칸)
        "volume": 1,
        "pages": {
            55: [(0, (290, 490, 1015, 1300), "교재 55쪽 맨 앞 완성품 사진 — 축구로봇: 뒤 큰 바퀴 2개·메인보드·눈블록 머리·깃발 방향은 여기서 확인"), (1, box("L", 3), ""), (2, box("R", 3), "")],
            56: [(3 + i, box(*g), "") for i, g in enumerate(GRID)],
            57: [(9 + i, box(*g), "") for i, g in enumerate(GRID)],
            58: [(15 + i, box(*g), "") for i, g in enumerate(GRID)],
            59: [(21 + i, box(*g), "") for i, g in enumerate(GRID)],
            60: [(27, box("L", 1), ""), (99, box("R", 1), "완성")],
        },
        "extra": [],
    },
    "windmill": {   # 1권 2차시 풍차 27~31쪽 — 27쪽은 위에 완성품·LIST, 그림 2칸(1~2)은 맨 아랫줄. 28~30쪽 6칸씩(3~20), 31쪽 21~25 + 완성
        "volume": 1,
        "pages": {
            27: [(0, (330, 465, 940, 1290), "교재 27쪽 맨 앞 완성품 사진 — 풍차: 십자 날개·가운데 큰 기어·아래 DC모터와 메인보드·바닥판 방향은 여기서 확인"), (1, box("L", 3), ""), (2, box("R", 3), "")],
            28: [(3 + i, box(*g), "") for i, g in enumerate(GRID)],
            29: [(9 + i, box(*g), "") for i, g in enumerate(GRID)],
            30: [(15 + i, box(*g), "") for i, g in enumerate(GRID)],
            31: [(21 + i, box(*g), "") for i, g in enumerate(GRID[:5])] + [(99, box("R", 3), "완성")],
        },
        "extra": [],
    },
    "eqkchair": {   # EQ로봇 키즈 1권 "의자 (18년8월~)" 조립도 PDF(4쪽) — 2·3쪽이 4칸 배치. 쪽 이미지는 미리 렌더한 eqkchair1_p00N.jpg
        "volume": 1, "prefix": "eqkchair",
        "pages": {
            2: [(0, (0, 0, 712, 534), "교재 2쪽 완성품 사진 — 의자"), (1, (718, 0, 1430, 534), ""), (2, (0, 540, 712, 1046), ""), (3, (718, 540, 1430, 1046), "")],
            3: [(4, (0, 0, 712, 534), ""), (5, (718, 0, 1430, 534), ""), (6, (0, 540, 712, 1046), "")],
        },
        "extra": [],
    },
    "armoredcar": {   # 3권 4차시 장갑차 42~47쪽 — 42쪽 맨 앞 완성품(중간 큰 조립 렌더; 오른쪽 위 타원은 전차 실물 사진이라 쓰지 않음) + 1·2번, 43~46쪽 6칸씩(3~26), 47쪽 27~31 + 완성(쪽 틀 위치가 box3 와 달라 직접 잡음)
        "volume": 3,
        "pages": {
            42: [(0, (365, 715, 1320, 1295), "교재 42쪽 맨 앞 완성품 사진 — 장갑차(긴 검은 판+빨간 막대 한쪽, 서보·메인보드·큰 고무바퀴 반대쪽), 앞뒤·위 방향은 여기서 확인"), (1, (105, 1345, 700, 1805), ""), (2, (725, 1345, 1320, 1805), "")],
            43: [(3 + i, box3(*g), "") for i, g in enumerate(GRID)],
            44: [(9 + i, box3(*g), "") for i, g in enumerate(GRID)],
            45: [(15 + i, box3(*g), "") for i, g in enumerate(GRID)],
            46: [(21 + i, box3(*g), "") for i, g in enumerate(GRID)],
            47: [(27, (99, 280, 704, 750), ""), (28, (718, 280, 1325, 750), ""), (29, (99, 808, 704, 1278), ""), (30, (718, 808, 1325, 1278), ""), (31, (99, 1338, 704, 1810), ""), (99, (718, 1338, 1325, 1810), "완성")],
        },
        "extra": [],
    },
}

def page_image(volume, page, prefix="cubo"):   # prefix: 차시마다 따로 받은 PDF(EQ로봇 등) — 미리 렌더해 둔 임시 파일 이름
    p = os.path.join(tempfile.gettempdir(), "%s%d_p%03d.jpg" % (prefix, volume, page))
    if not os.path.exists(p):
        url = "https://brfeszcyjsaprbakqsjl.supabase.co/storage/v1/object/public/textbook-files/pages/cubo%d/p%03d.jpg" % (volume, page)
        urllib.request.urlretrieve(url, p)   # 서버에 올려 둔 쪽(스카이 로보 1권 일부). 없으면 PDF 를 pymupdf 로 렌더해 이 이름으로 저장해 둔다
    return cv2.imread(p)

def crop(im, b, width=1000):
    x0, y0, x1, y1 = [int(v * K) for v in b]
    c = im[y0:y1, x0:x1]
    s = width / c.shape[1]
    return cv2.resize(c, None, fx=s, fy=s, interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC)

def save(c, path): cv2.imwrite(path, c, [cv2.IMWRITE_JPEG_QUALITY, 78])

def redo(name, only):   # --only 6,15 : 이미 만든 NN.jpg 에서 그 단계의 돌린 그림(NN_1)만 다시 만든다(격자 NN_2 는 지운다 — refs_grid_sky.py 로 다시 그린다. 다른 단계는 그대로)
    B = BOOKS[name]; out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "refs", name); p = os.path.join(out, "index.json"); index = json.load(open(p, encoding="utf-8"))
    for step, k, how, note in B["extra"]:
        if step not in only: continue
        c = cv2.imread(os.path.join(out, "%02d.jpg" % step)); h, w = c.shape[:2]
        if "level" in how: c = cv2.warpAffine(c, cv2.getRotationMatrix2D((w / 2, h / 2), -how["level"], 1.0), (w, h), borderValue=(255, 255, 255))
        save(c, os.path.join(out, "%02d_%d.jpg" % (step, k)))
        index = [r for r in index if not (r["step"] == step and r["idx"] in (k, 2))] + [{"step": step, "idx": k, "file": "%02d_%d.jpg" % (step, k), "note": note}]
        g = os.path.join(out, "%02d_2.jpg" % step)
        if os.path.exists(g): os.remove(g)
    index.sort(key=lambda r: (r["step"], r["idx"])); json.dump(index, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1); print("다시 만든 단계:", sorted(only))

def main():
    if "--only" in sys.argv: redo(sys.argv[1], {int(x) for x in sys.argv[sys.argv.index("--only") + 1].split(",")}); return
    name = sys.argv[1]; B = BOOKS[name]; out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "refs", name); os.makedirs(out, exist_ok=True)
    index = []; crops = {}
    for page, items in B["pages"].items():
        im = page_image(B["volume"], page, B.get("prefix", "cubo"))
        for step, b, note in items:
            c = crop(im, b); fn = "%02d.jpg" % step; save(c, os.path.join(out, fn)); crops[step] = c
            index.append({"step": step, "idx": 0, "file": fn, "note": note or ("교재 %d쪽 단계 %s 그림" % (page, "완성" if step == 99 else step))})
    for step, k, pg, b, note in B.get("cells", []):   # ▶ 전 그림
        c = crop(page_image(B["volume"], pg, B.get("prefix", "cubo")), b); fn = "%02d_%d.jpg" % (step, k); save(c, os.path.join(out, fn)); index.append({"step": step, "idx": k, "file": fn, "note": note})
    for step, k, how, note in B["extra"]:
        c = crops[step]; h, w = c.shape[:2]
        if "level" in how:   # 수평이 되게: 장면을 −level° 돌린다(cv2 양수 = 반시계)
            M = cv2.getRotationMatrix2D((w / 2, h / 2), -how["level"], 1.0); c = cv2.warpAffine(c, M, (w, h), borderValue=(255, 255, 255))
        if "zoom" in how:
            x0, y0, x1, y1 = how["zoom"]; c = c[int(y0 * h):int(y1 * h), int(x0 * w):int(x1 * w)]
            c = cv2.resize(c, None, fx=how.get("scale", 1.0), fy=how.get("scale", 1.0), interpolation=cv2.INTER_CUBIC)
        fn = "%02d_%d.jpg" % (step, k); save(c, os.path.join(out, fn)); index.append({"step": step, "idx": k, "file": fn, "note": note})
    index.sort(key=lambda r: (r["step"], r["idx"]))
    json.dump(index, open(os.path.join(out, "index.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    tot = sum(os.path.getsize(os.path.join(out, r["file"])) for r in index)
    print("만든 그림 %d장, 합계 %d KB → %s" % (len(index), tot // 1024, out))

if __name__ == "__main__": main()



