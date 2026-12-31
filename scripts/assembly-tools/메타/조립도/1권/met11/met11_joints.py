# 배틀로봇 맨티스 관절 등록 — 이미 있는 관절은 건너뛴다. 실행(assembly-tools 에서): python 메타/조립도/1권/met11/met11_joints.py
import json, os, sys, urllib.request
sys.path.insert(0, os.getcwd())
import _jq_meta as q
A = "met-1-met11"; NOTE = "[색칠할 부품 = part_a, 좌표는 part_a 기준 로컬 mm] "
def post(t, rows):
    urllib.request.urlopen(urllib.request.Request(q.U + "/rest/v1/" + t, data=json.dumps(rows).encode("utf-8"), method="POST",
        headers={"apikey": q.K, "Authorization": "Bearer " + q.K, "Content-Type": "application/json", "Prefer": "return=minimal"})); print(t, len(rows), "등록")
HAVE = {j["joint_id"] for j in q.get("ivs_assembly_joints", "assembly_id=eq.%s&select=joint_id" % A)}
J, G = [], []
for no, side in (("1", "오른쪽"), ("2", "왼쪽")):   # 5번 작은기어: DC모터 축에 직접(고정 볼트 없음). DC모터 1번 = 뒤집은 뒤 +X
    J.append(dict(assembly_id=A, joint_id="gear" + no, name=side + " 작은기어 축", step=5, group_id="gear" + no, kind="axis", rides_group_id=None, is_driver=True,
        part_a="DC모터 %s번" % no, part_b="작은기어 %s번" % no, pivot_x=9, pivot_y=20.9, pivot_z=0, axis_x=0, axis_y=1, axis_z=0, min_angle=None, max_angle=None,
        note=NOTE + "[모터직결] " + side + " DC모터 축에 끼운 작은기어."))
    G.append(dict(assembly_id=A, group_id="gear" + no, name=side + " 작은기어", parent_group_id=None, kind="body", link_length=None, root_joint_id="gear" + no,
        members=[{"name": "작은기어 %s번" % no}], note="모터 축과 함께 돈다(5번)."))
for no, side in (("1", "첫째"), ("2", "둘째")):   # 6번 큰기어: 15서포트(육각 몸통에 큰기어)가 39브라켓 구멍에서 링크너트(약간 풂)와 함께 돈다
    J.append(dict(assembly_id=A, joint_id="biggear" + no, name=side + " 큰기어 축", step=6, group_id="biggear" + no, kind="axis", rides_group_id=None, is_driver=False,
        part_a="15서포트 %s번" % no, part_b="39브라켓 %s번" % no, pivot_x=0, pivot_y=-5.5, pivot_z=0, axis_x=0, axis_y=1, axis_z=0, min_angle=None, max_angle=None,
        note=NOTE + side + " 큰기어 축. 서포트 수나사가 브라켓 가운데 구멍에서 돈다."))
    G.append(dict(assembly_id=A, group_id="biggear" + no, name=side + " 큰기어 묶음", parent_group_id=None, kind="body", link_length=None, root_joint_id="biggear" + no,
        members=[{"name": n} for n in ("15서포트 %s번" % no, "큰기어 %s번" % no, "링크너트 %s번" % no)], note="큰기어는 육각 서포트에 물려 함께 돈다(6번)."))
# 9번: 큰기어 축(biggear 묶음)에 서포트 와셔·작은바퀴·10서포트·너트·5볼트가 함께 돈다. 관절 표시는 바퀴를 조이는 5볼트에 둔다(part_a 에 바퀴 금지)
def patch(gid, rows):
    urllib.request.urlopen(urllib.request.Request(q.U + "/rest/v1/ivs_assembly_joint_groups?assembly_id=eq.%s&group_id=eq.%s" % (A, gid), data=json.dumps(rows).encode("utf-8"), method="PATCH",
        headers={"apikey": q.K, "Authorization": "Bearer " + q.K, "Content-Type": "application/json", "Prefer": "return=minimal"})); print(gid, "묶음 갱신")
for no, side, bolt in (("1", "첫째", 21), ("2", "둘째", 22)):
    patch("biggear" + no, {"members": [{"name": n} for n in ["%s %s번" % (p, no) for p in ("15서포트", "큰기어", "링크너트", "서포트 와셔", "작은바퀴", "10서포트")] + ["너트 %d번" % (8 + int(no)), "5볼트 %d번" % bolt]]})
    J.append(dict(assembly_id=A, joint_id="wheel" + no, name=side + " 작은바퀴 축", step=9, group_id="biggear" + no, kind="axis", rides_group_id=None, is_driver=False,
        part_a="5볼트 %d번" % bolt, part_b="작은바퀴 %s번" % no, pivot_x=0, pivot_y=0, pivot_z=0, axis_x=0, axis_y=1, axis_z=0, min_angle=None, max_angle=None,
        note=NOTE + side + " 작은바퀴 축(큰기어와 같은 축). 5볼트가 서포트 암나사에 조여져 바퀴·큰기어와 함께 돈다(9번)."))
