-- 인증선생님 소개: 선생님이 data 에 작성하고, 본사(관리자)가 인증하면 published 에 복사돼 공개 페이지(/teachers)에 보임
-- (SQL 에디터에서 한 번 실행. 다시 실행해도 됩니다)

create table if not exists public.ivs_teacher_profiles (
  teacher_id uuid primary key default auth.uid() references public.ivs_teachers(id) on delete cascade,
  data jsonb not null default '{}'::jsonb,
  published jsonb,
  published_at timestamptz,
  updated_at timestamptz not null default now()
);

alter table public.ivs_teacher_profiles enable row level security;

-- 선생님 본인은 published 를 쓸 수 없음(권한이 아래 컬럼에만 열려 있음). 공개 페이지는 서버(service role)가 읽음.
revoke all on public.ivs_teacher_profiles from anon, authenticated;
grant select on public.ivs_teacher_profiles to authenticated;
grant insert (teacher_id, data, updated_at) on public.ivs_teacher_profiles to authenticated;
grant update (teacher_id, data, updated_at) on public.ivs_teacher_profiles to authenticated;

-- 승인된 선생님만 자기 소개 한 줄을 읽고 씀
drop policy if exists teacher_profiles_own on public.ivs_teacher_profiles;
create policy teacher_profiles_own on public.ivs_teacher_profiles for all to authenticated
  using (teacher_id = auth.uid() and exists (select 1 from public.ivs_teachers t where t.id = auth.uid() and t.approved))
  with check (teacher_id = auth.uid() and exists (select 1 from public.ivs_teachers t where t.id = auth.uid() and t.approved));
