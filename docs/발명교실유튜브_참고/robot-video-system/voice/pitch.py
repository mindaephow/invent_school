# 음색은 그대로 두고 높이·길이만 바꾸기. Shotcut(무료 영상 편집기)에 든 러버밴드를 쓴다 — 없는 PC 는 Shotcut 을 먼저 깐다.
import os, ctypes as C
import numpy as np

HOME = r"C:\Program Files\Shotcut"
if not os.path.exists(HOME + r"\librubberband-2.dll"): raise SystemExit("Shotcut 이 없어요. https://shotcut.org 에서 깔고 다시 돌려 주세요.")
os.add_dll_directory(HOME)
R = C.CDLL(HOME + r"\librubberband-2.dll")
P = C.POINTER(C.POINTER(C.c_float))
R.rubberband_new.restype = C.c_void_p
R.rubberband_new.argtypes = [C.c_uint, C.c_uint, C.c_int, C.c_double, C.c_double]
for f, a in (("study", [C.c_void_p, P, C.c_uint, C.c_int]), ("process", [C.c_void_p, P, C.c_uint, C.c_int]), ("available", [C.c_void_p]),
             ("retrieve", [C.c_void_p, P, C.c_uint]), ("delete", [C.c_void_p]), ("set_max_process_size", [C.c_void_p, C.c_uint])):
    getattr(R, "rubberband_" + f).argtypes = a
R.rubberband_retrieve.restype = C.c_uint
ptr = lambda a: (C.POINTER(C.c_float) * 1)(a.ctypes.data_as(C.POINTER(C.c_float)))

def shift(x, sr, pitch, time=1.0):
    x = np.ascontiguousarray(x, np.float32)
    h = R.rubberband_new(sr, 1, 0x01000000 | 0x20000000, time, pitch)   # 음색 유지 | 고음질
    R.rubberband_set_max_process_size(h, len(x)); R.rubberband_study(h, ptr(x), len(x), 1); R.rubberband_process(h, ptr(x), len(x), 1)
    out = []
    while (n := R.rubberband_available(h)) > 0:
        b = np.zeros(n, np.float32); k = R.rubberband_retrieve(h, ptr(b), n); out.append(b[:k])
    R.rubberband_delete(h)
    return np.concatenate(out).astype(float)

def height(a, sr):   # 말의 가운데 높이(Hz). 못 재면 None
    n, F = sr // 20, []
    for i in range(0, len(a) - n, sr // 100):
        x = a[i:i + n] * np.hanning(n)
        if np.sqrt((x ** 2).mean()) < .012: continue
        c = np.fft.irfft(np.abs(np.fft.rfft(x, 2 * n)) ** 2); lo, hi = sr // 450, sr // 75; k = lo + c[lo:hi].argmax()
        if c[k] > .5 * c[0]: F.append(sr / k)
    return float(np.median(F)) if len(F) > 3 else None

if __name__ == "__main__":   # 스스로 확인: 200Hz 소리를 1.5배 높이고 길이는 그대로
    sr = 44100; t = np.arange(sr) / sr; y = shift(sum(np.sin(2 * np.pi * 200 * k * t) / k for k in range(1, 9)) * .3, sr, 1.5)
    assert abs(height(y, sr) - 300) < 8 and abs(len(y) / sr - 1) < .05; print("ok")
