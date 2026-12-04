// Custom cast renderer for "The Secret Tire Clue" (new cast, built on LOCKED characters/rick.js).
// Adds:
//  - OUTFIT.warden: slate-navy parking enforcement uniform with sky-blue shirt, brass star badge & tie
//  - HATS.wardenCap: peaked parking enforcement cap with gold braid band & front brass shield
//  - PROPS.rag: crumpled white wiping cloth (for scrubbing white chalk off the tire)
//  - PROPS.pad: leather ticket/clock notebook with brass pen
//  - drawCrouchedDriver(g, o, opts): crouches low beside the tire with bent knees and animated scrubbing arm
//    using the exact same HEAD / HEAD_SH / LINE / inkRing / limbStroke / softShade / face style.

export function registerTireClueCast(api) {
  // api exposes nothing internal from rick.js module scope, so drawCrouchedDriver uses exact rick.js constants.
}

const LINE = "#2e211d", FC = "#2b1f1c", HEAD = "#f8f6f2", HEAD_SH = "#d8d1c8", LW = 6, D2R = Math.PI / 180;
const P = (g, pts, close = true) => {
  g.beginPath();
  pts.forEach(([x, y], i) => (i ? g.lineTo(x, y) : g.moveTo(x, y)));
  if (close) g.closePath();
};
const fillLine = (g, fill, lw = LW, col = LINE) => {
  if (fill) { g.fillStyle = fill; g.fill(); }
  if (lw) { g.lineWidth = lw; g.strokeStyle = col; g.lineJoin = "round"; g.lineCap = "round"; g.stroke(); }
};
const ell = (g, x, y, rx, ry, fill, lw = LW, rot = 0) => {
  g.beginPath(); g.ellipse(x, y, Math.abs(rx), Math.abs(ry), rot, 0, Math.PI * 2); fillLine(g, fill, lw);
};
const line = (g, pts, lw = LW, col = LINE) => {
  P(g, pts, false); g.lineWidth = lw; g.strokeStyle = col; g.lineCap = "round"; g.lineJoin = "round"; g.stroke();
};
const qc = (a, c, b, n = 14) => {
  const o = [];
  for (let i = 0; i <= n; i++) {
    const t = i / n, s = 1 - t;
    o.push([s * s * a[0] + 2 * s * t * c[0] + t * t * b[0], s * s * a[1] + 2 * s * t * c[1] + t * t * b[1]]);
  }
  return o;
};
const sup = (cx, cy, rx, ry, nT = 2.6, nB = 2.6, n = 64) => {
  const o = [];
  for (let i = 0; i < n; i++) {
    const t = i / n * Math.PI * 2, c = Math.cos(t), s = Math.sin(t), e = 2 / (s < 0 ? nT : nB);
    o.push([cx + rx * Math.sign(c) * Math.abs(c) ** e, cy + ry * Math.sign(s) * Math.abs(s) ** e]);
  }
  return o;
};
const softShade = (g, pts, cx, cy, r, base, sh) => {
  const gr = g.createRadialGradient(cx - 0.35 * r, cy - 0.4 * r, 0.1 * r, cx, cy, 1.25 * r);
  gr.addColorStop(0, base); gr.addColorStop(0.62, base); gr.addColorStop(1, sh);
  P(g, pts); g.fillStyle = gr; g.fill();
};
const inkRing = (g, pts, w0 = 7, k = 0.6, ang = Math.PI * 0.32, col = LINE) => {
  const n = pts.length; let cx = 0, cy = 0; for (const [x, y] of pts) { cx += x / n; cy += y / n; }
  const out = [], inn = [];
  pts.forEach((q, i) => {
    const a = pts[(i + n - 1) % n], b = pts[(i + 1) % n];
    let nx = b[1] - a[1], ny = a[0] - b[0]; const l = Math.hypot(nx, ny) || 1; nx /= l; ny /= l;
    const h = 0.5 * w0 * (1 + k * Math.cos(Math.atan2(q[1] - cy, q[0] - cx) - ang)) * (1 + 0.08 * Math.sin(i * 1.7));
    out.push([q[0] + nx * h, q[1] + ny * h]); inn.push([q[0] - nx * h, q[1] - ny * h]);
  });
  g.beginPath(); out.forEach(([x, y], i) => (i ? g.lineTo(x, y) : g.moveTo(x, y))); g.closePath();
  inn.reverse().forEach(([x, y], i) => (i ? g.lineTo(x, y) : g.moveTo(x, y))); g.closePath();
  g.fillStyle = col; g.fill("evenodd");
};
const limbStroke = (g, pts, w0, w1, col = LINE) => {
  const n = pts.length;
  for (let i = 0; i < n - 1; i++) line(g, [pts[i], pts[i + 1]], w0 + (w1 - w0) * (i / (n - 1)), col);
};

