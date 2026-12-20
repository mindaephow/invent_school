-- 발명교실 유튜브(관리자 전용, public/youtube.html): 편마다 주제·내용·출연진·대본·상태. 영상 생성은 Muse.
-- Supabase SQL 에디터에서 한 번 실행하면 됩니다. (사용자가 직접 실행 — MCP run_sql 은 CREATE TABLE 을 막는다)
--   · 읽기·쓰기 모두 본사 관리자(app_metadata.role = 'admin')만

create table if not exists public.ivs_youtube_episodes (
  id uuid primary key default gen_random_uuid(),
  no int not null,                    -- 편 번호(제작 순서). 새 이론이 와도 기존 번호는 바꾸지 않고 뒤에 붙인다
  data jsonb not null default '{}'::jsonb,   -- title·textbook·theory·plot·cast·script_ko·script_en·quiz·status·memo
  updated_by uuid default auth.uid(),
  updated_at timestamptz not null default now()
);

alter table public.ivs_youtube_episodes enable row level security;

drop policy if exists "ivs_youtube_episodes admin all" on public.ivs_youtube_episodes;
create policy "ivs_youtube_episodes admin all" on public.ivs_youtube_episodes
  for all to authenticated
  using (coalesce(auth.jwt() -> 'app_metadata' ->> 'role', '') = 'admin')
  with check (coalesce(auth.jwt() -> 'app_metadata' ->> 'role', '') = 'admin');

grant select, insert, update, delete on public.ivs_youtube_episodes to authenticated;
grant all on public.ivs_youtube_episodes to service_role;
