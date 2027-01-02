# 터치배틀 관절 등록(15번 바퀴 4개, 모터직결, part_a = 고정 볼트) — 이미 있으면 멈춘다. 실행(assembly-tools 에서): python 메타/조립도/3권/met24/met24_joints_wheels.py
import json, os, sys, urllib.request
sys.path.insert(0, os.getcwd())
import _jq_meta as q
A = "met-3-met24"; NOTE = "[색칠할 부품 = part_a, 좌표는 part_a 기준 로컬 mm] "
def post(t, rows):
    urllib.request.urlopen(urllib.request.Request(q.U + "/rest/v1/" + t, data=json.dumps(rows).encode("utf-8"), method="POST",
        headers={"apikey": q.K, "Authorization": "Bearer " + q.K, "Content-Type": "application/json", "Prefer": "return=minimal"})); print(t, len(rows), "등록")
if q.get("ivs_assembly_joints", "assembly_id=eq.%s&joint_id=eq.drive_axis1&select=joint_id" % A): sys.exit("이미 등록됨")
groups, joints = [], []
for k in range(1, 5):
    gid, jid = "drive%d" % k, "drive_axis%d" % k
    groups.append(dict(assembly_id=A, group_id=gid, name="바퀴 %d" % k, parent_group_id=None, kind="body", link_length=None, root_joint_id=jid,
        members=[{"name": "중간바퀴 %d번" % k}, {"name": "32볼트 %d번" % k}], note="중간바퀴가 DC모터 축에 끼워져 32볼트와 함께 돈다(15번)."))
    joints.append(dict(assembly_id=A, joint_id=jid, name="바퀴 축 %d" % k, step=15, group_id=gid, kind="axis", rides_group_id=None, is_driver=True,
        part_a="32볼트 %d번" % k, part_b="DC모터 %d번" % k, pivot_x=0, pivot_y=0, pivot_z=0, axis_x=0, axis_y=1, axis_z=0, min_angle=None, max_angle=None,
        note=NOTE + "[모터직결] DC모터 축에 바로 끼운 바퀴."))
post("ivs_assembly_joint_groups", groups); post("ivs_assembly_joints", joints)
