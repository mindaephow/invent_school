# 장면 47장의 첫 프롬프트·코드를 만든 스크립트(저장소 루트에서 실행, 결과 public/youtube/bg/_prompts.tmp.json). 지금 원본은 DB 의 rowType bg 한 줄 — 화면에서 고친 값은 여기에 없다.
import io, json, re
src = 'docs/발명교실유튜브_참고/robot-video-system/remotion/src/'
places = io.open(src+'Places.jsx', encoding='utf-8').read().splitlines()
board = io.open(src+'Board01.jsx', encoding='utf-8').read().splitlines()
KO = '배경 그림(사람·캐릭터 없음). 그림체: 어린이 교육용 3D 애니메이션 — 둥글둥글한 모양, 선명한 색, 부드러운 조명과 그림자, 장난감 같은 질감(첨부한 캐릭터 시트와 어울리게). 가로 16:9, 눈높이에서 정면으로 본 넓은 화면. 화면 아래 40%는 캐릭터가 설 수 있게 비워 둔 바닥. 말풍선·자막·로고·워터마크 없음.\n\n장면: '
EN = 'A background illustration with no people or characters. Art style: 3D animated render for children\'s education, soft rounded shapes, bright saturated colors, warm soft lighting and gentle shadows, clean toy-like materials, matching the attached character sheets. Wide 16:9, front view at eye level. The lower 40% of the frame is open floor left empty for characters. No speech bubbles, captions, logos or watermarks.\n\nScene: '
RAW = """교실 앞(칠판)|초등학교 로봇 교실 앞벽. 가운데 큰 초록 칠판, 왼쪽에 색칸 시간표, 칠판 오른쪽에 알림판과 오늘의 급식판(쌀밥·미역국·불고기·김치·우유). 연노란 벽, 나무 바닥.|Front wall of an elementary robotics classroom: a large green chalkboard in the center, a colorful weekly timetable on the left, and on the right of the chalkboard a notice board and a lunch menu board side by side. Pale yellow wall, wooden floor. Signs in Korean: 시간표, 알림, 오늘의 급식.
교실 뒤|교실 뒷벽. 색 도화지가 붙은 게시판과 아래에 파란 사물함 한 줄.|Back wall of the classroom: a bulletin board with colorful paper sheets and a row of blue lockers below it.
교실 왼쪽|교실 창가 벽. 큰 창문 3개와 창밖 하늘.|Window side of the classroom: three large windows showing the sky.
교실 오른쪽|교실 복도 쪽 벽. 나무 문, 책이 꽂힌 선반 두 개, 둥근 벽시계.|Corridor side of the classroom: a wooden door, two shelves full of books and a round wall clock.
과학실 앞(칠판)|과학실 앞벽. 가운데 칠판, 왼쪽에 원자 포스터와 현미경·플라스크 선반, 오른쪽에 플라스크와 시험관 선반.|Front wall of a school science lab: a chalkboard in the center, an atom poster and a shelf with a microscope and flasks on the left, shelves with flasks and test tubes on the right.
과학실 뒤|과학실 뒷벽. 위에는 실험 도구가 들어 있는 유리문 찬장, 아래에는 수도꼭지 4개가 달린 긴 개수대.|Back wall of the science lab: tall glass-door cabinets full of lab equipment above a long sink counter with four silver gooseneck faucets.
과학실 왼쪽|과학실 창가 벽. 위쪽에 창문 2개, 아래로 유리문 실험도구장이 길게 한 줄.|Window side of the science lab: two windows high on the wall and a long row of tall glass-door equipment cabinets below.
과학실 오른쪽|과학실 옆벽. 양쪽에 문, 가운데 안전 약속 액자 16개(4×4), 응급키트와 소화기.|Side wall of the science lab: a door at each end, sixteen framed safety rules in a 4 by 4 grid in the middle, a first-aid kit above a red fire extinguisher.
문 앞|학교 문 앞. 왼쪽에 유리 현관문, 따뜻한 색 벽과 바닥.|By the school entrance: a glass entrance door on the left, warm colored wall and floor.
복도|학교 복도. 연두빛 벽에 창문이 줄지어 있고 작은 안내판이 있다.|A school corridor: pale green wall with a row of windows and a small sign.
음악실|음악실. 피아노, 음표 액자, 북, 기타.|A music room: an upright piano, framed music notes, a drum and a guitar.
미술실|미술실. 창문, 그림이 올려진 이젤 두 개, 물감과 도구 선반, 팔레트.|An art room: a window, two easels with paintings, shelves of paints and tools, a palette.
체육관·운동장|학교 운동장. 골대, 농구대, 공, 나무, 맑은 하늘.|A school sports ground: a goal post with a net, a basketball hoop, balls, trees and a sunny sky.
급식실|급식실. 급식실 간판, 배식대 위 반찬통, 양옆 식탁.|A school cafeteria: a sign reading 급식실, a serving counter with food trays, tables on both sides.
도서관|학교 도서관. 벽 가득한 책장과 쉿 표지.|A school library: floor-to-ceiling bookshelves and a quiet sign reading 쉿!.
강당(개학식·졸업식)|강당 무대. 붉은 커튼, 입학·졸업 축하 현수막, 단상.|An auditorium stage: red curtains, a banner reading 입학·졸업을 축하해요, a podium.
컴퓨터실|컴퓨터실. 컴퓨터실 팻말, 모니터가 놓인 책상 네 개.|A computer room: a sign reading 컴퓨터실, four desks with monitors.
대회장|로봇 대회장. 로봇 대회 현수막, 조명, 경기대, 1·2·3등 시상대.|A robot competition hall: a banner reading 로봇 대회, spotlights, a competition table, a 1-2-3 podium.
보건실|학교 보건실. 침대 두 개, 흰 커튼, 빨간 십자 표시, 약장.|A school nurse's office: two beds, white curtains, a red cross sign, a medicine cabinet.
부품 동네 놀이터|동네 놀이터. 미끄럼틀, 그네, 타이어, 나무, 맑은 하늘.|A neighborhood playground: a slide, swings, a tire, trees and a sunny sky.
각 가족의 집|아늑한 집 거실. 커튼 달린 창문, 초록 소파, 액자, 텔레비전.|A cozy family living room: a curtained window, a green sofa, a framed picture and a television.
소풍·체험학습 장소|소풍 장소. 초록 언덕, 나무, 분홍 돗자리와 도시락 바구니.|A picnic spot: green hills, trees, a pink picnic mat with a lunch basket.
방학 중 동네|방학의 동네 골목. 알록달록한 집들, 나무, 맑은 하늘.|A neighborhood street during vacation: colorful houses, a tree, a sunny sky.
동네 공원|동네 공원. 나무, 긴 의자, 가로등, 꽃.|A neighborhood park: trees, a bench, a street lamp and flowers.
문구점|동네 문구점 안. 문구점 간판, 학용품이 가득한 선반, 계산대.|Inside a small stationery shop: a sign reading 문구점, shelves full of school supplies, a counter.
분식집|분식집. 간판, 메뉴판(떡볶이·김밥·순대·어묵), 조리대와 냄비, 작은 식탁.|A Korean snack bar: a sign reading 분식집, menu boards for tteokbokki, gimbap, sundae and fish cake, a cooking counter with pots, small tables.
시장|전통 시장. 과일·생선·야채·떡 가게 네 곳이 천막을 치고 나란히 있다.|A traditional Korean market: four stalls with awnings selling fruit, fish, vegetables and rice cakes.
버스정류장|버스정류장. 파란 지붕 쉼터, 긴 의자, 버스 표지판, 도로.|A bus stop: a shelter with a blue roof, a bench, a sign reading 버스, the road in front.
동네 도서관|동네 도서관. 간판, 창문, 책장, 책 읽는 탁자.|A small town library: a sign reading 동네 도서관, a window, bookshelves and a reading table.
개울·산책길|개울이 흐르는 산책길. 징검다리, 나무, 풀밭.|A walking path by a small stream with stepping stones, trees and grass.
아파트 앞마당|아파트 앞마당. 101·102·103동 아파트와 나무.|An apartment complex front yard: three apartment buildings numbered 101동, 102동, 103동 and trees.
마트|마트 안. 마트 간판, 상품이 가득한 진열대.|Inside a supermarket: a sign reading 마트, tall shelves full of goods.
편의점|편의점 안. 간판, 음료 냉장고, 진열대, 계산대.|Inside a convenience store: a sign reading 편의점, drink refrigerators, snack shelves, a checkout counter.
PC방|PC방. 어두운 벽, 컴퓨터와 빨간 게임 의자가 줄지어 있다.|A PC gaming room: dark walls, a row of computers with red gaming chairs.
전철 안|전철 안. 손잡이, 창문, 파란 긴 좌석, 가운데 문.|Inside a subway car: hanging hand straps, windows, long blue seats and a door in the middle.
버스 안|버스 안. 창문, 손잡이 봉, 빨간 좌석, 오른쪽에 출입문.|Inside a city bus: windows, a handrail, red seats and the door on the right.
학원|학원 교실. 학원 간판, 흰 칠판, 책상.|A private academy classroom: a sign reading 학원, a whiteboard and desks.
서점|서점. 간판, 책장, 새 책 진열대.|A bookstore: a sign reading 서점, bookshelves and a display table with a sign reading 새 책.
캠핑장|밤의 캠핑장. 텐트, 모닥불, 나무, 달과 별.|A campsite at night: tents, a campfire, trees, the moon and stars.
수영장|실내 수영장. 간판, 타일 벽, 파란 물, 사다리, 튜브.|An indoor swimming pool: a sign reading 수영장, tiled wall, blue water, a ladder and a swim ring.
물놀이장(계곡·바닷가)|바닷가 물놀이장. 파도, 모래사장, 파라솔, 튜브, 모래성.|A seaside beach: waves, sand, a parasol, a swim ring and a sand castle.
스케이트장|스케이트장. 간판, 색색의 판, 울타리, 하얀 얼음판.|An ice skating rink: a sign reading 스케이트장, colorful panels, a fence and white ice.
눈썰매장|눈썰매장. 눈 덮인 언덕, 나무, 빨간 썰매, 눈 내리는 하늘.|A snow sledding hill: snowy slopes, trees, a red sled and falling snow.
악당 아지트|악당의 비밀 아지트. 어두운 보라색 벽, 해골 표시, 번개, 횃불, 버튼 달린 조종대.|A villain's secret hideout: dark purple walls, a skull emblem, a lightning bolt, torches and a control desk with colorful buttons.
배틀 공간|교실 뒤 넓은 로봇 배틀 공간. 바닥 가운데 둥근 경기장, 넓은 빈 바닥.|A wide robot battle area: a round arena on the floor and plenty of open space.
마당|꽃이 핀 마당. 파란 하늘과 잔디, 꽃.|A flower garden yard: blue sky, grass and flowers.
검정|완전히 검은 화면.|A plain solid black frame."""
D = {l.split('|')[0]: l.split('|')[1:] for l in RAW.splitlines()}
def find(pat): return next(i for i in range(len(board)) if re.search(pat, board[i]))
def block(a, b): return '\n'.join(board[a:b])
front_a, door_a = find(r'\{!set && <Box'), find(r'\{set === "door"')
def code(name, url):
    f = url.rsplit('/',1)[1][:-4]
    if '/place/' in url: return '// Places.jsx · PLACE_ART (도우미 R·C·P·T·Win·Tree 등은 같은 파일 위쪽)\n' + next(l.strip() for l in places if l.startswith('  "%s": [' % name))
    if f == 'class': return '// Board01.jsx · 교실 앞\n' + block(front_a, door_a)
    if f == 'lab': return '// Board01.jsx · 과학실 앞\n' + block(find(r'^const Lab = '), find(r'^const Win = '))
    if f.startswith(('class-','lab-')) or f == 'safety': return '// Board01.jsx · 벽 (set = "%s")\n' % f + block(find(r'^const Win = '), find(r'^const Back = '))
    if f == 'battle': return '// Board01.jsx · 배틀 공간\n' + block(find(r'\{set === "battle" && <svg'), front_a)
    if f in ('door','hall'): return '// Board01.jsx · %s\n' % name + block(door_a, find(r'\{set === "hall"')+8)
    return '// Board01.jsx · 배경색과 바닥 (set = "%s")\n' % f + block(find(r'^const Back = '), find(r'\{set === "battle" && <svg'))
urls = {n: '/youtube/bg/place/'+f for n,f in json.load(io.open('public/youtube/bg/place/list.json', encoding='utf-8'))}
urls.update({n:'/youtube/bg/%s.jpg'%f for n,f in [('교실 앞(칠판)','class'),('교실 뒤','class-back'),('교실 왼쪽','class-left'),('교실 오른쪽','class-right'),('과학실 앞(칠판)','lab'),('과학실 뒤','safety'),('과학실 왼쪽','lab-left'),('과학실 오른쪽','lab-right'),('문 앞','door'),('복도','hall'),('배틀 공간','battle'),('마당','garden'),('검정','black')]})
missing = [n for n in urls if n not in D]
assert not missing, missing
out = {u: [KO + D[n][0], EN + D[n][1], code(n, u)] for n,u in urls.items()}
json.dump(out, io.open('public/youtube/bg/_prompts.tmp.json','w',encoding='utf-8'), ensure_ascii=False)
print(len(out), '장, 코드 글자수', sum(len(v[2]) for v in out.values()))
