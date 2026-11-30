"""ivs_textbooks 의 차시 목록을 public/robot-theory-books.js 로 만든다 (큐보 1~3단계는 robot-theory.html 에 따로 있다).
사용: 저장소 루트에서  python scripts/robot-theory-books.py"""
import datetime, io, json, re, sys
import requests

repo = sys.argv[1] if len(sys.argv) > 1 else '.'
env = dict(l.strip().split('=', 1) for l in io.open(repo + '/.env.local', encoding='utf-8-sig') if '=' in l and not l.startswith('#'))
env = {k.strip(): v.strip().strip('"') for k, v in env.items()}
key = env['SUPABASE_SERVICE_ROLE_KEY']
rows = requests.get(env['SUPABASE_URL'] + '/rest/v1/ivs_textbooks', params={'select': 'data'}, headers={'apikey': key, 'Authorization': 'Bearer ' + key}, timeout=60)
rows.raise_for_status()
books = []
for d in (r['data'] for r in rows.json()):
    name = d['name']
    if re.fullmatch(r'큐보[123]단계', name):
        continue
    pdf = any(str(f.get('name', '')).lower().endswith('.pdf') for f in d.get('files') or [])
    lessons = []
    for i, c in enumerate(d.get('chapters') or []):
        names = [str(f.get('name', '')) for f in c.get('files') or []]
        have = [label for label, pat in (('수업 PPT', r'\.pptx?$'), ('과학연계', r'과학연계'), ('교육계획안', r'교육계획안'), ('조립도', r'조립도'), ('이미지', r'이미지'), ('수업 PDF', r'^\d+-(?!.*(조립도|이미지)).*\.pdf$'))
                if any(re.search(pat, n, re.I) for n in names)]
        title = (c.get('title') or '').strip()
        if i == 0 and title.startswith('준비') and not have:
            continue
        lessons.append([i, title, (c.get('theme') or '').strip(), ', '.join(have)])
    books.append({'name': name, 'pdf': pdf, 'files': len(d.get('files') or []), 'lessons': lessons})

order = ['프로보 커넥트', '프로보 테크닉', '프로보 익사이팅', 'EQ로봇교실', 'EQ로봇 기초교육', 'EQ로봇 베이직', 'EQ로봇 키즈', 'EQ로봇 공개수업', 'EQ씽킹', '로보타미', '에이스랩']
books.sort(key=lambda b: (next((n for n, p in enumerate(order) if b['name'].startswith(p)), len(order)), b['name']))
with io.open(repo + '/public/robot-theory-books.js', 'w', encoding='utf-8', newline='\n') as f:
    f.write('/* 교재관리(ivs_textbooks)에 등록된 차시 목록 — 큐보 1~3단계 제외. 차시: [번호, 이름, 주제, 가진 자료] */\n')
    f.write("const BOOK_LIST_AT = '%s';   // 목록 갱신 시각 (자동)\n" % datetime.datetime.now().strftime('%Y-%m-%d %H:%M'))
    f.write('const BOOK_LIST = [\n' + ''.join(json.dumps(b, ensure_ascii=False, separators=(',', ':')) + ',\n' for b in books) + '];\n')
for b in books:
    print(b['name'], len(b['lessons']), 'pdf' if b['pdf'] else '', b['files'])
print(len(books), '권', sum(len(b['lessons']) for b in books), '차시')
