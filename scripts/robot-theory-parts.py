"""로봇이론·FAQ 의 큐보 부품 그림: 교재 '구성 부품 리스트' 쪽에서 부품만 잘라 public/robot-theory-parts.js 로 만든다.
사용: python scripts/robot-theory-parts.py <교재 쪽 그림 폴더> [확인용 그림.jpg]
폴더에는 cubo1/p006·p007, cubo2/p007, cubo3/p002·p003 (너비 1100px JPG) 이 있어야 한다."""
import base64, io, json, sys
from PIL import Image, ImageDraw, ImageFont

# 쪽 → {부품 이름(띄어쓰기 없이): (왼쪽, 위, 오른쪽, 아래)}
CROPS = {
    'cubo1/p006': {
        '15프레임': (110, 465, 270, 497), '17프레임': (110, 515, 333, 548), '19프레임': (110, 567, 397, 601), '115프레임': (111, 619, 588, 653),
        '25프레임': (107, 690, 264, 755), '27프레임': (275, 690, 495, 755), '29프레임': (506, 690, 789, 755),
        '35프레임': (108, 814, 265, 910), '37프레임': (276, 814, 495, 910), '39프레임': (506, 814, 788, 910),
        '315프레임': (109, 967, 577, 1063), '59프레임': (108, 1140, 395, 1300),
        '90도프레임': (480, 1200, 583, 1302), '반원프레임': (601, 1113, 806, 1301), '135도프레임': (807, 1045, 967, 1305),
    },
    'cubo3/p002': {'215프레임': (637, 567, 1012, 620), '515프레임': (351, 892, 737, 1023), '713프레임': (87, 1122, 410, 1300)},
    'cubo1/p007': {
        '리벳': (128, 295, 192, 373), '부시': (320, 268, 358, 322), 'T축': (323, 334, 467, 376), '축': (322, 402, 616, 434),
        '3단블록': (89, 560, 246, 643), '2단블록': (257, 560, 376, 643), '1열브라켓': (453, 543, 547, 657), '2열브라켓': (578, 536, 680, 657),
        '눈블록': (813, 565, 920, 641), '작은바퀴': (106, 780, 299, 970), '데코바퀴': (320, 786, 512, 964),
        '작은기어': (613, 820, 724, 930), '큰기어': (775, 780, 977, 972),
        'DC모터': (96, 1146, 357, 1322), '메인보드': (373, 1120, 664, 1340), '리모컨': (666, 1138, 942, 1334),
    },
    'cubo3/p003': {
        '8볼트': (106, 333, 172, 397), '12볼트': (263, 303, 332, 402), '너트': (423, 336, 480, 387), '육각큰기어': (430, 592, 620, 764),
        '중간바퀴': (104, 901, 362, 1117), '서보모터': (383, 966, 647, 1094), '서보혼': (712, 903, 772, 1132), '둥근서보혼': (838, 956, 1010, 1117),
        '서보고정볼트': (206, 1256, 272, 1337), 'Touch센서': (498, 1196, 602, 1354), '3P케이블': (743, 1198, 962, 1347),
    },
    'cubo2/p007': {'스프라켓': (350, 853, 547, 1027), '캐터필러': (568, 823, 782, 1030), 'IR센서': (131, 1206, 197, 1364), 'LED': (283, 1206, 347, 1364)},
}

root, check = sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None
out, thumbs = {}, []
for page, parts in CROPS.items():
    img = Image.open(f'{root}/{page}.jpg').convert('RGB')
    for name, box in parts.items():
        c = img.crop(box)
        c.thumbnail((300, 220))
        b = io.BytesIO()
        c.save(b, 'JPEG', quality=85)
        out[name] = 'data:image/jpeg;base64,' + base64.b64encode(b.getvalue()).decode()
        thumbs.append((name, c))
with io.open('public/robot-theory-parts.js', 'w', encoding='utf-8', newline='\n') as f:
    f.write('/* scripts/robot-theory-parts.py 로 만든다. 큐보 교재 구성 부품 리스트에서 자른 부품 그림 */\nconst PART_PIC = ' + json.dumps(out, ensure_ascii=False, indent=0) + ';\n')
if check:
    W, H = 200, 180
    sheet = Image.new('RGB', (W * 7, H * ((len(thumbs) + 6) // 7)), (190, 200, 230))
    d, font = ImageDraw.Draw(sheet), ImageFont.truetype('C:/Windows/Fonts/malgun.ttf', 13)
    for i, (name, c) in enumerate(thumbs):
        c = c.copy()
        c.thumbnail((W - 10, H - 30))
        x, y = i % 7 * W, i // 7 * H
        sheet.paste(c, (x + 5, y + 5))
        d.text((x + 5, y + H - 20), name, fill='black', font=font)
    sheet.save(check, quality=85)
print(len(out), '개')
