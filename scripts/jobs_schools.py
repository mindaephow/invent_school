# 5개 시 초·중·고의 홈페이지와 공고 게시판 주소를 app/jobs/schools.json 에 만든다. 학교가 바뀔 때 다시 돌린다.
#   python scripts/jobs_schools.py
import html, json, re, sys, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
CITIES = ("성남시", "안양시", "과천시", "군포시", "의왕시")
HOME = re.compile(r"(?:https?://)?([a-z0-9-]+\.(?:goesn|goegu|goeay)\.kr)")


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "invent-school-jobs/1.0"})
    res = urllib.request.urlopen(req, timeout=25)
    return res.geturl(), res.read().decode("utf-8", "replace")


def text(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s))).strip()


def homes():
    found = set()
    # 성남·안양과천은 교육지원청 목록에 홈페이지 주소가 있다.
    for url in ["https://www.goesn.kr/goesn/cm/cntnts/cntntsView.do?mi=23643&cntntsId=4406",
                "https://www.goesn.kr/goesn/cm/cntnts/cntntsView.do?mi=23732&cntntsId=4407",
                "https://www.goeay.kr/goeay/ssm/scholStts/selectScholSttsList.do?mi=10420"]:
        found.update(HOME.findall(get(url)[1]))
    # 군포의왕은 학교 이름만 있어 나이스에서 주소를 찾는다.
    base = "https://www.goegu.kr/goegu/ssm/scholStts/selectScholSttsList.do?mi=7268&currPage="
    names = set()
    for page in range(1, 12):
        names.update(re.findall(r"([가-힣]+(?:초등학교|중학교|고등학교))", get(base + str(page))[1]))
    for name in names:
        query = urllib.parse.urlencode({"Type": "json", "ATPT_OFCDC_SC_CODE": "J10", "SCHUL_NM": name})
        data = json.loads(get("https://open.neis.go.kr/hub/schoolInfo?" + query)[1])
        for row in data.get("schoolInfo", [0, {"row": []}])[1]["row"]:
            m = HOME.search(row.get("HMPG_ADRES") or "")
            if m and row["SCHUL_NM"] == name and any(c in row["ORG_RDNMA"] for c in ("군포시", "의왕시")):
                found.add(m.group(1))
    return sorted(h for h in found if not h.startswith("www."))


def school(host):
    try:
        url, page = get(f"https://{host}")
        m = re.search(r'location\.href\s*=\s*"([^"]+)"', page)
        if m:
            url, page = get(urllib.parse.urljoin(url, m.group(1)))
        title = text((re.search(r"<title>([\s\S]*?)</title>", page) or [0, ""])[1])
        name = (re.search(r"[가-힣]+(?:초등학교|중학교|고등학교)", title) or [None])[0]
        address = (re.search(r"(?:성남|안양|과천|군포|의왕)시\s?(?:[가-힣]+구)?", text(page)) or [""])[0]
        boards = []
        for href, label in re.findall(r'<a[^>]+href="([^"]*selectNttList\.do\?[^"]+)"[^>]*>([\s\S]{0,120}?)</a>', page):
            full = urllib.parse.urljoin(url, html.unescape(href))
            if re.search(r"채용|구인|강사|공고|공지|방과\s?후", text(label)) and full not in boards:
                boards.append(full)
        boards.sort(key=lambda b: 0 if re.search(r"bbsId", b) else 1)
        return {"name": name, "region": address, "home": url, "boards": boards[:4]}
    except Exception as error:  # 열리지 않는 학교는 건너뛰고 수를 알린다.
        return {"name": None, "home": f"https://{host}", "error": str(error)[:60]}


with ThreadPoolExecutor(12) as pool:
    rows = list(pool.map(school, homes()))
good = [r for r in rows if r["name"] and r["boards"] and r["region"].startswith(CITIES)]
Path("app/jobs/schools.json").write_text(json.dumps(good, ensure_ascii=False, indent=1), encoding="utf-8")
print("홈페이지", len(rows), "/ 게시판 찾음", len(good), "/ 실패", sum("error" in r for r in rows))
print({c: sum(r["region"].startswith(c) for r in good) for c in CITIES})
