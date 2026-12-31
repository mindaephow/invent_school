# 샷건 관절 등록 — 이미 있으면 멈춘다. 실행(assembly-tools 에서): python 메타/조립도/1권/met09/met09_joints.py
# 7번: 모터 혼+111프레임이 8번에서 차대(10서포트)에 고정되므로, 도는 쪽은 DC모터 몸통(그 위 총열 묶음)이다. 9~19번에서 모터 위에 올라가는 부품은 그 번호에서 members 에 더한다.
import json, os, sys, urllib.request
sys.path.insert(0, os.getcwd())
import _jq_meta as q
A = "met-1-met09"
def post(t, rows):
    urllib.request.urlopen(urllib.request.Request(q.U + "/rest/v1/" + t, data=json.dumps(rows).encode("utf-8"), method="POST",
        headers={"apikey": q.K, "Authorization": "Bearer " + q.K, "Content-Type": "application/json", "Prefer": "return=minimal"})); print(t, len(rows), "등록")
if q.get("ivs_assembly_joints", "assembly_id=eq.%s&select=joint_id" % A): sys.exit("이미 등록됨")
members = ["DC모터 1번"] + ["30서포트 %d번" % n for n in (1, 2, 3)] + ["5볼트 %d번" % n for n in (7, 8, 9)]
post("ivs_assembly_joint_groups", [dict(assembly_id=A, group_id="turret", name="모터 위 회전 묶음", parent_group_id=None, kind="body", link_length=None, root_joint_id="turret_axis",
    members=[{"name": n} for n in members], note="DC모터 몸통이 혼(111프레임으로 차대에 고정) 위에서 돈다(7번).")])
post("ivs_assembly_joints", [dict(assembly_id=A, joint_id="turret_axis", name="총 좌우 회전 축(모터 구동)", step=7, group_id="turret", kind="axis", rides_group_id=None, is_driver=True,
    part_a="8볼트 5번", part_b="DC모터 1번", pivot_x=0, pivot_y=-0.6, pivot_z=0, axis_x=0, axis_y=1, axis_z=0, min_angle=None, max_angle=None,
    note="[색칠할 부품 = part_a, 좌표는 part_a 기준 로컬 mm] [모터직결] DC모터 육각 축에 끼운 모터 혼을 8볼트로 조인 곳. 혼·111프레임은 차대에 고정되고 모터 몸통이 돈다.")])
