-- 선생님 AI 도우미(출석체크 대화) 사용 기록 + 하루 집계 view.
-- 선생님 입력 원문·학생 이름·API 키 값은 저장하지 않는다(개인정보·보안). 쓰기는 서버(service role)만.
-- Supabase SQL 에디터에서 한 번 실행하면 된다(여러 번 실행해도 안전).

create table if not exists public.ivs_ai_usage (
  id uuid primary key default gen_random_uuid(),
  created_at timestamptz not null default now(),
  teacher_id uuid not null references public.ivs_teachers(id) on delete cascade,
  feature text not null default 'attendance',                     -- attendance | course_create | roster_photo | roster_excel (제약 없음 → SQL 변경 불필요)
  provider text check (provider in ('gemini', 'claude')),       -- 한도 초과로 AI 를 안 불렀으면 null
  model text,
  key_index int,                                                  -- 몇 번째 키(값은 저장 금지)
  status text not null check (status in ('ok', 'rate_limited', 'error', 'limit_blocked', 'unresolved')),
  fallback_used boolean not null default false,
  input_chars int not null default 0,
  output_chars int not null default 0,
  tokens int,
  latency_ms int,
  students_total int not null default 0,
  students_saved int not null default 0,
  students_unresolved int not null default 0,
  error_message text check (char_length(error_message) <= 200)
);
create index if not exists ivs_ai_usage_teacher_day_idx on public.ivs_ai_usage (teacher_id, created_at desc);

alter table public.ivs_ai_usage enable row level security;
drop policy if exists ai_usage_teacher_read on public.ivs_ai_usage;
create policy ai_usage_teacher_read on public.ivs_ai_usage for select to authenticated using (teacher_id = auth.uid());
-- insert/update/delete 정책 없음 + 권한 없음 → 서버(service role)만 쓴다
revoke all on public.ivs_ai_usage from anon, authenticated;
grant select on public.ivs_ai_usage to authenticated;

-- 선생님별·날짜별(한국 날짜) 집계. 관리자는 /api/admin 의 ai_usage 로 본다.
create or replace view public.ivs_ai_usage_daily with (security_invoker = true) as
select
  teacher_id,
  (created_at at time zone 'Asia/Seoul')::date as day,
  feature,
  count(*) as calls,
  count(*) filter (where status in ('ok', 'unresolved')) as success_calls,
  round(100.0 * count(*) filter (where status in ('ok', 'unresolved')) / nullif(count(*) filter (where status <> 'limit_blocked'), 0), 1) as success_pct,
  count(*) filter (where fallback_used) as fallback_calls,
  round(100.0 * count(*) filter (where fallback_used) / nullif(count(*) filter (where status <> 'limit_blocked'), 0), 1) as fallback_pct,
  round(avg(latency_ms) filter (where status <> 'limit_blocked')) as avg_latency_ms,
  count(*) filter (where status = 'rate_limited') as rate_limited_calls,
  count(*) filter (where status = 'limit_blocked') as limit_blocked_calls,
  coalesce(sum(tokens), 0) as tokens
from public.ivs_ai_usage
group by 1, 2, 3;
grant select on public.ivs_ai_usage_daily to authenticated;
-- 서버(service_role 키)가 사용량을 기록·집계해야 한다: 이 DB 는 새 표에 service_role 권한을 자동으로 주지 않는다(2026-12-17 42501 오류)
grant select, insert, update, delete on public.ivs_ai_usage to service_role;
grant select on public.ivs_ai_usage_daily to service_role;
