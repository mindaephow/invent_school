// 발소리·점프 효과음을 코드로 만들어 1번(HTML)·4번(영상)에 붙인다: node compare/model_test/sfx.mjs
import fs from "node:fs";
import assert from "node:assert";
import { execSync } from "node:child_process";
const R = 22050, D = "compare/model_test/";
const tone = (buf, at, dur, f0, f1, vol, noise = 0) => {
  let ph = 0;
  for (let i = 0; i < dur * R; i++) {
    const k = i / (dur * R), n = Math.round(at * R) + i;
    ph += (2 * Math.PI * (f0 + (f1 - f0) * k)) / R;
    if (n < buf.length) buf[n] += vol * Math.exp(-4 * k) * ((1 - noise) * Math.sin(ph) + noise * (((i * 7919) % 101) / 50 - 1));
  }
};
const wav = (name, { steps, jumps, lands }) => {
  const b = new Float32Array(15 * R);
  steps.forEach((t) => tone(b, t, 0.09, 170, 70, 0.55, 0.25));
  jumps.forEach((t) => tone(b, t, 0.3, 260, 900, 0.35));
  lands.forEach((t) => tone(b, t, 0.16, 130, 50, 0.8, 0.2));
  const h = Buffer.alloc(44 + b.length * 2);
  h.write("RIFF"); h.writeUInt32LE(36 + b.length * 2, 4); h.write("WAVEfmt ", 8); h.writeUInt32LE(16, 16);
  h.writeUInt16LE(1, 20); h.writeUInt16LE(1, 22); h.writeUInt32LE(R, 24); h.writeUInt32LE(R * 2, 28);
  h.writeUInt16LE(2, 32); h.writeUInt16LE(16, 34); h.write("data", 36); h.writeUInt32LE(b.length * 2, 40);
  b.forEach((v, i) => h.writeInt16LE(Math.round(Math.max(-1, Math.min(1, v)) * 32767), 44 + i * 2));
  assert(b.some((v) => v !== 0));
  fs.writeFileSync(D + name, h);
};
const seq = (a, step, n) => Array.from({ length: n }, (_, i) => a + i * step);
// 1번: 걷기 ph=t*9, 달리기 ph=(t-11)*19 에서 발이 닿는 순간
wav("sfx1.wav", {
  steps: [...seq(Math.PI / 18, Math.PI / 9, 8), ...seq(11 + Math.PI / 38, Math.PI / 19, 12)],
  jumps: [6.02, 13.2, 14.2], lands: [6.45, 13.8, 14.8],
});
// 4번: gait 간격 0.3(걷기)·0.16(달리기)
wav("sfx4.wav", {
  steps: [...seq(0.3, 0.3, 10), ...seq(11.16, 0.16, 6), ...seq(12.12, 0.16, 6)],
  jumps: [6.02, 13.18, 14.16], lands: [6.44, 13.8, 14.78],
});
execSync(`npx remotion ffmpeg -y -v error -i ${D}montage.mp4 -i ${D}sfx4.wav -map 0:v -map 1:a -c:v copy -c:a aac -shortest ${D}montage_sfx.mp4`, { stdio: "inherit" });

let h = fs.readFileSync(D + "index.html", "utf8");
const data = (f, m) => `data:${m};base64,` + fs.readFileSync(D + f).toString("base64");
const btn = (js) => `<button onclick="${js}">🔊 효과음과 함께 처음부터 보기</button>`;
const videos = h.match(/<video [^>]*><\/video>/g);
assert(videos.length === 2 && h.includes("</iframe>"));
h = h.replace(videos[1], videos[1].replace("<video ", '<video id="v4" ').replace(/src="[^"]*"/, () => `src="${data("montage_sfx.mp4", "video/mp4")}"`)
  + btn("var v=document.getElementById('v4');document.getElementById('a1').pause();v.muted=false;v.currentTime=0;v.play()"));
h = h.replace("</iframe>", () => `</iframe><audio id="a1" loop src="${data("sfx1.wav", "audio/wav")}"></audio>`
  + btn("var f=this.parentNode.querySelector('iframe'),a=document.getElementById('a1');document.getElementById('v4').muted=true;a.pause();f.onload=function(){a.currentTime=0;a.play();f.onload=null};f.srcdoc=f.srcdoc"));
h = h.replace("음성은 아직 없음.", "음성은 아직 없음. 1·4번에는 발소리와 점프 효과음을 넣음.");
fs.writeFileSync(D + "index.html", h);
