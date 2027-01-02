# 파워봇 관절 등록(10번 링크, 11번 서보 팔) — 이미 있는 관절은 건너뛴다. 실행(assembly-tools 에서): python 메타/조립도/2권/met21/met21_joints.py
# 111프레임은 링크볼트에서 헛돌고, 17프레임·모터 혼은 서보 축(11번 8볼트)과 함께 돈다.
import json, os, sys, urllib.request
sys.path.insert(0, os.getcwd())
import _jq_meta as q
A = "met-2-met21"; NOTE = "[색칠할 부품 = part_a, 좌표는 part_a 기준 로컬 mm] "
def post(t, rows):
    urllib.request.urlopen(urllib.request.Request(q.U + "/rest/v1/" + t, data=json.dumps(rows).encode("utf-8"), method="POST",
        headers={"apikey": q.K, "Authorization": "Bearer " + q.K, "Content-Type": "application/json", "Prefer": "return=minimal"})); print(t, len(rows), "등록")
here = os.path.dirname(os.path.abspath(__file__))
steps = json.load(open(os.path.join(here, "met21_asm.json"), encoding="utf-8"))["steps"]
count, names = {}, {}
for i, s in enumerate(steps, 1):   # "부품 k번" = 조립도 전체에서 그 이름이 놓인 순서
    for p in s.get("parts") or []:
        count[p["n"]] = count.get(p["n"], 0) + 1; names.setdefault(i, []).append("%s %d번" % (p["n"], count[p["n"]]))
def of(i, n): return [x for x in names[i] if x.rsplit(" ", 1)[0] == n]
link, arm8 = of(10, "링크볼트")[0], of(11, "8볼트")[0]
frame111 = of(10, "111프레임")[0]
arm = [x for x in names[10] if x not in (link, frame111)] + [arm8, link]
def joint(jid, gid, name, step, pa, pb, driver, rides, note):
    return dict(assembly_id=A, joint_id=jid, name=name, step=step, group_id=gid, kind="axis", rides_group_id=rides, is_driver=driver,
        part_a=pa, part_b=pb, pivot_x=0, pivot_y=-0.6, pivot_z=0, axis_x=0, axis_y=1, axis_z=0, min_angle=None, max_angle=None, note=NOTE + note)
def group(gid, name, parent, jid, members, note):
    return dict(assembly_id=A, group_id=gid, name=name, parent_group_id=parent, kind="body", link_length=None, root_joint_id=jid, members=[{"name": n} for n in members], note=note)
G = [group("arm", "무기 팔(서보) 묶음", None, "servo_arm", arm, "서보 혼·17프레임이 함께 돈다(11번)."),
     group("link", "111프레임 링크", "arm", "arm_link", [frame111], "링크볼트에서 111프레임만 헛돈다(10번).")]
J = [joint("arm_link", "link", "111프레임 링크 축", 10, link, of(10, "17프레임")[0], False, "arm", "링크볼트에 헐겁게 걸린 111프레임."),
     joint("servo_arm", "arm", "무기 팔 서보 축", 11, arm8, of(5, "서보모터")[0], True, None, "[모터직결] 서보 축에 끼운 모터 혼과 17프레임. 축 = 8볼트.")]
hinges = of(16, "경첩"); lk21 = of(21, "링크볼트")[0]
plate = [x for i in (18, 19, 20) for x in names[i]] + of(21, "너트")
G.append(group("plate", "앞판(경첩)", None, "plate_hinge", plate, "앞 경첩 2개를 축으로 앞판이 들린다(20번). 링크가 23브라켓을 당긴다."))
J += [joint("plate_hinge", "plate", "앞판 경첩 축", 20, hinges[0], hinges[1], False, None, "경첩 축 = 로컬 x."),
      joint("link_plate", "link", "111프레임-23브라켓 링크 축", 21, lk21, of(19, "23브라켓")[0], False, "arm", "링크볼트로 111프레임과 23브라켓을 잇는다(21번).")]
J[-2].update(pivot_x=0, pivot_y=0, pivot_z=0, axis_x=1, axis_y=0, axis_z=0)
J.append(dict(joint("plate_hinge2", "plate", "앞판 경첩 축(둘째)", 20, hinges[1], hinges[0], False, None, "둘째 경첩도 관절 표시(사용자 2027-01-02)."), pivot_y=0, axis_x=1, axis_y=0))
for i, side in enumerate(("오른쪽", "왼쪽")):   # 22번 바퀴: 축 = 32모터볼트(로컬 y), 구동 = DC모터(-X 가 먼저)
    gid = "wheel%d" % (i + 1); bolt = of(22, "32모터볼트")[i]
    G.append(group(gid, side + " 바퀴", None, gid + "_axis", [of(22, "중간바퀴")[i], bolt, of(22, "너트")[i]], "DC모터 축에 끼운 바퀴(22번)."))
    J.append(joint(gid + "_axis", gid, side + " 바퀴 축(모터 구동)", 22, bolt, of(3, "DC모터")[i], True, None, "[모터직결] DC모터 축에 바퀴를 32모터볼트로 조였다."))
HAVE = {r["joint_id"] for r in q.get("ivs_assembly_joints", "assembly_id=eq.%s&select=joint_id" % A)}
NEW = [j for j in J if j["joint_id"] not in HAVE]
if not NEW: sys.exit("이미 등록됨")
post("ivs_assembly_joint_groups", [g for g in G if g["root_joint_id"] in {j["joint_id"] for j in NEW}]); post("ivs_assembly_joints", NEW)
