# 복싱로봇 알리 관절 등록 — 관절이 이미 있으면 멈춘다. 실행(assembly-tools 에서): python 메타/조립도/1권/met08/met08_joints.py
# 3번 작은기어: DC모터 축(p1)에 직접 끼움. 고정 볼트가 없어 색칠 부품 = 축이 달린 DC모터(기어는 members 에만).
import json, os, sys, urllib.request
sys.path.insert(0, os.getcwd())
import _jq_meta as q
A = "met-1-met08"; NOTE = "[색칠할 부품 = part_a, 좌표는 part_a 기준 로컬 mm] "
def post(t, rows):
    urllib.request.urlopen(urllib.request.Request(q.U + "/rest/v1/" + t, data=json.dumps(rows).encode("utf-8"), method="POST",
        headers={"apikey": q.K, "Authorization": "Bearer " + q.K, "Content-Type": "application/json", "Prefer": "return=minimal"})); print(t, len(rows), "등록")
HAVE = {j["joint_id"] for j in q.get("ivs_assembly_joints", "assembly_id=eq.%s&select=joint_id" % A)}
J, G = [], []
for no, side in (("1", "앞"), ("2", "뒤")):   # DC모터 1번 = 앞(+Z)
    J.append(dict(assembly_id=A, joint_id="gear" + no, name=side + " 작은기어 축", step=3, group_id="gear" + no, kind="axis", rides_group_id=None, is_driver=True,
        part_a="DC모터 %s번" % no, part_b="작은기어 %s번" % no, pivot_x=9, pivot_y=20.9, pivot_z=0, axis_x=0, axis_y=1, axis_z=0, min_angle=None, max_angle=None,
        note=NOTE + "[모터직결] " + side + " DC모터 축에 끼운 작은기어(고정 볼트 없음)."))
    G.append(dict(assembly_id=A, group_id="gear" + no, name=side + " 작은기어", parent_group_id=None, kind="body", link_length=None, root_joint_id="gear" + no,
        members=[{"name": "작은기어 %s번" % no}], note="모터 축과 함께 돈다(3번)."))
# 4번 큰기어: 15서포트(육각 몸통에 큰기어)가 39브라켓 구멍에서 링크너트(약간 풀어 둠)와 함께 돈다. 색칠 부품 = 서포트(기어는 members 에만).
for no, side in (("1", "왼쪽"), ("2", "오른쪽")):
    J.append(dict(assembly_id=A, joint_id="biggear" + no, name=side + " 큰기어 축", step=4, group_id="biggear" + no, kind="axis", rides_group_id=None, is_driver=False,
        part_a="15서포트 %s번" % no, part_b="39브라켓 %s번" % no, pivot_x=0, pivot_y=-5.5, pivot_z=0, axis_x=0, axis_y=1, axis_z=0, min_angle=None, max_angle=None,
        note=NOTE + side + " 큰기어 축. 서포트 수나사가 브라켓 구멍에서 돈다(링크너트는 조였다가 약간 풂)."))
    G.append(dict(assembly_id=A, group_id="biggear" + no, name=side + " 큰기어 묶음", parent_group_id=None, kind="body", link_length=None, root_joint_id="biggear" + no,
        members=[{"name": n} for n in ("15서포트 %s번" % no, "큰기어 %s번" % no, "링크너트 %s번" % no)], note="큰기어는 육각 서포트에 물려 함께 돈다(4번)."))
# 7번: 서포트 끝에 와셔·작은바퀴(10서포트·너트 달린 6번 벌)·5볼트를 큰기어 묶음에 더한다(묶음이 이미 등록돼 있으면 members 만 고친다). 관절 표시는 바퀴를 고정하는 5볼트(도는 부품은 part_a 금지)
for no, side, bolt, nut in (("1", "왼쪽", 11, 7), ("2", "오른쪽", 12, 8)):
    ms = [{"name": n} for n in ("15서포트 %s번" % no, "큰기어 %s번" % no, "링크너트 %s번" % no, "서포트 와셔 %s번" % no, "작은바퀴 %s번" % no, "10서포트 %s번" % no, "너트 %d번" % nut, "5볼트 %d번" % bolt)]
    for g in G:
        if g["group_id"] == "biggear" + no: g["members"] = ms
    if "biggear" + no in HAVE:
        urllib.request.urlopen(urllib.request.Request(q.U + "/rest/v1/ivs_assembly_joint_groups?assembly_id=eq.%s&group_id=eq.biggear%s" % (A, no), data=json.dumps({"members": ms}).encode("utf-8"), method="PATCH",
            headers={"apikey": q.K, "Authorization": "Bearer " + q.K, "Content-Type": "application/json", "Prefer": "return=minimal"})); print("biggear" + no, "members", len(ms))
    J.append(dict(assembly_id=A, joint_id="wheel" + no, name=side + " 작은바퀴 축", step=7, group_id="biggear" + no, kind="axis", rides_group_id=None, is_driver=False,
        part_a="5볼트 %d번" % bolt, part_b="15서포트 %s번" % no, pivot_x=0, pivot_y=0, pivot_z=0, axis_x=0, axis_y=1, axis_z=0, min_angle=None, max_angle=None,
        note=NOTE + side + " 작은바퀴 축(큰기어와 같은 축). 5볼트가 서포트 암나사에 조여져 바퀴·큰기어와 함께 돈다(7번)."))
J = [j for j in J if j["joint_id"] not in HAVE]; G = [g for g in G if g["root_joint_id"] not in HAVE]
if not J: sys.exit("이미 등록됨")
if G: post("ivs_assembly_joint_groups", G)
post("ivs_assembly_joints", J)
