# 덤프로봇 스카니아 관절 등록 — 있는 관절은 건너뛴다. 실행(assembly-tools 에서): python 메타/조립도/2권/met16/met16_joints.py
# 4번: 링크볼트(둘째 판이 첫 판 7번 칸에서 돈다). 5번: 서보 육각 축(혼·첫 판이 서보와 함께 돈다, 8볼트).
import json, os, sys, urllib.request
sys.path.insert(0, os.getcwd())
import _jq_meta as q
A = "met-2-met16"; NOTE = "[색칠할 부품 = part_a, 좌표는 part_a 기준 로컬 mm] "
def post(t, rows):
    urllib.request.urlopen(urllib.request.Request(q.U + "/rest/v1/" + t, data=json.dumps(rows).encode("utf-8"), method="POST",
        headers={"apikey": q.K, "Authorization": "Bearer " + q.K, "Content-Type": "application/json", "Prefer": "return=minimal"})); print(t, len(rows), "등록")
HAVE = {j["joint_id"] for j in q.get("ivs_assembly_joints", "assembly_id=eq.%s&select=joint_id" % A)}
def joint(jid, name, step, gid, a, b, rides, driver, note):
    return dict(assembly_id=A, joint_id=jid, name=name, step=step, group_id=gid, kind="axis", rides_group_id=rides, is_driver=driver, part_a=a, part_b=b,
        pivot_x=0, pivot_y=-0.6, pivot_z=0, axis_x=0, axis_y=1, axis_z=0, min_angle=None, max_angle=None, note=NOTE + note)
def group(gid, name, parent, root, members, note, length=None):
    return dict(assembly_id=A, group_id=gid, name=name, parent_group_id=parent, kind="body", link_length=length, root_joint_id=root, members=[{"name": n} for n in members], note=note)
J = [joint("servo_arm", "서보 팔 축", 5, "servo_arm", "8볼트 14번", "서보모터 1번", None, True, "[모터직결] 서보 육각 축에 끼운 모터 혼을 8볼트로 조인 곳(5번)."),
     joint("link_pin", "링크볼트 축", 4, "link1", "링크볼트 1번", "17프레임 1번", "servo_arm", False, "첫 판 7번 칸의 링크볼트에서 둘째 판이 돈다(4번).")]
G = [group("servo_arm", "서보 팔 묶음", None, "servo_arm", ("8볼트 14번", "모터 혼 1번", "17프레임 1번", "8볼트 13번"), "모터 혼과 첫 판이 서보와 함께 돈다(5번)."),
     group("link1", "연결판", "servo_arm", "link_pin", ("17프레임 2번", "링크볼트 1번", "너트 9번"), "둘째 판(4번).")]
J = [j for j in J if j["joint_id"] not in HAVE]; G = [g for g in G if g["root_joint_id"] not in HAVE]
if G: post("ivs_assembly_joint_groups", G)
if J: post("ivs_assembly_joints", J)
