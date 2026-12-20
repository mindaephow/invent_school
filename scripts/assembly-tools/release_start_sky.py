# 스카이 로보 전용 사본 — release_start.py 에서 갈라냈다(2026-12-20). 원본(큐보) 수정은 자동으로 들어오지 않는다.
# 분류 ① 결합 방식과 무관한 도구(이름·경로만 바꿈). 함께 쓰는 asmlib_sky·stepchecks_sky·violations_sky 의 결합 규칙은 따로다.
# 조립도 작업을 시작할 때 📷 카메라·❄ 모습 기록·✓ 완료 표시를 백업하고 모두 푼다(규칙 00-1 ①, 사용자 지시 2026-11-13).
# 또 ⑥(2026-12-06): 아직 만들지 않은 번호(refs/<이름>/_worked_upto.json 의 upto 보다 큰 번호)의 옛 산출물도 한 번에 치운다 —
#   (가) <이름>_evidence.json 백업 후 그 번호 항목 삭제 (나) fits/NN_*.json·NN_axes.json·파생 그림(index.json 의 idx>=1)을 refs/<이름>/_old/<시각>/ 로 옮기고 index.json 에서 뺌(책 원본 NN.jpg·00*·99* 는 둔다)
#   (다) DB ivs_assembly_refs 의 같은 (step, idx) 행을 백업 JSON 에 넣고 삭제. 파일 쪽 로직은 release_old_sky.py.
#   python release_start_sky.py <이름>            → DB(ivs_assembly_cams·poses·status)의 그 조립도 행을 refs/<이름>/_release_backup/<시각>.json 에 저장한 뒤 삭제
#   python release_start_sky.py <이름> --보기     → 지울 개수만 보여 준다(삭제 안 함, ⑥ 개수 포함)
# handoff.py <이름> --아이디 <계정> --시작 이 자동으로 부른다 — 작업을 시작할 때 한 번만 돈다(번호 작업 도중에는 돌리지 않는다: 새로 저장한 값이 지워진다).
import asmpath  # 조립도 파일 자리 연결
import json, os, re, sys, time, urllib.request
sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import userdone_sky as userdone
if len(sys.argv) < 2 or sys.argv[1].startswith("--"): sys.exit(__doc__)
name = sys.argv[1]; view = "--보기" in sys.argv
env = userdone._env(); url = (env.get("SUPABASE_URL") or env.get("NEXT_PUBLIC_SUPABASE_URL")).rstrip("/"); key = env["SUPABASE_SERVICE_ROLE_KEY"]
H = {"apikey": key, "Authorization": "Bearer " + key, "Content-Type": "application/json", "Prefer": "return=representation"}
def req(method, path):
    r = urllib.request.Request(url + "/rest/v1/" + path, headers=H, method=method)
    return json.loads(urllib.request.urlopen(r, timeout=30).read().decode("utf-8") or "[]")
mid = re.search(r'id: "((?:cubo|sky|eq[a-z]+)-[^"]+)"', open(asmpath.ap(name, "_entry.js"), encoding="utf-8").read()).group(1)
TABLES = (("ivs_assembly_cams", "📷 카메라"), ("ivs_assembly_poses", "❄ 모습 기록"), ("ivs_assembly_status", "✓ 완료 표시"))
rows = {t: req("GET", "%s?assembly_id=eq.%s&select=*" % (t, mid)) for t, _ in TABLES}
for t, label in TABLES: print("%s: %d개 (번호 %s)" % (label, len(rows[t]), sorted(r.get("step") for r in rows[t])))
# ⑥ 옛 작업 산출물(규칙 00-1 ⑥): 대상 = upto 보다 큰 번호
import release_old_sky as release_old
REFS = os.path.join(HERE, "refs", name); EVP = asmpath.ap(name, "_evidence.json")
try: upto = int(json.load(open(os.path.join(REFS, "_worked_upto.json"), encoding="utf-8")).get("upto", 0))
except Exception: upto = 0
def old_db_rows(imgs):
    want = {(e["step"], e["idx"]) for e in imgs}
    return [r for r in req("GET", "ivs_assembly_refs?assembly_id=eq.%s&step=gt.%d&step=lt.99&select=*" % (mid, upto)) if (r.get("step"), r.get("idx")) in want]
