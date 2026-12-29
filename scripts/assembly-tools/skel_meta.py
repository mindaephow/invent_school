# 메타: 작업자 읽기 결과(메타/읽기/<이름>.json) → 번호 뼈대·진행기록. 사용: python skel_meta.py <이름> [--write]
# 2권은 T 표, 3~6권은 메타/읽기/<권>권_차시.json 에서 차시·작품을 읽는다.
import io,json,sys,os,subprocess,collections,re
SP=os.path.join(os.path.dirname(os.path.abspath(__file__)),'메타')
T={"met12":(1,'레이싱카 스피드레이서',0), "met13":(2,'중장비로봇 트레일러',0), "met14":(3,'축구로봇 드리블',0), "met15":(4,'배틀로봇 더블샷건',0), "met16":(5,'덤프로봇 스카니아',0), "met17":(6,'로봇팔 메탈 글러브',0), "met18":(7,'악어로봇 크로커',0), "met19":(8,'투석기로봇 캐터',0), "met20":(9,'레이싱로봇 포뮬러',0), "met21":(10,'배틀로봇 파워봇',0), "met22":(11,'바이크로봇 스쿠터',0)}
def check_table(d):   # CLAUDE.md "조립할 때 확인할 것"(사용자 2026-12-30): 시작 셋팅에서 추정·못 본 것
    e=lambda x:str(x).replace('|','/').replace('\n',' ')
    rows=[('1번 전','완성 사진과 방향선(앞·위 방향)이 맞나'),('1번 전','번호를 누르면 책 그림이 화면에 뜨나'),('1번 전','조종 안내 버튼 글이 책 작동방법과 같나'),('번호마다','부품 종류·개수를 다시 센다(1회 읽기 값)'),('번호마다','모터·센서 단자와 번호 칸 표시')]
    if d.get('newparts'): rows.append(('처음 쓰는 번호','새 부품 3D 를 책 그림과 비교: '+', '.join(d['newparts'])))
    rows+=[('적힌 번호',x) for x in d.get('unsure',[])]+[('완성','부품 합계 = 필요 부품, 케이블·모드 번호, 대칭')]
    return ['','## 조립할 때 확인할 것','빈 칸이 남아 있으면 완성이 아니다(CLAUDE.md 시작 셋팅 절).','| 언제 | 확인할 것 | 확인(날짜·결과) |','|---|---|---|']+['| %s | %s | |'%(w,e(x)) for w,x in rows]+['']
name=sys.argv[1]; vol='2'
if name not in T:
    for v in ('3','4','5','6'):
        for c in json.load(io.open(os.path.join(SP,'읽기',v+'권_차시.json'),encoding='utf-8')):
            T[c['name']]=(c['lesson'],c['title'],0)
            if c['name']==name: vol=v
