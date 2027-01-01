# 악어로봇 크로커 관절 등록 — 있는 관절은 건너뛴다. 실행(assembly-tools 에서): python 메타/조립도/2권/met18/met18_joints.py
import json, os, sys, urllib.request
sys.path.insert(0, os.getcwd())
import _jq_meta as q
A = "met-2-met18"; NOTE = "[색칠할 부품 = part_a, 좌표는 part_a 기준 로컬 mm] [모터직결] "
def post(t, rows):
    urllib.request.urlopen(urllib.request.Request(q.U + "/rest/v1/" + t, data=json.dumps(rows).encode("utf-8"), method="POST",
        headers={"apikey": q.K, "Authorization": "Bearer " + q.K, "Content-Type": "application/json", "Prefer": "return=minimal"})); print(t, len(rows), "등록")
HAVE = {j["joint_id"] for j in q.get("ivs_assembly_joints", "assembly_id=eq.%s&select=joint_id" % A)}
J, G = [], []
# 6번 작은기어: DC모터 축(p1)에 직접 끼움(고정 볼트 없음) — 색칠 부품 = 축이 달린 DC모터, 기어는 members. DC모터 1번 = -X = 오른쪽
for no, side in (("1", "오른쪽"), ("2", "왼쪽")):
    J.append(dict(assembly_id=A, joint_id="gear" + no, name=side + " 작은기어 축", step=6, group_id="gear" + no, kind="axis", rides_group_id=None, is_driver=True,
        part_a="DC모터 %s번" % no, part_b="작은기어 %s번" % no, pivot_x=9, pivot_y=20.9, pivot_z=0, axis_x=0, axis_y=1, axis_z=0, min_angle=None, max_angle=None,
        note=NOTE + side + " DC모터 축에 끼운 작은기어(고정 볼트 없음)."))
    G.append(dict(assembly_id=A, group_id="gear" + no, name=side + " 작은기어", parent_group_id=None, kind="body", link_length=None, root_joint_id="gear" + no,
        members=[{"name": "작은기어 %s번" % no}], note="모터 축과 함께 돈다(6번)."))
# 10번 링크볼트: 가로 17프레임(1번)에 겹친 세로 17프레임(2번)이 링크볼트 축으로 돈다(색칠 = 링크볼트, 도는 부품 = 세로 프레임)
J.append(dict(assembly_id=A, joint_id="link1", name="링크볼트 연결", step=10, group_id="link1", kind="axis", rides_group_id=None, is_driver=False,
    part_a="링크볼트 1번", part_b="17프레임 2번", pivot_x=0, pivot_y=0.9, pivot_z=0, axis_x=0, axis_y=1, axis_z=0, min_angle=None, max_angle=None,
    note="[색칠할 부품 = part_a, 좌표는 part_a 기준 로컬 mm] 링크볼트 하나로 물린 곳(10번)."))
G.append(dict(assembly_id=A, group_id="link1", name="링크 세로 프레임", parent_group_id=None, kind="body", link_length=None, root_joint_id="link1",
    members=[{"name": "17프레임 2번"}], note="링크볼트 축으로 돈다(10번)."))
# 11번 서보모터 출력축에 끼운 모터 혼(링크 묶음) — 색칠 = 축이 달린 서보모터. 링크볼트 관절(link1)은 이 묶음 위의 2단 관절
J.append(dict(assembly_id=A, joint_id="servo1", name="서보모터 축", step=11, group_id="servo1", kind="axis", rides_group_id=None, is_driver=True,
    part_a="서보모터 1번", part_b="모터 혼 1번", pivot_x=9, pivot_y=20.9, pivot_z=0, axis_x=0, axis_y=1, axis_z=0, min_angle=None, max_angle=None,
    note=NOTE + "서보 출력축에 끼운 모터 혼(11번)."))
G.append(dict(assembly_id=A, group_id="servo1", name="서보혼 링크", parent_group_id=None, kind="body", link_length=None, root_joint_id="servo1",
    members=[{"name": n} for n in ("모터 혼 1번", "17프레임 1번", "링크볼트 1번", "8볼트 17번", "8볼트 18번", "너트 19번", "너트 20번")], note="서보 축과 함께 돈다(11번)."))
# 13번 경첩: 통 가운데(로컬 원점)의 핀, 축 = 로컬 x. 아래 날개에 달릴 부품은 뒤 번호에서 members 에 넣는다
for _n, _plate in ((1, 3), (2, 4)):
    J.append(dict(assembly_id=A, joint_id="hinge%d" % _n, name="경첩 %d" % _n, step=13, group_id="hinge%d" % _n, kind="axis", rides_group_id=None, is_driver=False,
        part_a="경첩 %d번" % _n, part_b="37프레임 %d번" % _plate, pivot_x=0, pivot_y=0, pivot_z=0, axis_x=1, axis_y=0, axis_z=0, min_angle=None, max_angle=None,
        note="[색칠할 부품 = part_a, 좌표는 part_a 기준 로컬 mm] 37프레임 끝 경첩의 핀(13번)."))
    G.append(dict(assembly_id=A, group_id="hinge%d" % _n, name="경첩 %d 날개" % _n, parent_group_id=None, kind="body", link_length=None, root_joint_id="hinge%d" % _n,
        members=[], note="뒤 번호에서 날개에 달릴 부품을 넣는다."))
