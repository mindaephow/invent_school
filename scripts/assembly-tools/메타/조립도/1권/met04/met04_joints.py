# 청소로봇 클리니 관절 등록 — 관절이 이미 있으면 멈춘다. 실행(assembly-tools 에서): python 메타/조립도/1권/met04/met04_joints.py
# 12번 데코바퀴(육각 홈 = 10서포트에 물림)는 서포트·5볼트·너트와 함께 돌고, 도는 곳은 서포트 돌기 ↔ 팔 프레임 구멍(모터 없음).
import json, os, sys, urllib.request
sys.path.insert(0, os.getcwd())
import _jq_meta as q
A = "met-1-met04"; NOTE = "[색칠할 부품 = part_a, 좌표는 part_a 기준 로컬 mm] "
def post(t, rows):
    urllib.request.urlopen(urllib.request.Request(q.U + "/rest/v1/" + t, data=json.dumps(rows).encode("utf-8"), method="POST",
        headers={"apikey": q.K, "Authorization": "Bearer " + q.K, "Content-Type": "application/json", "Prefer": "return=minimal"})); print(t, len(rows), "등록")
HAVE = {j["joint_id"] for j in q.get("ivs_assembly_joints", "assembly_id=eq.%s&select=joint_id" % A)}   # 있는 관절은 건너뛴다
J, G = [], []
for no, side, sup, bolt, wheel, nut in (("1", "왼쪽", 5, 21, 1, 17), ("2", "오른쪽", 6, 22, 2, 21)):
    ms = ["10서포트 %d번" % sup, "데코바퀴 %d번" % wheel, "5볼트 %d번" % bolt, "너트 %d번" % nut]
    J.append(dict(assembly_id=A, joint_id="caster" + no, name=side + " 데코바퀴 축", step=12, group_id="caster" + no, kind="axis", rides_group_id=None, is_driver=False,
        part_a=ms[0], part_b="315프레임 %d번" % (2 + int(no)), pivot_x=0, pivot_y=-5, pivot_z=0, axis_x=0, axis_y=1, axis_z=0, min_angle=None, max_angle=None,
        note=NOTE + side + " 팔 끝. 서포트 돌기가 팔 프레임 구멍에서 돈다(모터 없음)."))
    G.append(dict(assembly_id=A, group_id="caster" + no, name=side + " 데코바퀴 묶음", parent_group_id=None, kind="body", link_length=None, root_joint_id="caster" + no,
        members=[{"name": n} for n in ms], note="바퀴가 육각 서포트에 물려 볼트·너트와 함께 돈다(12번)."))
# 13번 작은기어: DC모터 축(p1)에 직접 끼움. 고정 볼트가 없어 색칠 부품 = 축이 달린 DC모터(기어는 members 에만).
for no, side, ax in (("1", "오른쪽", 1), ("2", "왼쪽", 2)):   # DC모터 1번 = +X
    J.append(dict(assembly_id=A, joint_id="gear" + no, name=side + " 작은기어 축", step=13, group_id="gear" + no, kind="axis", rides_group_id=None, is_driver=True,
        part_a="DC모터 %s번" % no, part_b="작은기어 %s번" % no, pivot_x=9, pivot_y=20.9, pivot_z=0, axis_x=0, axis_y=1, axis_z=0, min_angle=None, max_angle=None,
        note=NOTE + "[모터직결] " + side + " DC모터 축에 끼운 작은기어(고정 볼트 없음)."))
    G.append(dict(assembly_id=A, group_id="gear" + no, name=side + " 작은기어", parent_group_id=None, kind="body", link_length=None, root_joint_id="gear" + no,
        members=[{"name": "작은기어 %s번" % no}], note="모터 축과 함께 돈다(13번)."))
# 14번 큰기어: 15서포트(육각 몸통에 큰기어)가 39브라켓 구멍에서 링크너트(약간 풀어 둠)와 함께 돈다. 16번에서 와셔·작은바퀴·5볼트를 members 에 더한다
for no, side in (("1", "왼쪽"), ("2", "오른쪽")):
    J.append(dict(assembly_id=A, joint_id="biggear" + no, name=side + " 큰기어 축", step=14, group_id="biggear" + no, kind="axis", rides_group_id=None, is_driver=False,
        part_a="15서포트 %s번" % no, part_b="39브라켓 %s번" % no, pivot_x=0, pivot_y=-5.5, pivot_z=0, axis_x=0, axis_y=1, axis_z=0, min_angle=None, max_angle=None,
        note=NOTE + side + " 큰기어 축. 서포트 수나사가 브라켓 구멍에서 돈다(링크너트는 조였다가 약간 풂)."))
    G.append(dict(assembly_id=A, group_id="biggear" + no, name=side + " 큰기어 묶음", parent_group_id=None, kind="body", link_length=None, root_joint_id="biggear" + no,
        members=[{"name": n} for n in ("15서포트 %s번" % no, "큰기어 %s번" % no, "링크너트 %s번" % no)], note="큰기어는 육각 서포트에 물려 함께 돈다(14번)."))
# 16번: 서포트 끝에 와셔·작은바퀴·5볼트를 더한다(관절이 이미 등록돼 있으면 묶음 members 만 고친다)
for no, bolt in (("1", 27), ("2", 28)):
    ms = [{"name": n} for n in ("15서포트 %s번" % no, "큰기어 %s번" % no, "링크너트 %s번" % no, "서포트 와셔 %s번" % no, "작은바퀴 %s번" % no, "5볼트 %d번" % bolt)]
    for g in G:
        if g["group_id"] == "biggear" + no: g["members"] = ms
    if "biggear" + no in HAVE:
        urllib.request.urlopen(urllib.request.Request(q.U + "/rest/v1/ivs_assembly_joint_groups?assembly_id=eq.%s&group_id=eq.biggear%s" % (A, no), data=json.dumps({"members": ms}).encode("utf-8"), method="PATCH",
            headers={"apikey": q.K, "Authorization": "Bearer " + q.K, "Content-Type": "application/json", "Prefer": "return=minimal"})); print("biggear" + no, "members", len(ms))
# 16번 작은바퀴: 큰기어와 같은 축·같은 묶음(biggear)이고, 끼운 번호의 관절 표시는 바퀴를 고정하는 5볼트에 둔다(도는 부품은 part_a 금지)
for no, side, bolt in (("1", "왼쪽", 27), ("2", "오른쪽", 28)):
    J.append(dict(assembly_id=A, joint_id="wheel" + no, name=side + " 작은바퀴 축", step=16, group_id="biggear" + no, kind="axis", rides_group_id=None, is_driver=False,
        part_a="5볼트 %d번" % bolt, part_b="15서포트 %s번" % no, pivot_x=0, pivot_y=0, pivot_z=0, axis_x=0, axis_y=1, axis_z=0, min_angle=None, max_angle=None,
        note=NOTE + side + " 작은바퀴 축(큰기어와 같은 축). 5볼트가 서포트 암나사에 조여져 바퀴·큰기어와 함께 돈다(16번)."))
J = [j for j in J if j["joint_id"] not in HAVE]; G = [g for g in G if g["root_joint_id"] not in HAVE]
if not J: sys.exit("이미 등록됨")
if G: post("ivs_assembly_joint_groups", G)
post("ivs_assembly_joints", J)
