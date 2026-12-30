// অধ্যায় ১-২: একই বেতন, প্রথম বছর। সময় lines.json থেকে, তাই ছবি-কণ্ঠ-শব্দ একসঙ্গে।
import { readFileSync } from 'node:fs';
import { createScene } from '../engine/scene.js';

const L = JSON.parse(readFileSync(new URL('../../lines.json', import.meta.url)));
const at = (i) => L[i][0], end = (i) => L[i][1];
export const DUR = end(L.length - 1) + 1.5;
const S = createScene({ id: 'part1', title: 'Same salary', duration: DUR, score: 'none' });
export const CUES = [];
const cue = (t, name, v = 0.6) => CUES.push([t, name, v]);

const AX = 560, BX = 1260, JX = 1470;
const st = (t, x, face, more = {}) => ({ t, p: 'stand', x, face, ...more });
const hold = { hF: [44, -26] };
// হাঁটা: ছোট ছোট ধাপে x বদলালে পা নিজে থেকে ওঠে
const walk = (t0, x0, x1, face, secs, more = {}) => {
  const n = Math.max(2, Math.round(secs / 0.3));
  return Array.from({ length: n + 1 }, (_, i) => {
    if (i && i < n + 1) cue(t0 + secs * i / n, 'foot' + (1 + i % 2), 0.25);
    return st(t0 + secs * i / n, x0 + (x1 - x0) * i / n, face, { e: 'lin', ...more });
  });
};
const laugh = (t, x, face) => [0, 1, 2, 3, 4, 5].map((i) => st(t + i * 0.22, x, face, { lean: i % 2 ? -12 : -4, tilt: i % 2 ? -18 : -8, hF: [20, -48], e: 'io' }));
const sad = { lean: 14, tilt: 24, hF: [8, -70], hB: [-8, -70] };

S.fighters({
  A: [
    st(0, AX, 1, hold), st(at(1) - 0.3, AX, 1, hold), st(at(1) + 0.4, AX, 1, sad), st(at(2) + 0.2, AX, 1, sad),
    st(at(3), AX, 1), st(at(4), AX, 1, hold), st(at(6), AX, 1, hold),
    ...walk(at(6) + 0.3, AX, 300, -1, 1.5), ...walk(at(6) + 2.2, 300, AX, 1, 1.5, hold),
    st(end(7), AX, 1, hold), st(end(8), AX, 1, hold), st(at(10) - 0.1, AX, 1),
    ...laugh(at(10), AX, 1), st(at(11) + 0.4, AX, 1),
    st(at(12), AX, 1), st(at(13), 620, -1, { hF: [50, -10] }), st(at(14), 620, -1, sad), st(at(15), 620, -1, hold),
    st(at(16), 620, -1), st(at(17), AX, -1, { hF: [30, 30], hB: [-30, 30] }), st(at(19), AX, -1), st(at(20), AX, -1, { hF: [30, 30], hB: [-30, 30] }),
    st(DUR, AX, -1),
  ],
  B: [
    st(0, BX, -1, hold), st(at(1) - 0.3, BX, -1, hold), st(at(1) + 0.4, BX, -1, { tilt: -10 }), st(at(3), BX, -1),
    st(at(4), BX, -1, hold), st(at(8), BX, -1, hold),
    ...walk(at(8) + 0.1, BX, 1390, 1, 1.0),
    st(at(9) + 0.6, 1390, 1, { hF: [60, -20] }), st(at(9) + 1.6, 1390, 1, { hF: [66, 4], e: 'io' }), st(at(10) - 0.2, 1390, 1),
    st(at(11), 1390, 1, { hF: [46, -10] }), st(at(11) + 0.8, 1390, 1, { hF: [62, -30] }), st(end(11) + 0.3, 1390, 1),
    st(at(15), 1390, -1), ...walk(at(15), 1390, 1180, -1, 1.0),
    st(at(15) + 1.6, 1180, -1, { hF: [34, -18] }), st(at(15) + 2.3, 1180, -1, { hF: [18, 6] }), st(at(15) + 3.0, 1180, -1, { hF: [30, -20] }),
    st(at(16) + 0.5, 1180, -1), st(at(17), 1180, 1), ...walk(at(17), 1180, 1390, 1, 1.0),
    st(at(20), 1390, 1, { hF: [40, -40] }), st(DUR, 1390, 1, { hF: [40, -40] }),
  ],
});

