# 포뮬러 관절 등록 — 같은 joint_id 가 있으면 건너뛴다. 실행(assembly-tools 에서): python 메타/조립도/2권/met20/met20_joints.py
# 4번: 37프레임(앞바퀴 틀)은 링크볼트 한 곳으로만 메인프레임에 물려 돈다.
import json, os, sys, urllib.request
sys.path.insert(0, os.getcwd())
import _jq_meta as q
A = "met-2-met20"; NOTE = "[색칠할 부품 = part_a, 좌표는 part_a 기준 로컬 mm] "
def post(t, rows):
    urllib.request.urlopen(urllib.request.Request(q.U + "/rest/v1/" + t, data=json.dumps(rows).encode("utf-8"), method="POST",
        headers={"apikey": q.K, "Authorization": "Bearer " + q.K, "Content-Type": "application/json", "Prefer": "return=minimal"})); print(t, len(rows), "등록")
have = {j["joint_id"] for j in q.get("ivs_assembly_joints", "assembly_id=eq.%s&select=joint_id" % A)}
J, G = [], []
for k, side, nut in (("1", "왼쪽", 5), ("2", "오른쪽", 6)):
    jid = "knuckle" + k
    if jid in have: continue
    J.append(dict(assembly_id=A, joint_id=jid, name=side + " 앞바퀴 틀 축(링크볼트)", step=4, group_id="knuckle" + k, kind="axis", rides_group_id=None, is_driver=False,
        part_a="링크볼트 %s번" % k, part_b="메인프레임 1번", pivot_x=0, pivot_y=-0.6, pivot_z=0, axis_x=0, axis_y=1, axis_z=0, min_angle=None, max_angle=None,
        note=NOTE + side + " 37프레임이 링크볼트를 축으로 돈다(조향)."))
    G.append(dict(assembly_id=A, group_id="knuckle" + k, name=side + " 앞바퀴 틀", parent_group_id=None, kind="body", link_length=None, root_joint_id=jid,
        members=[{"name": n} for n in ("37프레임 %s번" % k, "링크볼트 %s번" % k, "너트 %d번" % nut)], note="4번. 7~10번 부품은 그때 더한다."))
if J: post("ivs_assembly_joint_groups", G); post("ivs_assembly_joints", J)
else: print("4번 이미 등록됨")

# 6번: 115·17프레임 연결대(조향 링크)는 링크볼트 한 곳씩으로 두 앞바퀴 틀에 물린다 → 막대 묶음 + 핀 2개(길이 70).
def patch(t, q_, row):
    urllib.request.urlopen(urllib.request.Request(q.U + "/rest/v1/" + t + "?" + q_, data=json.dumps(row).encode("utf-8"), method="PATCH",
        headers={"apikey": q.K, "Authorization": "Bearer " + q.K, "Content-Type": "application/json", "Prefer": "return=minimal"})); print(t, q_, "갱신")
if "tie1" not in have:
    post("ivs_assembly_joint_groups", [dict(assembly_id=A, group_id="tierod", name="앞바퀴 연결대", parent_group_id=None, kind="link", link_length=70, root_joint_id=None,
        members=[{"name": n} for n in ("115프레임 1번", "17프레임 1번", "8볼트 1번", "8볼트 2번", "너트 7번", "너트 8번")], note="5~6번. 두 앞바퀴 틀을 잇는 조향 연결대.")])
    post("ivs_assembly_joints", [dict(assembly_id=A, joint_id="tie" + k, name=side + " 연결대 축(링크볼트)", step=6, group_id="tierod", kind="pin", rides_group_id="knuckle" + k, is_driver=False,
        part_a="링크볼트 %s번" % b, part_b="115프레임 1번", pivot_x=0, pivot_y=-0.6, pivot_z=0, axis_x=0, axis_y=1, axis_z=0, min_angle=None, max_angle=None,
        note=NOTE + side + " 37프레임 앞 끝에서 연결대가 링크볼트를 축으로 돈다.") for k, b, side in (("1", "3", "왼쪽"), ("2", "4", "오른쪽"))])
    for k, nut5, b, nut in (("1", 5, 3, 9), ("2", 6, 4, 10)):
        patch("ivs_assembly_joint_groups", "assembly_id=eq.%s&group_id=eq.knuckle%s" % (A, k), {"members": [{"name": n} for n in ("37프레임 %s번" % k, "링크볼트 %s번" % k, "너트 %d번" % nut5, "링크볼트 %d번" % b, "너트 %d번" % nut)]})
else: print("6번 이미 등록됨")

# 7번: 23브라켓은 37프레임에 8볼트 2개로 붙는다(관절 아님) → 앞바퀴 틀 묶음에 더한다.
for k, names in (("1", ["23브라켓 2번", "8볼트 5번", "8볼트 6번", "너트 13번", "너트 14번"]), ("2", ["23브라켓 1번", "8볼트 3번", "8볼트 4번", "너트 11번", "너트 12번"])):
    g = q.get("ivs_assembly_joint_groups", "assembly_id=eq.%s&group_id=eq.knuckle%s&select=members" % (A, k))[0]["members"]
    new = [{"name": n} for n in names if n not in {m["name"] for m in g}]
    if new: patch("ivs_assembly_joint_groups", "assembly_id=eq.%s&group_id=eq.knuckle%s" % (A, k), {"members": g + new})
    else: print("7번 이미 등록됨", k)

