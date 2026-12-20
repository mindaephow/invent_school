# 로봇 브랜드별 조립 환경 목록 — 규격이 같은 교구는 한 브랜드로 묶는다(사용자 2026-12-06: 큐보는 큐보끼리·EQ 는 EQ끼리·에이스랩은 로보트론·타미주니어와·커넥트는 익사이팅과). 새 브랜드(큐보·EQ 외)는 여기 한 곳에 등록한다(new_brand.py 가 자동으로 적는다).
#   큐보 = 기본(아래 목록에 없는 이름), EQ = eqlib.EQ 접두어(eqk·eqc) — 둘은 기존 코드 그대로 둔다.
#   각 브랜드: 규칙 문서 `<폴더>/규칙/`, 조립도 `<폴더>/조립도/<권>권/<이름>/`, 작업자 `agents/<키>-worker.md`, 스킬 `<키>-assembly`, 기록 `<폴더>/규칙/감독기록.jsonl`·`worker_log.jsonl`.
#   조립도 이름은 접두어로 시작해야 한다(브랜드 구분 = 이름 앞부분).
import os
HERE = os.path.dirname(os.path.abspath(__file__))

# 키: (폴더, 표시 이름, 접두어 튜플, 설명)
NEW = {
    "robotron": ("로보트론", "로보트론(에이스랩·로보타미주니어)", ("ace", "jun"), "에이스랩 1~4단계·로보타미주니어 1~5단계 — 홀 4.5mm·2핀, 규격 `로보트론/부품규격.md` (ace = 에이스랩, jun = 로보타미주니어)"),
    "probo":    ("프로보",   "프로보(커넥트·익사이팅)",       ("prc", "pri"), "프로보 커넥트 1~6단계·프로보 익사이팅 1~4단계 — 홀 6.0mm·2핀 (prc = 커넥트, pri = 익사이팅)"),
    "technic":  ("프로보테크닉", "프로보 테크닉",           ("prt",), "프로보 테크닉 1~7단계 — 볼트너트 방식(리벳 계열과 별도)"),
    "meta":     ("메타",         "메타",                    ("met",), "메타 — 볼트너트 방식, DB 교재 아직 없음"),
    "sky":      ("스카이로보",   "스카이 로보(J-Robo)",     ("sky",), "스카이 로보 1~7단계 — 볼트너트·블록 방식, 규격 `스카이로보/부품규격.md`"),
}


def brand_of(name):
    """조립도 이름 → 새 브랜드 키(없으면 None = 큐보 또는 EQ)."""
    for k, (_, _, pre, _) in NEW.items():
        if name and name.startswith(pre): return k
    return None


def folder(key): return os.path.join(HERE, NEW[key][0])
def rules_dir(key): return os.path.join(folder(key), "규칙")
def base_dir(key): return os.path.join(folder(key), "조립도")
def worker(key): return key + "-worker"
def all_prefixes(): return tuple(p for v in NEW.values() for p in v[2])
def key_of_agent(agent):
    return next((k for k in NEW if agent == worker(k) or agent.startswith(k)), None)
