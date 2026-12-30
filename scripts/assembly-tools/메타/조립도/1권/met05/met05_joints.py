# 축구로봇 스트라이커 관절 등록 — 관절이 이미 있으면 멈춘다. 실행(assembly-tools 에서): python 메타/조립도/1권/met05/met05_joints.py
# 바퀴는 DC모터 육각 축에 직접 끼우고 5볼트로 조인다(15번). 도는 곳은 모터 축 두 군데 — 바퀴·5볼트가 한 묶음.
import json, os, sys, urllib.request
sys.path.insert(0, os.getcwd())
import _jq_meta as q
A = "met-1-met05"; NOTE = "[색칠할 부품 = part_a, 좌표는 part_a 기준 로컬 mm] [모터직결] "
def post(t, rows):
    urllib.request.urlopen(urllib.request.Request(q.U + "/rest/v1/" + t, data=json.dumps(rows).encode("utf-8"), method="POST",
        headers={"apikey": q.K, "Authorization": "Bearer " + q.K, "Content-Type": "application/json", "Prefer": "return=minimal"})); print(t, len(rows), "등록")
if q.get("ivs_assembly_joints", "assembly_id=eq.%s&select=joint_id" % A): sys.exit("이미 등록됨")
J, G = [], []
for no, side, k in (("1", "왼쪽", 1), ("2", "오른쪽", 2)):   # 왼쪽 = -X(8번 DC모터 1번), 오른쪽 = +X(9번 DC모터 2번)
    bolt = "5볼트 %d번" % (18 + k)
    J.append(dict(assembly_id=A, joint_id="wheel_axis" + no, name=side + " 바퀴 축(모터 구동)", step=15, group_id="wheel" + no, kind="axis", rides_group_id=None, is_driver=True,
        part_a=bolt, part_b="DC모터 %d번" % k, pivot_x=0, pivot_y=0, pivot_z=0, axis_x=0, axis_y=1, axis_z=0, min_angle=None, max_angle=None,
        note=NOTE + side + " DC모터 육각 축에 끼운 작은바퀴를 5볼트로 조인 축."))
    G.append(dict(assembly_id=A, group_id="wheel" + no, name=side + " 바퀴 묶음", parent_group_id=None, kind="body", link_length=None, root_joint_id="wheel_axis" + no,
        members=[{"name": bolt}, {"name": "작은바퀴 %d번" % k}], note="바퀴와 5볼트가 모터 축과 함께 돈다(15번)."))
post("ivs_assembly_joint_groups", G); post("ivs_assembly_joints", J)