les,title,p0=T[name]
d=json.load(io.open(os.path.join(SP,'읽기',name+'.json'),encoding='utf-8')); S=d['steps']; n=len(S)
assert [s['n'] for s in S]==list(range(1,n+1))
tot=collections.Counter()
for s in S: tot.update({k:int(v) for k,v in s['used'].items()})
MAX={"DC모터":2,"작은바퀴":2,"데코바퀴":2,"작은기어":2,"큰기어":2,"모터 혼":2,"메인프레임":1,"17프레임":4,"111프레임":2,"115프레임":6,"315프레임":4,"22브라켓":4,"23브라켓":6,"135브라켓":4,"39브라켓":2,"5볼트":40,"8볼트":40,"너트":50,"링크볼트":10,"16볼트(건전지볼트)":1,"링크너트":5,"서포트 와셔":2,"10서포트":8,"15서포트":4,"20서포트":6,"30서포트":6,"메인보드1":1,"건전지 케이스":1}
over=[]
lst=dict(tot); lst['리모컨']=1
last=p0+(n-1)//3   # 참고용
sys.path.insert(0, os.getcwd()); import refs_make_meta as rm
PG={st:pg-(0 if vol in '456' else 2) for pg,items in rm.BOOKS[name]['pages'].items() for st,_,_ in items if 1<=st<=n}
pages='교재 %d~%d쪽' % (PG[1], PG[n])
env=dict(os.environ,PYTHONIOENCODING='utf-8')
subprocess.run([sys.executable,'set_active.py',name],env=env,capture_output=True)
r=subprocess.run([sys.executable,'new_assembly_meta.py',name,title,vol,'--list',json.dumps(lst,ensure_ascii=False)],env=env,capture_output=True)
base=os.path.join('메타','조립도',vol+'권',name); py=os.path.join(base,name+'.py')
s=io.open(py,encoding='utf-8').read()
NOTE='리모컨은 조립하지 않는 부품이에요. 번호 조립은 아직 시작 전이에요.'
s=s.replace('교재 ?~?쪽',pages).replace('(1~?단계)','(1~%d단계)'%n)
s=s.replace('만드는 중 — 단계가 끝나기 전까지 LIST 개수는 안 맞는 것이 정상',NOTE)
io.open(os.path.join(base,name+'_def.json'),'w',encoding='utf-8').write(json.dumps({"listNote":NOTE},ensure_ascii=False))
if '_USED = ' not in s:
    pg=PG
    body=['','# ── 번호 뼈대(01) + 부품·창고 정리 1차(03·04) — 책 그림에서 센 값 ──',
      '_PAGE = %r'%pg,
      '_USED = %r'%{s_['n']:(', '.join('%s %d'%(k,int(v)) for k,v in s_['used'].items()) or '없음(합치는 단계·선 연결)') for s_ in S},
      '_SLOT = %r'%{s_['n']:int(s_['slot']) for s_ in S},
      '_HIST = %r'%{s_['n']:s_.get('history','') for s_ in S if s_.get('history')},
      'for _n in range(1, %d):'%(n+1),
      '    _s = A.step("[교재 %d] (작성 전) 교재 %d쪽 — 번호만 등록한 뼈대." % (_n, _PAGE[_n]), noPart=True)',
      '    _s.cam = (-0.79, 0.95, False, None, None, None); _s.camSrc = "guess"',
      '    _s.kw["slot"] = _SLOT[_n]',
      '    if _n in _HIST: _s.kw["history"] = _HIST[_n]',
      '    elif _n > 1 and _SLOT[_n] != _SLOT[_n - 1]: _s.kw["history"] = "창고 %d에서 조립" % _SLOT[_n]',
      'import stepchecks_meta; stepchecks_meta.apply(A, "%s")'%name,
      'for _i, _u in _USED.items(): A.steps[_i - 1].note += "\\n▣ 사용 부품: " + _u','']
    s=s.replace('A.save_links()                                    #','\n'.join(body)+'\nA.save_links()                                    #',1)
s=re.sub(r'_PAGE = .*', lambda m: '_PAGE = %r'%PG, s); s=re.sub(r'교재 \d+~\d+쪽', pages, s)
io.open(py,'w',encoding='utf-8').write(s)
# 진행기록.md
esc=lambda x:str(x).replace('|','/').replace('\n',' ')
sv=d.get('servo'); sv=[] if not sv else (sv if isinstance(sv,list) else [sv]); svt=', '.join('OUT %s'%x for x in sv)
sens=d.get('sensors') or []
TERM={'DC모터':('메인보드 왼쪽·오른쪽 DC모터 커넥터','DC'),'서보모터':(svt or '-','servo')}
for part,mark in (('LED','LED'),('터치센서','touch'),('레이저 모듈','laser')):
    TERM[part]=(', '.join(x[1] for x in sens if x[0].startswith(part)) or '-',mark)
