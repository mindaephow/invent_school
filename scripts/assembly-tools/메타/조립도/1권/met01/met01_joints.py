# 디펜더 관절 등록 — 관절이 이미 있으면 멈춘다. 실행(assembly-tools 에서): python 메타/조립도/1권/met01/met01_joints.py
# 도는 곳 = 모터 축에 끼운 바퀴 2개(11번). 바퀴에 붙은 30·10서포트와 5볼트가 같이 돈다(10번).
import json, os, sys, urllib.request
sys.path.insert(0, os.getcwd())
import _jq_meta as q
A = "met-1-met01"; NOTE = "[색칠할 부품 = part_a, 좌표는 part_a 기준 로컬 mm] [모터직결] "
def post(t, rows):
    urllib.request.urlopen(urllib.request.Request(q.U + "/rest/v1/" + t, data=json.dumps(rows).encode("utf-8"), method="POST",
        headers={"apikey": q.K, "Authorization": "Bearer " + q.K, "Content-Type": "application/json", "Prefer": "return=minimal"})); print(t, len(rows), "등록")
if q.get("ivs_assembly_joints", "assembly_id=eq.%s&select=joint_id" % A): sys.exit("이미 등록됨")
J, G = [], []
for k, side in ((1, "왼쪽"), (2, "오른쪽")):
    m = ["5볼트 %d번" % (16 + k), "작은바퀴 %d번" % k, "5볼트 %d번" % (11 + 2 * k), "5볼트 %d번" % (12 + 2 * k), "30서포트 %d번" % (2 + k), "10서포트 %d번" % (2 + k)]
    J.append(dict(assembly_id=A, joint_id="wheel_axis%d" % k, name=side + " 바퀴 축(모터 구동)", step=11, group_id="wheel%d" % k, kind="axis", rides_group_id=None, is_driver=True,
        part_a=m[0], part_b=m[1], pivot_x=0, pivot_y=-0.6, pivot_z=0, axis_x=0, axis_y=1, axis_z=0, min_angle=None, max_angle=None,
        note=NOTE + side + " DC모터 육각 축에 끼운 작은바퀴."))
    G.append(dict(assembly_id=A, group_id="wheel%d" % k, name=side + " 바퀴 묶음", parent_group_id=None, kind="body", link_length=None, root_joint_id="wheel_axis%d" % k,
        members=[{"name": n} for n in m], note="바퀴에 붙은 30·10서포트와 5볼트가 같이 돈다(10·11번)."))
post("ivs_assembly_joint_groups", G); post("ivs_assembly_joints", J)
