// High-res procedural canvas textures for 3D PBR hero props & in-world signs
// Project: orange_juice_jackpot ("The $5 Orange Juice That Paid Out $315 Million")
// Exported by blender/export.mjs -> data/tex/<name>.png and loaded via mat_tex(name).

const C = (w, h, draw) => {
  const c = document.createElement('canvas');
  c.width = w; c.height = h;
  draw(c.getContext('2d'), w, h);
  return c;
};
const INK = '#241a16';

const grain = (g, w, h, amt = 0.045, count = 480) => {
  let s = 1337;
  const rnd = () => ((s = (s * 16807) % 2147483647) / 2147483647);
  for (let i = 0; i < count; i++) {
    g.fillStyle = `rgba(0,0,0,${(rnd() * amt).toFixed(3)})`;
    g.fillRect(rnd() * w, rnd() * h, 2 + rnd() * 24, 2 + rnd() * 3);
  }
};

const fitText = (g, txt, maxW, startPx, font = 'Arial Black, Impact, sans-serif') => {
  let s = startPx;
  g.font = `900 ${s}px ${font}`;
  while (g.measureText(txt).width > maxW && s > 10) {
    s -= 2;
    g.font = `900 ${s}px ${font}`;
  }
  return s;
};

const board = (w, h, bg, fg, lines, { border = '#e8b944', sub = null, rim = 20 } = {}) => C(w, h, (g) => {
  const gr = g.createLinearGradient(0, 0, 0, h);
  gr.addColorStop(0, bg);
  gr.addColorStop(1, bg);
  g.fillStyle = gr; g.fillRect(0, 0, w, h);
  // Subtle aged vignette
  const vg = g.createRadialGradient(w / 2, h / 2, h * 0.25, w / 2, h / 2, w * 0.68);
  vg.addColorStop(0, 'rgba(255,255,255,0.06)');
  vg.addColorStop(1, 'rgba(0,0,0,0.22)');
  g.fillStyle = vg; g.fillRect(0, 0, w, h);

  g.strokeStyle = border; g.lineWidth = rim;
  g.strokeRect(rim, rim, w - 2 * rim, h - 2 * rim);
  g.strokeStyle = INK; g.lineWidth = 8;
  g.strokeRect(4, 4, w - 8, h - 8);

  const usableH = h - 4 * rim - (sub ? 56 : 0);
  const lh = usableH / lines.length;
  lines.forEach((t, i) => {
    const s = fitText(g, t, w - 6 * rim, lh * 0.80);
    g.textAlign = 'center'; g.textBaseline = 'middle';
    const y = 2 * rim + lh * (i + 0.5);
    g.lineWidth = Math.max(4, s * 0.11); g.strokeStyle = INK; g.strokeText(t, w / 2, y);
    g.fillStyle = Array.isArray(fg) ? fg[i % fg.length] : fg; g.fillText(t, w / 2, y);
  });
  if (sub) {
    fitText(g, sub, w - 6 * rim, 38);
    g.textAlign = 'center'; g.textBaseline = 'middle';
    g.fillStyle = border; g.fillText(sub, w / 2, h - 2 * rim - 24);
  }
  grain(g, w, h, 0.05, 500);
});

