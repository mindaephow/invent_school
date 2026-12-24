// Firestore-style db.collection(...).where(...).get()/.add()/.doc(id).update()/.delete()
// backed by Supabase Postgres. Each "collection" is a table with (id uuid, data jsonb, ...).
// Mirrors the Claude Artifact `db` capability's API shape so the app code written against
// that API doesn't need to change. Access control lives in the database (RLS), not here.
//
// Teacher and student pages use different storageKeys so one role's login never leaks into the other's.
// 설치한 선생님용 바로가기(teacher.html 이 ivsTeacherApp 표시)에서는 선생님 로그인을 localStorage 에도 남겨 앱을 다시 열어도 유지한다.
function createSupabaseDb(supabaseUrl, supabaseKey, options) {
  options = options || {};
  let storage;
  try { storage = window.sessionStorage; storage.getItem('x'); }
  catch (e) {
    const mem = {};
    storage = { getItem: k => (k in mem ? mem[k] : null), setItem: (k, v) => { mem[k] = String(v); }, removeItem: k => { delete mem[k]; } };
  }
  const client = window.supabase.createClient(supabaseUrl, supabaseKey, {
    auth: {
      storage,
      storageKey: options.storageKey || 'ivs-auth',
      persistSession: true,
      autoRefreshToken: true,
      detectSessionInUrl: options.detectSessionInUrl === true
    }
  });

  // 같은 주소의 다른 화면이 보낸 로그아웃 방송은 무시한다 — 진짜 로그아웃은 알리기 전에 이 화면의 저장본을 먼저 지운다(2026-12-24, 설계 화면이 가끔 튕김)
  const onAuth = client.auth.onAuthStateChange.bind(client.auth);
  client.auth.onAuthStateChange = (cb) => onAuth((event, session) => {
    if (event === 'SIGNED_OUT' && storage.getItem(options.storageKey || 'ivs-auth')) return;
    return cb(event, session);
  });
  if (options.storageKey === 'ivs-teacher-auth' && storage.getItem('ivsTeacherApp')) {
    const keep = (event) => { try {
      const v = storage.getItem('ivs-teacher-auth');
      if (v) localStorage.setItem('ivsTeacherKeep', v); else if (event === 'SIGNED_OUT') localStorage.removeItem('ivsTeacherKeep');
    } catch (e) {} };
    client.auth.onAuthStateChange(keep);
    window.addEventListener('pagehide', keep);
  }

  const TABLES = {
    teachers: 'ivs_teachers',
    courses: 'ivs_courses',
    students: 'ivs_students',
    records: 'ivs_records',
    curriculum: 'ivs_curriculum',
    projects: 'ivs_projects',
    teacherProjects: 'ivs_teacher_projects',
    feedback: 'ivs_feedback',
    workChecks: 'ivs_work_checks',
    schoolCalendars: 'ivs_school_calendars'
  };

  // row.data is the document; other columns (login_id, user_id, ...) come along as `row`
  function wrapRow(row) {
    return { id: row.id, data: () => row.data || {}, row };
  }

  function collection(name) {
    const table = TABLES[name] || name;
    const filters = [];

    const api = {
      where(field, op, value) {
        filters.push({ field, op, value });
        return api;
      },
      async get() {
        let q = client.from(table).select('*');
        filters.forEach(f => {
          const col = `data->>${f.field}`;
          const val = String(f.value);
          if (f.op === '!=') q = q.neq(col, val);
          else q = q.eq(col, val);
        });
        const { data, error } = await q;
        if (error) { console.error('[db] get failed', table, error); return { empty: true, docs: [], error }; }
        const docs = (data || []).map(wrapRow);
        return { empty: docs.length === 0, docs };
      },
      async add(obj) {
        const { data, error } = await client.from(table).insert({ data: obj }).select('id').single();
        if (error) { console.error('[db] add failed', table, error); throw error; }
        return { id: data.id };
      },
      doc(id) {
        return {
          async update(patch) {
            const { data: cur, error: e1 } = await client.from(table).select('data').eq('id', id).single();
            if (e1) { console.error('[db] update-read failed', table, id, e1); throw e1; }
            const merged = Object.assign({}, cur.data || {}, patch);
            const { error } = await client.from(table).update({ data: merged }).eq('id', id);
            if (error) { console.error('[db] update failed', table, id, error); throw error; }
          },
          async delete() {
            const { error } = await client.from(table).delete().eq('id', id);
            if (error) { console.error('[db] delete failed', table, id, error); throw error; }
          }
        };
      }
    };
    return api;
  }

  return {
    collection,
    client,
    auth: client.auth,
    rpc: (fn, args) => client.rpc(fn, args)
  };
}
