# 투석기로봇 캐터 관절 등록 — 관절이 이미 있으면 건너뛴다. 실행(assembly-tools 에서): python 메타/조립도/2권/met19/met19_joints.py
# 11번 앞 중간바퀴: 32볼트·10서포트·바퀴·너트가 한 묶음, 도는 곳은 서포트 수나사 ↔ 315프레임 끝 구멍(모터 없음).
import json, os, sys, urllib.request
sys.path.insert(0, os.getcwd())
import _jq_meta as q
A = "met-2-met19"; NOTE = "[색칠할 부품 = part_a, 좌표는 part_a 기준 로컬 mm] "
def post(t, rows):
    urllib.request.urlopen(urllib.request.Request(q.U + "/rest/v1/" + t, data=json.dumps(rows).encode("utf-8"), method="POST",
        headers={"apikey": q.K, "Authorization": "Bearer " + q.K, "Content-Type": "application/json", "Prefer": "return=minimal"})); print(t, len(rows), "등록")
HAVE = {j["joint_id"] for j in q.get("ivs_assembly_joints", "assembly_id=eq.%s&select=joint_id" % A)}
for g, jid, side, mem, base in (("wheel1", "wheel_axis1", "+Z", ["32볼트 1번", "중간바퀴 1번", "10서포트 11번", "너트 29번"], "315프레임 1번"),
                                ("wheel2", "wheel_axis2", "-Z", ["32볼트 2번", "중간바퀴 2번", "10서포트 12번", "너트 30번"], "315프레임 2번")):
    if jid in HAVE: print(jid, "이미 있음"); continue
    post("ivs_assembly_joint_groups", [dict(assembly_id=A, group_id=g, name=side + " 바퀴 묶음", parent_group_id=None, kind="body", link_length=None, root_joint_id=jid,
        members=[{"name": n} for n in mem], note="32볼트·10서포트·바퀴·너트가 함께 돈다(11번).")])
    post("ivs_assembly_joints", [dict(assembly_id=A, joint_id=jid, name=side + " 바퀴 축", step=11, group_id=g, kind="axis", rides_group_id=None, is_driver=False,
        part_a=mem[0], part_b=base, pivot_x=0, pivot_y=0, pivot_z=0, axis_x=0, axis_y=1, axis_z=0, min_angle=None, max_angle=None,
        note=NOTE + side + " 10서포트 수나사가 315프레임 끝 구멍 1곳에만 끼워져 그 축으로 돈다.")])