const cam = (t, x, y, z) => ({ t, x, y, z, e: 'io' });
const WIDE = [910, -185, 1.5], ONA = [560, -125, 2.3], ONB = [1340, -125, 2.3];
S.camera([
  cam(0, ...WIDE), cam(at(1), ...WIDE), cam(at(1) + 1.2, ...ONB), cam(at(1) + 2.6, ...ONB), cam(at(1) + 3.4, ...ONA), cam(at(2) + 0.8, ...WIDE),
  cam(at(6), ...WIDE), cam(at(6) + 1, 500, -140, 2.0), cam(at(8), ...ONB), cam(at(10) - 0.4, ...ONB), cam(at(10) + 0.3, ...ONA), cam(at(11), ...ONB),
  cam(at(12), ...ONA), cam(at(15) - 0.5, ...ONA), cam(at(15) + 0.3, ...ONB), cam(at(16) - 0.3, ...WIDE), cam(at(19), ...ONA), cam(at(20), ...ONB), cam(DUR, 1360, -115, 2.5),
]);

const rect = (c, x, y, w, h, fill, line = 4) => { c.beginPath(); c.roundRect(x, y, w, h, 10); c.fillStyle = fill; c.fill(); if (line) { c.lineWidth = line; c.strokeStyle = '#111'; c.stroke(); } };
const word = (c, s, x, y, size, col = '#111') => { c.font = `bold ${size}px sans-serif`; c.textAlign = 'center'; c.lineWidth = size / 6; c.strokeStyle = '#fff'; c.strokeText(s, x, y); c.fillStyle = col; c.fillText(s, x, y); };
const show = (t, a, b = DUR) => t >= a && t < b;
const coin = (c, x, y) => { c.beginPath(); c.arc(x, y, 9, 0, 7); c.fillStyle = '#ffc93c'; c.fill(); c.lineWidth = 2.5; c.strokeStyle = '#111'; c.stroke(); };

// মাস গণনা ও জার
const months = (t) => (t < at(9) + 1.6 ? 0 : t < at(16) ? 1 : Math.min(12, 2 + Math.floor((t - at(16)) / ((end(18) - at(16)) / 11))));
cue(at(9) + 1.6, 'coin', 0.8); for (let m = 2; m <= 12; m++) cue(at(16) + (m - 2) * (end(18) - at(16)) / 11, 'coin', 0.45);
for (let i of [6, 6.4]) cue(at(4) + (i - 6), 'paper1', 0.5);
[[at(6) + 1.9, 'bag'], [at(12) + 0.4, 'bag'], [at(12) + 1.8, 'bag'], [at(14) + 0.5, 'wallet'], [at(11) + 1.0, 'cane'], [at(1) + 3.0, 'breath']].forEach(([t, n]) => cue(t, n, 0.6));
cue(at(10) + 0.2, 'laugh', 0.45);

