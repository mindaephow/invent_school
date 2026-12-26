# 화면 대본(장면·칸·인물)을 파일로 받기: python pull.py <편> <나올 json>   (영상 뽑기 render_ep.mjs 가 읽는다)
import sys, json, pathlib, urllib.request
ROOT = pathlib.Path(__file__).resolve().parents[4]
env = dict(l.strip().split("=", 1) for l in (ROOT / ".env.local").read_text(encoding="utf-8").splitlines() if "=" in l and not l.startswith("#"))
U, K = (env[k].strip("\"'") for k in ("SUPABASE_URL", "SUPABASE_SERVICE_ROLE_KEY"))
rows = json.load(urllib.request.urlopen(urllib.request.Request(U + "/rest/v1/ivs_youtube_episodes?data->>rowType=eq.must&select=data", headers={"apikey": K, "Authorization": "Bearer " + K}), timeout=30))
d = [r["data"] for r in rows if r["data"].get("ep") == int(sys.argv[1])][0]
pathlib.Path(sys.argv[2]).write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8"); print("장면", len(d["scenes"]))
