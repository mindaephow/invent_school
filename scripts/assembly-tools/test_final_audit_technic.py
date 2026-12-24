# final_audit_technic·joincheck_technic.engaged 자체 확인: python test_final_audit_technic.py
import copy, runpy, numpy as np
import asmpath, final_audit_technic as fa
from joincheck_technic import engaged
assert not fa.cam_missing("fit", {"err_px": 1.2}) and not fa.cam_missing("eye", {})
assert fa.cam_missing("guess", {"err_px": 1.2}) and fa.cam_missing("fit", {}) and fa.cam_missing("fit", {"err_px": 1, "carried": True})
assert fa.evidence_ok([("✅", "증거", "")]) and not fa.evidence_ok([("❌", "증거", "")]) and not fa.evidence_ok([])
A = runpy.run_path("prt02.py", run_name="probe")["A"]
for P in [p for p in A.parts if "볼트" in p.n or "너트" in p.n]:
    assert engaged(P, A.parts), P.name
    Q = copy.copy(P); Q.p = np.array(P.p, float) + [3.0, 3.0, 3.0]   # 축에서 벗어나면 결합이 아니다
    assert not engaged(Q, [o for o in A.parts if o is not P]), P.name
print("통과")
