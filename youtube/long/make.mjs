// রেন্ডার: ইঞ্জিনের ফ্রেম + নিচে বর্ণনার লেখা -> out/video.mp4 (শব্দ out/mix.wav)। --sheet হলে শুধু নমুনা ফ্রেম।
import { createCanvas } from '@napi-rs/canvas';
import { spawn } from 'node:child_process';
import { writeFileSync, readFileSync } from 'node:fs';
import { setCanvasFactory } from './src/film.js';
import scene, { DUR, CUES } from './src/scenes/part1.js';

setCanvasFactory((w, h) => createCanvas(w, h));
const L = JSON.parse(readFileSync('lines.json')), W = 1920, H = 1080, FPS = 30;
const cv = createCanvas(W, H), c = cv.getContext('2d');
writeFileSync('out/cues.json', JSON.stringify({ dur: DUR, cues: CUES }));
function draw(t) {
  scene.draw(c, t, {});
  // অধ্যায়ের শিরোনাম পর্দার স্থানাঙ্কে, যেন ক্যামেরা যেখানেই থাকুক দেখা যায়
  const title = t >= L[2][0] && t < L[2][1] + 0.6 ? '5 YEARS EARLIER' : t >= L[12][0] && t < L[17][0] ? 'YEAR 1' : '';
  if (title) { c.setTransform(1, 0, 0, 1, 0, 0); c.font = 'bold 84px sans-serif'; c.textAlign = 'center'; c.lineWidth = 14; c.strokeStyle = '#fff'; c.strokeText(title, W / 2, 120); c.fillStyle = '#d98b00'; c.fillText(title, W / 2, 120); }
  const line = L.find((l) => t >= l[0] - 0.1 && t < l[1] + 0.25);
  if (!line) return;
  c.setTransform(1, 0, 0, 1, 0, 0); c.font = 'bold 38px sans-serif'; c.textAlign = 'center';
  const rows = [''];
  for (const w of line[2].split(' ')) { const n = (rows.at(-1) + ' ' + w).trim(); if (c.measureText(n).width > 1780) rows.push(w); else rows[rows.length - 1] = n; }
  c.fillStyle = 'rgba(0,0,0,0.72)'; c.fillRect(40, H - 45 - rows.length * 48, 1840, rows.length * 48 + 24);
  c.fillStyle = '#fff'; rows.forEach((r, i) => c.fillText(r, W / 2, H - 36 - (rows.length - 1 - i) * 48));
}
if (process.argv.includes('--sheet')) {
  const times = [0.8, L[1][0] + 1.6, L[2][0] + 0.5, L[4][0] + 0.5, L[7][0] + 0.5, L[9][0] + 1.0, L[10][0] + 0.7, L[11][0] + 1.5, L[14][0] + 0.8, L[15][0] + 1.8, L[18][1], DUR - 0.5];
  const s = createCanvas(1920, 1440), g = s.getContext('2d');
  times.forEach((t, i) => { draw(t); g.drawImage(cv, (i % 3) * 640, Math.floor(i / 3) * 360, 640, 360); });
  writeFileSync('out/sheet.png', s.toBuffer('image/png'));
} else {
  const f = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', `${W}x${H}`, '-r', `${FPS}`, '-i', '-', '-i', 'out/mix.wav',
    '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '22', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', 'out/video.mp4'], { stdio: ['pipe', 'inherit', 'inherit'] });
  for (let k = 0; k < Math.round(DUR * FPS); k++) { draw(k / FPS); if (!f.stdin.write(Buffer.from(c.getImageData(0, 0, W, H).data))) await new Promise((r) => f.stdin.once('drain', r)); }
  f.stdin.end(); await new Promise((r) => f.on('close', r));
}
