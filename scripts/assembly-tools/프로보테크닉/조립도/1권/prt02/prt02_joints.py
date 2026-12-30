# 에어크래프트 관절 등록 — 관절이 이미 있으면 멈춘다. 실행(assembly-tools 에서): python 프로보테크닉/조립도/1권/prt02/prt02_joints.py
# 도는 곳 = 아래 모터 축의 바퀴(6번), 위 모터 축의 프로펠러(11번, 10번에서 만든 휠+15프레임 2개+볼트·너트 4벌이 같이 돈다).
import json, os, sys, urllib.request
sys.path.insert(0, os.getcwd())
import _jq_meta as q
A = "prt-1-prt02"; NOTE = "[색칠할 부품 = part_a, 좌표는 part_a 기준 로컬 mm] [모터직결] "
def post(t, rows):
    urllib.request.urlopen(urllib.request.Request(q.U + "/rest/v1/" + t, data=json.dumps(rows).encode("utf-8"), method="POST",
        headers={"apikey": q.K, "Authorization": "Bearer " + q.K, "Content-Type": "application/json", "Prefer": "return=minimal"})); print(t, len(rows), "등록")
if q.get("ivs_assembly_joints", "assembly_id=eq.%s&select=joint_id" % A): sys.exit("이미 등록됨")
J, G = [], []
for jid, gid, name, step, m in (
    ("wheel_axis1", "wheel1", "아래 바퀴", 6, ["8mm볼트 13번", "휠 1번", "타이어 1번"]),
    ("prop_axis1", "prop1", "프로펠러", 11, ["8mm볼트 22번", "휠 2번", "15프레임 1번", "15프레임 2번"] + ["8mm볼트 %d번" % i for i in range(18, 22)] + ["플랜지너트 %d번" % i for i in range(20, 24)])):
    J.append(dict(assembly_id=A, joint_id=jid, name=name + " 축(모터 구동)", step=step, group_id=gid, kind="axis", rides_group_id=None, is_driver=True,
        part_a=m[0], part_b=m[1], pivot_x=0, pivot_y=0, pivot_z=0, axis_x=0, axis_y=1, axis_z=0, min_angle=None, max_angle=None,
        note=NOTE + "DC모터(R-120) 축에 끼운 휠을 8mm볼트로 조인다."))
    G.append(dict(assembly_id=A, group_id=gid, name=name + " 묶음", parent_group_id=None, kind="body", link_length=None, root_joint_id=jid,
        members=[{"name": n} for n in m], note="모터 축과 같이 도는 부품(교재 %d번)." % step))
post("ivs_assembly_joint_groups", G); post("ivs_assembly_joints", J)
