// 물건 하나를 큰 그림에 그려 넣는다. 게임과 점검 그림(tools/dense.py --sheet)이 함께 쓴다.
import { COLS, CELL } from '../boards.js';

export const CUT = 152; // 물건 하나와 그림자가 다 들어가는 네모의 한 변
const SPRITE = 150, FLAT = .8, SHADE = '66,44,30'; // 물건 그림의 긴 쪽(tools/dense.py와 같다), 눕힌 물건의 납작한 정도, 그림자의 갈색
const spare = document.createElement('canvas'), grain = document.createElement('canvas');
spare.width = spare.height = grain.width = grain.height = CUT;

/** 수채화 종이의 결. 물건만 매끈하면 붙여 놓은 것처럼 보인다 */
{
  const g = grain.getContext('2d'), dots = g.createImageData(CUT, CUT);
  let seed = 7;
  for (let i = 0; i < dots.data.length; i += 4) {
    seed = (seed * 16807) % 2147483647;
    const v = seed / 2147483647 - .5;
    dots.data[i] = dots.data[i + 1] = dots.data[i + 2] = v > 0 ? 255 : 0;
    dots.data[i + 3] = Math.abs(v) * 44;
  }
  g.putImageData(dots, 0, 0);
}

/** ctx는 장면의 칸(2496x1664)에 맞춰 둔 것. 가운데(x, y)에 놓고, 앞 물건에 가려지는 곳(front)은 그리지 않는다. */
export function paint(ctx, art, [kind, x, y, size, rot, flip, front, light, way, foot]) {
  const s = spare.getContext('2d'), k = size / SPRITE; // 큰 그림과 같은 촘촘함으로 그려서 늘린다. 더 또렷하면 떠 보인다
  s.clearRect(0, 0, CUT, CUT); s.save(); s.imageSmoothingQuality = 'high'; s.translate(CUT / 2, CUT / 2);
  const thing = (how) => {
    s.save(); s.globalCompositeOperation = how; if (way === 'l') s.scale(1, FLAT);
    s.rotate((rot * Math.PI) / 180); s.scale(flip ? -k : k, k);
    s.drawImage(art, (kind % COLS) * CELL, Math.floor(kind / COLS) * CELL, CELL, CELL, -CELL / 2, -CELL / 2, CELL, CELL); s.restore();
  };
  thing('source-over');
  s.globalCompositeOperation = 'multiply'; s.fillStyle = `#${light}`; s.fillRect(-CUT / 2, -CUT / 2, CUT, CUT);
  thing('destination-in');
  s.globalCompositeOperation = 'source-atop'; s.drawImage(grain, -CUT / 2, -CUT / 2);
  s.restore();

  ctx.save(); ctx.translate(x, y); ctx.beginPath(); ctx.rect(-CUT, -CUT, 2 * CUT, 2 * CUT);
  for (const p of front) { for (let i = 0; i < p.length; i += 2) ctx[i ? 'lineTo' : 'moveTo'](p[i] / 2, p[i + 1] / 2); ctx.closePath(); }
  ctx.clip('evenodd');
  const dot = ctx.getTransform().a; // 그림자의 번짐과 거리는 화면 칸으로 잰다
  if (way === 's') { // 바닥에 닿은 곳의 그늘
    const [fx, fy, r] = foot;
    for (const [dx, wide, high, deep] of [[-size * .12, 1.25, size * .13, .2], [-size * .03, 1, size * .06, .42]]) {
      ctx.save(); ctx.translate(fx + dx, fy); ctx.scale(r * wide, high);
      const g = ctx.createRadialGradient(0, 0, .35, 0, 0, 1.15); g.addColorStop(0, `rgba(${SHADE},${deep})`); g.addColorStop(1, `rgba(${SHADE},0)`);
      ctx.fillStyle = g; ctx.fillRect(-1.2, -1.2, 2.4, 2.4); ctx.restore();
    }
  } else if (way === 'h' || way === 'n') { ctx.shadowColor = `rgba(${SHADE},.24)`; ctx.shadowBlur = 4 * dot; ctx.shadowOffsetX = -size * .08 * dot; ctx.shadowOffsetY = size * .06 * dot; }
  else if (way === 'p' || way === 'l') { ctx.shadowColor = `rgba(${SHADE},.42)`; ctx.shadowBlur = 5 * dot; ctx.shadowOffsetX = -dot; ctx.shadowOffsetY = 2.5 * dot; }
  ctx.drawImage(spare, -CUT / 2, -CUT / 2);
  if (way === 'n') { ctx.shadowColor = 'transparent'; ctx.fillStyle = '#5a4632'; ctx.beginPath(); ctx.arc(foot[0], foot[1] + 1, 2.8, 0, 7); ctx.fill(); ctx.fillStyle = '#c9b79c'; ctx.beginPath(); ctx.arc(foot[0] - .8, foot[1] + .2, 1, 0, 7); ctx.fill(); }
  ctx.restore();
}
