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
else: print("이미 등록됨")
