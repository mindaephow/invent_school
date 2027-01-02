# 터치배틀 뒤 팔 관절(서보 OUT4) 등록(17번). 실행: python 메타/조립도/3권/met24/met24_joints_rear.py
import json, os, sys, urllib.request
sys.path.insert(0, os.getcwd())
import _jq_meta as q
A = "met-3-met24"
def post(t, rows):
    urllib.request.urlopen(urllib.request.Request(q.U + "/rest/v1/" + t, data=json.dumps(rows).encode("utf-8"), method="POST",
        headers={"apikey": q.K, "Authorization": "Bearer " + q.K, "Content-Type": "application/json", "Prefer": "return=minimal"})); print(t, len(rows), "등록")
if q.get("ivs_assembly_joints", "assembly_id=eq.%s&joint_id=eq.arm_axis2&select=joint_id" % A): sys.exit("이미 등록됨")
members = ["323프레임 3번", "8볼트 8번", "8볼트 9번", "17프레임 2번", "모터 혼 2번", "너트 15번", "너트 16번", "5볼트 37번", "5볼트 38번", "22브라켓 9번", "5볼트 39번", "5볼트 40번", "22브라켓 10번", "8볼트 10번", "메인프레임 2번", "5볼트 41번", "5볼트 42번", "5볼트 43번", "5볼트 44번"]
post("ivs_assembly_joint_groups", [dict(assembly_id=A, group_id="arm2", name="뒤 팔 묶음", parent_group_id=None, kind="body", link_length=None, root_joint_id="arm_axis2", members=[{"name": n} for n in members], note="모터 혼이 뒤 서보 축에 끼워져 팔과 방패 전체가 돈다(17번).")])
post("ivs_assembly_joints", [dict(assembly_id=A, joint_id="arm_axis2", name="뒤 팔 축(서보 OUT4)", step=17, group_id="arm2", kind="axis", rides_group_id=None, is_driver=True,
    part_a="8볼트 10번", part_b="서보모터 2번", pivot_x=0, pivot_y=-0.6, pivot_z=0, axis_x=0, axis_y=1, axis_z=0, min_angle=None, max_angle=None,
    note="[색칠할 부품 = part_a, 좌표는 part_a 기준 로컬 mm] [모터직결] 서보 육각 축에 끼운 모터 혼. 팔 전체가 같이 돈다.")])
