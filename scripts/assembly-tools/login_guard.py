"""로그인 질문 관문(사용자 지시 2026-12-14, 감독.md 작업 흐름 0): 작업자(cubo-worker)를 부르기 전에
AskUserQuestion 으로 '로그인 완료 / 아직 로그인 중' 버튼 질문을 먼저 띄웠는지 본다. 훅 이벤트는 입력 JSON 의 hook_event_name 으로 구분한다.
  PostToolUse + AskUserQuestion + 입력 전체에 "로그인 완료" -> .claude/login_asked.json 에 {session_id, time} 기록.
  PreToolUse + Agent + subagent_type == cubo-worker -> 마커의 session_id 가 지금 session_id 와 같아야 통과, 아니면 exit 2 로 막는다(scope_guard.py 와 같은 방식).
한계: 질문을 띄웠는지만 보고 사용자가 실제로 로그인했는지는 모른다."""
import json, os, re, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
MARK = os.path.join(HERE, "..", "..", ".claude", "login_asked.json")
try: j = json.loads(sys.stdin.buffer.read().decode("utf-8"))
except Exception: sys.exit(0)
ev, tool, sid = j.get("hook_event_name"), j.get("tool_name"), str(j.get("session_id") or "")
ti = j.get("tool_input") or {}
# 처음에 한 번만 묻는다(사용자 2026-12-16 "처음에 한번만 물어보라고"): 한 번 확인되면 12시간 동안은 세션·작업 폴더가 바뀌어도 다시 묻지 않는다.
# 감독이 브라우저에서 조립도 번호를 연 결과("clicked":true — 선생님 로그인이 돼야 열린다)도 확인으로 친다("니가 브라우저에서 확인하면 되는걸").
def _mark():
    os.makedirs(os.path.dirname(MARK), exist_ok=True)
    json.dump({"session_id": sid, "time": time.strftime("%Y-%m-%d %H:%M:%S"), "t": time.time()}, open(MARK, "w", encoding="utf-8"), ensure_ascii=False)
if ev == "PostToolUse" and tool == "AskUserQuestion":
    r = j.get("tool_response")   # 답(answers)만 본다 — 질문 선택지에도 "로그인 완료" 글자가 있어 답하지 않아도 기록됐다(2026-12-17)
    if "로그인 완료" in json.dumps((r.get("answers") if isinstance(r, dict) else None) or {}, ensure_ascii=False): _mark()
    sys.exit(0)
if ev == "UserPromptSubmit":   # 채팅에 "로그인 완료"·"로그인 했어" 라고 쓴 것도 확인으로 친다(2026-12-17 "아까 로그인 확인 했잖아")
    p = str(j.get("prompt") or "")
    if re.search(r"로그인\s*(완료|했|됐)", p) and not re.search(r"아직|안\s*(했|됐|됨)|못\s*했", p): _mark()
    sys.exit(0)
if ev == "PostToolUse" and "Claude_Browser__javascript_tool" in str(tool):
    if '"clicked":true' in json.dumps(j.get("tool_response") or "", ensure_ascii=False).replace("\\", ""): _mark()
    sys.exit(0)
if ev == "PreToolUse" and tool == "Agent" and ti.get("subagent_type") == "cubo-worker":
    try:
        m = json.load(open(MARK, encoding="utf-8"))
        ok = (m.get("session_id") == sid and sid != "") or (time.time() - float(m.get("t") or 0) < 12 * 3600)
    except Exception: ok = False
    if not ok:
        sys.stderr.reconfigure(encoding="utf-8")
        sys.stderr.write("막힘(로그인 질문): 작업자를 부르기 전에 AskUserQuestion 으로 '로그인 완료 / 아직 로그인 중' 버튼 질문을 먼저 띄우세요(감독.md 작업 흐름 0).\n")
        sys.exit(2)
sys.exit(0)