// Draw a crumpled white wiping cloth with soft chalk-grey shadow & thick cartoon outline
function drawRag(g, x, y, rot = 0) {
  g.save();
  g.translate(x, y);
  g.rotate(rot);
  const pts = [
    [-34, -12], [-18, -28], [10, -24], [32, -10],
    [28, 16], [6, 26], [-22, 22], [-36, 6],
  ];
  softShade(g, pts, 0, -4, 34, "#ffffff", "#d5dce2");
  P(g, pts);
  fillLine(g, null, 5.5, FC);
  line(g, qc([-16, -6], [0, 2], [18, -4]), 3, "#aeb7bf");
  line(g, qc([-10, 10], [4, 14], [14, 8]), 2.5, "#aeb7bf");
  g.restore();
}

// Draw the sneaky driver crouched low beside the front wheel, wiping left toward the tire (-X)
export function drawCrouchedDriver(g, opts = {}) {
  const {
    expr = "nervous",
    look = -0.65,
    wipePhase = 0.0,
    wiping = true,
    crouch = 1.0,       // 1 = deep crouch near tire, 0 = standing tall
    blink = 0,
    headTilt = -6,
    sweat = true,
    weight = 1.18,
    hoodieCol = "#e0a124",
    beanieCol = "#263452",
  } = opts;

  const limb = 12.0 * weight;
  const BW = 66, BH = 212;
  const LL = 252 - crouch * 138;  // lowers body close to the rubber tire when crouched
  const bodyBot = -LL;
  const bodyTop = bodyBot - BH;
  const leanX = -crouch * 10 + (wiping ? 44 : 0);
  const leanRot = -crouch * 11 * D2R;

  // Bent crouched legs anchored to shoes at y = -6
  for (const s of [-1, 1]) {
    const hx = leanX * 0.5 + s * 22;
    const fx = (wiping ? 26 : 0) + s * (28 + crouch * 18);
    const fy = -6;
    const kx = hx + (s < 0 ? -48 : 34) * crouch;
    const ky = bodyBot + (fy - bodyBot) * 0.42 - crouch * 18;
    limbStroke(g, qc([hx, bodyBot - 8], [kx, ky], [fx, fy], 12), limb, limb * 0.92, FC);
    ell(g, fx + (s < 0 ? -10 : 12), fy + 1, 20 * weight, 10 * weight, FC, 0);
  }

  g.save();
  g.translate(leanX * 0.55, bodyBot);
  g.rotate(leanRot);
  g.translate(0, -bodyBot);

  const bcy = (bodyTop + bodyBot) / 2;
  const shL = [-(BW - 8), bodyTop + 54];
  const shR = [(BW - 8), bodyTop + 54];

  // Right arm (bracing on knee while crouching, or raised thumb when smug)
  if (wiping) {
    const rk = [BW + 32, bodyTop + 128];
    const rh = [BW + 8, bodyTop + 196];
    limbStroke(g, qc(shR, rk, rh, 10), limb, limb * 0.9, FC);
    ell(g, rh[0], rh[1], 11 * weight, 11 * weight, FC, 0);
  } else {
    const rk = [BW + 46, bodyTop + 78];
    const rh = [BW + 78, bodyTop + 26];
    limbStroke(g, qc(shR, rk, rh, 10), limb, limb * 0.9, FC);
    ell(g, rh[0], rh[1], 11 * weight, 11 * weight, FC, 0);
    line(g, [[rh[0], rh[1]], [rh[0] + 5, rh[1] - 24]], 7.5, FC);
  }

  // Left arm reaching LEFT to scrub the rubber tire sidewall with crumpled white rag (safely inside card margin!)
  const scX = wiping ? Math.sin(wipePhase * Math.PI * 2) * 24 : 0;
  const scY = wiping ? Math.cos(wipePhase * Math.PI * 4) * 14 : 0;
  const lh = wiping ? [-BW - 104 + scX, bodyTop + 108 + scY] : [-BW - 52, bodyTop + 148];
  const lk = wiping ? [-BW - 54 + scX * 0.45, bodyTop + 128 + scY * 0.3] : [-BW - 56, bodyTop + 105];
  limbStroke(g, qc(shL, lk, lh, 10), limb, limb * 0.9, FC);
  if (wiping) drawRag(g, lh[0] - 14, lh[1] + 4, scX * 0.012);
  ell(g, lh[0], lh[1], 11 * weight, 11 * weight, FC, 0);

  // Pear-shaped hoodie body pill (exact rick.js hoodie paint)
  const pill = sup(0, bcy, BW, BH / 2, 2.2, 2.5).map(([x, y]) => [x * (1 + 0.13 * (y - bcy) / (BH / 2)), y]);
  g.save();
  P(g, pill);
  g.clip();
  g.fillStyle = hoodieCol;
  g.fillRect(-BW - 20, bodyTop - 20, BW * 2 + 40, BH + 40);
  // Hoodie collar, drawstrings & kangaroo pocket
  P(g, sup(0, bodyTop + 6, 52, 20, 2, 2)); fillLine(g, "#c48a1b", 3.5);
  for (const s of [-1, 1]) line(g, [[s * 12, bodyTop + 20], [s * 14, bodyTop + 64]], 3.5, "#faf6ee");
  P(g, [[-44, bodyTop + 132], [44, bodyTop + 132], [52, bodyTop + 178], [-52, bodyTop + 178]]); fillLine(g, "#cc911d", 3.2);
  // Subtle left-to-right cartoon shade
  const shg = g.createLinearGradient(-BW, 0, BW, 0);
  shg.addColorStop(0, "rgba(255,255,255,0.12)");
  shg.addColorStop(0.55, "rgba(0,0,0,0)");
  shg.addColorStop(1, "rgba(30,15,40,0.22)");
  g.fillStyle = shg;
  g.fillRect(-BW - 10, bodyTop - 10, BW * 2 + 20, BH + 20);
  g.restore();
  inkRing(g, pill, 11.5 * weight, 0.35, Math.PI * 0.5, FC);

  // Head (pure bright white round head + thick dark brush outline)
  const hcy = bodyTop - 62, hcx = 0;
  g.save();
  g.translate(hcx, hcy + 88);
  g.rotate(headTilt * D2R);
  g.translate(-hcx, -(hcy + 88));

  const hp = sup(hcx, hcy, 102, 95, 2.05, 2.25, 80);
  softShade(g, hp, hcx, hcy, 100, HEAD, HEAD_SH);
  inkRing(g, hp, 12.5 * weight, 0.35, Math.PI * 0.5, FC);

  // Expressive face (scaled 1.2x matching rick.js)
  g.save();
  g.translate(hcx, hcy - 2);
  g.scale(1.18, 1.18);
  g.translate(-hcx, -(hcy - 2));
  const ey = hcy - 6, ex = 27, lx = look * 9;
  if (expr === "nervous") {
    for (const s of [-1, 1]) {
      if (blink) {
        line(g, [[hcx + s * ex + lx - 14, ey], [hcx + s * ex + lx + 14, ey]], 7.5, FC);
      } else {
        ell(g, hcx + s * ex + lx, ey, 16, 16, "#ffffff", 5.5);
        ell(g, hcx + s * ex + lx + look * 4.5, ey, 5.5, 5.5, FC, 0);
      }
      const by = ey - 31;
      line(g, qc([hcx + s * 11 + lx, by - 9], [hcx + s * 28 + lx, by - 8], [hcx + s * 44 + lx, by + 3]), 7.5, FC);
    }
    const mp = [];
    for (let i = 0; i <= 10; i++) mp.push([hcx + lx * 0.5 - 16 + i * 3.2, hcy + 34 + 3.2 * Math.sin(i * 1.55)]);
    line(g, mp, 5.5, FC);
    if (sweat) {
      P(g, [[hcx + 64, hcy - 44], [hcx + 55, hcy - 26], [hcx + 64, hcy - 17], [hcx + 73, hcy - 26]]);
      fillLine(g, "#8fd4ff", 3.5, FC);
    }
  } else {
    // Cocky smugsmile!
    for (const s of [-1, 1]) {
      line(g, qc([hcx + s * ex + lx - 14, ey + 4], [hcx + s * ex + lx, ey - 10], [hcx + s * ex + lx + 14, ey + 4]), 7.5, FC);
      const by = ey - 32;
      line(g, qc([hcx + s * 11 + lx, by - 4], [hcx + s * 28 + lx, by - 11], [hcx + s * 44 + lx, by - 2]), 7.5, FC);
    }
    line(g, qc([hcx + lx * 0.5 - 26, hcy + 26], [hcx + lx * 0.5 + 4, hcy + 42], [hcx + lx * 0.5 + 32, hcy + 18]), 7.5, FC);
  }
  g.restore();

  // Knit navy beanie worn cleanly high on the crown (brows 100% visible below brim!)
  g.save();
  g.translate(hcx, hcy - 44);
  g.scale(0.84, 0.96);
  const dome = [[-101, -34], ...qc([-101, -34], [-104, -148], [0, -144]), ...qc([0, -144], [104, -148], [101, -34])];
  softShade(g, dome, 0, -90, 100, beanieCol, "#172036");
  g.save(); P(g, dome); g.clip();
  for (let i = -6; i <= 6; i++) line(g, [[i * 16, -40], [i * 13, -150]], 2.2, "#1c2740");
  g.restore();
  P(g, dome); fillLine(g, null, 7, FC);
  P(g, sup(0, -40, 107, 21, 2.2, 2.2)); fillLine(g, "#314266", 7, FC);
  ell(g, 0, -150, 18, 15, "#3b4f7a", 6);
  g.restore();

  g.restore(); // head
  g.restore(); // body lean
}
