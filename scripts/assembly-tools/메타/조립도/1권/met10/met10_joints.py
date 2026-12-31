# 집게로봇 캐치 관절 등록 — 관절이 이미 있으면 건너뛴다. 실행(assembly-tools 에서): python 메타/조립도/1권/met10/met10_joints.py
# 3번 데코바퀴(육각 홈 = 10서포트에 물림)는 서포트·5볼트·너트와 함께 돌고, 도는 곳은 서포트 돌기 <-> 17프레임 구멍(모터 없음, 5_부품사전 데코바퀴).
import json, os, sys, urllib.request
sys.path.insert(0, os.getcwd())
import _jq_meta as q
A = "met-1-met10"; NOTE = "[색칠할 부품 = part_a, 좌표는 part_a 기준 로컬 mm] "
def post(t, rows):
    urllib.request.urlopen(urllib.request.Request(q.U + "/rest/v1/" + t, data=json.dumps(rows).encode("utf-8"), method="POST",
        headers={"apikey": q.K, "Authorization": "Bearer " + q.K, "Content-Type": "application/json", "Prefer": "return=minimal"})); print(t, len(rows), "등록")
HAVE = {j["joint_id"] for j in q.get("ivs_assembly_joints", "assembly_id=eq.%s&select=joint_id" % A)}
J, G = [], []
for no, side, bolt in (("1", "첫째", 5), ("2", "둘째", 10)):   # 둘째 = 3번에서 복사한 벌
    ms = ["10서포트 %s번" % no, "데코바퀴 %s번" % no, "5볼트 %d번" % bolt, "너트 %s번" % no]
    J.append(dict(assembly_id=A, joint_id="caster" + no, name=side + " 데코바퀴 축", step=3, group_id="caster" + no, kind="axis", rides_group_id=None, is_driver=False,
        part_a=ms[0], part_b="17프레임 %s번" % no, pivot_x=0, pivot_y=-5, pivot_z=0, axis_x=0, axis_y=1, axis_z=0, min_angle=None, max_angle=None,
        note=NOTE + side + " 앞바퀴. 서포트 돌기가 17프레임 구멍에서 돈다(모터 없음)."))
    G.append(dict(assembly_id=A, group_id="caster" + no, name=side + " 데코바퀴 묶음", parent_group_id=None, kind="body", link_length=None, root_joint_id="caster" + no,
        members=[{"name": n} for n in ms], note="바퀴가 육각 서포트에 물려 볼트·너트와 함께 돈다(3번)."))
# 9번: 팔(모터 혼+111프레임+볼트·너트)은 모터 육각 축에 끼워 8볼트(8볼트 8번)로 조인 한 묶음으로 돈다. 색칠 = 그 8볼트(모터 혼은 일반 부품).
arm = ["8볼트 8번", "모터 혼 1번", "111프레임 1번", "8볼트 7번", "너트 8번"]
J.append(dict(assembly_id=A, joint_id="arm1", name="집게 팔 축(모터 구동)", step=9, group_id="arm1", kind="axis", rides_group_id=None, is_driver=True,
    part_a=arm[0], part_b="DC모터 1번", pivot_x=0, pivot_y=-0.6, pivot_z=0, axis_x=0, axis_y=1, axis_z=0, min_angle=None, max_angle=None,
    note=NOTE + "[모터직결] DC모터 육각 축에 끼운 모터 혼 팔. 111프레임이 한 묶음으로 같이 돈다."))
G.append(dict(assembly_id=A, group_id="arm1", name="집게 팔 묶음", parent_group_id=None, kind="body", link_length=None, root_joint_id="arm1",
    members=[{"name": n} for n in arm], note="8번에서 만든 팔을 9번에서 모터 축에 끼우고 8볼트로 조임."))
# 22번: 작은바퀴를 뒤 모터 육각 축에 직접 끼우고 5볼트로 고정 — 바퀴·볼트가 함께 돈다(G11).
wheel = ["5볼트 26번", "작은바퀴 1번"]
J.append(dict(assembly_id=A, joint_id="wheel1", name="뒤 바퀴 축(모터 구동)", step=22, group_id="wheel1", kind="axis", rides_group_id=None, is_driver=True,
    part_a=wheel[0], part_b="DC모터 2번", pivot_x=0, pivot_y=-0.6, pivot_z=0, axis_x=0, axis_y=1, axis_z=0, min_angle=None, max_angle=None,
    note=NOTE + "[모터직결] DC모터 육각 축에 끼운 뒤 바퀴. 5볼트로 조여 한 묶음으로 돈다."))
G.append(dict(assembly_id=A, group_id="wheel1", name="뒤 바퀴 묶음", parent_group_id=None, kind="body", link_length=None, root_joint_id="wheel1",
    members=[{"name": n} for n in wheel], note="22번에서 모터 축에 끼운 작은바퀴."))
J = [j for j in J if j["joint_id"] not in HAVE]; G = [g for g in G if g["root_joint_id"] not in HAVE]
if not J: sys.exit("이미 등록됨")
post("ivs_assembly_joint_groups", G)
post("ivs_assembly_joints", J)
