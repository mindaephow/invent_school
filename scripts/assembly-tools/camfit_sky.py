# 스카이 로보 전용 사본 — camfit.py 에서 갈라냈다(2026-12-20). 원본(큐보) 수정은 자동으로 들어오지 않는다.
# 분류 ① 결합 방식과 무관한 도구(이름·경로만 바꿈). 함께 쓰는 asmlib_sky·stepchecks_sky·violations_sky 의 결합 규칙은 따로다.
# 교재 그림의 판 모서리 점(3D↔화면 픽셀)으로 카메라를 맞춘다. 사용: from camfit_sky import fitcam; fitcam(obj,img,W,H)
import asmpath  # 조립도 파일 자리(스카이로보/조립도/<권>/<이름>/) 연결
import numpy as np, math, cv2
from pnp_sky import fit, cam_from, angles
def fitcam(obj,img,W,H,target=(60,20,0),fovs=(20,25,30,35,40,45,50)):
    out=None
    for fov in fovs:
        r=fit(obj,img,W,H,fov)
        if not r: continue
        e,rv,tv,K=r; C,fwd,up,right=cam_from(rv,tv); az,el,rad=angles(C,target)
        if out is None or e<out[0]: out=(e,fov,az,el,rad)
    e,fov,az,el,rad=out
    return {"err":round(e,1),"fov":fov,"az":round(az,1),"el":round(el,1),"theta":round(math.radians(az),2),"phi":round(math.radians(90-el),2)}