export const TEXTURES = {
  // 1. Hero $5 Orange Juice wrap label
  oj_label: () => C(512, 512, (g, w, h) => {
    g.fillStyle = '#fff9eb'; g.fillRect(0, 0, w, h);
    g.fillStyle = '#1d7a46'; g.fillRect(0, 0, w, 92);
    g.fillStyle = '#ff8c14'; g.fillRect(0, h - 76, w, 76);
    // Sunburst emblem
    g.fillStyle = '#ff9d1c'; g.beginPath(); g.arc(w / 2, 200, 64, 0, Math.PI * 2); g.fill();
    g.fillStyle = '#259652'; g.beginPath(); g.ellipse(w / 2 + 28, 138, 28, 12, -0.5, 0, Math.PI * 2); g.fill();
    g.textAlign = 'center'; g.textBaseline = 'middle';
    g.fillStyle = '#fffdf7'; g.font = '900 44px Arial Black, sans-serif'; g.fillText('SUNNY GROVE', w / 2, 48);
    g.fillStyle = '#1b5e36'; g.font = '900 48px Arial Black, sans-serif'; g.fillText('ORANGE JUICE', w / 2, 298);
    // Big red price sticker "$5.00"
    g.save(); g.translate(w / 2, 392); g.rotate(-0.05);
    g.fillStyle = '#d62828'; g.beginPath(); g.roundRect(-142, -52, 284, 104, 18); g.fill();
    g.lineWidth = 7; g.strokeStyle = '#fff275'; g.stroke();
    g.fillStyle = '#ffffff'; g.font = '900 72px Arial Black, sans-serif'; g.fillText('$5.00', 0, 4);
    g.restore();
    grain(g, w, h, 0.03, 240);
  }),

  // 2. Wife's grocery store sale flyer ($2.50!)
  sale_flyer: () => C(512, 640, (g, w, h) => {
    g.fillStyle = '#fff27a'; g.fillRect(0, 0, w, h);
    g.fillStyle = '#cc2222'; g.fillRect(0, 0, w, 150);
    g.textAlign = 'center'; g.textBaseline = 'middle';
    g.fillStyle = '#ffffff'; g.font = '900 84px Arial Black, sans-serif'; g.fillText('WEEKLY', w / 2, 56);
    g.fillStyle = '#ffe66d'; g.font = '900 58px Arial Black, sans-serif'; g.fillText('MEGA SALE!', w / 2, 118);
    g.fillStyle = INK; g.font = '900 44px Arial Black, sans-serif'; g.fillText('ORANGE JUICE', w / 2, 232);
    g.fillStyle = '#ff8c14'; g.beginPath(); g.arc(w / 2, 342, 68, 0, Math.PI * 2); g.fill();
    g.strokeStyle = INK; g.lineWidth = 8; g.stroke();
    g.fillStyle = '#cc2222'; g.font = '900 128px Arial Black, sans-serif'; g.fillText('$2.50', w / 2, 488);
    g.fillStyle = '#1b5e36'; g.font = '900 32px Arial Black, sans-serif'; g.fillText('50% OFF — SAVE $2.50!', w / 2, 580);
    g.strokeStyle = '#cc2222'; g.lineWidth = 14; g.strokeRect(7, 7, w - 14, h - 14);
    grain(g, w, h, 0.04, 320);
  }),

  // 3. Mortgage refinance folder on kitchen table
  mortgage_doc: () => C(512, 640, (g, w, h) => {
    g.fillStyle = '#f4ebd4'; g.fillRect(0, 0, w, h);
    g.fillStyle = '#243b55'; g.fillRect(28, 32, w - 56, 110);
    g.textAlign = 'center'; g.textBaseline = 'middle';
    g.fillStyle = '#ffffff'; g.font = '900 40px Arial Black, sans-serif'; g.fillText('HOME REFINANCE', w / 2, 74);
    g.fillStyle = '#ffd166'; g.font = 'bold 26px sans-serif'; g.fillText('TUITION FUND · MAY 2018', w / 2, 118);
    for (let i = 0; i < 9; i++) {
      g.fillStyle = '#8b8378';
      g.fillRect(46, 190 + i * 38, (i % 3 === 2 ? 280 : 410), 10);
    }
    // Red APPROVED / DUE stamp
    g.save(); g.translate(w / 2 + 20, 495); g.rotate(-0.18);
    g.strokeStyle = '#c0392b'; g.lineWidth = 10; g.strokeRect(-176, -48, 352, 96);
    g.fillStyle = '#c0392b'; fitText(g, 'COLLEGE DUE', 310, 44); g.fillText('COLLEGE DUE', 0, 2);
    g.restore();
    grain(g, w, h, 0.05, 360);
  }),

  // 3b. Official NJ Lottery Prize Claim Form (4 shaking copies in c10_forms!)
  claim_form: () => C(512, 640, (g, w, h) => {
    g.fillStyle = '#faf6ea'; g.fillRect(0, 0, w, h);
    g.strokeStyle = '#156b38'; g.lineWidth = 10; g.strokeRect(14, 14, w - 28, h - 28);
    g.fillStyle = '#156b38'; g.fillRect(28, 28, w - 56, 114);
    g.textAlign = 'center'; g.textBaseline = 'middle';
    g.fillStyle = '#ffd84d'; fitText(g, 'NJ LOTTERY', w - 90, 44); g.fillText('NJ LOTTERY', w / 2, 68);
    g.fillStyle = '#ffffff'; fitText(g, 'PRIZE CLAIM FORM', w - 90, 28); g.fillText('PRIZE CLAIM FORM', w / 2, 114);
    g.fillStyle = '#123d23'; fitText(g, '$315,300,000', w - 96, 52); g.fillText('$315,300,000', w / 2, 198);
    g.fillStyle = '#d4a017'; g.fillRect(52, 232, w - 104, 6);
    for (let i = 0; i < 6; i++) {
      g.fillStyle = '#8d968f';
      g.fillRect(50, 268 + i * 38, (i % 2 === 0 ? 408 : 300), 10);
    }
    // Red SIGN HERE box w/ shaky squiggle
    g.strokeStyle = '#c0392b'; g.lineWidth = 6; g.strokeRect(48, 502, w - 96, 86);
    g.fillStyle = '#c0392b'; g.font = '900 22px Arial Black, sans-serif'; g.textAlign = 'left';
    g.fillText('X  SIGN HERE:', 64, 526);
    g.strokeStyle = '#1d3557'; g.lineWidth = 5; g.beginPath();
    g.moveTo(76, 566);
    for (let k = 0; k < 18; k++) g.lineTo(76 + k * 20, 562 + (k % 2 === 0 ? -12 : 12));
    g.stroke();
    grain(g, w, h, 0.04, 280);
  }),

  // 4. Glowing Powerball marquee board (in-world sign!)
  powerball_sign: () => C(1024, 420, (g, w, h) => {
    g.fillStyle = '#0e1320'; g.fillRect(0, 0, w, h);
    g.strokeStyle = '#ffcb3d'; g.lineWidth = 18; g.strokeRect(12, 12, w - 24, h - 24);
    // Header balls: P O W E R [BALL]
    const letters = ['P', 'O', 'W', 'E', 'R'];
    letters.forEach((ch, i) => {
      const bx = 210 + i * 116;
      g.fillStyle = '#ffffff'; g.beginPath(); g.arc(bx, 112, 48, 0, Math.PI * 2); g.fill();
      g.fillStyle = '#111622'; g.font = '900 54px Arial Black, sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle';
      g.fillText(ch, bx, 115);
    });
    g.fillStyle = '#e62229'; g.beginPath(); g.arc(802, 112, 54, 0, Math.PI * 2); g.fill();
    g.fillStyle = '#ffffff'; g.font = '900 32px Arial Black, sans-serif'; g.fillText('BALL', 802, 114);
    // Giant glowing amber LED readout
    g.fillStyle = '#170d06'; g.fillRect(68, 194, w - 136, 146);
    g.strokeStyle = '#ff9914'; g.lineWidth = 6; g.strokeRect(68, 194, w - 136, 146);
    g.fillStyle = '#ffe156'; g.font = '900 112px Arial Black, sans-serif';
    g.fillText('$315 MILLION', w / 2, 268);
    g.fillStyle = '#ff8a80'; g.font = '900 28px Arial Black, sans-serif';
    g.fillText('QUICK PICK $2  ·  ODDS: 1 IN 292.2 MILLION', w / 2, 374);
  }),

  // 5. Real verified winning Powerball ticket (May 19, 2018: 03 06 09 17 56 PB 25)
  lotto_ticket: () => C(512, 720, (g, w, h) => {
    g.fillStyle = '#fbf8ef'; g.fillRect(0, 0, w, h);
    g.fillStyle = '#d62828'; g.fillRect(0, 0, w, 128);
    g.textAlign = 'center'; g.textBaseline = 'middle';
    g.fillStyle = '#ffffff'; g.font = '900 56px Arial Black, sans-serif'; g.fillText('POWERBALL', w / 2, 56);
    g.fillStyle = '#ffe66d'; g.font = 'bold 24px monospace'; g.fillText('NJ LOTTERY · QUICK PICK', w / 2, 102);
    g.fillStyle = '#222'; g.font = 'bold 26px monospace';
    g.fillText('SAT MAY 19 2018  ·  $2.00', w / 2, 182);
    g.fillRect(36, 212, w - 72, 4);
    // Winning white balls
    const nums = ['03', '06', '09', '17', '56'];
    nums.forEach((n, i) => {
      const bx = 76 + i * 74;
      g.fillStyle = '#ffffff'; g.beginPath(); g.arc(bx, 310, 31, 0, Math.PI * 2); g.fill();
      g.lineWidth = 5; g.strokeStyle = '#1b1f2a'; g.stroke();
      g.fillStyle = '#111'; g.font = '900 30px Arial Black, sans-serif'; g.fillText(n, bx, 312);
    });
    // Red Powerball 25
    g.fillStyle = '#d62828'; g.beginPath(); g.arc(446, 310, 34, 0, Math.PI * 2); g.fill();
    g.lineWidth = 5; g.strokeStyle = '#1b1f2a'; g.stroke();
    g.fillStyle = '#ffffff'; g.font = '900 32px Arial Black, sans-serif'; g.fillText('25', 446, 312);

    g.fillStyle = '#222'; g.font = 'bold 28px monospace';
    g.fillText('A. QP 03 06 09 17 56  PB 25', w / 2, 412);
    g.fillStyle = '#555'; g.font = 'bold 24px monospace';
    g.fillText('HACKENSACK, NJ · SHOPRITE', w / 2, 470);
    g.fillText('PRINTED: 17:42:08.001', w / 2, 512);
    // Barcode
    for (let x = 56; x < w - 56; x += 9) {
      g.fillStyle = '#111';
      g.fillRect(x, 566, ((x * 7) % 5) + 2, 96);
    }
    g.strokeStyle = INK; g.lineWidth = 8; g.strokeRect(4, 4, w - 8, h - 8);
    grain(g, w, h, 0.03, 260);
  }),

  // 6. Self-scanner screen: TICKET 1 -> NOT A WINNER ($0)
  scanner_zero: () => C(640, 400, (g, w, h) => {
    g.fillStyle = '#1b1d2b'; g.fillRect(0, 0, w, h);
    g.fillStyle = '#5c1818'; g.fillRect(24, 24, w - 48, h - 48);
    g.strokeStyle = '#ff5c5c'; g.lineWidth = 10; g.strokeRect(24, 24, w - 48, h - 48);
    g.textAlign = 'center'; g.textBaseline = 'middle';
    g.fillStyle = '#ff9a9a'; g.font = '900 42px Arial Black, sans-serif'; g.fillText('TICKET #1', w / 2, 104);
    g.fillStyle = '#ffffff'; g.font = '900 72px Arial Black, sans-serif'; g.fillText('NOT A WINNER', w / 2, 208);
    g.fillStyle = '#ff5c5c'; g.font = '900 58px Arial Black, sans-serif'; g.fillText('$0.00', w / 2, 306);
  }),

  // 7. Self-scanner screen: TICKET 2 -> "SEE RETAILER"
  scanner_see: () => C(640, 400, (g, w, h) => {
    g.fillStyle = '#141926'; g.fillRect(0, 0, w, h);
    g.fillStyle = '#2b2005'; g.fillRect(24, 24, w - 48, h - 48);
    g.strokeStyle = '#ffd23f'; g.lineWidth = 12; g.strokeRect(24, 24, w - 48, h - 48);
    g.textAlign = 'center'; g.textBaseline = 'middle';
    g.fillStyle = '#ffe57f'; g.font = '900 36px Arial Black, sans-serif'; g.fillText('⚠  HIGH PRIZE ALERT  ⚠', w / 2, 92);
    g.fillStyle = '#ffffff'; g.font = '900 78px Arial Black, sans-serif'; g.fillText('SEE RETAILER', w / 2, 206);
    g.fillStyle = '#ffd23f'; g.font = 'bold 30px monospace'; g.fillText('MUST BE SEEN BY CLERK', w / 2, 308);
  }),

  // 8. Cashier validation slip: JACKPOT! $315,300,000
  jackpot_slip: () => C(512, 680, (g, w, h) => {
    g.fillStyle = '#fff9d6'; g.fillRect(0, 0, w, h);
    g.fillStyle = '#157a3c'; g.fillRect(0, 0, w, 130);
    g.textAlign = 'center'; g.textBaseline = 'middle';
    g.fillStyle = '#ffe66d'; fitText(g, 'NJ LOTTERY VALIDATION', w - 68, 42); g.fillText('NJ LOTTERY VALIDATION', w / 2, 66);
    g.fillStyle = '#c88a00'; g.fillRect(28, 172, w - 56, 134);
    g.strokeStyle = INK; g.lineWidth = 8; g.strokeRect(28, 172, w - 56, 134);
    g.fillStyle = '#ffffff'; g.font = '900 84px Arial Black, sans-serif'; g.fillText('JACKPOT', w / 2, 240);
    g.fillStyle = '#116330'; g.font = '900 66px Arial Black, sans-serif'; g.fillText('$315.3 M', w / 2, 392);
    g.fillStyle = '#333'; g.font = 'bold 28px monospace'; g.fillText('CASH VALUE: $183.2M', w / 2, 464);
    g.fillText('03-06-09-17-56 [25]', w / 2, 514);
    g.fillStyle = '#d62828'; g.font = '900 32px Arial Black, sans-serif'; g.fillText('LONE WINNING TICKET!', w / 2, 592);
    g.strokeStyle = '#c88a00'; g.lineWidth = 14; g.strokeRect(7, 7, w - 14, h - 14);
    grain(g, w, h, 0.03, 220);
  }),

  // 9. Giant ceremonial check for Press Conference Finale!
  giant_check: () => C(1280, 560, (g, w, h) => {
    const gr = g.createLinearGradient(0, 0, w, h);
    gr.addColorStop(0, '#fffdf2'); gr.addColorStop(0.5, '#f6f0d8'); gr.addColorStop(1, '#e8f5e9');
    g.fillStyle = gr; g.fillRect(0, 0, w, h);
    g.strokeStyle = '#176b3a'; g.lineWidth = 22; g.strokeRect(18, 18, w - 36, h - 36);
    g.strokeStyle = '#e5b83b'; g.lineWidth = 8; g.strokeRect(38, 38, w - 76, h - 76);
    g.fillStyle = '#176b3a'; g.fillRect(46, 46, w - 92, 92);
    g.textAlign = 'left'; g.textBaseline = 'middle';
    g.fillStyle = '#ffffff'; g.font = '900 44px Arial Black, sans-serif'; g.fillText('NEW JERSEY LOTTERY · POWERBALL', 80, 92);
    g.textAlign = 'right'; g.fillStyle = '#ffe66d'; g.font = 'bold 30px monospace'; g.fillText('MAY 19, 2018', w - 80, 92);
    g.textAlign = 'left'; g.fillStyle = '#444'; g.font = 'bold 28px sans-serif'; g.fillText('PAY TO THE ORDER OF:', 84, 206);
    g.fillStyle = '#1a2740'; g.font = '900 62px Arial Black, sans-serif'; g.fillText('TAYEB SOUAMI', 84, 266);
    g.fillStyle = '#176b3a'; g.fillRect(80, 306, 620, 5);
    // Big green amount box
    g.fillStyle = '#ffffff'; g.fillRect(720, 198, 480, 118);
    g.strokeStyle = '#176b3a'; g.lineWidth = 8; g.strokeRect(720, 198, 480, 118);
    g.textAlign = 'center'; g.fillStyle = '#116330'; g.font = '900 58px Arial Black, sans-serif';
    g.fillText('$315,300,000', 960, 258);
    g.fillStyle = '#c88a00'; g.font = '900 42px Arial Black, sans-serif';
    g.fillText('THREE HUNDRED FIFTEEN MILLION DOLLARS', w / 2, 392);
    g.fillStyle = '#666'; g.font = 'bold 26px monospace';
    g.fillText('MEMO: 1 BOTTLE OF $5 ORANGE JUICE  ·  CASH OPTION $183.2M', w / 2, 468);
    grain(g, w, h, 0.03, 400);
  }),

  // 10. Ironic in-world signs (Rule G37: 3-6 signs carrying a joke or fact!)
  sign_refund: () => board(960, 280, '#185436', ['#ffffff', '#ffe066'], ['CUSTOMER SERVICE', 'RETURNS & REFUNDS'], { border: '#ffe066', sub: 'NO RECEIPT? GOOD LUCK!' }),
  sign_best5: () => board(1200, 300, '#182848', ['#ffe066', '#ffffff'], ['BEST $5 EVER RETURNED', 'NJ POWERBALL PRESS EVENT'], { border: '#ff9914', sub: 'ODDS: 1 IN 292,200,000' }),
  sign_budget: () => board(768, 280, '#6e1d1d', ['#fff3b0', '#ffffff'], ['FAMILY BUDGET', 'TIGHT AS A SUBMARINE'], { border: '#ffd166' }),
  sign_28heads: () => board(820, 300, '#1c2b4a', ['#ffd23f', '#ffffff'], ['28 HEADS IN A ROW', '1 IN 268,435,456'], { border: '#4cc9f0' }),
  sign_carwash: () => board(840, 260, '#1565c0', ['#ffffff', '#80deea'], ['EXPRESS CAR WASH', 'OPEN SUNDAY'], { border: '#ffd23f' }),
  sign_3weeks: () => board(900, 280, '#2a4d3c', ['#ffffff', '#ffd166'], ['STAYED 3 MORE WEEKS', 'FOR 200 COWORKERS'], { border: '#a3d9a5' }),

  // 11. Labelled 3D domino faces (Moody Interior Cutaway Analogy!)
  dom_1: () => board(320, 600, '#1f2937', ['#ff9f1c', '#ffffff'], ['$5.00', 'JUICE'], { border: '#ff9f1c', rim: 14 }),
  dom_2: () => board(320, 600, '#7f1d1d', ['#ffe066', '#ffffff'], ['$2.50', 'FLYER'], { border: '#ffe066', rim: 14 }),
  dom_3: () => board(320, 600, '#14532d', ['#86efac', '#ffffff'], ['DRIVE', 'BACK'], { border: '#86efac', rim: 14 }),
  dom_4: () => board(320, 600, '#1e3a5f', ['#7dd3fc', '#ffffff'], ['REFUND', 'LINE'], { border: '#7dd3fc', rim: 14 }),
  dom_5: () => board(320, 600, '#4c1d95', ['#fde047', '#ffffff'], ['QUICK', 'PICK'], { border: '#fde047', rim: 14 }),
  dom_6: () => board(320, 600, '#92400e', ['#fef08a', '#ffffff'], ['0.001', 'SEC!'], { border: '#fef08a', rim: 14 }),
  dom_7: () => board(320, 600, '#14532d', ['#ffd700', '#ffffff'], ['$315M', 'WIN!'], { border: '#ffd700', rim: 14 }),

  // 12. 3D floating $100 banknote texture
  banknote: () => C(512, 240, (g, w, h) => {
    g.fillStyle = '#c8dfb8'; g.fillRect(0, 0, w, h);
    g.strokeStyle = '#2d5a2e'; g.lineWidth = 14; g.strokeRect(12, 12, w - 24, h - 24);
    g.fillStyle = '#3c733d'; g.beginPath(); g.ellipse(w / 2, h / 2, 74, 78, 0, 0, Math.PI * 2); g.fill();
    g.fillStyle = '#e7f2dc'; g.beginPath(); g.ellipse(w / 2, h / 2, 56, 60, 0, 0, Math.PI * 2); g.fill();
    g.textAlign = 'center'; g.textBaseline = 'middle';
    g.fillStyle = '#1f4220'; g.font = '900 72px Arial Black, sans-serif'; g.fillText('$', w / 2, h / 2 + 4);
    g.font = '900 44px Arial Black, sans-serif';
    g.fillText('100', 84, 64); g.fillText('100', w - 84, 64);
    g.fillText('100', 84, h - 60); g.fillText('100', w - 84, h - 60);
  }),

  // 13. Digital millisecond LED clock in domino_lab
  ms_clock: () => C(768, 256, (g, w, h) => {
    g.fillStyle = '#0c0f14'; g.fillRect(0, 0, w, h);
    g.strokeStyle = '#ff4d4d'; g.lineWidth = 12; g.strokeRect(10, 10, w - 20, h - 20);
    g.textAlign = 'center'; g.textBaseline = 'middle';
    g.fillStyle = '#ff5252'; fitText(g, '17:42:08.001', w - 88, 96, 'monospace'); g.fillText('17:42:08.001', w / 2, 118);
    g.fillStyle = '#ffd166'; g.font = 'bold 28px monospace'; g.fillText('RNG TIMESTAMP LOCKED', w / 2, 206);
  }),
};
