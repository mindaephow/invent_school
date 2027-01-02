# 터치배틀 관절 등록(앞 팔) — 관절이 이미 있으면 멈춘다. 실행(assembly-tools 에서): python 메타/조립도/3권/met24/met24_joints.py
# 앞 팔은 모터 혼 육각이 서보 축에 끼워져 한 묶음으로 돈다. 팔 끝 바퀴 2개는 10서포트 돌기가 프레임 구멍에서 도는 빈 바퀴(10서포트·5볼트·너트와 함께).
import json, os, sys, urllib.request
sys.path.insert(0, os.getcwd())
import _jq_meta as q
A = "met-3-met24"; NOTE = "[색칠할 부품 = part_a, 좌표는 part_a 기준 로컬 mm] "
def post(t, rows):
    urllib.request.urlopen(urllib.request.Request(q.U + "/rest/v1/" + t, data=json.dumps(rows).encode("utf-8"), method="POST",
        headers={"apikey": q.K, "Authorization": "Bearer " + q.K, "Content-Type": "application/json", "Prefer": "return=minimal"})); print(t, len(rows), "등록")
if q.get("ivs_assembly_joints", "assembly_id=eq.%s&select=joint_id" % A): sys.exit("이미 등록됨")
def J(jid, name, step, gid, driver, pa, pb, py, rides, note):
    return dict(assembly_id=A, joint_id=jid, name=name, step=step, group_id=gid, kind="axis", rides_group_id=rides, is_driver=driver,
        part_a=pa, part_b=pb, pivot_x=0, pivot_y=py, pivot_z=0, axis_x=0, axis_y=1, axis_z=0, min_angle=None, max_angle=None, note=NOTE + note)
def G(gid, name, parent, jid, names, note):
    return dict(assembly_id=A, group_id=gid, name=name, parent_group_id=parent, kind="body", link_length=None, root_joint_id=jid, members=[{"name": n} for n in names], note=note)
arm = ["8볼트 5번", "모터 혼 1번", "323프레임 1번", "17프레임 1번", "8볼트 3번", "8볼트 4번", "너트 7번", "너트 8번",
       "40서포트 1번", "40서포트 2번", "너트 10번", "너트 11번", "5서포트 1번", "5서포트 2번", "323프레임 2번", "5볼트 35번", "5볼트 36번"]
w1 = ["10서포트 5번", "작은바퀴 1번", "5볼트 33번", "너트 9번"]
w2 = ["10서포트 6번", "작은바퀴 2번", "5볼트 34번", "너트 12번"]
groups = [G("arm1", "앞 팔 묶음", None, "arm_axis1", arm, "모터 혼이 서보 축에 끼워져 팔 전체가 돈다(10번)."),
          G("wheel1", "앞 팔 바퀴 1", "arm1", "wheel_axis1", w1, "10서포트 돌기가 323프레임 구멍에서 돈다(8번)."),
          G("wheel2", "앞 팔 바퀴 2", "arm1", "wheel_axis2", w2, "10서포트 돌기가 323프레임 구멍에서 돈다(11번).")]
joints = [J("arm_axis1", "앞 팔 축(서보 OUT3)", 10, "arm1", True, "8볼트 5번", "서보모터 1번", -0.6, None, "[모터직결] 서보 육각 축에 끼운 모터 혼. 팔 전체가 같이 돈다."),
          J("wheel_axis1", "앞 팔 바퀴 축 1", 8, "wheel1", False, "10서포트 5번", "323프레임 1번", -5, "arm1", "10서포트 돌기를 축으로 도는 빈 바퀴."),
          J("wheel_axis2", "앞 팔 바퀴 축 2", 11, "wheel2", False, "10서포트 6번", "323프레임 2번", -5, "arm1", "10서포트 돌기를 축으로 도는 빈 바퀴.")]
post("ivs_assembly_joint_groups", groups); post("ivs_assembly_joints", joints)
