# 메타바이크 관절 등록 — 관절이 이미 있으면 멈춘다. 실행(assembly-tools 에서): python 메타/조립도/3권/met25/met25_joints.py
# 3번: 앞바퀴는 육각 10서포트에 물려 서포트와 한 몸이고, 서포트가 115프레임 15번 구멍에서 링크너트를 살짝 푼 채 돈다.
import json, os, sys, urllib.request
sys.path.insert(0, os.getcwd())
import _jq_meta as q
A = "met-3-met25"; NOTE = "[색칠할 부품 = part_a, 좌표는 part_a 기준 로컬 mm] "
def post(t, rows):
    urllib.request.urlopen(urllib.request.Request(q.U + "/rest/v1/" + t, data=json.dumps(rows).encode("utf-8"), method="POST",
        headers={"apikey": q.K, "Authorization": "Bearer " + q.K, "Content-Type": "application/json", "Prefer": "return=minimal"})); print(t, len(rows), "등록")
if q.get("ivs_assembly_joints", "assembly_id=eq.%s&select=joint_id" % A): sys.exit("이미 등록됨")
G = [dict(assembly_id=A, group_id="front_wheel", name="앞바퀴 묶음", parent_group_id=None, kind="body", link_length=None, root_joint_id="front_wheel_axis",
          members=[{"name": "10서포트 1번"}, {"name": "중간바퀴 1번"}], note="바퀴는 육각 서포트에 물려 함께 돈다(3번).")]
J = [dict(assembly_id=A, joint_id="front_wheel_axis", name="앞바퀴 축(자유 회전)", step=3, group_id="front_wheel", kind="axis", rides_group_id=None, is_driver=False,
          part_a="10서포트 1번", part_b="115프레임 1번", pivot_x=0, pivot_y=0, pivot_z=0, axis_x=0, axis_y=1, axis_z=0, min_angle=None, max_angle=None,
          note=NOTE + "링크너트를 살짝 풀어 서포트·바퀴가 프레임 구멍에서 돈다.")]
post("ivs_assembly_joint_groups", G); post("ivs_assembly_joints", J)
