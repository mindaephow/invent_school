# EVA 스펀지 상세내역(data.detail, 구멍 11개) 넣기 (remotefan 25번 선행, 2026-12-26). 되돌리기: python scripts/eva_sponge_apply.py undo
import sys, json, os, urllib.request
root = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
db = os.path.join(root, 'scripts', 'DB백업'); bak = os.path.join(db, '큐보_EVA스펀지_수정전.json')
env = {}
for ln in open(os.path.join(root, '.env.local'), encoding='utf-8'):
    if '=' in ln and not ln.startswith('#'): k, v = ln.split('=', 1); env[k.strip()] = v.strip().strip('"')
url = (env.get('SUPABASE_URL') or env['NEXT_PUBLIC_SUPABASE_URL']).rstrip('/') + '/rest/v1/ivs_part_catalog?id=eq.2dfaeec7-a5a1-43f0-82c0-50097cbe9703'
key = env['SUPABASE_SERVICE_ROLE_KEY']
H = {'apikey': key, 'Authorization': 'Bearer ' + key, 'Content-Type': 'application/json', 'Prefer': 'return=minimal'}
def read(): return json.load(urllib.request.urlopen(urllib.request.Request(url + '&select=data', headers=H), timeout=60))[0]['data']
def write(d): urllib.request.urlopen(urllib.request.Request(url, data=json.dumps({'data': d}).encode(), headers=H, method='PATCH'), timeout=60)
if sys.argv[1:] == ['undo']:
    write(json.load(open(bak, encoding='utf-8'))); print('UNDO OK')
else:
    row = read(); assert row['name'] == 'EVA 스펀지', row['name']
    if not os.path.exists(bak): json.dump(row, open(bak, 'w', encoding='utf-8'), ensure_ascii=False)
    row['detail'] = json.load(open(os.path.join(db, '큐보_EVA스펀지_상세내역.json'), encoding='utf-8'))
    write(row); print('OK holes =', read()['detail']['구멍']['개수'])
