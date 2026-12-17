// 저장한 서류를 화면에서 바로 보여 준다(내려받지 않고 미리보기). 승인된 선생님·관리자만.
// PDF 는 브라우저 PDF 보기 주소, 한글·워드·엑셀은 scripts/jobs-preview.mjs 가 미리 표까지 변환해 둔 HTML(docs/<키>/prev-N.html).
import { allowed } from '../../allowed'
import { BUCKET, store } from '../../archive'
import { docKey } from '../../docs'
import { textOf } from '../../extract'

export const dynamic = 'force-dynamic'
const esc = (s) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;')

export async function GET(request) {
  if (!(await allowed())) return Response.json({ error: '선생님 전용입니다.' }, { status: 401 })
  const params = new URL(request.url).searchParams
  const url = params.get('url'), n = Number(params.get('n'))
  if (!url || !Number.isInteger(n)) return Response.json({ error: '서류를 지정해 주세요.' }, { status: 400 })
  const dir = `docs/${docKey(url)}`
  const manifest = await store().from(BUCKET).download(`${dir}/manifest.json`)
  if (!manifest.data) return Response.json({ error: '저장한 서류가 없습니다.' }, { status: 404 })
  const file = JSON.parse(await manifest.data.text()).files[n]
  if (!file) return Response.json({ error: '그 서류가 없습니다.' }, { status: 404 })
  if (/\.pdf$/i.test(file.name)) {
    const signed = await store().from(BUCKET).createSignedUrl(file.path, 600)
    return Response.json({ name: file.name, pdf: signed.data?.signedUrl || null, note: signed.data ? null : '서류를 불러오지 못했습니다.' })
  }
  const made = await store().from(BUCKET).download(`${dir}/prev-${n}.html`)
  if (made.data) return Response.json({ name: file.name, html: await made.data.text() })
  if (!/\.(hwpx?|docx?|xlsx?)$/i.test(file.name)) return Response.json({ name: file.name, note: '그림이나 압축 파일은 미리보기가 없습니다. 내려받아 보세요.' })
  // 아직 변환해 두지 않은 서류: 글자만이라도 보여 준다.
  try {
    const bytes = await store().from(BUCKET).download(file.path)
    const text = (await textOf(Buffer.from(await bytes.data.arrayBuffer()), file.name)).trim()
    return Response.json(text ? { name: file.name, html: `<p style="color:#64748b">※ 표 모양 미리보기를 아직 만들지 못해 글자만 보여 줍니다.</p><pre style="white-space:pre-wrap">${esc(text.slice(0, 60000))}</pre>` } : { name: file.name, note: '이 서류는 읽지 못했습니다. 내려받아 보세요.' })
  } catch {
    return Response.json({ name: file.name, note: '이 서류는 읽지 못했습니다. 내려받아 보세요.' })
  }
}
