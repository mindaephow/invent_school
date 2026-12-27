-- 부품 목록 조회가 느리던 근본 원인(2026-12-28): 과목·이름이 3D 원본(data.spec 등)과 한 덩어리라,
-- 고를 때마다 덩어리를 전부 풀어 DB 시간 제한(8초)을 넘겼다. 큰 것만 뺀 light 칸을 DB 가 자동으로 만들어 둔다.
-- 기존 data 는 바꾸지 않는다. 되돌리기: alter table public.ivs_part_catalog drop column light;
set statement_timeout = '10min';
alter table public.ivs_part_catalog
  add column if not exists light jsonb
  generated always as (data - 'spec' - 'print' - 'printSkin' - 'snapshot' - 'snapshots' - 'detail') stored;
notify pgrst, 'reload schema';
