# 만든 것을 통파일 하나씩 편에 등록: python register.py <편> <종류> <파일>   (화면 '에피소드' → 편 맨 위에 종류마다 한 칸씩 나온다)
#   video 완성 영상 · picture 글자 없는 그림 영상(100MB 아래로 줄여서) · sound 전체 음성 · narration 해설만 · voice 대사만 · effect 효과음만 · music 배경음악만
#   text 전체 대본(음성대본.md 를 주면 읽는 방법 표시를 빼고 등록) · subtitle 자막(srt) · cuts 편집점(편집점.json, 뒤에 앞 주제가 mp4 를 붙이면 완성 영상 시각도 맞춘다)  → public/youtube/<종류>/<편>.<확장자>
import re, sys, json, time, shutil, pathlib, subprocess, datetime, urllib.request, urllib.parse

ROOT = pathlib.Path(__file__).resolve().parents[4]
ep, kind, src = int(sys.argv[1]), sys.argv[2], sys.argv[3]; EXT = {"video": "mp4", "picture": "mp4", "text": "txt", "subtitle": "srt"}; assert kind in {*EXT, "code", "cuts", "sound", "narration", "voice", "effect", "music"}
env = dict(l.strip().split("=", 1) for l in (ROOT / ".env.local").read_text(encoding="utf-8").splitlines() if "=" in l and not l.startswith("#"))
URL, KEY = (env[k].strip("\"'") for k in ("SUPABASE_URL", "SUPABASE_SERVICE_ROLE_KEY"))
def api(q, body=None):
    r = urllib.request.Request(f"{URL}/rest/v1/ivs_youtube_episodes?{q}", data=body and json.dumps(body).encode(), method="PATCH" if body else "GET",
                               headers={"apikey": KEY, "Authorization": "Bearer " + KEY, "Content-Type": "application/json", "Prefer": "return=representation"})
    return json.load(urllib.request.urlopen(r, timeout=30))

out = ROOT / f"public/youtube/{kind}/{ep:02d}.{EXT.get(kind, 'mp3')}"; kind in ("code", "cuts") or out.parent.mkdir(parents=True, exist_ok=True)
def clean(md):   # 음성대본.md → 읽기 좋은 글
    t = md[md.index("## "):]; t = re.sub(r"\{[^}]*\}|\[[^\]]*\]|<\w+>|★", "", t); t = re.sub(r"^♪.*\n", "", t, flags=re.M)
    t = re.sub(r"^▶ *(.*?) *$", r"   (\1)", t, flags=re.M); t = re.sub(r"^\+ *", "   ", t, flags=re.M); t = re.sub(r"^- *", "   ", t, flags=re.M)
    return re.sub(r" +$", "", re.sub(r"(?<=\S)  +", " ", re.sub(r"^## ", "■ ", t, flags=re.M)), flags=re.M)

if kind in ("code", "cuts"): out = pathlib.Path(src)   # 코드는 누구나 여는 public 에 두지 않는다. 관리자 화면(route.js)이 내려준다
elif src.endswith(".md"): out.write_text(clean(pathlib.Path(src).read_text(encoding="utf-8")), encoding="utf-8-sig")
elif kind not in EXT and src.endswith(".wav"): subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", src, "-af", "volume=4.5dB,alimiter=limit=0.89:level=false", "-b:a", "128k", str(out)], check=True)
else: shutil.copy(src, out)
row = [r for r in api("data->>rowType=eq.must&select=*") if r["data"].get("ep") == ep][0]; d = row["data"]
d[kind] = f"/youtube.html?code={ep:02d}&v={int(time.time())}" if kind == "code" else f"/youtube/{kind}/{out.name}?v={int(time.time())}"
if kind == "cuts": d["cuts"] = {"head": float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", sys.argv[4]])) if len(sys.argv) > 4 else 0, "list": json.loads(out.read_text(encoding="utf-8"))}
for sc in d["scenes"]: sc.pop("s", None)
assert out.stat().st_size < 100e6 or kind == "video", "깃허브는 100MB 까지예요. 줄여서 다시 등록해 주세요"
assert api(f"id=eq.{row['id']}&updated_at=eq.{urllib.parse.quote(row['updated_at'])}", {"data": d, "updated_at": datetime.datetime.now(datetime.timezone.utc).isoformat()}), "그 사이 누가 고쳤어요. 다시 돌려 주세요"
print("등록", kind if kind == "cuts" else d[kind], f"{out.stat().st_size / 1e6:.1f}MB")
