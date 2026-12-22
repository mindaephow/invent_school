# 스카이로보 모드 표시 검사: LED 자리가 생성기(make-metasky-parts.mjs)와 같은지, finish 가 완성 화면 값을 만드는지.  python test_mode_mark_sky.py
import os, types, numpy as np
import cable3_sky, cubo_finish_sky

src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "make-metasky-parts.mjs"), encoding="utf-8").read()
assert "[3, -2.8, -8.6].flatMap" in src and "cyl(2.1, 0.3, 0.25, -11, y)" in src and "cyl(2.1, 0.3, 0.25, 11, y)" in src, "생성기 LED 자리가 바뀜 — cable3_sky.LED_* 를 맞출 것"
b = cable3_sky.mode_mark([0, 0, 0], np.eye(3), ["R2", "G4"])
c = [np.mean(x["pts"], axis=0).round(2).tolist() for x in b]
assert c == [[-11, 7.35, 2.8], [11, 7.35, -3]] and [x["color"] for x in b] == [0xe0182d, 0x7ed321], c
A = types.SimpleNamespace(meta={})
cubo_finish_sky.finish(A, types.SimpleNamespace(p=[0, 0, 0], R=np.eye(3)), ["R2"])
assert len(A.meta["finalBands"]) == 1 and A.meta["finalMark"] == {"type": "caution", "label": "리모컨 모드", "leds": ["R2"], "ports": ["L-M", "R-M"]}
print("OK")
