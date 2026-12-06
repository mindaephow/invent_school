p='큐보/조립도/1권/eqc01/진행기록.md'
s=open(p,encoding='utf8',newline='').read(); nl='\r\n' if '\r\n' in s else '\n'
i=s.index('- 상태(')
line="- 상태(2026-12-06): **14 카메라·16~18번 완성(작업자, 감독 판정·증거 전)**: 14 카메라 θ−2.48 φ0.60. 16 = T 자리 그대로(1단 윗돌기 ← h1·h3), 카메라 θ0.87 φ0.90(18점 1.71px, 뒤·+Z 쪽). 17 = 부싱축·초록·고무링을 파랑 판 h24(끝 홈) → h14(넷째 가운데 교점)로, θ−0.48 φ0.75(11점 1.67px). 18 = 판을 몸 가운데로(M5.p4·p5 → h11·h12, p3 → 끝 홈 h15), 띄움은 E6 값을 연결점에서 계산(6.4), θ0.96 φ0.93(19점 1.39px). 16~18 격자·그림 DB 올림. ⚠ 16 T 띄움 108.6(auto_hover) 높음, ⚠ 17 초록 꺾인 팔 끝 투영 차이, ⚠ joincheck 6건(5~8번 목 프레임에 브릭 돌기, 이번에 안 고침)."
s=s[:i]+line+nl+s[i:]
open(p,'w',encoding='utf8',newline='').write(s)
q='큐보/규칙/규칙대기.md'
t=open(q,encoding='utf8',newline='').read(); nl='\r\n' if '\r\n' in t else '\n'
rows=["- eqc01 18번 | EQ E6 덮인 길 띄움을 계산하는 규칙 도구가 없음(auto_hover 는 늘리기만 함). 4_막힐때 표의 'eqc01 18번 hover=6' 문장은 이제 옛 값 | 스크립트에서 (돌기 높이 + 덮은 틈)/2 를 연결점에서 계산해 hover=_h18 | moves 에 E6 띄움 함수, 4_막힐때·E6 문장 갱신",
"- eqc01 16번 | auto_hover 가 T 프레임을 108.6 까지 띄움(꺾인 1×9 프레임의 축정렬 상자가 길을 막은 것으로 읽는 듯, 추정) — 화면에서 T 가 머리 높이에 뜸 | 손대지 않음 | auto_hover 길 검사를 부품 윤곽(check_local 띄우는 길과 같은 방식)으로",
"- eqc01 16~18번 | mkfit3d 격자를 새로 만들고 build --write 해도 화면 홀라인·카메라 칩이 옛 '파일 없음' 빨강 — verify_step.py 를 돌려야 반영 | verify_step 14 16 17 18 뒤 build --write | ③ 8·9단계에 verify_step 을 적거나 build 가 칩을 새로 계산",
"- eqc01 17번 | 1×2 둔각프레임 꺾인 팔 끝이 책 17번 투영보다 아래(수십 px, 부품 꺾임 규격 추정) | 손대지 않음 | EQ 둔각프레임 각·길이를 책 사진으로 다시 확인"]
open(q,'w',encoding='utf8',newline='').write(t+('' if t.endswith('\n') else nl)+nl.join(rows)+nl)