_pl = release_old.plan(REFS, EVP, upto); _db = old_db_rows(_pl["imgs"])
print("⑥ 옛 산출물(번호 %d 초과): 증거 항목 %d개 · 옛 손 격자 %d개 · 카메라(NN_axes) %d개 · 파생 그림 %d장(index) · DB 그림 행 %d개" % (upto, len(_pl["evidence"]), len(_pl["fits"]), len(_pl["axes"]), len(_pl["imgs"]), len(_db)))
if view: sys.exit(0)
if any(rows.values()):
    bdir = os.path.join(HERE, "refs", name, "_release_backup"); os.makedirs(bdir, exist_ok=True)
    bf = os.path.join(bdir, time.strftime("%Y%m%d_%H%M%S") + ".json"); json.dump({"assembly_id": mid, "rows": rows}, open(bf, "w", encoding="utf-8"), ensure_ascii=False)
    print("백업:", os.path.relpath(bf, HERE))
    for t, label in TABLES:
        if rows[t]: req("DELETE", "%s?assembly_id=eq.%s" % (t, mid)); print("풀었다 —", label, len(rows[t]), "개")
else: print("풀 것이 없다.")

# 손 좌표(규칙 1번·C6·00-1 ③): 조립 스크립트의 손 좌표를 백업하고 지운다(strip_hand_sky.py) — 부품 위치는 원점 미배치로 돌아가고 번호 작업에서 attach/recv 규칙 좌표로 다시 놓는다
import subprocess
subprocess.run([sys.executable, os.path.join(HERE, "strip_hand_sky.py"), name], env=dict(os.environ, PYTHONIOENCODING="utf-8"))
# 기본 셋팅(결합 전 띄움 자동·바닥 아래 일괄 올림)을 부품·창고 정리 전에 스크립트에 넣는다(사용자 지시 2026-12-08)
subprocess.run([sys.executable, os.path.join(HERE, "prep_defaults_sky.py"), name], env=dict(os.environ, PYTHONIOENCODING="utf-8"))

# ⑥ 실제 정리(upto 는 위에서 읽은 값 — 아래 작업 범위 되돌림보다 먼저)
_ts = time.strftime("%Y%m%d_%H%M%S")
if _db:
    _bd = os.path.join(REFS, "_release_backup"); os.makedirs(_bd, exist_ok=True)
    json.dump({"assembly_id": mid, "ivs_assembly_refs": _db}, open(os.path.join(_bd, _ts + "_refs_db.json"), "w", encoding="utf-8"), ensure_ascii=False)
    for r in _db: req("DELETE", "ivs_assembly_refs?assembly_id=eq.%s&step=eq.%d&idx=eq.%d" % (mid, r["step"], r["idx"]))
    print("풀었다 — DB 그림", len(_db), "개 (백업 _release_backup/%s_refs_db.json)" % _ts)
_p6 = release_old.apply(REFS, EVP, upto, _ts)
print("풀었다 — 증거 %d·격자 %d·카메라 %d·파생 그림 %d (_old/%s, 증거 백업 _release_backup)" % (len(_p6["evidence"]), len(_p6["fits"]), len(_p6["axes"]), len(_p6["imgs"]), _ts))

try:   # 작업 범위 되돌림: build 는 number_start 로 시작한 번호까지만 막는다(규칙 A1)
    json.dump({"upto": 0}, open(os.path.join(HERE, "refs", name, "_worked_upto.json"), "w", encoding="utf-8")); print("작업 범위: 0 (number_start 로 번호를 시작할 때마다 늘어난다)")
except Exception as e_: print("작업 범위 기록 실패:", e_)
