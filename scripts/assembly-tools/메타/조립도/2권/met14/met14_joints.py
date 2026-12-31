# 축구로봇 드리블 바퀴 관절 등록 — 이미 있으면 멈춘다. 실행(assembly-tools 에서): python 메타/조립도/2권/met14/met14_joints.py
# 뒤 바퀴는 DC모터 축에 직결(구동). 앞 바퀴는 데코바퀴 육각 홈이 10서포트에 물려 서포트·볼트·너트와 함께 팔 구멍에서 헛돈다.
import json, os, sys, urllib.request
sys.path.insert(0, os.getcwd())
import _jq_meta as q
A = "met-2-met14"; NOTE = "[색칠할 부품 = part_a, 좌표는 part_a 기준 로컬 mm] "
def post(t, rows):
    urllib.request.urlopen(urllib.request.Request(q.U + "/rest/v1/" + t, data=json.dumps(rows).encode("utf-8"), method="POST",
        headers={"apikey": q.K, "Authorization": "Bearer " + q.K, "Content-Type": "application/json", "Prefer": "return=minimal"})); print(t, len(rows), "등록")
if q.get("ivs_assembly_joints", "assembly_id=eq.%s&select=joint_id" % A): sys.exit("이미 등록됨")
J, G = [], []
def add(jid, gid, name, driver, pa, pb, py, members, jnote, gnote):
    J.append(dict(assembly_id=A, joint_id=jid, name=name + " 축", step=13, group_id=gid, kind="axis", rides_group_id=None, is_driver=driver,
        part_a=pa, part_b=pb, pivot_x=0, pivot_y=py, pivot_z=0, axis_x=0, axis_y=1, axis_z=0, min_angle=None, max_angle=None, note=NOTE + jnote))
    G.append(dict(assembly_id=A, group_id=gid, name=name + " 묶음", parent_group_id=None, kind="body", link_length=None, root_joint_id=jid,
        members=[{"name": n} for n in members], note=gnote))
for no, side, k in (("1", "왼쪽", 1), ("2", "오른쪽", 2)):   # 왼쪽 = +X
    add("wheel_drive" + no, "wheelD" + no, side + " 뒤 바퀴", True, "모터볼트 %d번" % k, "DC모터 %d번" % k, -0.6,
        ["작은바퀴 %d번" % k, "모터볼트 %d번" % k], "[모터직결] " + side + " DC모터 육각 축에 끼운 작은바퀴.", "모터 축과 함께 돈다(13번).")
for no, side, sup, bolt, wh, nut, fr in (("1", "왼쪽", 2, 19, 1, 30, 4), ("2", "오른쪽", 1, 20, 2, 25, 3)):
    add("wheel_free" + no, "wheelF" + no, side + " 앞 바퀴", False, "10서포트 %d번" % sup, "315프레임 %d번" % fr, -5,
        ["10서포트 %d번" % sup, "데코바퀴 %d번" % wh, "5볼트 %d번" % bolt, "너트 %d번" % nut], side + " 앞 바퀴: 서포트 돌기가 팔 구멍에서 헛돈다.", "바퀴·서포트·볼트·너트가 함께 돈다(13번).")
post("ivs_assembly_joint_groups", G); post("ivs_assembly_joints", J)
