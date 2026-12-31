# 샷건 관절 등록 — 이미 있는 관절은 건너뛴다. 실행(assembly-tools 에서): python 메타/조립도/1권/met09/met09_joints.py
# 7번: 모터 혼+111프레임이 8번에서 차대(10서포트)에 고정되므로, 도는 쪽은 DC모터 몸통(그 위 총열 묶음)이다. 9~19번에서 모터 위에 올라가는 부품은 그 번호에서 members 에 더한다.
import json, os, sys, urllib.request
sys.path.insert(0, os.getcwd())
import _jq_meta as q
A = "met-1-met09"
def post(t, rows):
    urllib.request.urlopen(urllib.request.Request(q.U + "/rest/v1/" + t, data=json.dumps(rows).encode("utf-8"), method="POST",
        headers={"apikey": q.K, "Authorization": "Bearer " + q.K, "Content-Type": "application/json", "Prefer": "return=minimal"})); print(t, len(rows), "등록")
have = {j["joint_id"] for j in q.get("ivs_assembly_joints", "assembly_id=eq.%s&select=joint_id" % A)}
members = ["DC모터 1번"] + ["30서포트 %d번" % n for n in (1, 2, 3)] + ["5볼트 %d번" % n for n in (7, 8, 9)]
if "turret_axis" not in have:
    post("ivs_assembly_joint_groups", [dict(assembly_id=A, group_id="turret", name="모터 위 회전 묶음", parent_group_id=None, kind="body", link_length=None, root_joint_id="turret_axis",
        members=[{"name": n} for n in members], note="DC모터 몸통이 혼(111프레임으로 차대에 고정) 위에서 돈다(7번).")])
    post("ivs_assembly_joints", [dict(assembly_id=A, joint_id="turret_axis", name="총 좌우 회전 축(모터 구동)", step=7, group_id="turret", kind="axis", rides_group_id=None, is_driver=True,
        part_a="8볼트 5번", part_b="DC모터 1번", pivot_x=0, pivot_y=-0.6, pivot_z=0, axis_x=0, axis_y=1, axis_z=0, min_angle=None, max_angle=None,
        note="[색칠할 부품 = part_a, 좌표는 part_a 기준 로컬 mm] [모터직결] DC모터 육각 축에 끼운 모터 혼을 8볼트로 조인 곳. 혼·111프레임은 차대에 고정되고 모터 몸통이 돈다.")])
# 17번: DC모터 2번 육각 축에 올린 모터 혼 2번(23브라켓·10서포트·볼트·너트 묶음)이 모터 위에서 돈다(39브라켓으로 모터가 메인프레임에 고정, 18번).
if "launcher_axis" not in have:
    post("ivs_assembly_joint_groups", [dict(assembly_id=A, group_id="launcher", name="발사 모터 혼 묶음", parent_group_id=None, kind="body", link_length=None, root_joint_id="launcher_axis",
        members=[{"name": n} for n in ("모터 혼 2번", "23브라켓 1번", "10서포트 5번", "8볼트 13번", "8볼트 14번", "너트 22번", "너트 23번")], note="17번: DC모터 2번 축에 끼운 모터 혼에 달린 부품이 함께 돈다.")])
    post("ivs_assembly_joints", [dict(assembly_id=A, joint_id="launcher_axis", name="발사 모터 축(모터 구동)", step=17, group_id="launcher", kind="axis", rides_group_id=None, is_driver=True,
        part_a="8볼트 14번", part_b="DC모터 2번", pivot_x=0, pivot_y=-0.6, pivot_z=0, axis_x=0, axis_y=1, axis_z=0, min_angle=None, max_angle=None,
        note="[색칠할 부품 = part_a, 좌표는 part_a 기준 로컬 mm] [모터직결] DC모터 육각 축에 끼운 모터 혼을 8볼트로 조인 곳.")])

# 19·20번: 창고 4 몸통(9~18번)과 메인보드 묶음(20번)이 총 좌우 회전 묶음에 올라간다. 발사 모터 혼 묶음은 그 위에 얹혀 돈다(rides).
def patch(t, q_, body):
    urllib.request.urlopen(urllib.request.Request(q.U + "/rest/v1/" + t + "?" + q_, data=json.dumps(body).encode("utf-8"), method="PATCH",
        headers={"apikey": q.K, "Authorization": "Bearer " + q.K, "Content-Type": "application/json", "Prefer": "return=minimal"})); print(t, q_, "갱신")
import collections
cnt = collections.Counter(); late = []
for i, st in enumerate(json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "met09_asm.json"), encoding="utf-8"))["steps"], 1):
    for pt in st.get("parts") or []:
        cnt[pt["n"]] += 1
        if 9 <= i <= 20: late.append("%s %d번" % (pt["n"], cnt[pt["n"]]))
g = {r["group_id"]: r for r in q.get("ivs_assembly_joint_groups", "assembly_id=eq.%s&select=group_id,members" % A)}
skip = {m["name"] for m in g["launcher"]["members"]}
patch("ivs_assembly_joint_groups", "assembly_id=eq.%s&group_id=eq.turret" % A, dict(members=[{"name": n} for n in members + [n for n in late if n not in skip and n not in members]]))
patch("ivs_assembly_joint_groups", "assembly_id=eq.%s&group_id=eq.launcher" % A, dict(parent_group_id="turret"))
patch("ivs_assembly_joints", "assembly_id=eq.%s&joint_id=eq.launcher_axis" % A, dict(rides_group_id="turret"))
