# 퍼피 관절 등록 — 관절이 이미 있으면 멈춘다. 실행(assembly-tools 에서): python 메타/조립도/1권/met02/met02_joints.py
# 바퀴는 육각 구멍이 육각 서포트에 물려 다리와 한 몸이다. 도는 곳은 모터 축(8볼트로 조인 곳) 두 군데뿐.
import json, os, sys, urllib.request
sys.path.insert(0, os.getcwd())
import _jq_meta as q
A = "met-1-met02"; NOTE = "[색칠할 부품 = part_a, 좌표는 part_a 기준 로컬 mm] [모터직결] "
def post(t, rows):
    urllib.request.urlopen(urllib.request.Request(q.U + "/rest/v1/" + t, data=json.dumps(rows).encode("utf-8"), method="POST",
        headers={"apikey": q.K, "Authorization": "Bearer " + q.K, "Content-Type": "application/json", "Prefer": "return=minimal"})); print(t, len(rows), "등록")
if q.get("ivs_assembly_joints", "assembly_id=eq.%s&select=joint_id" % A): sys.exit("이미 등록됨")
J, G = [], []
for no, side, bolt, mo, k, sup, nuts in (("1", "왼쪽", 11, 1, 2, 8, (13, 14)), ("2", "오른쪽", 12, 2, 1, 7, (11, 12))):
    leg = ["8볼트 %d번" % bolt, "모터 혼 %d번" % k, "17프레임 %d번" % k, "작은바퀴 %d번" % k, "10서포트 %d번" % sup, "8볼트 %d번" % (8 + k), "5볼트 %d번" % (10 + k)] + ["너트 %d번" % n for n in nuts]
    J.append(dict(assembly_id=A, joint_id="leg_axis" + no, name=side + " 바퀴 다리 축(모터 구동)", step=7, group_id="leg" + no, kind="axis", rides_group_id=None, is_driver=True,
        part_a=leg[0], part_b="DC모터 %d번" % mo, pivot_x=0, pivot_y=-0.6, pivot_z=0, axis_x=0, axis_y=1, axis_z=0, min_angle=None, max_angle=None,
        note=NOTE + side + " DC모터 육각 축에 끼운 모터 혼. 프레임·바퀴가 한 묶음으로 같이 돈다."))
    G.append(dict(assembly_id=A, group_id="leg" + no, name=side + " 바퀴 다리 묶음", parent_group_id=None, kind="body", link_length=None, root_joint_id="leg_axis" + no,
        members=[{"name": n} for n in leg], note="바퀴는 육각 서포트에 물려 다리와 함께 돈다(7번)."))
post("ivs_assembly_joint_groups", G); post("ivs_assembly_joints", J)
