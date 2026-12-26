import LoginLinks from './LoginLinks'

export const CONTACT_PHONE = '010-2704-0307'

export const css = `
:root{
  --font:'Pretendard Variable', Pretendard, -apple-system, BlinkMacSystemFont, 'Apple SD Gothic Neo', 'Malgun Gothic', system-ui, sans-serif;
  --bg:#F7F8FB; --panel:#FFFFFF; --soft:#F1F3F9; --line:#E4E8F1;
  --ink:#0F1729; --ink-2:#4A5568; --ink-3:#8A94A8;
  --blue:#2D5BFF; --blue-ink:#2449D6; --blue-soft:#EEF2FF; --blue-line:#D5DEFF; --hl:rgba(45,91,255,0.16);
  --accent:#FF6A3D;
  --primary:#0F1729; --on-primary:#FFFFFF;
  --dark:#0F1729; --dark-2:#1B2540; --on-dark:#FFFFFF; --on-dark-2:rgba(255,255,255,0.72);
  --shadow-s:0 1px 2px rgba(15,23,41,0.04);
  --shadow-m:0 1px 2px rgba(15,23,41,0.04), 0 14px 32px -16px rgba(15,23,41,0.16);
}
@media (prefers-color-scheme: dark){
  :root{
    --bg:#0A0F1E; --panel:#111A30; --soft:#16203A; --line:#222D48;
    --ink:#EEF1F8; --ink-2:#A9B3C8; --ink-3:#6F7A93;
    --blue:#7F9CFF; --blue-ink:#9DB3FF; --blue-soft:#161F3D; --blue-line:#2A3866; --hl:rgba(127,156,255,0.22);
    --accent:#FF8659;
    --primary:#EEF1F8; --on-primary:#0A0F1E;
    --dark:#16203A; --dark-2:#1D2A4A; --on-dark:#FFFFFF; --on-dark-2:rgba(255,255,255,0.72);
    --shadow-s:none;
    --shadow-m:0 14px 32px -16px rgba(0,0,0,0.6);
  }
}
*{box-sizing:border-box;}
button, input, summary{font-family:inherit;}
html{scroll-behavior:smooth; scroll-padding-top:76px;}
body{
  margin:0; background:var(--bg); color:var(--ink);
  font-family:var(--font); font-size:16px; line-height:1.7; letter-spacing:-0.012em;
  word-break:keep-all; overflow-wrap:break-word;
  -webkit-font-smoothing:antialiased; -moz-osx-font-smoothing:grayscale; text-rendering:optimizeLegibility;
}
a{color:inherit;}
.wrap{max-width:1080px; margin:0 auto; padding:0 24px;}
@media (max-width:520px){ .wrap{padding:0 16px;} }

.topbar{position:sticky; top:0; z-index:50; background:color-mix(in srgb, var(--bg) 82%, transparent); backdrop-filter:saturate(180%) blur(14px); -webkit-backdrop-filter:saturate(180%) blur(14px); border-bottom:1px solid transparent;}
.nav{display:flex; align-items:center; gap:24px; height:64px;}
.brand{display:inline-flex; align-items:center; gap:10px; font-weight:800; font-size:19px; letter-spacing:-0.04em; text-decoration:none; white-space:nowrap;}
.logo{flex:none; width:32px; height:32px; border-radius:10px; display:block;}
.brand-name{display:flex; flex-direction:column; align-items:center; line-height:1.15;}
.brand-name small{font-size:11px; font-weight:700; letter-spacing:0.34em; text-indent:0.34em; color:#B98200;}
.headlogo{flex:none; width:42px; height:37px; display:block; transform:scaleX(-1);}
@media (prefers-color-scheme: dark){ .brand-name small{color:#F2B705;} }
.nav-links{display:flex; gap:4px; margin-left:8px;}
.nav-links a{font-size:14.5px; font-weight:500; color:var(--ink-2); text-decoration:none; padding:8px 12px; border-radius:8px;}
.nav-links a:hover{color:var(--ink); background:var(--soft);}
.nav-actions{display:flex; gap:8px; margin-left:auto;}
@media (max-width:860px){ .nav-links{display:none;} }
@media (max-width:520px){ .brand{font-size:16.5px; gap:8px;} .logo{width:28px; height:28px;} .nav{gap:10px;} .headlogo{width:34px; height:30px;} .brand-name small{font-size:10px;} }

.btn{
  display:inline-flex; align-items:center; justify-content:center; text-decoration:none; font-weight:600; font-size:14px; line-height:1; white-space:nowrap;
  padding:11px 16px; border-radius:999px; border:1px solid var(--line); background:var(--panel); color:var(--ink);
  transition:background .15s ease, border-color .15s ease, transform .15s ease;
}
.btn:hover{border-color:var(--ink-3);}
.btn.primary{background:var(--primary); border-color:var(--primary); color:var(--on-primary);}
.btn.primary:hover{opacity:0.9;}
.btn.big{font-size:15.5px; padding:16px 26px;}
.btn:focus-visible{outline:2px solid var(--blue); outline-offset:3px;}
@media (max-width:520px){ .nav-actions .btn{padding:9px 12px; font-size:13px;} }

.hero{
  position:relative; margin:12px 0 0; padding:72px 48px 76px; border-radius:32px; overflow:hidden;
  border:1px solid var(--line); background:var(--panel);
  background-image:
    radial-gradient(60% 80% at 100% 0%, var(--blue-soft) 0%, transparent 70%),
    radial-gradient(40% 60% at 0% 100%, var(--blue-soft) 0%, transparent 70%);
}
.hero::before{
  content:""; position:absolute; inset:0; opacity:0.5; pointer-events:none;
  background-image:radial-gradient(var(--blue-line) 1px, transparent 1.2px); background-size:22px 22px;
  -webkit-mask-image:linear-gradient(115deg, transparent 30%, #000 100%); mask-image:linear-gradient(115deg, transparent 30%, #000 100%);
}
.hero-inner{position:relative; z-index:1; max-width:600px;}
.kicker{display:inline-flex; align-items:center; gap:8px; font-size:13px; font-weight:600; color:var(--blue-ink); background:var(--blue-soft); border:1px solid var(--blue-line); padding:6px 14px 6px 10px; border-radius:999px; letter-spacing:-0.01em;}
.kicker::before{content:""; width:7px; height:7px; border-radius:50%; background:var(--accent);}
h1{font-size:clamp(26px, 4.1vw, 42px); line-height:1.42; margin:22px 0 20px; letter-spacing:-0.042em; font-weight:700; word-break:keep-all; text-wrap:balance;}
h1 em{font-style:normal; color:var(--blue-ink); background:linear-gradient(transparent 64%, var(--hl) 64%); padding:0 2px; border-radius:2px;}
.lead{font-size:clamp(16px, 1.9vw, 18px); color:var(--ink-2); margin:0 0 34px; max-width:520px; text-wrap:pretty;}
/* 첫 화면 큰 제목 4문장이 5초씩 번갈아 나온다. 높이는 가장 긴 문장에 맞춰 고정 */
.roll{display:grid;}
.roll > span{grid-area:1 / 1; opacity:0; animation:roll 30s infinite;}
.roll > span:nth-child(2){animation-delay:5s;}
.roll > span:nth-child(3){animation-delay:10s;}
.roll > span:nth-child(4){animation-delay:15s;}
.roll > span:nth-child(5){animation-delay:20s;}
.roll > span:nth-child(6){animation-delay:25s;}
@keyframes roll{0%{opacity:0; transform:translateY(16px);} 2%,15.3%{opacity:1; transform:none;} 17.3%,100%{opacity:0; transform:translateY(-16px);}}
.roll-dots{display:flex; gap:8px; margin:0 0 20px;}
.roll-dots i{width:8px; height:8px; border-radius:4px; background:var(--line); animation:rolldot 30s infinite;}
.roll-dots i:nth-child(2){animation-delay:5s;}
.roll-dots i:nth-child(3){animation-delay:10s;}
.roll-dots i:nth-child(4){animation-delay:15s;}
.roll-dots i:nth-child(5){animation-delay:20s;}
.roll-dots i:nth-child(6){animation-delay:25s;}
@keyframes rolldot{0%,16.6%{width:24px; background:var(--blue-ink);} 16.7%,100%{width:8px; background:var(--line);}}
@media (prefers-reduced-motion: reduce){ .roll > span{animation:none;} .roll > span:first-child{opacity:1;} .roll-dots{display:none;} }
.hero-cta{display:flex; gap:10px; flex-wrap:wrap;}
.hero-art{position:absolute; right:32px; bottom:28px; width:min(38%, 380px); z-index:1; display:grid;}
.hero-art svg{grid-area:1 / 1; width:100%; opacity:0; animation:art 24s var(--d) infinite;}
@keyframes art{0%{opacity:0;} 2%,15%{opacity:1;} 17%,100%{opacity:0;}}
.hero-art .move{animation:24s var(--d) infinite both ease-out;}
.hero-art .fly-rocket{animation-name:fly-rocket;}
.hero-art .fly-plane{animation-name:fly-plane;}
.hero-art .drop-block{animation-name:drop-block;}
.hero-art .bob{animation-name:bob;}
.hero-art .rise{animation-name:rise;}
@keyframes fly-rocket{0%{transform:translate(-50px,50px);} 17%,100%{transform:translate(40px,-34px);}}
@keyframes fly-plane{0%{transform:translate(-110px,34px);} 17%,100%{transform:translate(50px,-22px);}}
@keyframes drop-block{0%{transform:translateY(-90px);} 8%,100%{transform:none;}}
@keyframes bob{0%,6%,12%,100%{transform:none;} 3%,9%,15%{transform:translateY(-10px);}}
@keyframes rise{0%{transform:translateY(26px);} 17%,100%{transform:translateY(-14px);}}
@media (prefers-reduced-motion: reduce){ .hero-art svg, .hero-art .move{animation:none;} .hero-art svg:first-child{opacity:1;} }
@media (max-width:1100px){ .hero-art{display:none;} .hero-inner{max-width:680px;} }
@media (max-width:760px){ .hero{padding:44px 22px 48px; border-radius:24px;} .btn.big{padding:14px 22px;} }

.summary{
  margin:16px 0 0; padding:34px 40px; border-radius:28px; background:var(--blue-soft);
  border:1px solid var(--blue-line); font-size:clamp(18px, 2.5vw, 24px); line-height:1.6; font-weight:600; letter-spacing:-0.035em; text-wrap:balance;
}
.summary em{font-style:normal; color:var(--blue-ink); background:linear-gradient(transparent 64%, var(--hl) 64%);}
@media (max-width:760px){ .summary{padding:24px 22px; border-radius:22px;} }

section{padding:104px 0 0; counter-increment:sec;}
@media (max-width:760px){ section{padding-top:72px;} }
body{counter-reset:sec;}
section > .eyebrow{display:flex; align-items:center; gap:10px; font-size:13.5px; font-weight:600; color:var(--blue-ink); letter-spacing:-0.01em; margin:0 0 14px;}
section > .eyebrow::before{content:counter(sec, decimal-leading-zero); font-variant-numeric:tabular-nums; font-weight:700; color:var(--ink-3); padding-right:10px; border-right:1px solid var(--line);}
h2{font-size:clamp(25px, 3.5vw, 36px); line-height:1.32; margin:0 0 16px; letter-spacing:-0.045em; font-weight:700; text-wrap:balance; max-width:760px;}
.section-lead{color:var(--ink-2); font-size:17px; margin:0 0 40px; max-width:700px; text-wrap:pretty;}
.section-lead b{color:var(--ink); font-weight:600;}
@media (max-width:760px){ .section-lead{font-size:16px; margin-bottom:28px;} }
section.plain > h2{margin-bottom:28px;}

.card{background:var(--panel); border:1px solid var(--line); border-radius:24px; padding:30px; box-shadow:var(--shadow-s);}
.card h3{margin:0 0 8px; font-size:20px; letter-spacing:-0.035em; font-weight:700;}
.card p{margin:0; color:var(--ink-2);}
.card .eyebrow{font-size:12.5px; font-weight:600; color:var(--ink-3); margin:0 0 10px; letter-spacing:0;}

.compare{display:grid; grid-template-columns:1fr 1fr; gap:16px;}
/* 태블릿은 좌우로, 휴대폰만 위아래(사용자 2026-12-01) */
@media (max-width:520px){ .compare{grid-template-columns:1fr;} }
.col{background:var(--panel); border:1px solid var(--line); border-radius:24px; padding:32px;}
.col.hl{background:var(--dark); border-color:var(--dark); color:var(--on-dark); box-shadow:var(--shadow-m);}
.col h3{margin:0 0 20px; font-size:14px; font-weight:600; color:var(--ink-3); letter-spacing:0;}
.col.hl h3{color:var(--on-dark-2);}
.col ul{list-style:none; margin:0; padding:0; display:grid; gap:0;}
.col li{display:flex; gap:12px; align-items:flex-start; color:var(--ink-2); font-size:16.5px; padding:14px 0; border-top:1px solid var(--line);}
.col li:first-child{border-top:0; padding-top:0;}
.col li::before{content:"–"; color:var(--ink-3); font-weight:600;}
.col.hl li{color:var(--on-dark); font-weight:500; border-top-color:rgba(255,255,255,0.12);}
.col.hl li::before{content:"✓"; color:#8FB0FF; font-weight:700;}
@media (max-width:760px){ .col{padding:18px 14px;} .col li{font-size:14px; gap:8px; padding:11px 0;} .compare{gap:10px;} }
@media (max-width:520px){ .col{padding:24px;} }

.steps{display:grid; grid-template-columns:repeat(4, 1fr); gap:16px; counter-reset:step;}
@media (max-width:960px){ .steps{grid-template-columns:repeat(2, 1fr);} }
@media (max-width:560px){ .steps{grid-template-columns:1fr;} }
@media (min-width:720px){ .steps.three{grid-template-columns:repeat(3, 1fr);} }
.step{background:var(--panel); border:1px solid var(--line); border-radius:24px; padding:28px; position:relative;}
.step::before{
  counter-increment:step; content:counter(step, decimal-leading-zero);
  display:block; font-size:14px; font-weight:700; color:var(--blue-ink); font-variant-numeric:tabular-nums;
  margin-bottom:38px; letter-spacing:0.02em;
}
.step::after{content:""; position:absolute; left:28px; top:52px; width:28px; height:3px; border-radius:2px; background:var(--accent);}
.step h3{margin:0 0 10px; font-size:19px; letter-spacing:-0.035em; font-weight:700;}
.step p{margin:0; color:var(--ink-2); font-size:15.5px;}

.scamper{display:grid; grid-template-columns:repeat(auto-fit, minmax(310px, 1fr)); gap:14px;}
.sc{background:var(--panel); border:1px solid var(--line); border-radius:22px; padding:22px; display:flex; gap:18px; align-items:flex-start;}
.sc b{
  flex:none; width:52px; height:52px; border-radius:16px; display:grid; place-items:center;
  font-weight:800; font-size:24px; background:var(--blue-soft); color:var(--blue-ink); border:1px solid var(--blue-line);
  letter-spacing:0;
}
.sc h3{margin:0; font-size:18px; letter-spacing:-0.035em; font-weight:700;}
.sc small{display:block; color:var(--ink-3); font-size:12.5px; margin:1px 0 8px; letter-spacing:0;}
.sc p{margin:0 0 12px; color:var(--ink-2); font-size:15px; line-height:1.6;}
.sc .ex{margin:0; display:inline-block; font-size:13.5px; font-weight:500; color:var(--ink); background:var(--soft); border-radius:8px; padding:6px 11px; line-height:1.5;}

.addsub{display:grid; grid-template-columns:1fr 1fr; gap:16px; margin-top:16px;}
@media (max-width:760px){ .addsub{grid-template-columns:1fr;} }
.addsub .card ul{list-style:none; margin:18px 0 0; padding:0; display:flex; flex-wrap:wrap; gap:8px;}
.addsub .card li{font-size:14px; font-weight:500; background:var(--soft); color:var(--ink); border-radius:999px; padding:8px 14px; line-height:1.4;}

.methods{display:grid; grid-template-columns:repeat(auto-fit, minmax(320px, 1fr)); gap:16px; counter-reset:m;}
.method{background:var(--panel); border:1px solid var(--line); border-radius:24px; padding:28px; display:grid; grid-template-columns:auto 1fr; column-gap:18px;}
.method::before{counter-increment:m; content:counter(m); grid-row:1 / span 2; width:34px; height:34px; border-radius:50%; display:grid; place-items:center; font-weight:700; font-size:14px; background:var(--blue-soft); color:var(--blue-ink); border:1px solid var(--blue-line);}
.method h3{margin:4px 0 8px; font-size:18.5px; letter-spacing:-0.035em; font-weight:700;}
.method p{margin:0; color:var(--ink-2); font-size:15.5px;}

.tabs-wrap{display:block;}
.tablist{display:flex; gap:2px; padding:5px; width:fit-content; max-width:100%; overflow-x:auto; background:var(--soft); border:1px solid var(--line); border-radius:999px; scrollbar-width:none; -webkit-overflow-scrolling:touch;}
.tablist::-webkit-scrollbar{display:none;}
.tab{
  flex:none; cursor:pointer; font:inherit; font-weight:600; font-size:15px; letter-spacing:-0.02em; padding:10px 20px;
  border-radius:999px; border:0; background:transparent; color:var(--ink-2);
  transition:background .15s ease, color .15s ease, box-shadow .15s ease;
}
.tab:hover{color:var(--ink);}
.tab.on{background:var(--panel); color:var(--ink); box-shadow:0 1px 2px rgba(15,23,41,0.10), 0 0 0 1px var(--line);}
.tab:focus-visible{outline:2px solid var(--blue); outline-offset:2px;}
.tabpanel{
  margin-top:18px; min-height:170px; padding:36px; border-radius:28px; display:flex; align-items:center;
  background:var(--panel); border:1px solid var(--line); box-shadow:var(--shadow-m);
  animation:tabin .3s ease;
}
.tabpanel.block{display:block; padding:40px;}
@keyframes tabin{from{opacity:0; transform:translateY(8px);} to{opacity:1; transform:none;}}
@media (prefers-reduced-motion: reduce){ .tabpanel{animation:none;} html{scroll-behavior:auto;} }
@media (max-width:760px){ .tabpanel, .tabpanel.block{padding:24px 20px; border-radius:22px;} }
.bigchips{display:flex; flex-wrap:wrap; gap:12px;}
.bigchip{background:var(--blue-soft); color:var(--blue-ink); border:1px solid var(--blue-line); border-radius:999px; padding:14px 30px; font-weight:700; font-size:clamp(18px, 2.6vw, 24px); letter-spacing:-0.035em;}
.stats{display:grid; grid-template-columns:repeat(auto-fit, minmax(200px, 1fr)); gap:14px; width:100%;}
.stat{background:var(--soft); border-radius:20px; padding:24px;}
.stat-label{font-size:13.5px; font-weight:600; color:var(--ink-3); margin-bottom:8px; letter-spacing:0;}
.stat-value{font-size:clamp(22px, 3vw, 28px); font-weight:700; line-height:1.3; letter-spacing:-0.04em;}

.subject-panel h3{margin:0 0 8px; font-size:clamp(24px, 3.4vw, 32px); letter-spacing:-0.045em; font-weight:700;}
.subject-desc{margin:0; color:var(--ink-2); font-size:17px;}
.topic-list{list-style:none; margin:28px 0 0; padding:0; display:grid; grid-template-columns:repeat(auto-fit, minmax(280px, 1fr)); gap:12px;}
.topic-list li{position:relative; background:var(--soft); border-radius:18px; padding:18px 18px 18px 54px; font-size:15.5px; line-height:1.6;}
.topic-list li::before{content:"✓"; position:absolute; left:18px; top:18px; width:24px; height:24px; border-radius:50%; display:grid; place-items:center; background:var(--blue); color:#fff; font-size:12px; font-weight:800; line-height:1;}
.subject-feature{
  margin-top:26px; padding:32px; border-radius:24px; color:var(--on-dark); position:relative; overflow:hidden;
  background:radial-gradient(70% 120% at 100% 0%, rgba(45,91,255,0.5) 0%, transparent 65%), var(--dark);
}
.subject-feature h4{margin:0 0 14px; font-size:20px; letter-spacing:-0.035em; font-weight:700; color:var(--on-dark);}
.subject-feature p{margin:0 0 10px; color:var(--on-dark-2); font-size:16px;}
.subject-feature ul{list-style:none; margin:20px 0 0; padding:0; display:flex; flex-wrap:wrap; gap:8px;}
.subject-feature li{background:rgba(255,255,255,0.1); border:1px solid rgba(255,255,255,0.14); border-radius:999px; padding:8px 15px; font-size:14px; font-weight:500;}
@media (max-width:760px){ .subject-feature{padding:24px 20px;} }

.faq{border-top:1px solid var(--line); max-width:820px;}
.faq details{border-bottom:1px solid var(--line);}
.faq summary{
  cursor:pointer; list-style:none; position:relative; padding:24px 44px 24px 0;
  font-weight:600; font-size:17.5px; line-height:1.5; letter-spacing:-0.03em;
}
.faq summary::-webkit-details-marker{display:none;}
.faq summary::after{
  content:""; position:absolute; right:4px; top:50%; width:10px; height:10px; margin-top:-8px;
  border-right:2px solid var(--ink-3); border-bottom:2px solid var(--ink-3); transform:rotate(45deg); transition:transform .2s ease, border-color .2s ease;
}
.faq details[open] summary::after{transform:rotate(-135deg); margin-top:-3px; border-color:var(--blue);}
.faq summary:hover{color:var(--blue-ink);}
.faq summary:focus-visible{outline:2px solid var(--blue); outline-offset:2px; border-radius:6px;}
.faq .ans{margin:0; padding:0 44px 26px 0; color:var(--ink-2); font-size:16.5px; text-wrap:pretty;}
.faq .ans a{color:var(--blue-ink); font-weight:700; text-decoration:none;}
.faq .ans a:hover{text-decoration:underline;}
footer a{color:inherit;}

.cta{
  margin:112px 0 0; padding:72px 32px; border-radius:36px; text-align:center; color:var(--on-dark); position:relative; overflow:hidden;
  background:radial-gradient(55% 90% at 50% 0%, rgba(45,91,255,0.55) 0%, transparent 70%), var(--dark);
}
.cta h2{color:var(--on-dark); margin:0 auto 12px; text-align:center;}
.cta p{margin:0 0 30px; color:var(--on-dark-2); font-size:17px;}
.cta .btn{border-color:transparent;}
.cta .btn.primary{background:#fff; color:#0F1729;}
.cta .btn:not(.primary){background:rgba(255,255,255,0.12); color:#fff; border:1px solid rgba(255,255,255,0.22);}
.cta-actions{display:flex; gap:10px; justify-content:center; flex-wrap:wrap;}
@media (max-width:760px){ .cta{margin-top:80px; padding:48px 22px; border-radius:26px;} }
footer{padding:40px 0 56px; text-align:center; color:var(--ink-3); font-size:13.5px; letter-spacing:0;}
/* 태블릿·휴대폰: 버리는 여백을 줄인다(사용자 2026-12-01) */
@media (max-width:1366px){
  .hero{padding:32px 28px 36px;}
  h1{margin:14px 0 12px; line-height:1.34;}
  .lead{margin-bottom:20px;}
  .roll-dots{margin-bottom:14px;}
  .summary{padding:20px 24px;}
  section{padding-top:44px;}
  section > .eyebrow{margin-bottom:8px;}
  h2{margin-bottom:10px;}
  .section-lead{margin-bottom:18px; max-width:none;}
  section.plain > h2{margin-bottom:16px;}
  .card, .step, .method{padding:20px;}
  .step::before{margin-bottom:20px;}
  .step::after{left:20px; top:44px;}
  .tabpanel, .tabpanel.block{padding:20px; min-height:0; margin-top:12px;}
  .stat{padding:16px;}
  .topic-list{margin-top:16px;}
  .subject-feature{margin-top:16px; padding:20px;}
  .faq summary{padding-top:15px; padding-bottom:15px;}
  .cta{margin-top:48px; padding:36px 22px;}
  footer{padding:24px 0 32px;}
  body #faq > h2{margin-bottom:16px;}
}
@media (min-width:761px) and (max-width:1366px){ .col{padding:20px 22px;} .col h3{margin-bottom:12px;} .col li{padding:10px 0;} }
@media (min-width:521px) and (max-width:760px){ .col h3{margin-bottom:10px;} }
footer a{font-weight:600; color:var(--ink-2); text-decoration:none;}
footer a:hover{text-decoration:underline;}
#faq > h2{margin-bottom:36px;}
.region-pick{display:flex; align-items:center; gap:10px; margin:24px 0 20px; font-weight:600;}
.region-pick select{font:inherit; padding:10px 14px; border-radius:12px; border:1px solid var(--line); background:var(--panel); color:var(--ink);}
.teacher-list{display:grid; grid-template-columns:repeat(auto-fill, minmax(280px, 1fr)); gap:16px; align-items:start;}
.teacher-intro{white-space:pre-line; margin-top:16px !important;}
.teacher-more summary{cursor:pointer; list-style:none; margin-top:14px; padding-top:12px; border-top:1px solid var(--line); text-align:center; font-size:14px; font-weight:700; color:var(--blue-ink);}
.teacher-more summary::-webkit-details-marker{display:none;}
.teacher-more summary::after{content:"자세히 보기 ▾";}
.teacher-more[open] summary::after{content:"접기 ▴";}
.teacher-top{display:flex; align-items:center; gap:18px; margin-bottom:16px;}
.teacher-photo{display:block; width:96px; height:96px; border-radius:50%; object-fit:cover; background:var(--soft);}
.teacher-icon{width:34px; height:34px; border-radius:50%; background:var(--soft); padding:3px;}
.teacher-badges{display:flex; flex-wrap:wrap; gap:8px 6px; list-style:none; padding:0; margin:0; flex:1; min-width:0;}
.teacher-badges li{display:flex; flex-direction:column; align-items:center; gap:2px; min-width:34px; font-size:11.5px; font-weight:700; color:var(--ink-2); white-space:nowrap;}
.teacher-list dl{display:grid; grid-template-columns:auto 1fr; gap:6px 14px; margin:18px 0 0; font-size:15px;}
.teacher-list dt{color:var(--ink-3); font-weight:600;}
.teacher-list dd{margin:0;}
.teacher-active{margin:10px 0 0;padding:8px 10px;border:1px solid #067647;border-radius:10px;color:#067647;font-size:13px;line-height:1.5}
.teacher-ask{display:block; margin-top:18px; padding:12px; text-align:center; font-size:14.5px; font-weight:700; color:var(--blue-ink); background:var(--blue-soft); border:1px solid var(--blue-line); border-radius:12px; text-decoration:none;}
`

