// 첨부 서류(한글·PDF)에서 글자를 뽑고, 강사가 알고 싶은 것(과목·요일 줄, 금액, 접수 시각)을 찾는다.
import { inflateRawSync } from 'zlib'
import { unzipSync, strFromU8 } from 'fflate'
import CFB from 'cfb'
import { extractText, getDocumentProxy } from 'unpdf'

const entity = (s) => s.replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&amp;/g, '&').replace(/&quot;/g, '"')

// 한글(hwpx): 표의 한 줄이 한 줄이 되게, 칸은 | 로 나눈다.
function hwpxText(bytes) {
  const files = unzipSync(new Uint8Array(bytes), { filter: (f) => /^Contents\/section\d+\.xml$/.test(f.name) })
  return Object.keys(files).sort().map((name) => {
    const xml = strFromU8(files[name]).replace(/<hp:tbl[ >][\s\S]*?<\/hp:tbl>/g, (table) =>
      `\n${table.replace(/<\/hp:p>/g, ' ').replace(/<\/hp:tc>/g, ' | ').replace(/<\/hp:tr>/g, '\n')}\n`)
    return entity(xml.replace(/<\/hp:p>/g, (m) => '\n').replace(/<[^>]+>/g, ''))
  }).join('\n')
}

// 한글(hwp 5): 본문 구역의 글자 기록(67)만 읽는다.
function hwpText(bytes) {
  const cfb = CFB.read(bytes, { type: 'buffer' })
  const header = CFB.find(cfb, '/FileHeader')?.content
  if (!header || (header[36] & 2)) return '' // 암호가 걸린 문서
  const out = []
  for (let i = 0; ; i++) {
    const entry = CFB.find(cfb, `/BodyText/Section${i}`)
    if (!entry) return out.join('\n')
    const data = header[36] & 1 ? inflateRawSync(Buffer.from(entry.content)) : Buffer.from(entry.content)
    for (let at = 0; at + 4 <= data.length;) {
      const head = data.readUInt32LE(at)
      let size = head >>> 20
      at += 4
      if (size === 0xfff) { size = data.readUInt32LE(at); at += 4 }
      if ((head & 0x3ff) === 67) {
        let line = ''
        for (let p = at; p + 1 < at + size; p += 2) {
          const code = data.readUInt16LE(p)
          if (code >= 32) line += String.fromCharCode(code)
          else if (code === 9 || (code >= 1 && code <= 8) || code === 11 || code === 12 || (code >= 14 && code <= 23)) p += 14 // 그림·표 같은 표시는 건너뛴다
        }
        out.push(line)
      }
      at += size
    }
  }
}

export async function textOf(bytes, name) {
  if (/\.hwpx$/i.test(name)) return hwpxText(bytes)
  if (/\.hwp$/i.test(name)) return hwpText(bytes)
  if (/\.pdf$/i.test(name)) {
    const { text } = await extractText(await getDocumentProxy(new Uint8Array(bytes)), { mergePages: false })
    return text.join('\n')
  }
  return ''
}
