# 로봇팔 메탈 글러브 관절 등록(13·14번 링크볼트 축은 아래). 서보 관절(8번: 서보 축에 끼운 모터 혼·17프레임 묶음, 축 = 위에서 조인 8볼트). 이미 있는 관절은 건너뛴다.
# 실행(assembly-tools 에서): python 메타/조립도/2권/met17/met17_joints.py
import json, os, sys, urllib.request
sys.path.insert(0, os.getcwd())
import _jq_meta as q
A = "met-2-met17"; NOTE = "[색칠할 부품 = part_a, 좌표는 part_a 기준 로컬 mm] "
def post(t, rows):
    urllib.request.urlopen(urllib.request.Request(q.U + "/rest/v1/" + t, data=json.dumps(rows).encode("utf-8"), method="POST",
        headers={"apikey": q.K, "Authorization": "Bearer " + q.K, "Content-Type": "application/json", "Prefer": "return=minimal"})); print(t, len(rows), "등록")
HAVE = {r["joint_id"] for r in q.get("ivs_assembly_joints", "assembly_id=eq.%s&select=joint_id" % A)}
J = [dict(assembly_id=A, joint_id="servo_hand", name="서보 축", step=8, group_id="hand", kind="axis", rides_group_id=None, is_driver=True,
    part_a="8볼트 7번", part_b="서보모터 1번", pivot_x=0, pivot_y=-0.6, pivot_z=0, axis_x=0, axis_y=1, axis_z=0, min_angle=None, max_angle=None,
    note=NOTE + "[모터직결] 서보 축에 끼운 모터 혼과 17프레임. 축 = 8볼트.")]
G = [dict(assembly_id=A, group_id="hand", name="서보 혼 묶음", parent_group_id=None, kind="body", link_length=None, root_joint_id="servo_hand",
    members=[{"name": n} for n in ["17프레임 1번", "모터 혼 1번", "5볼트 13번", "5볼트 14번", "5서포트 1번", "5서포트 2번", "8볼트 7번"]], note="서보 혼과 17프레임만 돈다(8번). 9·10번 115·37 묶음은 서보 귀 서포트에 고정(11번).")]
# 13번: 두 팔(111+17 묶음)이 서보 귀에 고정된 115 끝에서 링크볼트를 축으로 돈다(서보 혼 묶음에 실리지 않는다). 14번: 315 위의 17프레임이 링크볼트를 축으로 돈다.
def _axis(jid, name, step, gid, bolt, frame, rides, what):
    return dict(assembly_id=A, joint_id=jid, name=name, step=step, group_id=gid, kind="axis", rides_group_id=rides, is_driver=False,
        part_a=bolt, part_b=frame, pivot_x=0, pivot_y=-0.6, pivot_z=0, axis_x=0, axis_y=1, axis_z=0, min_angle=None, max_angle=None, note=NOTE + what)
# 17번: 14~16번 손 묶음(315 C줄 5열·15열)이 앞 팔 10서포트에 앉아 앞 팔과 같이 돈다.
HAND17 = (["315프레임 3번", "315프레임 4번", "115프레임 3번", "115프레임 4번", "26브라켓 1번", "26브라켓 2번", "링크볼트 3번"]
          + ["135브라켓 %d번" % i for i in (1, 2, 3)] + ["8볼트 %d번" % i for i in range(16, 32)] + ["너트 %d번" % i for i in range(17, 35)])
# 21번: 18~20번 손 묶음(315 A줄 5열·15열)이 뒤 팔 10서포트에 앉아 뒤 팔과 같이 돈다(17번의 거울).
HAND21 = (["315프레임 5번", "315프레임 6번", "115프레임 5번", "115프레임 6번", "26브라켓 3번", "26브라켓 4번", "링크볼트 4번"]
          + ["135브라켓 %d번" % i for i in (4, 5, 6)] + ["8볼트 %d번" % i for i in range(32, 48)] + ["너트 %d번" % i for i in range(36, 54)])
for gid, jid, ko, names, no in (("arm_back", "arm_back_axis", "뒤 팔", ["111프레임 1번", "5볼트 15번", "8볼트 14번", "17프레임 2번", "10서포트 9번", "너트 15번", "와셔 1번"] + HAND21, 1),
                                ("arm_front", "arm_front_axis", "앞 팔", ["111프레임 2번", "5볼트 16번", "8볼트 15번", "17프레임 3번", "10서포트 10번", "너트 16번", "와셔 2번"] + HAND17, 2)):
    J.append(_axis(jid, ko + " 축(링크볼트)", 13, gid, "링크볼트 %d번" % no, "111프레임 %d번" % no, None, "%s이 링크볼트를 축으로 돈다(13번)." % ko))
    G.append(dict(assembly_id=A, group_id=gid, name=ko, parent_group_id=None, kind="body", link_length=None, root_joint_id=jid, members=[{"name": n} for n in names], note="링크볼트 하나로만 물려 돈다(13번)."))
