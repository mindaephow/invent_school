# 큐보 5볼트·135도 브라켓 상세내역(data.detail) 넣기 (remotefan 23번 선행, 2026-12-26). 수정 전 행 = 같은 폴더 큐보_135브라켓_5볼트_수정전_*.json
import sys,json,os,urllib.request
sys.path.insert(0,os.path.join(os.path.dirname(__file__),'..','assembly-tools')); import partlib
env={}
for ln in open(os.path.join(os.path.dirname(__file__),'..','..','.env.local'),encoding='utf-8'):
    if '=' in ln and not ln.startswith('#'): k,v=ln.split('=',1); env[k.strip()]=v.strip().strip('"')
url=(env.get('SUPABASE_URL') or env['NEXT_PUBLIC_SUPABASE_URL']).rstrip('/')+'/rest/v1/ivs_part_catalog'; key=env['SUPABASE_SERVICE_ROLE_KEY']
H={'apikey':key,'Authorization':'Bearer '+key,'Content-Type':'application/json','Prefer':'return=minimal'}
B5='8bb5c0c8-dfae-46c5-b50e-9c3202bbfa9d'; BR='197bb915-d4d4-44d0-a1a1-64d10057ac79'
eight=partlib._db('select=data->detail&id=eq.2477d9f4-74d7-4f6d-8650-1c9883f6724e')[0]['detail']
d5=json.loads(json.dumps(eight))
d5['작성']='2026-12-26 8볼트 상세내역 형식 + 5볼트 STL·연결점 실측 — 고칠 때는 이 항목도 같이 고친다'
d5['크기_mm']={'출처':eight['크기_mm']['출처'],'가로(x)':6.8,'높이(y)':6.8,'세로(z)':6.8}
d5['돌기']={'개수':1,'목록':[{'길이':5,'방향':'-y','번호':'p1','위치':[0.0,-0.9,0.0],'지름':4.0}]}
d5['규칙_수치']={'길이':5}
d5['연결점_메모']='5볼트(몸통 길이 5, 머리 접시 반지름 4.5). 몸통(반지름 2.0)이 아래(-y)로 뻗는다. 얇은 금속 브라켓(1mm)+프레임(5mm)을 지나 아래 너트에 물린다(교재 4권 23·27·28번).'
d5['함께_알아둘_것']=['교재 4권 p.6 부품 그림 5mm볼트(10)']; d5.pop('연결점_확인',None)
dbr={'작성':'2026-12-26 교재 4권 p.6 부품 그림 + 23·27·28번',
 '크기_mm':{'출처':'STL 첫 조각(본체) 실측(make-metasky-parts.mjs 큐보 135도 브라켓)','가로(x)':43.0,'높이(y)':18.5,'세로(z)':10.0},
 '연결점_메모':'금속판 두께 1·폭 10, 꺾임 135°. 눕힌 날개 2구(h1·h2, 간격 10, 지름 5.5), 꺾인 날개 3구(h3·h4·h5, 간격 5, 지름 4.2; 교재 조립 그림은 h3·h5 만 쓰고 가운데 자리에 글자). 꺾인 날개 구멍 방향이 사선이라 돌기·구멍 목록을 두지 않고 data.connectors 를 원본으로 둔다(DB 트리거는 축 방향만 옮길 수 있다).'}
for rid,det in ((B5,d5),(BR,dbr)):
    row=partlib._db('select=data&id=eq.'+rid)[0]['data']; row['detail']=det
    urllib.request.urlopen(urllib.request.Request(url+'?id=eq.'+rid,data=json.dumps({'data':row}).encode(),headers=H,method='PATCH'),timeout=60)
    n=partlib._db('select=data&id=eq.'+rid)[0]['data']; print(n['name'],n['detail']['크기_mm']['가로(x)'],json.dumps(n['connectors'],ensure_ascii=False)[:300])
