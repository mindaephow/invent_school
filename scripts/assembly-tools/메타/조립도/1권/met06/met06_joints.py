# 자동차로봇 스피드 관절 등록(작은바퀴 = DC모터 직결) — 이미 있으면 멈춘다. 실행(assembly-tools 에서): python 메타/조립도/1권/met06/met06_joints.py
import json, os, sys, urllib.request
sys.path.insert(0, os.getcwd())
import _jq_meta as q
A = "met-1-met06"; NOTE = "[색칠할 부품 = part_a, 좌표는 part_a 기준 로컬 mm] [모터직결] "
def post(t, rows):
    urllib.request.urlopen(urllib.request.Request(q.U + "/rest/v1/" + t, data=json.dumps(rows).encode("utf-8"), method="POST",
        headers={"apikey": q.K, "Authorization": "Bearer " + q.K, "Content-Type": "application/json", "Prefer": "return=minimal"})); print(t, len(rows), "등록")
have = {r["joint_id"] for r in q.get("ivs_assembly_joints", "assembly_id=eq.%s&select=joint_id" % A)}
J, G = [], []
for no, side, k, bolt in (("1", "+Z", 1, 13), ("2", "-Z", 2, 14)):
    wheel = ["작은바퀴 %d번" % k, "5볼트 %d번" % bolt]
    J.append(dict(assembly_id=A, joint_id="wheel_axis" + no, name=side + " 작은바퀴 축(모터 구동)", step=4, group_id="wheel" + no, kind="axis", rides_group_id=None, is_driver=True,
        part_a=wheel[1], part_b="DC모터 %d번" % k, pivot_x=0, pivot_y=0, pivot_z=0, axis_x=0, axis_y=1, axis_z=0, min_angle=None, max_angle=None,
        note=NOTE + side + " DC모터 육각 축에 끼운 작은바퀴와 고정 볼트."))
    G.append(dict(assembly_id=A, group_id="wheel" + no, name=side + " 작은바퀴 묶음", parent_group_id=None, kind="body", link_length=None, root_joint_id="wheel_axis" + no,
        members=[{"name": n} for n in wheel], note="바퀴와 5볼트가 모터 축과 함께 돈다(4번)."))
# 11번 앞 데코바퀴: 바퀴(육각)·10서포트·너트·5볼트가 함께 23브라켓 날개 구멍에서 돈다(모터 없음)
for no, side, k, bolt, nut in (("3", "+Z", 1, 15, 9), ("4", "-Z", 2, 16, 10)):
    front = ["데코바퀴 %d번" % k, "5볼트 %d번" % bolt, "10서포트 %d번" % k, "너트 %d번" % nut]
    J.append(dict(assembly_id=A, joint_id="wheel_axis" + no, name=side + " 데코바퀴 축", step=11, group_id="wheel" + no, kind="axis", rides_group_id=None, is_driver=False,
        part_a=front[1], part_b="23브라켓 %d번" % k, pivot_x=0, pivot_y=0, pivot_z=0, axis_x=0, axis_y=1, axis_z=0, min_angle=None, max_angle=None,
        note="[색칠할 부품 = part_a, 좌표는 part_a 기준 로컬 mm] " + side + " 앞 데코바퀴·10서포트·고정 볼트가 23브라켓 날개 구멍에서 함께 돈다."))
    G.append(dict(assembly_id=A, group_id="wheel" + no, name=side + " 데코바퀴 묶음", parent_group_id=None, kind="body", link_length=None, root_joint_id="wheel_axis" + no,
        members=[{"name": n} for n in front], note="바퀴가 서포트·5볼트·너트와 함께 돈다(11번)."))
J = [j for j in J if j["joint_id"] not in have]; G = [g for g in G if g["root_joint_id"] not in have]
if not J: sys.exit("이미 등록됨")
post("ivs_assembly_joint_groups", G); post("ivs_assembly_joints", J)
