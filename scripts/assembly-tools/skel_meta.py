# 메타: 작업자 읽기 결과(메타/읽기/<이름>.json) → 번호 뼈대·진행기록. 사용: python skel_meta.py <이름> [--write]
# T 표(이름→차시·작품)는 2권용이다. 다른 권은 T 와 권 번호를 바꿔 쓴다.
import io,json,sys,os,subprocess,collections,re
SP=os.path.join(os.path.dirname(os.path.abspath(__file__)),'메타')
T={"met12":(1,'레이싱카 스피드레이서',0), "met13":(2,'중장비로봇 트레일러',0), "met14":(3,'축구로봇 드리블',0), "met15":(4,'배틀로봇 더블샷건',0), "met16":(5,'덤프로봇 스카니아',0), "met17":(6,'로봇팔 메탈 글러브',0), "met18":(7,'악어로봇 크로커',0), "met19":(8,'투석기로봇 캐터',0), "met20":(9,'레이싱로봇 포뮬러',0), "met21":(10,'배틀로봇 파워봇',0), "met22":(11,'바이크로봇 스쿠터',0)}
name=sys.argv[1]; les,title,p0=T[name]
d=json.load(io.open(os.path.join(SP,'읽기',name+'.json'),encoding='utf-8')); S=d['steps']; n=len(S)
assert [s['n'] for s in S]==list(range(1,n+1))
tot=collections.Counter()
for s in S: tot.update({k:int(v) for k,v in s['used'].items()})
MAX={"DC모터":2,"작은바퀴":2,"데코바퀴":2,"작은기어":2,"큰기어":2,"모터 혼":2,"메인프레임":1,"17프레임":4,"111프레임":2,"115프레임":6,"315프레임":4,"22브라켓":4,"23브라켓":6,"135브라켓":4,"39브라켓":2,"5볼트":40,"8볼트":40,"너트":50,"링크볼트":10,"16볼트(건전지볼트)":1,"링크너트":5,"서포트 와셔":2,"10서포트":8,"15서포트":4,"20서포트":6,"30서포트":6,"메인보드1":1,"건전지 케이스":1}
over=[]
lst=dict(tot); lst['리모컨']=1
last=p0+(n-1)//3   # 참고용
sys.path.insert(0, os.getcwd()); import refs_make_meta as rm
PG={st:pg-2 for pg,items in rm.BOOKS[name]['pages'].items() for st,_,_ in items if 1<=st<=n}
pages='교재 %d~%d쪽' % (PG[1], PG[n])
env=dict(os.environ,PYTHONIOENCODING='utf-8')
subprocess.run([sys.executable,'set_active.py',name],env=env,capture_output=True)
r=subprocess.run([sys.executable,'new_assembly_meta.py',name,title,'2','--list',json.dumps(lst,ensure_ascii=False)],env=env,capture_output=True)
base=os.path.join('메타','조립도','2권',name); py=os.path.join(base,name+'.py')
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
md=['# %s — 메타 2권 %d차시 %s (%s, PDF 쪽 %s부터, 번호 1~%d)'%(name,les,title,pages,PG[1]+2,n),'','## 모터·센서','| 번호 | 부품 | 단자 | 화면 표시 |','|---|---|---|---|',
 '| %s | DC모터 %d | %s | DC |'%('·'.join(str(s_['n']) for s_ in S if s_['used'].get('DC모터')) or '-',tot.get('DC모터',0),esc(d.get('wire',''))),'','서보모터: %s · 센서: %s'%(('OUT %s'%d['servo']) if d.get('servo') else '없음', ', '.join('%s → %s'%tuple(x[:2]) for x in d.get('sensors') or []) or '없음'),'',
 '## 대칭','- %s (작업자 눈 읽기, 추정). 방향선도 추정.'%esc(d.get('symmetry','')),'','## 책 문구','| 번호 | 원문 | 위치 | 뜻 | 확인 |','|---|---|---|---|---|']
for s_ in S:
    for ph in s_.get('phrases',[]):
        ph=(list(ph)+['','',''])[:3]; md.append('| %d | %s | %s | %s | 1차 |'%(s_['n'],esc(ph[0]),esc(ph[1]),esc(ph[2])))
md+=['','## 상태','- 2026-12-29: 시작 셋팅(번호 뼈대·책 그림·완성 사진·방향선·부품/창고/문구 1차·조종 안내). 조립은 시작 전. 리모컨 모드 = %s번.'%d.get('mode'),
 '- ⚠ 부품 수는 작업자 1회 읽기(감독 재검 안 함). 불확실: %s'%(esc('; '.join(d.get('unsure',[]))) or '없음'),
 '- ⚠ hideMade·showMade 는 번호 조립을 시작할 때 채운다(지금은 slot·history 만).','']
io.open(os.path.join(base,'진행기록.md'),'w',encoding='utf-8').write('\n'.join(md))
print(name,n,'번호',sum(tot.values()),'부품','초과/이름오류',over,'불확실',len(d.get('unsure',[])))
if '--write' in sys.argv:
    r=subprocess.run([sys.executable,'build_meta.py',name,'--write'],env=env,capture_output=True)
    print(r.stdout.decode('utf-8','replace')[-700:]); print(r.stderr.decode('utf-8','replace')[-500:])
