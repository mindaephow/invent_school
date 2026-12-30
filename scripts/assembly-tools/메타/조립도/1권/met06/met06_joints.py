# 자동차로봇 스피드 관절 등록(작은바퀴 = DC모터 직결) — 이미 있으면 멈춘다. 실행(assembly-tools 에서): python 메타/조립도/1권/met06/met06_joints.py
import json, os, sys, urllib.request
sys.path.insert(0, os.getcwd())
import _jq_meta as q
A = "met-1-met06"; NOTE = "[색칠할 부품 = part_a, 좌표는 part_a 기준 로컬 mm] [모터직결] "
def post(t, rows):
    urllib.request.urlopen(urllib.request.Request(q.U + "/rest/v1/" + t, data=json.dumps(rows).encode("utf-8"), method="POST",
        headers={"apikey": q.K, "Authorization": "Bearer " + q.K, "Content-Type": "application/json", "Prefer": "return=minimal"})); print(t, len(rows), "등록")
if q.get("ivs_assembly_joints", "assembly_id=eq.%s&select=joint_id" % A): sys.exit("이미 등록됨")
J, G = [], []
for no, side, k, bolt in (("1", "+Z", 1, 13), ("2", "-Z", 2, 14)):
    wheel = ["작은바퀴 %d번" % k, "5볼트 %d번" % bolt]
    J.append(dict(assembly_id=A, joint_id="wheel_axis" + no, name=side + " 작은바퀴 축(모터 구동)", step=4, group_id="wheel" + no, kind="axis", rides_group_id=None, is_driver=True,
        part_a=wheel[1], part_b="DC모터 %d번" % k, pivot_x=0, pivot_y=0, pivot_z=0, axis_x=0, axis_y=1, axis_z=0, min_angle=None, max_angle=None,
        note=NOTE + side + " DC모터 육각 축에 끼운 작은바퀴와 고정 볼트."))
    G.append(dict(assembly_id=A, group_id="wheel" + no, name=side + " 작은바퀴 묶음", parent_group_id=None, kind="body", link_length=None, root_joint_id="wheel_axis" + no,
        members=[{"name": n} for n in wheel], note="바퀴와 5볼트가 모터 축과 함께 돈다(4번)."))
post("ivs_assembly_joint_groups", G); post("ivs_assembly_joints", J)
