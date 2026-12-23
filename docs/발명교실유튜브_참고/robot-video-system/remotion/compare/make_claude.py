# 씽씽이 그림(양쪽 공통)과 claude-svg-skill 관절(rig.Actor)로 만든 5초 동작 → src/compare.json
# 실행: python -I compare/make_claude.py <claude-svg-skill 폴더>
import json, sys
from pathlib import Path
sys.path.append(sys.argv[1])
import numpy as np
from claudesvg import codeaudio, rig
from claudesvg.motion import Stage

# 스킬 코드가 CSS 애니메이션 이름에 "|" 를 넣어 입모양 전환이 꺼진다 → 이름만 바꿔 준다(받은 파일은 안 고침)
_name = Stage._name
Stage._name = lambda self, hint: _name(self, hint.replace("|", "-"))

INK = "#1f2d3d"
S = f'stroke="{INK}" stroke-width="5" stroke-linejoin="round" stroke-linecap="round"'

def corner(x, y, sx, sy):
    return f'<path transform="translate({x},{y}) scale({sx},{sy})" d="M0,0 H38 Q42,12 30,14 H14 V30 Q12,42 0,38 Z" fill="#4a94cc" {S}/>'

def wire(d, c):
    return f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="15" stroke-linecap="round"/><path d="{d}" fill="none" stroke="{c}" stroke-width="8" stroke-linecap="round"/>'

HEAD = (wire("M-44,-184 C-46,-246 22,-250 24,-188", "#d9463f") + wire("M-14,-188 C-10,-252 52,-246 46,-184", "#454b54")
        + "".join(f'<rect x="{x - 11}" y="-192" width="22" height="22" rx="4" fill="#d9a441" {S}/>' for x in (-44, 46))
        + f'<rect x="-128" y="-108" width="46" height="24" rx="6" fill="#b9c2cb" {S}/><rect x="82" y="-108" width="46" height="24" rx="6" fill="#b9c2cb" {S}/>'
        + f'<rect x="-92" y="-172" width="184" height="180" rx="16" fill="#aeb9c4" {S}/>'
        + f'<rect x="-74" y="-154" width="148" height="144" rx="12" fill="#d3dbe2" {S}/>'
        + '<path d="M-66,-64 L2,-146 H30 L-66,-30 Z" fill="#fff" opacity="0.45"/>'
        + corner(-92, -172, 1, 1) + corner(92, -172, -1, 1) + corner(-92, 8, 1, -1) + corner(92, 8, -1, -1)
        + "".join(f'<circle cx="{x}" cy="{y}" r="5" fill="#8b97a3" {S}/>' for x in (-60, 60) for y in (-138, -26))
        + f'<path d="M-52,-132 Q-38,-146 -20,-137 M20,-137 Q38,-146 52,-132" fill="none" stroke="{INK}" stroke-width="10" stroke-linecap="round"/>')

def eyes_open():
    return "".join(f'<ellipse cx="{x}" cy="-96" rx="21" ry="26" fill="#fff" {S}/><ellipse cx="{x}" cy="-92" rx="13" ry="18" fill="{INK}"/>'
                   f'<circle cx="{x + 5}" cy="-101" r="6" fill="#fff"/>' for x in (-35, 35))

def eyes_happy():
    return "".join(f'<path d="M{x - 20},-90 Q{x},-118 {x + 20},-90" fill="none" stroke="{INK}" stroke-width="9" stroke-linecap="round"/>' for x in (-35, 35))

MOUTHS = {
    "closed": f'<path d="M-30,-56 Q0,-32 30,-56" fill="none" stroke="{INK}" stroke-width="7" stroke-linecap="round"/>',
    "small": f'<path d="M-22,-54 Q0,-30 22,-54 Q0,-48 -22,-54 Z" fill="#8a2f38" {S}/>',
    "o": f'<ellipse cx="0" cy="-43" rx="14" ry="17" fill="#8a2f38" {S}/>',
    "wide": f'<path d="M-32,-57 H32 Q28,-22 0,-21 Q-28,-22 -32,-57 Z" fill="#8a2f38" {S}/><path d="M-15,-29 Q0,-41 15,-29 Q0,-18 -15,-29 Z" fill="#ee7f7a"/>',
}

def leg(side):
    return (f'<path d="M0,0 V58" stroke="{INK}" stroke-width="24" stroke-linecap="round"/><path d="M0,0 V58" stroke="#454b54" stroke-width="15" stroke-linecap="round"/>'
            f'<path transform="scale({side},1)" d="M-24,72 Q-24,48 4,50 Q40,52 40,72 Q40,80 30,80 H-16 Q-24,80 -24,72 Z" fill="#fff" {S}/>')

def arm(side):
    d = f"M0,0 Q{side * 44},18 {side * 34},78"
    return (f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="24" stroke-linecap="round"/><path d="{d}" fill="none" stroke="#454b54" stroke-width="15" stroke-linecap="round"/>'
            f'<g transform="translate({side * 34},88)"><circle r="23" fill="#fff" {S}/><circle cx="{-side * 20}" cy="-6" r="10" fill="#fff" {S}/>'
            f'<path d="M-9,2 V16 M2,4 V19 M13,2 V14" stroke="{INK}" stroke-width="4" stroke-linecap="round"/></g>')

class Zoomy(rig.Parts):
    dims = rig.Dims(hip_y=-78, leg_x=34, shoulder_x=86, shoulder_y=-150, neck_y=-82, eye_y=-96, eye_dx=35)
    def leg(self, s): return leg(s)
    def torso(self): return ""
    def arm(self, s): return arm(s)
    def head(self): return HEAD
    def eyes(self, emotion, look): return eyes_happy() if emotion == "happy" else eyes_open()
    def mouth(self, shape, emotion): return MOUTHS[shape]

# 음성이 없어서 글자 수만큼 소리 크기를 흉내 낸 신호를 입모양에 쓴다(양쪽 공통)
TOTAL, START, DUR = 5.0, 1.0, 1.9
t = np.arange(int(DUR * codeaudio.RATE)) / codeaudio.RATE
sig = np.abs(np.sin(np.pi * t * 6)) * (0.6 + 0.4 * np.sin(np.pi * t * 1.7)) * np.sin(2 * np.pi * 220 * t)

stage = Stage(total=TOTAL)
a = rig.Actor(stage, Zoomy(), "zoomy", 480, 880, scale=1.7)
a.speak(START, sig, gesture=True)
a.emote(3.1, "happy").wave(3.1, 1.5, side=1)
body = a.render()
out = Path(__file__).resolve().parents[1] / "src" / "compare.json"
out.write_text(json.dumps({
    "claude": f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 1080" width="960" height="1080">{stage.style()}{body}</svg>',
    "head": HEAD, "eyesOpen": eyes_open(), "eyesHappy": eyes_happy(), "mouths": MOUTHS,
    "legs": [leg(-1), leg(1)], "arms": [arm(-1), arm(1)], "mouthKeys": a.mouth_keys,
}, ensure_ascii=False), encoding="utf-8")
print("claude-svg 쪽 SVG", len(body), "자")