def outs(s_):   # 그 번호의 책 글에 적힌 서보 출력(없으면 작품 전체 값)
    f=sorted({x for g in re.finditer(r'OUT ?(\d)(?: ?[,·] ?(?:OUT)? ?(\d))?', ' '.join(str(p) for p in s_.get('phrases',[]))) for x in g.groups() if x})
    return ', '.join('OUT %s'%x for x in f) or svt or '-'
if vol=='4':   # 4권은 DC 커넥터가 L.M1/L.M2·R.M1/R.M2 로 나뉜다(케이블 연결 번호 글)
    TERM['DC모터']=({'met35':'R.M1','met37':'앞쪽 L.M1, 캐터필러 L.M2·R.M2','met33':'L.M1·R.M1','met40':'L.M1·R.M1'}.get(name,'L.M1·R.M1·L.M2·R.M2'),'DC')
if vol in '56':   # 5·6권: 서보는 양축서보모터·서보모터 둘, DC 단자는 읽기 결과의 케이블 글
    TERM['DC모터']=(' '.join(str(d.get('motors','')).split()).replace('|','/') or '-','DC'); TERM['양축서보모터']=(svt or '-','servo'); TERM['130모터']=('R.M1','DC'); TERM['리모컨 수신부']=('INPUT R','표시 없음')
NOMODEL=[]   # 4권 새 부품은 2026-12-30 3D 등록 끝
rows=['| %d | %s %d | %s | %s |'%(s_['n'],part,int(s_['used'][part]),outs(s_) if part in ('서보모터','양축서보모터') else t,mk) for s_ in S for part,(t,mk) in TERM.items() if s_['used'].get(part)]
md=['# %s — 메타 %s권 %d차시 %s (%s, PDF 쪽 %s부터, 번호 1~%d)'%(name,vol,les,title,pages,PG[1]+(0 if vol in '456' else 2),n),'','## 모터·센서','| 번호 | 부품 | 단자 | 화면 표시 |','|---|---|---|---|']+rows+['',
 '선 연결: '+esc(d.get('wire','')),'','서보모터: %s · 센서: %s'%(svt or '없음', ', '.join('%s → %s'%tuple(x[:2]) for x in sens) or '없음'),'',
 '## 대칭','- %s (작업자 눈 읽기, 추정). 방향선도 추정.'%esc(d.get('symmetry','')),'','## 책 문구','| 번호 | 원문 | 위치 | 뜻 | 확인 |','|---|---|---|---|---|']
for s_ in S:
    for ph in s_.get('phrases',[]):
        ph=(list(ph)+['','',''])[:3]; md.append('| %d | %s | %s | %s | 1차 |'%(s_['n'],esc(ph[0]),esc(ph[1]),esc(ph[2])))
md+=['','## 상태','- 2026-12-30: 시작 셋팅(번호 뼈대·책 그림·완성 사진·방향선·부품/창고/문구 1차·조종 안내). 조립은 시작 전. 리모컨 모드 = %s번.'%d.get('mode'),
 '- ⚠ 부품 수는 작업자 1회 읽기(감독 재검 안 함). 불확실: %s'%(esc('; '.join(d.get('unsure',[]))) or '없음'),
 *(['- ⚠ 3D 모델 없음(부품 DB에 없음, 규칙 A2): '+', '.join('%s %d'%(x,tot[x]) for x in NOMODEL)] if NOMODEL else []),
 '- ⚠ hideMade·showMade 는 번호 조립을 시작할 때 채운다(지금은 slot·history 만).','']
md+=check_table(d)
io.open(os.path.join(base,'진행기록.md'),'w',encoding='utf-8').write('\n'.join(md))
print(name,n,'번호',sum(tot.values()),'부품','초과/이름오류',over,'불확실',len(d.get('unsure',[])))
if '--write' in sys.argv:
    r=subprocess.run([sys.executable,'build_meta.py',name,'--write'],env=env,capture_output=True)
    print(r.stdout.decode('utf-8','replace')[-700:]); print(r.stderr.decode('utf-8','replace')[-500:])
