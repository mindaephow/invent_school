-- 육각큰기어(377c49fb-98a6-442d-935b-0c66a86e1f47) 구멍 5개의 길이(len) null -> 9 (큰기어 46x9 와 같은 두께)
-- 수정 전 백업: scripts/DB백업/육각큰기어_377c49fb_수정전_20261213.txt
-- Supabase SQL Editor 에서 실행. 연결점(conn.json)은 상세내역에서 자동으로 만들어진다.

-- 1) 적용
UPDATE ivs_part_catalog
SET data = jsonb_set(
  data,
  '{detail,구멍,목록}',
  (SELECT jsonb_agg(h || '{"길이":9}'::jsonb ORDER BY ord)
     FROM jsonb_array_elements(data->'detail'->'구멍'->'목록') WITH ORDINALITY AS x(h, ord))
)
WHERE id = '377c49fb-98a6-442d-935b-0c66a86e1f47';

-- 2) 확인 (길이가 전부 9 로 나와야 한다)
SELECT h->>'번호' AS 번호, h->>'길이' AS 길이
FROM ivs_part_catalog, jsonb_array_elements(data->'detail'->'구멍'->'목록') AS h
WHERE id = '377c49fb-98a6-442d-935b-0c66a86e1f47';

-- 3) 되돌리기 (필요할 때만)
-- UPDATE ivs_part_catalog
-- SET data = jsonb_set(
--   data,
--   '{detail,구멍,목록}',
--   (SELECT jsonb_agg(h || '{"길이":null}'::jsonb ORDER BY ord)
--      FROM jsonb_array_elements(data->'detail'->'구멍'->'목록') WITH ORDINALITY AS x(h, ord))
-- )
-- WHERE id = '377c49fb-98a6-442d-935b-0c66a86e1f47';
