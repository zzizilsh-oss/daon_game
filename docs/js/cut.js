// 그림을 퍼즐 조각으로 자르는 선. 이웃한 조각끼리 볼록한 곳과 오목한 곳이 꼭 맞물린다.
/** 볼록한 곳의 자리가 변마다 조금씩 달라서, 그림이 비슷한 조각도 모양을 보면 제자리를 알 수 있다. */
export function cutUp(cols, rows, w, h) {
  const cw = w / cols, ch = h / rows, n = Math.min(cw, ch) * 0.19, edge = () => ({ s: Math.random() < 0.5 ? -1 : 1, m: 0.4 + Math.random() * 0.2 });
  const grid = (a, b) => Array.from({ length: a }, () => Array.from({ length: b }, edge)), down = grid(cols + 1, rows), over = grid(cols, rows + 1), f = (v) => v.toFixed(1);
  // (x, y)에서 (dx, dy)만큼 간다. back이면 같은 변을 거꾸로 간다
  const side = (x, y, dx, dy, e, back) => {
    if (!e) return `L${f(x + dx)} ${f(y + dy)}`;
    const L = Math.hypot(dx, dy), a = dx / L, b = dy / L, s = back ? -e.s : e.s, m = L * (back ? 1 - e.m : e.m), q = n * 0.55;
    const P = (u, v) => `${f(x + a * u - b * v * s)} ${f(y + b * u + a * v * s)}`;
    return `L${P(m - q * 0.8, 0)}C${P(m - q * 0.5, n * 0.35)} ${P(m - n * 0.95, n * 0.35)} ${P(m - n * 0.72, n * 0.85)}C${P(m - n * 0.5, n * 1.4)} ${P(m + n * 0.5, n * 1.4)} ${P(m + n * 0.72, n * 0.85)}C${P(m + n * 0.95, n * 0.35)} ${P(m + q * 0.5, n * 0.35)} ${P(m + q * 0.8, 0)}L${P(L, 0)}`;
  };
  const pieces = [];
  for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) {
    const x = c * cw, y = r * ch;
    pieces.push({
      c, r, x: x + cw / 2, y: y + ch / 2, w: cw, h: ch, pad: n * 1.35 + 3,
      d: `M${f(x)} ${f(y)}${side(x, y, cw, 0, r && over[c][r], false)}${side(x + cw, y, 0, ch, c < cols - 1 && down[c + 1][r], false)}${side(x + cw, y + ch, -cw, 0, r < rows - 1 && over[c][r + 1], true)}${side(x, y + ch, 0, -ch, c && down[c][r], true)}Z`,
    });
  }
  return pieces;
}
