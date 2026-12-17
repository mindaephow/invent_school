-- 휴대폰에서 AI 로 바꾼 내용을 PC 선생님 화면에 즉시 알리기 위해 필요합니다.
-- (선생님 화면이 ivs_teachers 본인 행의 변경을 실시간으로 받습니다.)
-- 이미 들어 있으면 오류가 나도 괜찮습니다.
-- RLS 가 적용되어 본인 행만 받습니다.
alter publication supabase_realtime add table public.ivs_teachers;
