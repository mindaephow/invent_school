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
# 15번: 팔 끝 데코바퀴(육각 홈 = 10서포트에 물림)는 서포트·5볼트·너트와 함께 돌고, 도는 곳은 서포트 돌기 ↔ 팔 프레임 구멍(모터 없음). 색칠 부품 = 5볼트
for no, side, frame, sup, bolt, nut in (("1", "첫째 팔", 1, 5, 25, 17),):
    J.append(dict(assembly_id=A, joint_id="caster" + no, name=side + " 데코바퀴 축", step=15, group_id="caster" + no, kind="axis", rides_group_id=None, is_driver=False,
        part_a="5볼트 %d번" % bolt, part_b="315프레임 %d번" % frame, pivot_x=0, pivot_y=0, pivot_z=0, axis_x=0, axis_y=1, axis_z=0, min_angle=None, max_angle=None,
        note=NOTE + side + " 데코바퀴 축. 바퀴·10서포트·5볼트·너트가 팔 프레임 구멍에서 함께 돈다(15번)."))
    G.append(dict(assembly_id=A, group_id="caster" + no, name=side + " 데코바퀴 묶음", parent_group_id=None, kind="body", link_length=None, root_joint_id="caster" + no,
        members=[{"name": n} for n in ("10서포트 %d번" % sup, "데코바퀴 %s번" % no, "5볼트 %d번" % bolt, "너트 %d번" % nut)], note="바퀴가 육각 서포트에 물려 함께 돈다(15번)."))
# 16번: 팔(14·15번) 전체가 링크볼트 1번(10서포트 4번 끝)을 축으로 흔들린다. caster1(데코바퀴)은 팔 위에 얹혀 간다. 17번: 115프레임 연결봉 — 바퀴(biggear2) 쪽 링크볼트 3번, 팔 20서포트 쪽 링크볼트 2번.
def pin(jid, name, step, gid, bolt, other, rides, note):
    J.append(dict(assembly_id=A, joint_id=jid, name=name, step=step, group_id=gid, kind="axis", rides_group_id=rides, is_driver=False,
        part_a="링크볼트 %d번" % bolt, part_b=other, pivot_x=0, pivot_y=0, pivot_z=0, axis_x=0, axis_y=1, axis_z=0, min_angle=None, max_angle=None, note=NOTE + note))
pin("arm1", "첫째 팔 축", 16, "arm1", 1, "10서포트 4번", None, "팔이 브라켓의 10서포트 끝 링크볼트를 축으로 흔들린다(16번).")
G.append(dict(assembly_id=A, group_id="arm1", name="첫째 팔", parent_group_id=None, kind="body", link_length=None, root_joint_id="arm1",
    members=[{"name": n} for n in ("315프레임 1번", "10서포트 5번", "20서포트 3번", "8볼트 11번", "8볼트 12번", "17프레임 1번", "17프레임 2번", "너트 17번", "너트 18번", "너트 19번", "너트 20번", "링크볼트 1번")], note="팔 전체(16번)."))
pin("link1wheel", "첫째 연결봉 바퀴 쪽", 17, "link1", 3, "10서포트 2번", "biggear2", "연결봉이 바퀴의 10서포트 끝에서 돈다(17번).")
pin("link1arm", "첫째 연결봉 팔 쪽", 17, "link1", 2, "20서포트 3번", "arm1", "연결봉이 팔의 20서포트 끝에서 돈다(17번).")
G.append(dict(assembly_id=A, group_id="link1", name="첫째 연결봉", parent_group_id=None, kind="body", link_length=70, root_joint_id="link1wheel",
    members=[{"name": n} for n in ("115프레임 1번", "115프레임 2번", "링크볼트 2번", "링크볼트 3번")], note="바퀴 → 연결봉 → 팔(17번)."))
