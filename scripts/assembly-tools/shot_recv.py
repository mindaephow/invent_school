# 화면 그림을 받아 저장하는 임시 수신기(127.0.0.1 전용, 25분 뒤 꺼짐) — 잠그기 전 번호마다 앞·뒤·재생 끝을 한 번에 찍어 책과 붙여 볼 때 쓴다(규칙 C12 ④)
#   python shot_recv.py <저장할 폴더> [화면 주소]      (개발 서버가 3178 이 아니면 둘째 인자로 http://localhost:<포트>)
#   화면(design.html 조립도)에서: await fetch('http://127.0.0.1:3999/04d',{method:'POST',body:document.querySelector('canvas').toDataURL('image/jpeg',0.85)})  → 04d.jpg  (이름 = 번호 두 자리 + a~f)
#   뒤쪽 = __ivsAssemblyBridge.camState() 의 theta 에 Math.PI 를 더해 camera() 로 준다. 재생 = 'asmPlayOne' 을 누르고 body 의 'asm-playing' 이 없어질 때까지 기다린다.
import http.server, base64, os, re, sys, threading
OUT = sys.argv[1]; ORIGIN = sys.argv[2] if len(sys.argv) > 2 else "http://localhost:3178"; os.makedirs(OUT, exist_ok=True)
class H(http.server.BaseHTTPRequestHandler):
    def _h(self, c=200):
        self.send_response(c); self.send_header("Access-Control-Allow-Origin", ORIGIN); self.send_header("Access-Control-Allow-Headers", "content-type"); self.end_headers()
    def do_OPTIONS(self): self._h()
    def do_POST(self):
        m = re.fullmatch(r"/([0-9]{2}[a-f])", self.path); n = int(self.headers["Content-Length"])
        if not m or self.headers.get("Origin") != ORIGIN or n > 8000000: return self._h(403)
        open(os.path.join(OUT, m.group(1) + ".jpg"), "wb").write(base64.b64decode(self.rfile.read(n).split(b",", 1)[1])); self._h()
    def log_message(self, *a): pass
s = http.server.ThreadingHTTPServer(("127.0.0.1", 3999), H); threading.Timer(1500, s.shutdown).start(); s.serve_forever()