# 9번: 앞바퀴(작은바퀴+5볼트+5서포트+링크너트)는 23브라켓 구멍에 5서포트 수나사 한 곳으로 물려 돈다(링크너트를 살짝 풀어 둠). -X 바퀴 1번은 knuckle2, +X 바퀴 2번은 knuckle1 에 올라탄다.
if "wheel1" not in have:
    for k, knuckle, bolt, side in (("1", "knuckle2", 13, "오른쪽"), ("2", "knuckle1", 14, "왼쪽")):
        post("ivs_assembly_joint_groups", [dict(assembly_id=A, group_id="wheel" + k, name=side + " 앞바퀴", parent_group_id=knuckle, kind="body", link_length=None, root_joint_id="wheel" + k,
            members=[{"name": n} for n in ("작은바퀴 %s번" % k, "5서포트 %s번" % k, "5볼트 %d번" % bolt, "링크너트 %s번" % k)], note="8~9번 앞바퀴.")])
        post("ivs_assembly_joints", [dict(assembly_id=A, joint_id="wheel" + k, name=side + " 앞바퀴 축(5서포트)", step=9, group_id="wheel" + k, kind="axis", rides_group_id=None, is_driver=False,
            part_a="5서포트 %s번" % k, part_b="23브라켓 %s번" % k, pivot_x=0, pivot_y=0, pivot_z=0, axis_x=0, axis_y=1, axis_z=0, min_angle=None, max_angle=None,
            note=NOTE + side + " 앞바퀴가 23브라켓 구멍의 5서포트 나사를 축으로 돈다.")])
else: print("9번 이미 등록됨")

# 10번: 뒷바퀴(중간바퀴)는 DC모터 육각 축에 끼우고 32모터볼트(+너트)로 조인다 → 바퀴·볼트·너트가 모터 축과 함께 돈다(모터 구동). +X = 왼쪽.
if "rwheel1" not in have:
    for k, side, nut in (("1", "왼쪽", 15), ("2", "오른쪽", 16)):
        post("ivs_assembly_joint_groups", [dict(assembly_id=A, group_id="rwheel" + k, name=side + " 뒷바퀴", parent_group_id=None, kind="body", link_length=None, root_joint_id="rwheel" + k,
            members=[{"name": n} for n in ("중간바퀴 %s번" % k, "32모터볼트 %s번" % k, "너트 %d번" % nut)], note="10번 뒷바퀴.")])
        post("ivs_assembly_joints", [dict(assembly_id=A, joint_id="rwheel" + k, name=side + " 뒷바퀴 축(모터 구동)", step=10, group_id="rwheel" + k, kind="axis", rides_group_id=None, is_driver=True,
            part_a="32모터볼트 %s번" % k, part_b="DC모터 %s번" % k, pivot_x=0, pivot_y=-0.6, pivot_z=0, axis_x=0, axis_y=1, axis_z=0, min_angle=None, max_angle=None,
            note="[색칠할 부품 = part_a, 좌표는 part_a 기준 로컬 mm] [모터직결] " + side + " DC모터 육각 축에 끼운 뒷바퀴.")])
else: print("10번 이미 등록됨")

# 16번: 서보모터 출력축에 끼운 모터 혼 묶음(17프레임·혼·8볼트 2·너트 2·10서포트)이 돈다. 축 = 혼을 조이는 8볼트(23번).
if "servo1" not in have:
    post("ivs_assembly_joint_groups", [dict(assembly_id=A, group_id="servoarm", name="서보 조향 팔", parent_group_id=None, kind="body", link_length=None, root_joint_id="servo1",
        members=[{"name": n} for n in ("17프레임 2번", "모터 혼 1번", "8볼트 22번", "너트 32번", "10서포트 1번", "너트 33번", "8볼트 23번")], note="14~16번 혼 묶음.")])
    post("ivs_assembly_joints", [dict(assembly_id=A, joint_id="servo1", name="서보 조향 축(모터 혼)", step=16, group_id="servoarm", kind="axis", rides_group_id=None, is_driver=True,
        part_a="8볼트 23번", part_b="서보모터 1번", pivot_x=0, pivot_y=-0.6, pivot_z=0, axis_x=0, axis_y=1, axis_z=0, min_angle=None, max_angle=None,
        note=NOTE + "[모터직결] 서보 출력축에 끼운 모터 혼과 17프레임 팔. 축 = 8볼트.")])
else: print("16번 이미 등록됨")

# 18번: 링크볼트 5번이 연결대(17·115프레임) 가운데 구멍을 지나 서보 팔 끝 10서포트에 조여진다 → 서보 팔이 돌면 연결대가 따라 움직이는 핀.
if "tie3" not in have:
    post("ivs_assembly_joints", [dict(assembly_id=A, joint_id="tie3", name="서보 팔 ↔ 연결대 축(링크볼트)", step=18, group_id="tierod", kind="pin", rides_group_id="servoarm", is_driver=False,
        part_a="링크볼트 5번", part_b="10서포트 1번", pivot_x=0, pivot_y=-0.6, pivot_z=0, axis_x=0, axis_y=1, axis_z=0, min_angle=None, max_angle=None,
        note=NOTE + "서보 팔 끝(10서포트)에서 연결대가 링크볼트를 축으로 돈다.")])
    g = q.get("ivs_assembly_joint_groups", "assembly_id=eq.%s&group_id=eq.tierod&select=members" % A)[0]["members"]
    if "링크볼트 5번" not in {m["name"] for m in g}: patch("ivs_assembly_joint_groups", "assembly_id=eq.%s&group_id=eq.tierod" % A, {"members": g + [{"name": "링크볼트 5번"}]})
else: print("18번 이미 등록됨")
