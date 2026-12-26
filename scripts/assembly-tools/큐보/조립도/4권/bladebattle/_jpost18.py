# 블레이드 배틀로봇 17·18번: 덮는 515(3번)·앞 215프레임·리벳(17~20번)도 서보 판 묶음(servo1)과 같이 돈다(G11). 이미 있으면 건너뜀.
import os, sys, json, urllib.request
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", ".."))
os.chdir(sys.path[0]); sys.stdout.reconfigure(encoding="utf-8")
import _jq
A = "cubo-4-bladebattle"
row = _jq.get("ivs_assembly_joint_groups", "assembly_id=eq.%s&group_id=eq.servo1&select=members" % A)[0]
have = [m["name"] for m in row["members"]]
new = [n for n in ["515프레임 3번", "215프레임 1번"] + ["리벳 %d번" % i for i in (17, 18, 19, 20)] if n not in have]
if not new: sys.exit("이미 등록됨")
r = urllib.request.Request(_jq.U + '/rest/v1/ivs_assembly_joint_groups?assembly_id=eq.%s&group_id=eq.servo1' % A, data=json.dumps({"members": row["members"] + [{"name": n} for n in new]}).encode('utf-8'), method='PATCH',
    headers={'apikey': _jq.K, 'Authorization': 'Bearer ' + _jq.K, 'Content-Type': 'application/json', 'Prefer': 'return=minimal'})
urllib.request.urlopen(r); print("servo1 +", new)