# 17번: 위판 묶음(15·16번 부품 + 17번 볼트·너트)이 경첩 핀을 축으로 열린다 — 두 경첩 묶음 모두의 members
UPPER = ["메인프레임 2번"] + ["30서포트 %d번" % i for i in range(1, 6)] + ["23브라켓 3번", "26브라켓 1번", "26브라켓 2번"] + ["8볼트 %d번" % i for i in range(23, 38)] + ["너트 %d번" % i for i in range(25, 35)]
# 18번 링크볼트(2번): 세로 17프레임 끝과 위판에 매달린 23브라켓 끝 구멍 — 닫힌 링크의 둘째 축
J.append(dict(assembly_id=A, joint_id="link2", name="링크와 위판 연결", step=18, group_id="link2", kind="axis", rides_group_id="link1", is_driver=False,
    part_a="링크볼트 2번", part_b="23브라켓 3번", pivot_x=0, pivot_y=0.9, pivot_z=0, axis_x=0, axis_y=1, axis_z=0, min_angle=None, max_angle=None,
    note="[색칠할 부품 = part_a, 좌표는 part_a 기준 로컬 mm] 링크볼트 하나로 물린 곳(18번)."))
G.append(dict(assembly_id=A, group_id="link2", name="링크 위 끝", parent_group_id="link1", kind="body", link_length=None, root_joint_id="link2", members=[], note="18번 링크볼트."))
# 19번 눈 바퀴: 5볼트 축으로 돈다(색칠 = 링크볼트, 도는 부품 = 바퀴). 위판(hinge1)에 실려 움직인다
for _n in (1, 2):
    J.append(dict(assembly_id=A, joint_id="wheel%d" % _n, name="눈 바퀴 %d" % _n, step=19, group_id="wheel%d" % _n, kind="axis", rides_group_id="hinge1", is_driver=False,
        part_a="5볼트 %d번" % (_n + 29), part_b="데코바퀴 %d번" % _n, pivot_x=0, pivot_y=0.9, pivot_z=0, axis_x=0, axis_y=1, axis_z=0, min_angle=None, max_angle=None,
        note="[색칠할 부품 = part_a, 좌표는 part_a 기준 로컬 mm] 10서포트에 5볼트로 단 데코바퀴(19번)."))
    G.append(dict(assembly_id=A, group_id="wheel%d" % _n, name="눈 바퀴 %d" % _n, parent_group_id="hinge1", kind="body", link_length=None, root_joint_id="wheel%d" % _n,
        members=[{"name": "데코바퀴 %d번" % _n}], note="5볼트 축으로 돈다(19번)."))
UPPER += ["링크볼트 2번", "너트 35번", "10서포트 6번", "10서포트 7번", "너트 36번", "너트 37번", "5볼트 30번", "5볼트 31번"]
J = [j for j in J if j["joint_id"] not in HAVE]; G = [g for g in G if g["root_joint_id"] not in HAVE]
if J: post("ivs_assembly_joint_groups", G); post("ivs_assembly_joints", J)
for t, f, body in (("ivs_assembly_joint_groups", "group_id=eq.hinge1", {"members": [{"name": n} for n in UPPER]}), ("ivs_assembly_joint_groups", "group_id=eq.hinge2", {"members": [{"name": n} for n in UPPER]}),
                   ("ivs_assembly_joint_groups", "group_id=eq.link1", {"parent_group_id": "servo1"}), ("ivs_assembly_joints", "joint_id=eq.link1", {"rides_group_id": "servo1"}),
                   ("ivs_assembly_joints", "joint_id=eq.wheel1", {"part_a": "5볼트 30번"}), ("ivs_assembly_joints", "joint_id=eq.wheel2", {"part_a": "5볼트 31번"})):
    urllib.request.urlopen(urllib.request.Request(q.U + "/rest/v1/%s?assembly_id=eq.%s&%s" % (t, A, f), data=json.dumps(body).encode("utf-8"), method="PATCH",
        headers={"apikey": q.K, "Authorization": "Bearer " + q.K, "Content-Type": "application/json", "Prefer": "return=minimal"})); print(t, body)
# 23번 링크너트를 살짝 푼 15서포트 — 39브라켓 구멍에서 돈다. 바퀴가 끼워지는 번호(24)로 등록(joint_gate 가 바퀴를 놓은 번호에서 찾는다). 24번에 큰기어·작은바퀴·5볼트를 같은 묶음에 넣는다
JA, GA = [], []
for _n in (1, 2):
    _bp = [-5.8, -4.2, 0]   # 39브라켓 h8
    JA.append(dict(assembly_id=A, joint_id="axle%d" % _n, name="뒷바퀴 축 %d" % _n, step=24, group_id="axle%d" % _n, kind="axis", rides_group_id=None, is_driver=False,
        part_a="39브라켓 %d번" % (_n + 2), part_b="15서포트 %d번" % _n, pivot_x=_bp[0], pivot_y=_bp[1], pivot_z=_bp[2], axis_x=0, axis_y=1, axis_z=0, min_angle=None, max_angle=None,
        note="[색칠할 부품 = part_a, 좌표는 part_a 기준 로컬 mm] 링크너트를 살짝 풀어 서포트가 돈다(23번)."))
    GA.append(dict(assembly_id=A, group_id="axle%d" % _n, name="뒷바퀴 %d" % _n, parent_group_id=None, kind="body", link_length=None, root_joint_id="axle%d" % _n,
        members=[{"name": m} for m in ("15서포트 %d번" % _n, "링크너트 %d번" % _n, "큰기어 %d번" % _n, "작은바퀴 %d번" % _n, "5볼트 %d번" % (41 + 2 * (_n - 1)))], note="서포트에 꿴 큰기어·바퀴가 함께 돈다(24번)."))
JA = [j for j in JA if j["joint_id"] not in HAVE]; GA = [g for g in GA if g["root_joint_id"] not in HAVE]
if JA: post("ivs_assembly_joint_groups", GA); post("ivs_assembly_joints", JA)
