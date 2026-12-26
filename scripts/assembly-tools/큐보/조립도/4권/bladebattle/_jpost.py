# 블레이드 배틀로봇 관절 등록: 뒤 작은바퀴 2개(자유 회전). 이미 있으면 건너뜀.
import os, sys, json, urllib.request
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", ".."))
os.chdir(sys.path[0]); sys.stdout.reconfigure(encoding="utf-8")
import _jq
A = "cubo-4-bladebattle"
def post(t, rows):
    r = urllib.request.Request(_jq.U + '/rest/v1/' + t, data=json.dumps(rows).encode('utf-8'), method='POST',
        headers={'apikey': _jq.K, 'Authorization': 'Bearer ' + _jq.K, 'Content-Type': 'application/json', 'Prefer': 'return=minimal'})
    urllib.request.urlopen(r); print(t, len(rows), "등록")
J, G = [], []
for jid, gid, step, axle, wheel, bush, nm in (("wheel_axis2", "wheel2", 13, "축 2번", "작은바퀴 2번", (3, 4, 5, 6), "뒤 작은바퀴 축(+X)"),
                                             ("wheel_axis1", "wheel1", 14, "축 1번", "작은바퀴 1번", (1, 2, 7, 8), "뒤 작은바퀴 축(-X)")):
    J.append(dict(assembly_id=A, joint_id=jid, name=nm, step=step, group_id=gid, kind="axis", rides_group_id=None, is_driver=False, part_a=axle, part_b=wheel,
        pivot_x=0, pivot_y=-8, pivot_z=0, axis_x=0, axis_y=1, axis_z=0, min_angle=None, max_angle=None,
        note="[색칠할 부품 = part_a, 좌표는 part_a 기준 로컬 mm] 25프레임 구멍에 꽂힌 바퀴 축 — 작은바퀴와 부시가 같이 돈다(자유 회전). 사용자 확인 필요."))
    G.append(dict(assembly_id=A, group_id=gid, name=nm + " 묶음", parent_group_id=None, kind="body", link_length=None, root_joint_id=jid,
        members=[{"name": m} for m in [axle, wheel] + ["부시 %d번" % i for i in bush]], note="축·작은바퀴·부시가 같이 돈다."))
if _jq.get("ivs_assembly_joints", "assembly_id=eq.%s&select=joint_id" % A): sys.exit("이미 등록됨")
post("ivs_assembly_joint_groups", G); post("ivs_assembly_joints", J)
