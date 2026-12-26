# 블레이드 배틀로봇 16번 관절 등록(G11): 서보모터 출력축(12볼트)으로 도는 515 판 묶음. 뒤 바퀴 묶음(wheel1·wheel2)은 이 묶음에 올라탄다. 이미 있으면 건너뜀.
import os, sys, json, urllib.request
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", ".."))
os.chdir(sys.path[0]); sys.stdout.reconfigure(encoding="utf-8")
import _jq
A = "cubo-4-bladebattle"
def req(method, path, body):
    r = urllib.request.Request(_jq.U + '/rest/v1/' + path, data=json.dumps(body).encode('utf-8'), method=method,
        headers={'apikey': _jq.K, 'Authorization': 'Bearer ' + _jq.K, 'Content-Type': 'application/json', 'Prefer': 'return=minimal'})
    urllib.request.urlopen(r); print(method, path.split("?")[0])
if _jq.get("ivs_assembly_joints", "assembly_id=eq.%s&joint_id=eq.servo_axis1&select=joint_id" % A): sys.exit("이미 등록됨")
names = ["12볼트 2번", "둥근서보혼 1번", "515프레임 2번"] + ["리벳 %d번" % i for i in (13, 14, 15, 16)] + ["25프레임 %d번" % i for i in (1, 2, 3, 4)] + ["2단블록 %d번" % i for i in (1, 2, 3, 4)]
req("POST", "ivs_assembly_joint_groups", [dict(assembly_id=A, group_id="servo1", name="서보 판 묶음", parent_group_id=None, kind="body", link_length=None, root_joint_id="servo_axis1",
    members=[{"name": n} for n in names], note="서보혼·리벳·515 판·25프레임·2단블록이 서보 축으로 같이 돈다.")])
req("POST", "ivs_assembly_joints", [dict(assembly_id=A, joint_id="servo_axis1", name="서보모터 축", step=16, group_id="servo1", kind="axis", rides_group_id=None, is_driver=True,
    part_a="12볼트 2번", part_b="515프레임 2번", pivot_x=0, pivot_y=0, pivot_z=0, axis_x=0, axis_y=1, axis_z=0, min_angle=None, max_angle=None,
    note="[색칠할 부품 = part_a, 좌표는 part_a 기준 로컬 mm] 서보모터 출력축에 12볼트로 고정한 둥근서보혼 — 위의 판 묶음이 같이 돈다(서보 구동). 회전 범위는 교재 확인 필요.")])
req("PATCH", "ivs_assembly_joint_groups?assembly_id=eq.%s&group_id=in.(wheel1,wheel2)" % A, {"parent_group_id": "servo1"})