S.env({
  far(c, t) {
    rect(c, -600, -1200, 3200, 1900, '#3b3350', 0);
    rect(c, 190, -560, 720, 560, '#f6c9ac'); rect(c, 910, -560, 720, 560, '#bcd8ee'); rect(c, 190, 0, 1440, 90, '#a9764f');
    c.beginPath(); c.moveTo(150, -560); c.lineTo(910, -760); c.lineTo(1670, -560); c.closePath(); c.fillStyle = '#8a4b45'; c.fill(); c.lineWidth = 5; c.strokeStyle = '#111'; c.stroke();
    for (const x of [250, 1480]) { rect(c, x, -470, 110, 120, '#96cdec'); c.beginPath(); c.moveTo(x + 55, -470); c.lineTo(x + 55, -350); c.stroke(); }
    rect(c, JX - 60, -70, 120, 70, '#b07a50');   // জারের টেবিল
    if (show(t, at(9), DUR)) {
      const n = months(t);
      rect(c, JX - 45, -190, 90, 120, 'rgba(230,245,255,0.6)');
      for (let i = 0; i < n * 2; i++) coin(c, JX - 24 + (i % 3) * 24, -82 - Math.floor(i / 3) * 13);
      if (t > at(11) + 1) rect(c, JX - 38, -206, 76, 18, '#c0784a');
      word(c, `$${(n * 300).toLocaleString('en-US')}`, JX, -225, 34, '#1f7a3a');
    }
    // আরমানের কেনা জিনিস
    if (show(t, at(12) + 0.4)) for (const dx of [0, 46]) rect(c, 200 + dx, -30, 42, 30, '#e4523c');
    if (show(t, at(12) + 1.8)) { rect(c, 690, -250, 200, 130, '#1d2233'); rect(c, 702, -238, 176, 106, '#6fd3ff', 0); rect(c, 700, -70, 180, 70, '#b07a50'); }
    if (show(t, at(17))) [[210, -100, '#e8649a'], [215, -160, '#7a62c8'], [820, -40, '#4fb0a0'], [760, -30, '#f0be50']].forEach(([x, y, k]) => rect(c, x, y, 62, 50, k));
    if (show(t, at(15), at(16))) rect(c, 1060, -80, 90, 80, '#b07a50');
    if (show(t, at(1) + 1.2, at(2))) { rect(c, 910, -560, 720, 560, 'rgba(20,24,70,0.45)', 0); word(c, 'z  z  z', 1340, -300, 48, '#27408b'); }
  },
  over(c, t, E) {
    const A = E.st.A, B = E.st.B, hx = (f) => [f.hF[0], -f.hF[1]];
    if (show(t, 0, at(1))) for (const f of [A, B]) { const [x, y] = hx(f); rect(c, x - 30, y - 34, 60, 42, '#d6a86c'); }
    if (show(t, at(4), at(6))) for (const f of [A, B]) { const [x, y] = hx(f); rect(c, x - 30, y - 22, 60, 38, '#fff'); word(c, '$2,000', x, y - 36, 30, '#1f7a3a'); }
    if (show(t, at(6) + 1.8, at(10) - 0.1)) { const [x, y] = hx(A); rect(c, x - 11, y - 30, 22, 40, '#2a2f45'); word(c, '$90 / month', AX, -290, 36, '#b3261e'); }
    if (show(t, at(8) + 1.0, at(9))) { const [x, y] = hx(B); rect(c, x - 18, y - 36, 36, 46, 'rgba(230,245,255,0.8)'); }
    if (show(t, at(9) + 0.4, at(9) + 1.6)) { const k = (t - at(9) - 0.4) / 1.2; coin(c, hx(B)[0] + (JX - hx(B)[0]) * k, hx(B)[1] + (-180 - hx(B)[1]) * k - 60 * Math.sin(Math.PI * k)); }
    if (show(t, at(14), at(18) + 1)) { const [x, y] = hx(A); rect(c, x - 22, y - 14, 44, 28, '#e4a82c'); word(c, 'CREDIT', AX, -250, 34, '#b3261e'); }
    if (show(t, at(15) + 1.4, at(16))) { const [x, y] = hx(B); rect(c, x - 14, y - 10, 28, 18, '#f0d28a'); }
    word(c, 'ARMAN', A.hip[0], 45, 30, '#b3261e'); word(c, 'SAMI', B.hip[0], 45, 30, '#1b4f9c');
  },
});

export default S.build();