function Logo() {
  return (
    <svg className="logo" viewBox="0 0 32 32" aria-hidden="true">
      <rect width="32" height="32" rx="10" fill="#2D5BFF" />
      <path d="M6 10 L20 15" stroke="#fff" strokeWidth="2.6" strokeLinecap="round" />
      <path d="M12 23 L26 19" stroke="#fff" strokeOpacity="0.7" strokeWidth="2.6" strokeLinecap="round" />
      <circle cx="9" cy="6.5" r="3" fill="#FF6A3D" />
    </svg>
  )
}

function HeadLogo() {
  return (
    <svg className="headlogo" viewBox="140 0 390 345" fill="none" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
      <path d="M262 332 L262 296 C214 270 190 224 190 172 C190 94 254 42 336 42 C420 42 474 98 474 168 C474 180 480 192 494 214 C500 224 496 230 482 232 L474 233 C474 244 478 250 470 256 C478 262 472 270 466 273 C470 296 454 308 428 305 L404 302 L404 332" stroke="currentColor" strokeWidth="20" />
      <path d="M262 184 C236 180 228 152 244 136 C236 112 258 92 282 96 C290 76 322 70 338 86 C358 72 390 82 392 104 C418 106 430 132 416 150 C428 174 408 196 384 190 C374 208 346 210 332 196 C316 212 284 208 280 190 C274 192 268 190 262 184 Z" fill="#FFF3B0" stroke="#F2B705" strokeWidth="13" />
      <g stroke="#F2B705" strokeWidth="12">
        <path d="M332 90 C320 108 344 120 330 138 C318 154 340 168 332 192" />
        <path d="M264 142 C282 130 298 142 292 158" />
        <path d="M360 110 C372 122 362 138 380 144" />
      </g>
      <path d="M332 24 L332 8 M222 62 L208 48 M442 62 L456 48 M172 146 L152 146 M494 140 L514 140" stroke="#F2B705" strokeWidth="18" />
    </svg>
  )
}

export function SiteHeader({ homeOnly }) {
  return (
    <header className="topbar">
      <div className="wrap nav">
        <a className="brand" href="/">
          <Logo />
          <span className="brand-name"><small>Brain Think</small>발명융합과학교실</span>
          <HeadLogo />
        </a>
        <nav className="nav-links" aria-label="페이지 안내">
          {homeOnly ? <a href="/">홈</a> : (<>
          <a href="/#how">수업 방식</a>
          <a href="/#subjects">수업 과목</a>
          <a href="/#ops">수업 운영</a>
          <a href="/teachers">인증선생님</a>
          <a href="/jobs">강사 공고</a>
          <a href="/#faq">자주 묻는 질문</a>
          </>)}
        </nav>
        <div className="nav-actions">
          <LoginLinks variant="nav" />
        </div>
      </div>
    </header>
  )
}

export function SiteFooter() {
  return (
    <footer>
      <div>발명융합과학교실</div>
      <div style={{ marginTop: 4 }}>
        기관 수업 문의 <a href={'tel:' + CONTACT_PHONE.replace(/-/g, '')}>{CONTACT_PHONE}</a>
      </div>
    </footer>
  )
}
