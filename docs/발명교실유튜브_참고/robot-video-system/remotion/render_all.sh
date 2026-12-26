#!/bin/bash
# 편 전체를 장면마다 뽑는다(멈추면 그 장면만 3번까지 다시, 이미 있는 장면은 건너뜀): bash render_all.sh <편> <대본 json> <시간표 json> <나올 폴더>
# 도는 동안 윈도우 임시 폴더를 비우지 않는다(뽑던 것이 사라진다)
mkdir -p "$4"
for n in $(node -e 'console.log([...new Set(JSON.parse(require("fs").readFileSync(process.argv[1],"utf8")).map(x=>x.장면))].join(" "))' "$3"); do
  f="$4/$(printf %02d $n).mp4"
  for k in 1 2 3; do [ -s "$f" ] && break; node render_ep.mjs "$1" "$2" "$3" "$4/tmp" video $n 2>&1 | grep -E '^[0-9]+ [0-9]+ 장|Error:' | cut -c1-140; [ -s "$4/tmp/$(printf %02d $n).mp4" ] && mv "$4/tmp/$(printf %02d $n).mp4" "$f"; done
done
rmdir "$4/tmp"; ls "$4" | wc -l
