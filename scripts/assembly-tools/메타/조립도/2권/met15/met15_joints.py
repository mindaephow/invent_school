# 배틀로봇 더블샷건 관절 등록 — 이미 있으면 멈춘다. 실행(assembly-tools 에서): python 메타/조립도/2권/met15/met15_joints.py
# 3번: 모터 혼이 서보 출력축에 끼워지고 8볼트로 조여진 곳이 도는 축(2번 묶음 전체가 함께 돈다)
import json, os, sys, urllib.request, re
sys.path.insert(0, os.getcwd())
import _jq_meta as q
A = "met-2-met15"
def post(t, rows):
    urllib.request.urlopen(urllib.request.Request(q.U + "/rest/v1/" + t, data=json.dumps(rows).encode("utf-8"), method="POST",
        headers={"apikey": q.K, "Authorization": "Bearer " + q.K, "Content-Type": "application/json", "Prefer": "return=minimal"})); print(t, len(rows), "등록")
if q.get("ivs_assembly_joints", "assembly_id=eq.%s&select=joint_id" % A): sys.exit("이미 등록됨")
cnt, names = {}, {}
for i, s in enumerate(json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "met15_asm.json"), encoding="utf-8"))["steps"][:3], 1):
    for p in s.get("parts") or []:
        cnt[p["n"]] = cnt.get(p["n"], 0) + 1; names.setdefault(i, []).append("%s %d번" % (p["n"], cnt[p["n"]]))
bolt = names[3][0]; members = names[2] + [bolt]; servo = [n for n in names[1] if n.startswith("서보모터")][0]
post("ivs_assembly_joint_groups", [dict(assembly_id=A, group_id="turret", name="서보 방아쇠 회전 묶음", parent_group_id=None, kind="body", link_length=None, root_joint_id="turret_axis",
    members=[{"name": n} for n in members], note="3번: 모터 혼에 달린 37프레임 묶음이 서보 출력축을 중심으로 돈다.")])
post("ivs_assembly_joints", [dict(assembly_id=A, joint_id="turret_axis", name="서보 출력축(모터 혼)", step=3, group_id="turret", kind="axis", rides_group_id=None, is_driver=True,
    part_a=bolt, part_b=servo, pivot_x=0, pivot_y=-0.6, pivot_z=0, axis_x=0, axis_y=1, axis_z=0, min_angle=None, max_angle=None,
    note="[색칠할 부품 = part_a, 좌표는 part_a 기준 로컬 mm] [모터직결] 서보 육각 축에 끼운 모터 혼을 8볼트로 조인 축.")])
print(bolt, servo, members)
