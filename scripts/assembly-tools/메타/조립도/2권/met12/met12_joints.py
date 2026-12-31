# 레이싱카 스피드레이서 관절 등록 — 관절이 이미 있으면 건너뛴다. 실행(assembly-tools 에서): python 메타/조립도/2권/met12/met12_joints.py
# 4번 앞 데코바퀴(육각 홈 = 10서포트에 물림)는 서포트·5볼트·너트와 함께 돌고, 도는 곳은 서포트 돌기 ↔ 315프레임 1번 구멍(모터 없음).
import json, os, sys, urllib.request
sys.path.insert(0, os.getcwd())
import _jq_meta as q
A = "met-2-met12"; NOTE = "[색칠할 부품 = part_a, 좌표는 part_a 기준 로컬 mm] "
def post(t, rows):
    urllib.request.urlopen(urllib.request.Request(q.U + "/rest/v1/" + t, data=json.dumps(rows).encode("utf-8"), method="POST",
        headers={"apikey": q.K, "Authorization": "Bearer " + q.K, "Content-Type": "application/json", "Prefer": "return=minimal"})); print(t, len(rows), "등록")
HAVE = {j["joint_id"] for j in q.get("ivs_assembly_joints", "assembly_id=eq.%s&select=joint_id" % A)}
# 10번 반대쪽 앞바퀴도 같은 방식(315프레임 3번 = 오른쪽 팔)
W = [("wheel1", "wheel_axis1", "왼쪽", 4, ["10서포트 3번", "데코바퀴 1번", "5볼트 1번", "너트 3번"], "315프레임 1번"),
     ("wheel2", "wheel_axis2", "오른쪽", 10, ["10서포트 6번", "데코바퀴 2번", "5볼트 4번", "너트 10번"], "315프레임 3번")]
for g, jid, side, step, ms, base in W:
    if jid in HAVE: print(jid, "이미 등록됨"); continue
    post("ivs_assembly_joint_groups", [dict(assembly_id=A, group_id=g, name=side + " 앞바퀴 묶음", parent_group_id=None, kind="body", link_length=None, root_joint_id=jid,
        members=[{"name": n} for n in ms], note="바퀴가 육각 서포트에 물려 볼트·너트와 함께 돈다(%d번)." % step)])
    post("ivs_assembly_joints", [dict(assembly_id=A, joint_id=jid, name=side + " 앞 데코바퀴 축", step=step, group_id=g, kind="axis", rides_group_id=None, is_driver=False,
        part_a=ms[0], part_b=base, pivot_x=0, pivot_y=-5, pivot_z=0, axis_x=0, axis_y=1, axis_z=0, min_angle=None, max_angle=None,
        note=NOTE + "서포트 돌기가 팔 프레임 1열 구멍에서 돈다(모터 없음).")])

# 20번 뒷바퀴(중간바퀴): DC모터 육각 축에 바로 끼우고 너트 먼저 끼운 32모터볼트로 조인다 — 바퀴·너트·볼트가 모터 축과 함께 돈다(칠할 축 = 볼트)
B = [("wheel3", "wheel_axis3", "-Z", ["32모터볼트 1번", "중간바퀴 1번", "너트 21번"], "DC모터 1번"),
     ("wheel4", "wheel_axis4", "+Z", ["32모터볼트 2번", "중간바퀴 2번", "너트 22번"], "DC모터 2번")]
for g, jid, side, ms, base in B:
    if jid in HAVE: print(jid, "이미 등록됨"); continue
    post("ivs_assembly_joint_groups", [dict(assembly_id=A, group_id=g, name=side + " 뒷바퀴 묶음", parent_group_id=None, kind="body", link_length=None, root_joint_id=jid,
        members=[{"name": n} for n in ms], note="바퀴가 모터 육각 축에 물려 너트·32모터볼트와 함께 돈다(20번).")])
    post("ivs_assembly_joints", [dict(assembly_id=A, joint_id=jid, name=side + " 뒷바퀴 모터 축", step=20, group_id=g, kind="axis", rides_group_id=None, is_driver=True,
        part_a=ms[0], part_b=base, pivot_x=0, pivot_y=0, pivot_z=0, axis_x=0, axis_y=1, axis_z=0, min_angle=None, max_angle=None,
        note=NOTE + "[모터직결] DC모터 육각 축으로 도는 구동 바퀴.")])
