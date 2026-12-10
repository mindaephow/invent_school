// 서보혼 h1·h2 구멍에 seat:"pos" 표시를 넣는다(사용자가 직접 실행). 쓰기 전 원래 행을 scripts/DB백업 에 저장한다.
import { createClient } from '@supabase/supabase-js';
import fs from 'fs';
const env = Object.fromEntries(fs.readFileSync('.env.local', 'utf8').split(/\r?\n/).filter(l => l.includes('='))
  .map(l => [l.slice(0, l.indexOf('=')).trim(), l.slice(l.indexOf('=') + 1).trim().replace(/^"|"$/g, '')]));
const sb = createClient(env.SUPABASE_URL, env.SUPABASE_SERVICE_ROLE_KEY);
const id = 'fad8071a-f852-4861-924d-eb95f395de0e';
const { data: row, error } = await sb.from('ivs_part_catalog').select('data').eq('id', id).single();
if (error) throw error;
fs.mkdirSync('scripts/DB백업', { recursive: true });
fs.writeFileSync(`scripts/DB백업/서보혼_${Date.now()}.json`, JSON.stringify(row));
const d = row.data;
for (const h of d.detail['구멍']['목록']) if (h['번호'] === 'h1' || h['번호'] === 'h2') h.seat = 'pos';
for (const h of d.connectors.holes) if (h.id === 'h1' || h.id === 'h2') h.seat = 'pos';
const { error: e2 } = await sb.from('ivs_part_catalog').update({ data: d }).eq('id', id);
if (e2) throw e2;
console.log('완료:', d.connectors.holes.map(h => h.id + (h.seat ? '(seat)' : '')).join(' '));
