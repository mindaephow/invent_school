# 스카이 로보 전용 사본 — prep_defaults.py 에서 갈라냈다(2026-12-20). 원본(큐보) 수정은 자동으로 들어오지 않는다.
# 분류 ① 결합 방식과 무관한 도구(이름·경로만 바꿈). 함께 쓰는 asmlib_sky·stepchecks_sky·violations_sky 의 결합 규칙은 따로다.
# 조립도 기본 셋팅(모든 번호에 적용되는 줄)을 일괄로 넣거나 뺀다 — 부품정리·창고정리 때의 기본값(사용자 지시 2026-12-08).
#   python prep_defaults_sky.py <이름|all>           넣기(이미 있으면 그대로)
#   python prep_defaults_sky.py <이름|all> --빼기    빼기
#   python prep_defaults_sky.py <이름|all> --보기    있는지만 본다
# handoff.py <이름> --시작(release_start_sky.py)이 자동으로 넣는다. 새 기본값은 ITEMS 에 한 줄 더한다.
import glob, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ITEMS = (  # (이름, 이미 있는지 보는 글자, 넣을 줄)
    ("결합 전 띄움 자동", "auto_hover(A)", "import moves as mv; mv.auto_hover(A)   # 기본 셋팅: 결합 전 띄움 거리"),
    ("바닥 아래 일괄 올림", "floor_lift_all(A)", "import asmlib_sky as asmlib; asmlib.floor_lift_all(A)   # 기본 셋팅: 모든 번호 바닥 위로(G24)"),
)


def _calls(line, key):
    return key in line.split("#")[0] and not line.startswith((" ", "\t"))


def edit(text, remove=False):
    """-> (새 글, 바뀐 항목 이름들)"""
    nl = "\r\n" if "\r\n" in text else "\n"
    lines = text.split(nl)
    changed = []
    for label, key, new in ITEMS:
        has = any(_calls(l, key) for l in lines)
        if remove and has:
            lines = [l for l in lines if not _calls(l, key)]
            changed.append(label)
        elif not remove and not has:
            at = next((i for i, l in enumerate(lines) if l.startswith("import stepchecks")), None)
            if at is None:
                at = next((i for i, l in enumerate(lines) if l.startswith("A.save_links()")), None)
            if at is None:
                raise SystemExit("❌ 넣을 자리(import stepchecks 또는 A.save_links())가 없다")
            lines.insert(at, new)
            changed.append(label)
    return nl.join(lines), changed


def scripts(name):
    found = [p for p in glob.glob(os.path.join(HERE, "스카이로보", "조립도", "*", "*", "*.py"))
             if os.path.basename(p)[:-3] == os.path.basename(os.path.dirname(p))]
    if name != "all":
        found = [p for p in found if os.path.basename(p)[:-3] == name]
    if not found:
        raise SystemExit("❌ 조립도 스크립트를 못 찾음: " + name)
    return sorted(found)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(args) != 1:
        raise SystemExit("사용: python prep_defaults_sky.py <이름|all> [--빼기|--보기]")
    for path in scripts(args[0]):
        name = os.path.basename(path)[:-3]
        text = open(path, encoding="utf-8", newline="").read()
        if "--보기" in sys.argv:
            print(name, " · ".join("%s %s" % (l, "있음" if any(_calls(x, k) for x in text.splitlines()) else "없음") for l, k, _ in ITEMS))
            continue
        remove = "--빼기" in sys.argv
        new, changed = edit(text, remove)
        if changed:
            compile(new, path, "exec")
            open(path, "w", encoding="utf-8", newline="").write(new)
        print(name, ("뺌: " if remove else "넣음: ") + ", ".join(changed) if changed else "바꿀 것 없음")