# 11·12번(-X 앞다리): 10번 벌이 링크볼트 1번(20서포트 1번 끝)을 축으로 흔들린다. 115프레임 2·3번 연결봉은 바퀴(biggear1) 쪽 링크볼트 2번, 앞다리 15서포트 쪽 링크볼트 3번
def pin(jid, name, step, gid, bolt, other, rides, note):
    J.append(dict(assembly_id=A, joint_id=jid, name=name, step=step, group_id=gid, kind="axis", rides_group_id=rides, is_driver=False,
        part_a="링크볼트 %d번" % bolt, part_b=other, pivot_x=0, pivot_y=0, pivot_z=0, axis_x=0, axis_y=1, axis_z=0, min_angle=None, max_angle=None, note=NOTE + note))
def body(gid, name, root, length, names, note):
    G.append(dict(assembly_id=A, group_id=gid, name=name, parent_group_id=None, kind="body", link_length=length, root_joint_id=root,
        members=[{"name": n} for n in names], note=note))
pin("arm1", "첫째 앞다리 축", 11, "arm1", 1, "20서포트 1번", None, "앞다리가 20서포트 끝 링크볼트를 축으로 흔들린다(11번).")
body("arm1", "첫째 앞다리", "arm1", None, ["315프레임 1번", "115프레임 1번", "17프레임 1번", "15서포트 3번", "링크볼트 1번"] + ["8볼트 %d번" % n for n in range(7, 11)] + ["너트 %d번" % n for n in range(11, 16)], "앞다리 전체(11번).")
pin("link1wheel", "첫째 연결봉 바퀴 쪽", 12, "link1", 2, "10서포트 1번", "biggear1", "연결봉이 바퀴의 10서포트 끝에서 돈다(12번).")
pin("link1arm", "첫째 연결봉 다리 쪽", 12, "link1", 3, "15서포트 3번", "arm1", "연결봉이 앞다리의 15서포트 끝에서 돈다(12번).")
body("link1", "첫째 연결봉", "link1wheel", 70, ["115프레임 2번", "115프레임 3번", "링크볼트 2번", "링크볼트 3번"], "바퀴 → 연결봉 → 앞다리(12번).")
# 14·15번(+X 앞다리): 11·12번의 반대쪽
pin("arm2", "둘째 앞다리 축", 14, "arm2", 4, "20서포트 2번", None, "앞다리가 20서포트 끝 링크볼트를 축으로 흔들린다(14번).")
body("arm2", "둘째 앞다리", "arm2", None, ["315프레임 2번", "115프레임 4번", "17프레임 2번", "15서포트 4번", "링크볼트 4번"] + ["8볼트 %d번" % n for n in range(11, 15)] + ["너트 %d번" % n for n in range(16, 21)], "앞다리 전체(14번).")
pin("link2wheel", "둘째 연결봉 바퀴 쪽", 15, "link2", 5, "10서포트 2번", "biggear2", "연결봉이 바퀴의 10서포트 끝에서 돈다(15번).")
pin("link2arm", "둘째 연결봉 다리 쪽", 15, "link2", 6, "15서포트 4번", "arm2", "연결봉이 앞다리의 15서포트 끝에서 돈다(15번).")
body("link2", "둘째 연결봉", "link2wheel", 70, ["115프레임 5번", "115프레임 6번", "링크볼트 5번", "링크볼트 6번"], "바퀴 → 연결봉 → 앞다리(15번).")
# 17번: 데코바퀴는 10서포트(16번)·너트·5볼트와 함께 23브라켓 날개 구멍에서 돈다(5_부품사전 데코바퀴)
for no, side, sp, nt, bolt in (("1", "-X 쪽", 3, 21, 23), ("2", "+X 쪽", 4, 22, 24)):
    J.append(dict(assembly_id=A, joint_id="deco" + no, name=side + " 데코바퀴 축", step=17, group_id="deco" + no, kind="axis", rides_group_id=None, is_driver=False,
        part_a="10서포트 %d번" % sp, part_b="23브라켓 %s번" % no, pivot_x=0, pivot_y=-5, pivot_z=0, axis_x=0, axis_y=1, axis_z=0, min_angle=None, max_angle=None,
        note=NOTE + side + " 데코바퀴 축. 서포트 수나사가 브라켓 날개 구멍에서 돈다(17번)."))
    G.append(dict(assembly_id=A, group_id="deco" + no, name=side + " 데코바퀴 묶음", parent_group_id=None, kind="body", link_length=None, root_joint_id="deco" + no,
        members=[{"name": n} for n in ("10서포트 %d번" % sp, "너트 %d번" % nt, "5볼트 %d번" % bolt, "데코바퀴 %s번" % no)], note="바퀴·서포트·볼트·너트가 함께 돈다(17번)."))
J = [j for j in J if j["joint_id"] not in HAVE]; G = [g for g in G if g["root_joint_id"] not in HAVE]
if not J: sys.exit("이미 등록됨")
if G: post("ivs_assembly_joint_groups", G)
post("ivs_assembly_joints", J)
