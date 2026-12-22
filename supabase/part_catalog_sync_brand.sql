-- 부품을 함께 쓰는 브랜드의 자동 반영(사용자 2026-12-22).
--   프로보 커넥트 ↔ 프로보 익사이팅, 에이스랩 ↔ 로보타미주니어. 어느 쪽을 고쳐도 다른 쪽에 반영한다(같은 부품, 사용자 2026-12-22).
--   이름(띄어쓰기 무시)이 같은 부품에, 이번 저장에서 바뀐 항목만 옮긴다.
--   부품 색이 다르면(로보트론 프레임 등) 대상의 색을 지키고, 색이 보이는 그림·썸네일과 크기 설명은 옮기지 않는다.
-- Supabase SQL 에디터에서 한 번 실행한다(run_sql 로는 만들 수 없다).

create or replace function public.ivs_part_catalog_sync_brand()
returns trigger language plpgsql security definer set search_path = public as $$
declare
  src text; dst text; dst_id text; t record; k text; d jsonb; same_color boolean; shapes jsonb;
begin
  if pg_trigger_depth() > 1 then return null; end if;   -- 반영으로 생긴 저장은 되돌려 보내지 않는다
  select data->>'name' into src from ivs_robot_categories where id::text = new.data->>'category';
  dst := case src when '프로보 커넥트' then '프로보 익사이팅' when '프로보 익사이팅' then '프로보 커넥트'
                 when '에이스랩' then '로보타미주니어' when '로보타미주니어' then '에이스랩' end;
  if dst is null then return null; end if;
  select id::text into dst_id from ivs_robot_categories where data->>'name' = dst;

  for t in select id, data from ivs_part_catalog
            where data->>'category' = dst_id
              and replace(data->>'name', ' ', '') = replace(new.data->>'name', ' ', '')
  loop
    d := t.data;
    same_color := (new.data->>'color') is not distinct from (t.data->>'color');
    foreach k in array array['spec','connectors','detail','thumbnail3d','thumbKey','snapshot','snapshots','image_svg','image_svg_diagonal','primary_image','size'] loop
      continue when coalesce(jsonb_typeof(new.data->k), 'null') = 'null';
      continue when tg_op = 'UPDATE' and (new.data->k) is not distinct from (old.data->k);
      continue when k = 'size' and src in ('에이스랩', '로보타미주니어');   -- 크기 설명에 브랜드 이름이 들어 있다
      continue when not same_color and k not in ('spec','connectors','detail');
      d := jsonb_set(d, array[k], new.data->k);
    end loop;
    -- 색이 다르면 대상 모양의 색을 같은 순서의 조각에 그대로 남긴다
    if not same_color and jsonb_typeof(d->'spec'->'shapes') = 'array' and jsonb_typeof(t.data->'spec'->'shapes') = 'array' then
      select jsonb_agg(case when t.data->'spec'->'shapes'->(o::int - 1) ? 'color'
                            then e || jsonb_build_object('color', t.data->'spec'->'shapes'->(o::int - 1)->'color')
                            else e end order by o)
        into shapes from jsonb_array_elements(d->'spec'->'shapes') with ordinality x(e, o);
      d := jsonb_set(d, '{spec,shapes}', coalesce(shapes, '[]'::jsonb));
    end if;
    if d is distinct from t.data then
      update ivs_part_catalog set data = d where id = t.id;
    end if;
  end loop;
  return null;
exception when others then
  raise warning '브랜드 간 부품 자동 반영 실패(원래 저장은 계속): %', sqlerrm;
  return null;
end;
$$;

drop trigger if exists ivs_part_catalog_sync_brand on public.ivs_part_catalog;
create trigger ivs_part_catalog_sync_brand
  after insert or update on public.ivs_part_catalog
  for each row execute function public.ivs_part_catalog_sync_brand();
