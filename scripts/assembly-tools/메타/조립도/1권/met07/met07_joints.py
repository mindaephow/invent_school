# 전투로봇 파이터 관절 등록(14번) — 관절이 이미 있으면 멈춘다. 실행(assembly-tools 에서): python 메타/조립도/1권/met07/met07_joints.py
# 바퀴는 육각 서포트에 물려 팔과 한 몸이다. 도는 곳은 DC모터 축(8볼트로 조인 곳) 두 군데뿐.
import json, os, sys, urllib.request
sys.path.insert(0, os.getcwd())
import _jq_meta as q
A = "met-1-met07"; NOTE = "[색칠할 부품 = part_a, 좌표는 part_a 기준 로컬 mm] [모터직결] "
def post(t, rows):
    urllib.request.urlopen(urllib.request.Request(q.U + "/rest/v1/" + t, data=json.dumps(rows).encode("utf-8"), method="POST",
        headers={"apikey": q.K, "Authorization": "Bearer " + q.K, "Content-Type": "application/json", "Prefer": "return=minimal"})); print(t, len(rows), "등록")
if q.get("ivs_assembly_joints", "assembly_id=eq.%s&select=joint_id" % A): sys.exit("이미 등록됨")
r = lambda n, *ks: ["%s %d번" % (n, k) for k in ks]
J, G = [], []
for no, side, bolt, mo, members in (
        ("1", "왼쪽", 23, 1, r("8볼트", 23, 17, 18, 19) + r("모터 혼", 1) + r("111프레임", 1) + r("115프레임", 3) + r("10서포트", 1, 2) + r("데코바퀴", 1) + r("작은바퀴", 1) + r("5볼트", 21, 22) + r("너트", 21, 22, 23, 24, 25)),
        ("2", "오른쪽", 24, 2, r("8볼트", 24, 20, 21, 22) + r("모터 혼", 2) + r("111프레임", 2) + r("115프레임", 4) + r("10서포트", 3, 4) + r("데코바퀴", 2) + r("작은바퀴", 2) + r("5볼트", 23, 24) + r("너트", 26, 27, 28, 29, 30))):
    J.append(dict(assembly_id=A, joint_id="arm_axis" + no, name=side + " 팔 축(모터 구동)", step=14, group_id="arm" + no, kind="axis", rides_group_id=None, is_driver=True,
        part_a="8볼트 %d번" % bolt, part_b="DC모터 %d번" % mo, pivot_x=0, pivot_y=-0.6, pivot_z=0, axis_x=0, axis_y=1, axis_z=0, min_angle=None, max_angle=None,
        note=NOTE + side + " DC모터 육각 축에 끼운 모터 혼. 팔 프레임과 바퀴 2개가 한 묶음으로 같이 돈다."))
    G.append(dict(assembly_id=A, group_id="arm" + no, name=side + " 팔 묶음", parent_group_id=None, kind="body", link_length=None, root_joint_id="arm_axis" + no,
        members=[{"name": n} for n in members], note="바퀴는 육각 서포트에 물려 팔과 함께 돈다(14번)."))
post("ivs_assembly_joint_groups", G); post("ivs_assembly_joints", J)