J.append(_axis("bar14_axis", "17프레임 연결대 축(링크볼트)", 14, "bar14", "링크볼트 3번", "315프레임 3번", "arm_front", "315프레임에 조인 링크볼트를 축으로 17프레임이 돈다(14번)."))
G.append(dict(assembly_id=A, group_id="bar14", name="17프레임 연결대", parent_group_id=None, kind="body", link_length=None, root_joint_id="bar14_axis", members=[{"name": "17프레임 4번"}], note="링크볼트 하나로만 물려 돈다(14번)."))
J.append(_axis("bar18_axis", "17프레임 연결대 축(링크볼트, 반대쪽)", 18, "bar18", "링크볼트 4번", "315프레임 5번", "arm_back", "두 번째 315프레임에 조인 링크볼트를 축으로 17프레임이 돈다(18번)."))
G.append(dict(assembly_id=A, group_id="bar18", name="17프레임 연결대(반대쪽)", parent_group_id=None, kind="body", link_length=None, root_joint_id="bar18_axis", members=[{"name": "17프레임 5번"}], note="링크볼트 하나로만 물려 돈다(18번)."))
HAVEG = {r["group_id"] for r in q.get("ivs_assembly_joint_groups", "assembly_id=eq.%s&select=group_id" % A)}
for g in G:   # 이미 있는 묶음은 members 만 갱신(뒤 번호에서 붙은 부품)
    if g["group_id"] not in HAVEG: post("ivs_assembly_joint_groups", [g]); continue
    urllib.request.urlopen(urllib.request.Request(q.U + "/rest/v1/ivs_assembly_joint_groups?assembly_id=eq.%s&group_id=eq.%s" % (A, g["group_id"]), data=json.dumps({"members": g["members"]}).encode("utf-8"), method="PATCH",
        headers={"apikey": q.K, "Authorization": "Bearer " + q.K, "Content-Type": "application/json", "Prefer": "return=minimal"})); print(g["group_id"], "members %d개" % len(g["members"]))
if "bar14_axis" in HAVE:   # 17번부터 315프레임 3번이 앞 팔에 실려 연결대 축도 앞 팔을 따라간다
    urllib.request.urlopen(urllib.request.Request(q.U + "/rest/v1/ivs_assembly_joints?assembly_id=eq.%s&joint_id=eq.bar14_axis" % A, data=json.dumps({"rides_group_id": "arm_front"}).encode("utf-8"), method="PATCH",
        headers={"apikey": q.K, "Authorization": "Bearer " + q.K, "Content-Type": "application/json", "Prefer": "return=minimal"})); print("bar14_axis rides arm_front")
if "bar18_axis" in HAVE:   # 21번부터 315프레임 5번이 뒤 팔에 실려 연결대 축도 뒤 팔을 따라간다
    urllib.request.urlopen(urllib.request.Request(q.U + "/rest/v1/ivs_assembly_joints?assembly_id=eq.%s&joint_id=eq.bar18_axis" % A, data=json.dumps({"rides_group_id": "arm_back"}).encode("utf-8"), method="PATCH",
        headers={"apikey": q.K, "Authorization": "Bearer " + q.K, "Content-Type": "application/json", "Prefer": "return=minimal"})); print("bar18_axis rides arm_back")
new = [j for j in J if j["joint_id"] not in HAVE]
if new: post("ivs_assembly_joints", new)
for tb, kid, body in ([("ivs_assembly_joint_groups", "group_id=eq." + g, {"parent_group_id": None}) for g in ("arm_back", "arm_front")]
                    + [("ivs_assembly_joints", "joint_id=eq." + j, {"rides_group_id": None}) for j in ("arm_back_axis", "arm_front_axis")]):   # 이미 hand 에 실려 등록된 것을 고친다
    urllib.request.urlopen(urllib.request.Request(q.U + "/rest/v1/%s?assembly_id=eq.%s&%s" % (tb, A, kid), data=json.dumps(body).encode("utf-8"), method="PATCH",
        headers={"apikey": q.K, "Authorization": "Bearer " + q.K, "Content-Type": "application/json", "Prefer": "return=minimal"})); print(kid, body)
