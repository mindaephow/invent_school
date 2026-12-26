# 블레이드 배틀로봇 22번 관절 등록(G11): 5번 구동 DC모터 십자 구멍(±Z)에 직접 꽂힌 앞 중간바퀴 2벌(축·바퀴·부시 2). 이미 있으면 건너뜀.
import os, sys, json, urllib.request
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", ".."))
os.chdir(sys.path[0]); sys.stdout.reconfigure(encoding="utf-8")
import _jq
A = "cubo-4-bladebattle"
def post(t, rows):
    r = urllib.request.Request(_jq.U + '/rest/v1/' + t, data=json.dumps(rows).encode('utf-8'), method='POST',
        headers={'apikey': _jq.K, 'Authorization': 'Bearer ' + _jq.K, 'Content-Type': 'application/json', 'Prefer': 'return=minimal'})
    urllib.request.urlopen(r); print(t, len(rows), "등록")
if _jq.get("ivs_assembly_joints", "assembly_id=eq.%s&joint_id=eq.motor_axis1&select=joint_id" % A): sys.exit("이미 등록됨")
J, G = [], []
for jid, gid, axle, wheel, bush, nm in (("motor_axis1", "drive1", "축 3번", "중간바퀴 1번", (9, 10), "앞 중간바퀴 축(+Z)"),
                                        ("motor_axis2", "drive2", "축 4번", "중간바퀴 2번", (11, 12), "앞 중간바퀴 축(-Z)")):
    G.append(dict(assembly_id=A, group_id=gid, name=nm + " 묶음", parent_group_id=None, kind="body", link_length=None, root_joint_id=jid,
        members=[{"name": m} for m in [axle, wheel] + ["부시 %d번" % i for i in bush]], note="축·중간바퀴·부시가 같이 돈다."))
    J.append(dict(assembly_id=A, joint_id=jid, name=nm, step=22, group_id=gid, kind="axis", rides_group_id=None, is_driver=True, part_a=axle, part_b=wheel,
        pivot_x=0, pivot_y=0, pivot_z=0, axis_x=0, axis_y=1, axis_z=0, min_angle=None, max_angle=None,
        note="[모터직결] [색칠할 부품 = part_a, 좌표는 part_a 기준 로컬 mm] 구동 DC모터(5번) 십자 구멍에 직접 꽂힌 축 — 중간바퀴·부시가 같이 돈다."))
post("ivs_assembly_joint_groups", G); post("ivs_assembly_joints", J)
