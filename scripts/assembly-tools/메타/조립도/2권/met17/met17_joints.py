# 로봇팔 메탈 글러브 서보 관절 등록(8번: 서보 축에 끼운 모터 혼·17프레임 묶음, 축 = 위에서 조인 8볼트). 이미 있는 관절은 건너뛴다.
# 실행(assembly-tools 에서): python 메타/조립도/2권/met17/met17_joints.py
import json, os, sys, urllib.request
sys.path.insert(0, os.getcwd())
import _jq_meta as q
A = "met-2-met17"; NOTE = "[색칠할 부품 = part_a, 좌표는 part_a 기준 로컬 mm] "
def post(t, rows):
    urllib.request.urlopen(urllib.request.Request(q.U + "/rest/v1/" + t, data=json.dumps(rows).encode("utf-8"), method="POST",
        headers={"apikey": q.K, "Authorization": "Bearer " + q.K, "Content-Type": "application/json", "Prefer": "return=minimal"})); print(t, len(rows), "등록")
HAVE = {r["joint_id"] for r in q.get("ivs_assembly_joints", "assembly_id=eq.%s&select=joint_id" % A)}
J = [dict(assembly_id=A, joint_id="servo_hand", name="서보 축", step=8, group_id="hand", kind="axis", rides_group_id=None, is_driver=True,
    part_a="8볼트 7번", part_b="서보모터 1번", pivot_x=0, pivot_y=-0.6, pivot_z=0, axis_x=0, axis_y=1, axis_z=0, min_angle=None, max_angle=None,
    note=NOTE + "[모터직결] 서보 축에 끼운 모터 혼과 17프레임. 축 = 8볼트.")]
G = [dict(assembly_id=A, group_id="hand", name="서보 혼 묶음", parent_group_id=None, kind="body", link_length=None, root_joint_id="servo_hand",
    members=[{"name": n} for n in ["17프레임 1번", "모터 혼 1번", "5볼트 13번", "5볼트 14번", "5서포트 1번", "5서포트 2번", "8볼트 7번",
    # 11번: 9·10번 묶음이 서보 귀 서포트에 조여져 합쳐진 것(8볼트 12·13번)
    "115프레임 1번", "115프레임 2번", "37프레임 1번", "10서포트 7번", "10서포트 8번", "8볼트 8번", "8볼트 9번", "8볼트 10번", "8볼트 11번", "8볼트 12번", "8볼트 13번", "너트 13번", "너트 14번"]], note="서보 혼과 함께 프레임·서포트가 돈다(8번).")]
if "servo_hand" in HAVE:   # 뒤 번호에서 묶음에 붙은 부품: 그룹 members 만 갱신
    urllib.request.urlopen(urllib.request.Request(q.U + "/rest/v1/ivs_assembly_joint_groups?assembly_id=eq.%s&group_id=eq.hand" % A, data=json.dumps({"members": G[0]["members"]}).encode("utf-8"), method="PATCH",
        headers={"apikey": q.K, "Authorization": "Bearer " + q.K, "Content-Type": "application/json", "Prefer": "return=minimal"})); sys.exit("members %d개 갱신" % len(G[0]["members"]))
post("ivs_assembly_joint_groups", G); post("ivs_assembly_joints", J)
