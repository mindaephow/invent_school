# 이 PC 의 작업 환경을 그때그때 찾는다 — 여러 PC 가 서로 다른 환경(저장소 위치·개발 서버 포트·계정)에서 동시에 작업한다(사용자 2026-12-06).
# 값을 코드·문서에 고정하지 않는다. PC 마다 다른 값은 git 에 없는 .claude/ 에만 둔다.
#   repo_root()  : 이 파일 위치로 계산한 저장소 폴더
#   dev_port()   : 지금 떠 있는 발명교실 개발 서버 포트(launch.json 들의 포트 + 기본 후보를 실제로 열어 보고, 발명교실 화면인지 확인)
#   my_id()/set_id(x) : 이 PC 의 작업 계정(.claude/pc_id.txt — session_start --아이디 가 적는다)
import os, json, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))

def repo_root():
    return os.path.abspath(os.path.join(HERE, "..", ".."))

def _launch_ports():
    """저장소와 그 위 폴더들의 .claude/launch.json 에서 발명교실 서버 설정의 포트(세션을 어느 폴더에서 열었는지 PC 마다 다르다)."""
    out, d = [], repo_root()
    while True:
        lj = os.path.join(d, ".claude", "launch.json")
        if os.path.exists(lj):
            try:
                for c in json.load(open(lj, encoding="utf-8")).get("configurations", []):
                    txt = json.dumps(c, ensure_ascii=False).lower()
                    if ("invent" in txt or "발명" in txt) and c.get("port"): out.append(int(c["port"]))
            except Exception: pass
        p = os.path.dirname(d)
        if p == d: break
        d = p
    return out

def _is_ours(port):
    try:
        body = urllib.request.urlopen("http://localhost:%d/design.html" % port, timeout=3).read(4000).decode("utf-8", "ignore")
        return "발명" in body
    except Exception:
        return False

def dev_port():
    """떠 있는 발명교실 개발 서버 포트. 없으면 None. 다른 프로젝트가 쓰는 포트(예 3000)는 화면 내용으로 걸러 낸다."""
    seen = []
    for p in _launch_ports() + [3178, 3177, 3179, 3000]:
        if p in seen: continue
        seen.append(p)
        if _is_ours(p): return p
    return None

def _id_file():
    return os.path.join(repo_root(), ".claude", "pc_id.txt")

def my_id():
    try: return open(_id_file(), encoding="utf-8").read().strip() or None
    except Exception: return None

def set_id(uid):
    if not uid: return
    os.makedirs(os.path.dirname(_id_file()), exist_ok=True)
    open(_id_file(), "w", encoding="utf-8").write(uid.strip())

if __name__ == "__main__":
    print("저장소:", repo_root()); print("개발 서버 포트:", dev_port()); print("이 PC 계정:", my_id())
