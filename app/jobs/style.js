// 공고 화면 두 곳의 모양. 색은 사이트(app/site.js) 변수를 그대로 쓴다.
export const jobsCss = `
.jobs{max-width:920px;margin:0 auto;padding:28px 0 72px}
.jobs h1{font-size:28px;margin:0 0 6px;line-height:1.3}
.jobs h2{font-size:17px;margin:0 0 14px;letter-spacing:-.03em}
.jobs .sub{color:var(--ink-3);font-size:13.5px;margin:0 0 20px}
.jobs .box{background:var(--panel);border:1px solid var(--line);border-radius:18px;padding:20px;margin-bottom:14px;box-shadow:var(--shadow-s)}
.jobs .row{display:grid;grid-template-columns:64px 1fr;gap:10px;padding:10px 0;border-bottom:1px solid var(--line)}
.jobs .row:first-child{padding-top:0}
.jobs .row>b{font-size:13px;color:var(--ink-3);line-height:30px}
.jobs .chips{display:flex;flex-wrap:wrap;gap:4px}
.jobs button,.jobs select,.jobs input{font:inherit;font-size:14px;color:var(--ink);background:var(--panel);border:1px solid var(--line);border-radius:8px}
.jobs button{cursor:pointer}
.jobs .chips button{border-color:transparent;background:transparent;padding:4px 10px;line-height:20px;color:var(--ink-2)}
.jobs .chips button:hover{background:var(--soft)}
.jobs .chips button.on{background:var(--blue);border-color:var(--blue);color:#fff;font-weight:600}
.jobs .chips small{opacity:.55;margin-left:3px;font-size:12px}
.jobs .tools{display:flex;flex-wrap:wrap;gap:8px;padding-top:14px}
.jobs .tools select,.jobs .tools input{padding:9px 12px}
.jobs .tools input{flex:1;min-width:160px}
.jobs table.lessons{width:100%;border-collapse:collapse;font-size:13.5px}
.jobs table.lessons th,.jobs table.lessons td{text-align:left;padding:7px 8px;border-bottom:1px solid var(--line)}
.jobs table.lessons th{font-size:12.5px;color:var(--ink-3)}
.jobs .seg{display:flex;background:var(--soft);border-radius:10px;padding:3px}
.jobs .seg button{border:0;background:transparent;padding:5px 14px}
.jobs .seg button.on{background:var(--panel);box-shadow:var(--shadow-m);font-weight:600}
.jobs .count{display:flex;justify-content:space-between;align-items:center;font-size:14px;color:var(--ink-2);margin:22px 4px 10px}
.jobs .count button{border:0;background:transparent;color:var(--ink-3);font-size:13px}
.jobs .tiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:10px}
.jobs .tile{background:var(--soft);border-radius:12px;padding:12px 14px}
.jobs .tile span{display:block;font-size:12.5px;color:var(--ink-3)}
.jobs .tile b{font-size:18px;letter-spacing:-.02em}
.jobs .tile small{display:block;font-size:12px;color:var(--ink-3)}
.jobs .tile.none b{font-size:14px;font-weight:500;color:var(--ink-3)}
.jobs summary{cursor:pointer;font-weight:700}
.jobs details>summary+*{margin-top:14px}
.jobs .bars{display:grid;grid-template-columns:60px 1fr 92px;gap:6px 10px;align-items:center;font-size:13px;margin-top:14px}
.jobs .bars i{display:block;height:8px;border-radius:4px;background:var(--blue)}
.jobs ul{list-style:none;margin:0;padding:0}
.jobs .job{background:var(--panel);border:1px solid var(--line);border-radius:16px;padding:16px 18px;margin-bottom:10px}
.jobs .top{display:flex;align-items:center;gap:8px;font-size:13px;color:var(--ink-3);flex-wrap:wrap}
.jobs .top strong{color:var(--ink);font-size:14px}
.jobs .dday{margin-left:auto;background:var(--soft);border-radius:999px;padding:1px 10px;font-weight:600;color:var(--ink-2)}
.jobs .dday.soon{background:var(--accent);color:#fff}
.jobs .title{font-size:16.5px;font-weight:600;margin:6px 0 8px;line-height:1.45}
.jobs .tags{display:flex;flex-wrap:wrap;gap:4px;margin-bottom:10px}
.jobs .tags span{font-size:12px;background:var(--blue-soft);color:var(--blue-ink);border-radius:6px;padding:1px 7px}
.jobs .links{display:flex;flex-wrap:wrap;gap:6px}
.jobs .links a,.jobs .top a,.jobs .go{font-size:13px;text-decoration:none;border:1px solid var(--line);border-radius:8px;padding:4px 10px;color:var(--ink-2)}
.jobs .links a:hover{border-color:var(--ink-3)}
.jobs .links a.main{margin-left:auto;background:var(--primary);border-color:var(--primary);color:var(--on-primary);font-weight:600}
.jobs .more{width:100%;padding:12px}
.jobs .note{font-size:12.5px;color:var(--ink-3);margin:12px 0 0}
.jobs .line{display:flex;gap:10px;flex-wrap:wrap;padding:9px 0;border-top:1px solid var(--line);font-size:14px}
.jobs .line:first-of-type{border-top:0}
.jobs .line>b{min-width:96px}
.jobs a{color:var(--blue-ink)}
.jobs .warn{color:#b3261e;font-size:13px}
@media(max-width:600px){.jobs .row{grid-template-columns:1fr;gap:2px}.jobs .links a.main{margin-left:0}}
`