# 18~21번: 반대쪽(오른) 팔 — 14~17번과 같은 방식(데코바퀴 caster2 · 팔 arm2 · 연결봉 link2, 바퀴 쪽은 biggear1).
CB, CS, CN, AS, LB = 26, 6, 21, 3, (4, 5, 6)
ARM2 = ["315프레임 2번", "10서포트 6번", "20서포트 4번", "8볼트 13번", "8볼트 14번", "17프레임 3번", "17프레임 4번", "너트 21번", "너트 22번", "너트 23번", "너트 24번", "링크볼트 4번"]
J.append(dict(assembly_id=A, joint_id="caster2", name="둘째 팔 데코바퀴 축", step=19, group_id="caster2", kind="axis", rides_group_id=None, is_driver=False,
    part_a="5볼트 %d번" % CB, part_b="315프레임 2번", pivot_x=0, pivot_y=0, pivot_z=0, axis_x=0, axis_y=1, axis_z=0, min_angle=None, max_angle=None,
    note=NOTE + "둘째 팔 데코바퀴 축. 바퀴·10서포트·5볼트·너트가 팔 프레임 구멍에서 함께 돈다(19번)."))
G.append(dict(assembly_id=A, group_id="caster2", name="둘째 팔 데코바퀴 묶음", parent_group_id=None, kind="body", link_length=None, root_joint_id="caster2",
    members=[{"name": n} for n in ("10서포트 %d번" % CS, "데코바퀴 2번", "5볼트 %d번" % CB, "너트 %d번" % CN)], note="바퀴가 육각 서포트에 물려 함께 돈다(19번)."))
pin("arm2", "둘째 팔 축", 20, "arm2", LB[0], "10서포트 %d번" % AS, None, "팔이 브라켓의 10서포트 끝 링크볼트를 축으로 흔들린다(20번).")
G.append(dict(assembly_id=A, group_id="arm2", name="둘째 팔", parent_group_id=None, kind="body", link_length=None, root_joint_id="arm2",
    members=[{"name": n} for n in ARM2], note="팔 전체(20번)."))
pin("link2wheel", "둘째 연결봉 바퀴 쪽", 21, "link2", LB[2], "10서포트 1번", "biggear1", "연결봉이 바퀴의 10서포트 끝에서 돈다(21번).")
pin("link2arm", "둘째 연결봉 팔 쪽", 21, "link2", LB[1], "20서포트 4번", "arm2", "연결봉이 팔의 20서포트 끝에서 돈다(21번).")
G.append(dict(assembly_id=A, group_id="link2", name="둘째 연결봉", parent_group_id=None, kind="body", link_length=70, root_joint_id="link2wheel",
    members=[{"name": n} for n in ("115프레임 3번", "115프레임 4번", "링크볼트 %d번" % LB[1], "링크볼트 %d번" % LB[2])], note="바퀴 → 연결봉 → 팔(21번)."))
J = [j for j in J if j["joint_id"] not in HAVE]; G = [g for g in G if g["root_joint_id"] not in HAVE]
if G: post("ivs_assembly_joint_groups", G)
if J: post("ivs_assembly_joints", J)
urllib.request.urlopen(urllib.request.Request(q.U + "/rest/v1/ivs_assembly_joint_groups?assembly_id=eq.%s&group_id=eq.caster1" % A, data=json.dumps({"parent_group_id": "arm1"}).encode("utf-8"), method="PATCH",
    headers={"apikey": q.K, "Authorization": "Bearer " + q.K, "Content-Type": "application/json", "Prefer": "return=minimal"})); print("caster1 parent = arm1")
urllib.request.urlopen(urllib.request.Request(q.U + "/rest/v1/ivs_assembly_joint_groups?assembly_id=eq.%s&group_id=eq.caster2" % A, data=json.dumps({"parent_group_id": "arm2"}).encode("utf-8"), method="PATCH",
    headers={"apikey": q.K, "Authorization": "Bearer " + q.K, "Content-Type": "application/json", "Prefer": "return=minimal"})); print("caster2 parent = arm2")
