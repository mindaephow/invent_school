# 청소로봇 클리니 관절 등록 — 관절이 이미 있으면 멈춘다. 실행(assembly-tools 에서): python 메타/조립도/1권/met04/met04_joints.py
# 12번 데코바퀴(육각 홈 = 10서포트에 물림)는 서포트·5볼트·너트와 함께 돌고, 도는 곳은 서포트 돌기 ↔ 팔 프레임 구멍(모터 없음).
import json, os, sys, urllib.request
sys.path.insert(0, os.getcwd())
import _jq_meta as q
A = "met-1-met04"; NOTE = "[색칠할 부품 = part_a, 좌표는 part_a 기준 로컬 mm] "
def post(t, rows):
    urllib.request.urlopen(urllib.request.Request(q.U + "/rest/v1/" + t, data=json.dumps(rows).encode("utf-8"), method="POST",
        headers={"apikey": q.K, "Authorization": "Bearer " + q.K, "Content-Type": "application/json", "Prefer": "return=minimal"})); print(t, len(rows), "등록")
if q.get("ivs_assembly_joints", "assembly_id=eq.%s&select=joint_id" % A): sys.exit("이미 등록됨")
J, G = [], []
for no, side, sup, bolt, wheel, nut in (("1", "왼쪽", 5, 21, 1, 17), ("2", "오른쪽", 6, 22, 2, 21)):
    ms = ["10서포트 %d번" % sup, "데코바퀴 %d번" % wheel, "5볼트 %d번" % bolt, "너트 %d번" % nut]
    J.append(dict(assembly_id=A, joint_id="caster" + no, name=side + " 데코바퀴 축", step=12, group_id="caster" + no, kind="axis", rides_group_id=None, is_driver=False,
        part_a=ms[0], part_b="315프레임 %d번" % (2 + int(no)), pivot_x=0, pivot_y=-5, pivot_z=0, axis_x=0, axis_y=1, axis_z=0, min_angle=None, max_angle=None,
        note=NOTE + side + " 팔 끝. 서포트 돌기가 팔 프레임 구멍에서 돈다(모터 없음)."))
    G.append(dict(assembly_id=A, group_id="caster" + no, name=side + " 데코바퀴 묶음", parent_group_id=None, kind="body", link_length=None, root_joint_id="caster" + no,
        members=[{"name": n} for n in ms], note="바퀴가 육각 서포트에 물려 볼트·너트와 함께 돈다(12번)."))
post("ivs_assembly_joint_groups", G); post("ivs_assembly_joints", J)
