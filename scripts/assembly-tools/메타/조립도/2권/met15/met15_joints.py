# 배틀로봇 더블샷건 관절 등록 — 이미 있으면 멈춘다. 실행(assembly-tools 에서): python 메타/조립도/2권/met15/met15_joints.py
# 3번: 모터 혼이 서보 출력축에 끼워지고 8볼트로 조여진 곳이 도는 축(2번 묶음 전체가 함께 돈다)
import json, os, sys, urllib.request, re
sys.path.insert(0, os.getcwd())
import _jq_meta as q
A = "met-2-met15"
def post(t, rows):
    urllib.request.urlopen(urllib.request.Request(q.U + "/rest/v1/" + t, data=json.dumps(rows).encode("utf-8"), method="POST",
        headers={"apikey": q.K, "Authorization": "Bearer " + q.K, "Content-Type": "application/json", "Prefer": "return=minimal"})); print(t, len(rows), "등록")
def wheels():   # 10번: 323프레임 밑 앞바퀴 2개 — 축 = 32볼트(분홍), 도는 묶음 = 바퀴만. 좌표는 32볼트 로컬 mm
    import numpy as np, runpy
    g = runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), "met15.py"))
    steps = g["A"].steps; cnt, nm = {}, {}
    for s in steps[:10]:
        for p in s.parts:
            cnt[p.n] = cnt.get(p.n, 0) + 1; nm[id(p)] = "%s %d번" % (p.n, cnt[p.n])
    for gid, side, w, (bt, sp) in (("wheel_l", "왼쪽", g["_wl"], g["_ax"][0]), ("wheel_r", "오른쪽", g["_wr"], g["_ax"][1])):
        piv = [round(float(v), 2) for v in bt.R.T @ (w.p - bt.p)]
        post("ivs_assembly_joint_groups", [dict(assembly_id=A, group_id=gid, name=side + " 중간바퀴", parent_group_id=None, kind="body", link_length=None, root_joint_id=gid + "_axis",
            members=[{"name": nm[id(w)]}], note="10번: 바퀴가 32볼트 축을 중심으로 돈다.")])
        post("ivs_assembly_joints", [dict(assembly_id=A, joint_id=gid + "_axis", name=side + " 바퀴 축(32볼트)", step=10, group_id=gid, kind="axis", rides_group_id=None, is_driver=False,
            part_a=nm[id(bt)], part_b=nm[id(sp)], pivot_x=piv[0], pivot_y=piv[1], pivot_z=piv[2], axis_x=0, axis_y=1, axis_z=0, min_angle=None, max_angle=None,
            note="[색칠할 부품 = part_a, 좌표는 part_a 기준 로컬 mm] 바퀴가 도는 축인 32볼트.")])
        print(side, nm[id(w)], nm[id(bt)], nm[id(sp)], piv)
if not q.get("ivs_assembly_joints", "assembly_id=eq.%s&joint_id=eq.wheel_l_axis&select=joint_id" % A): wheels()
def motor17():   # 17번: DC모터 육각 축에 끼운 모터 혼을 모터볼트로 조인 축(16번 브라켓 묶음 + 모터볼트가 함께 돈다)
    cnt, names = {}, {}
    for i, s in enumerate(json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "met15_asm.json"), encoding="utf-8"))["steps"][:17], 1):
        for p in s.get("parts") or []:
            cnt[p["n"]] = cnt.get(p["n"], 0) + 1; names.setdefault(i, []).append("%s %d번" % (p["n"], cnt[p["n"]]))
    motor = [n for n in names[17] if n.startswith("DC모터")][0]; bolt = [n for n in names[17] if n.startswith("모터볼트")][0]
    members = names[16] + [bolt]
    post("ivs_assembly_joint_groups", [dict(assembly_id=A, group_id="motor_l", name="DC모터 축 브라켓 묶음", parent_group_id=None, kind="body", link_length=None, root_joint_id="motor_l_axis",
        members=[{"name": n} for n in members], note="17번: 모터 혼에 달린 23브라켓 묶음이 DC모터 축을 중심으로 돈다.")])
    post("ivs_assembly_joints", [dict(assembly_id=A, joint_id="motor_l_axis", name="DC모터 축(모터 혼)", step=17, group_id="motor_l", kind="axis", rides_group_id=None, is_driver=True,
        part_a=bolt, part_b=motor, pivot_x=0, pivot_y=-0.6, pivot_z=0, axis_x=0, axis_y=1, axis_z=0, min_angle=None, max_angle=None,
        note="[색칠할 부품 = part_a, 좌표는 part_a 기준 로컬 mm] [모터직결] DC모터 육각 축에 끼운 모터 혼을 모터볼트로 조인 축.")])
    print(bolt, motor, members)
if not q.get("ivs_assembly_joints", "assembly_id=eq.%s&joint_id=eq.motor_l_axis&select=joint_id" % A): motor17()
def motor19():   # 19번: 둘째 벌(copy_to_slot) DC모터 축 — motor_l 과 같은 꼴. 첫 벌 = 왼쪽(motor_l), 둘째 벌 = 오른쪽(motor_r)
    cnt, nm, cp = {}, [], {}
    for i, s in enumerate(json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "met15_asm.json"), encoding="utf-8"))["steps"][:19], 1):
        for p in s.get("parts") or []:
            cnt[p["n"]] = cnt.get(p["n"], 0) + 1
            if i == 19 and p.get("copyOf"): cp[p["copyOf"]] = "%s %d번" % (p["n"], cnt[p["n"]])
    members = [v for k, v in cp.items() if k.startswith("16:")] + [cp["17:1"]]; motor, bolt = cp["17:0"], cp["17:1"]
    post("ivs_assembly_joint_groups", [dict(assembly_id=A, group_id="motor_r", name="DC모터 축 브라켓 묶음(둘째)", parent_group_id=None, kind="body", link_length=None, root_joint_id="motor_r_axis",
        members=[{"name": n} for n in members], note="19번: 둘째 벌 모터 혼에 달린 23브라켓 묶음이 DC모터 축을 중심으로 돈다.")])
    post("ivs_assembly_joints", [dict(assembly_id=A, joint_id="motor_r_axis", name="DC모터 축(모터 혼, 둘째)", step=19, group_id="motor_r", kind="axis", rides_group_id=None, is_driver=True,
        part_a=bolt, part_b=motor, pivot_x=0, pivot_y=-0.6, pivot_z=0, axis_x=0, axis_y=1, axis_z=0, min_angle=None, max_angle=None,
        note="[색칠할 부품 = part_a, 좌표는 part_a 기준 로컬 mm] [모터직결] DC모터 육각 축에 끼운 모터 혼을 모터볼트로 조인 축.")])
    print(bolt, motor, members)
if not q.get("ivs_assembly_joints", "assembly_id=eq.%s&joint_id=eq.motor_r_axis&select=joint_id" % A): motor19()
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
