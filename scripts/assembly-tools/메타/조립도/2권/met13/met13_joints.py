# met13 관절 등록: 6번 링크볼트 — 111프레임 2개(V자 연결대)가 링크볼트 하나로만 물려 돈다. 이미 있으면 건너뜀. python 메타/조립도/2권/met13/met13_joints.py (scripts/assembly-tools 에서)
import os, sys, json, urllib.request
sys.path.insert(0, os.getcwd())
import _jq_meta as _jq
A = "met-2-met13"
NOTE = "[색칠할 부품 = part_a, 좌표는 part_a 기준 로컬 mm] 10서포트 암나사에 조인 링크볼트를 축으로 111프레임 2개가 돈다(6번). 사용자 확인 필요."
G = dict(assembly_id=A, group_id="hitch1", name="트레일러 연결대 묶음", parent_group_id=None, kind="body", link_length=None, root_joint_id="hitch_axis1",
         members=[{"name": n} for n in ("111프레임 1번", "111프레임 2번")], note=NOTE)
J = dict(assembly_id=A, joint_id="hitch_axis1", name="트레일러 연결 축(링크볼트)", step=6, group_id="hitch1", kind="axis", rides_group_id=None, is_driver=False,
         part_a="링크볼트 1번", part_b="111프레임 1번", pivot_x=0, pivot_y=0, pivot_z=0, axis_x=0, axis_y=1, axis_z=0, min_angle=None, max_angle=None, note=NOTE)
def post(G, J):
    if _jq.get("ivs_assembly_joints", "assembly_id=eq.%s&joint_id=eq.%s&select=joint_id" % (A, J["joint_id"])): return print(J["joint_id"], "이미 등록됨")
    for t, row in (("ivs_assembly_joint_groups", G), ("ivs_assembly_joints", J)):
        urllib.request.urlopen(urllib.request.Request(_jq.U + "/rest/v1/" + t, data=json.dumps([row]).encode("utf-8"), method="POST",
            headers={"apikey": _jq.K, "Authorization": "Bearer " + _jq.K, "Content-Type": "application/json", "Prefer": "return=minimal"}))
        print(J["joint_id"], t, "1 등록")
post(G, J)
# 10번: 작은바퀴 2개를 DC모터 축에 끼움(1번 = 왼쪽 +X, 2번 = 오른쪽 -X). 색칠(part_a) = 모터볼트, 바퀴는 묶음 members
for k, side, ko in ((1, "l", "왼쪽"), (2, "r", "오른쪽")):
    note = "[모터직결] DC모터 육각 축에 직접 끼운 %s 작은바퀴를 모터볼트로 조였다(10번). 좌표는 part_a 기준 로컬 mm." % ko
    post(dict(assembly_id=A, group_id="wheel_" + side, name=ko + " 앞바퀴", parent_group_id=None, kind="body", link_length=None, root_joint_id="wheel_axis_" + side,
              members=[{"name": "작은바퀴 %d번" % k}, {"name": "모터볼트 %d번" % k}], note=note),
         dict(assembly_id=A, joint_id="wheel_axis_" + side, name=ko + " 앞바퀴 축", step=10, group_id="wheel_" + side, kind="axis", rides_group_id=None, is_driver=True,
              part_a="모터볼트 %d번" % k, part_b="DC모터 %d번" % k, pivot_x=0, pivot_y=0, pivot_z=0, axis_x=0, axis_y=1, axis_z=0, min_angle=None, max_angle=None, note=note))
# 14번: 뒷바퀴 2개 — 10서포트 수나사가 23브라켓 날개 h5 를 지나 링크너트(살짝 풂)로 잡혀 바퀴 묶음이 돈다. 색칠(part_a) = 10서포트, 바퀴는 묶음 members
for k, sup, side, ko in ((1, 6, "l", "왼쪽"), (2, 7, "r", "오른쪽")):
    note = "[색칠할 부품 = part_a, 좌표는 part_a 기준 로컬 mm] %s 뒷바퀴 묶음이 23브라켓 구멍에 낀 10서포트를 축으로 돈다(14번, 링크너트를 약간 풀어 둠)." % ko
    post(dict(assembly_id=A, group_id="rear_" + side, name=ko + " 뒷바퀴", parent_group_id=None, kind="body", link_length=None, root_joint_id="rear_axis_" + side,
              members=[{"name": "%s %d번" % (n, i)} for n, i in (("10서포트", sup), ("32볼트", k), ("중간바퀴", k), ("링크너트", k))], note=note),
         dict(assembly_id=A, joint_id="rear_axis_" + side, name=ko + " 뒷바퀴 축", step=14, group_id="rear_" + side, kind="axis", rides_group_id=None, is_driver=False,
              part_a="10서포트 %d번" % sup, part_b="23브라켓 %d번" % k, pivot_x=0, pivot_y=-3, pivot_z=0, axis_x=0, axis_y=1, axis_z=0, min_angle=None, max_angle=None, note=note))

# 19번: 짐칸(11~18번 부품 + 19번 5볼트 2)이 111 끝에 고정되어 hitch1 과 함께 돈다. 뒷바퀴 묶음은 짐칸 위에 탄다(parent). 이름 = asm.json 의 등장 순번(PATCH, 다시 돌려도 같다)
def cargo():
    cnt, out = {}, []
    wheel = {"10서포트 6번", "10서포트 7번", "32볼트 1번", "32볼트 2번", "중간바퀴 1번", "중간바퀴 2번", "링크너트 1번", "링크너트 2번"}
    for i, st in enumerate(json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "met13_asm.json"), encoding="utf-8"))["steps"][:19], 1):
        for p in st.get("parts") or []:
            cnt[p["n"]] = cnt.get(p["n"], 0) + 1
            nm = "%s %d번" % (p["n"], cnt[p["n"]])
            if i >= 11 and nm not in wheel: out.append({"name": nm})
    return out
def patch(q, body):
    urllib.request.urlopen(urllib.request.Request(_jq.U + "/rest/v1/ivs_assembly_joint_groups?assembly_id=eq.%s&%s" % (A, q), data=json.dumps(body).encode("utf-8"), method="PATCH",
        headers={"apikey": _jq.K, "Authorization": "Bearer " + _jq.K, "Content-Type": "application/json", "Prefer": "return=minimal"}))
patch("group_id=eq.hitch1", {"members": G["members"] + cargo()})
patch("group_id=in.(rear_l,rear_r)", {"parent_group_id": "hitch1"})
print("hitch1 묶음", len(G["members"] + cargo()), "개, 뒷바퀴 parent = hitch1")
