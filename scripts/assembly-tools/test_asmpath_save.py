# 읽기 전용 x_asm.json 에 저장 → 빌드 스크립트처럼 json.dump(..., open(...)) 했을 때 종료 코드가 0 이 아니어야 한다
import os, sys, stat, subprocess, tempfile
sys.stdout.reconfigure(encoding="utf-8")
tools = os.path.dirname(os.path.abspath(__file__))
d = tempfile.mkdtemp(); f = os.path.join(d, "x_asm.json")
open(f, "w").write("old"); os.chmod(f, stat.S_IREAD)
code = "import sys,json; sys.path.insert(0,%r); import asmpath; json.dump({'a':1}, open(%r,'w',encoding='utf-8')); print('저장함')" % (tools, f)
p = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, encoding="utf-8", env=dict(os.environ, PYTHONIOENCODING="utf-8"))
os.chmod(f, stat.S_IWRITE)
print("종료 코드", p.returncode, "| 출력:", p.stdout.strip(), "| 오류:", p.stderr.strip().splitlines()[-1:] )
print("파일 내용:", open(f).read())
assert p.returncode != 0 and "저장함" not in p.stdout, "저장 실패가 성공으로 끝났다"
print("통과")
