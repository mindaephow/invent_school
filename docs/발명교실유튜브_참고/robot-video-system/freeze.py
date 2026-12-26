# 편 확정본: 그 편을 만든 코드·설정·대본·녹음 조각을 압축 파일 하나로 묶고 화면 '코드' 탭에 등록한다.
#   python freeze.py <편> <소리 폴더 S> <영상 폴더 W>  → docs/발명교실유튜브_참고/확정본/<편>편.zip
# 확정본은 고치지 않는다: 이미 있으면 멈춘다. 저장소와 같은 폴더 모양이라 빈 폴더에 풀고 remotion 에서 npm install 하면 그대로 다시 만들 수 있다.
import sys, zipfile, pathlib, subprocess
R = pathlib.Path(__file__).resolve().parent; ROOT = R.parents[2]
ep, S, W = int(sys.argv[1]), pathlib.Path(sys.argv[2]).resolve(), pathlib.Path(sys.argv[3]).resolve()
out = R.parent / f"확정본/{ep:02d}편.zip"; assert not out.exists(), f"{out} 가 이미 있어요. 확정본은 고치지 않아요."
SKIP = {"node_modules", "out", "compare", "__pycache__", "tmp"}
pick = [p for d in (R / "remotion", R / "voice", ROOT / "public/youtube/bg", ROOT / "public/youtube/voices") for p in d.rglob("*") if p.is_file() and not SKIP & set(p.relative_to(d).parts)]
pick += [ROOT / "public/youtube/cast.js", ROOT / "app/youtube.html/content.html", R / "freeze.py", *R.glob("*.md"), *(R / f"episodes/ep{ep:02d}").glob("*.md")]
pick += [*S.glob("*.json"), *S.glob("장면*.wav"), S / "해설.wav", W / "대본.json", W / "글자/글자.json"]
assert all(p.exists() for p in pick), [p for p in pick if not p.exists()]
out.parent.mkdir(exist_ok=True)
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    for p in pick: z.write(p, p.relative_to(ROOT).as_posix())
with zipfile.ZipFile(out) as z: assert z.testzip() is None and len(z.namelist()) == len(pick)
print(out, len(pick), "개", f"{out.stat().st_size / 1e6:.1f}MB")
subprocess.run([sys.executable, str(R / "voice/register.py"), str(ep), "code", str(out)], check=True)
