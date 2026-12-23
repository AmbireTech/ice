// The home screen's design, "Seven · Night": the drawing code of the design page "Ice Home Screens"
// (icons, bars, tiles, light), kept here as the source of the device's artwork. bake.py renders the
// icons from it; design.html draws the whole grid with it, to compare the firmware's screens against.
const W = 240, H = 320;
function lin(g, x0, y0, x1, y1, stops) { const gr = g.createLinearGradient(x0, y0, x1, y1); for (const [o, c] of stops) gr.addColorStop(o, c); return gr; }
function rad(g, x, y, r0, r1, stops) { const gr = g.createRadialGradient(x, y, r0, x, y, r1); for (const [o, c] of stops) gr.addColorStop(o, c); return gr; }
function rr(g, x, y, w, h, r) { g.beginPath(); g.roundRect(x, y, w, h, r); }
function dropShadow(g, color, blur, oy = 0) {
  const m = g.getTransform(), k = Math.hypot(m.a, m.b);
  g.shadowColor = color; g.shadowBlur = blur * k; g.shadowOffsetX = 0; g.shadowOffsetY = oy * k;
}
const QR_ROWS = [
  "#####c#c#####", "#ccc#ccc#ccc#", "#c#c#c#c#c#c#", "#ccc#c#c#ccc#", "#####ccc#####", "ccccccccccccc", "#c##cc#ccc#c#",
  "ccccccc#ccccc", "#####cccc##c#", "#ccc#c#cccccc", "#c#c#ccc##c#c", "#ccc#c#ccccc#", "#####ccc#c#c#"];

// full-colour icons on a 24-unit box centred on (cx, cy); size is the box in pixels
function vicon(g, id, cx, cy, size, o = {}) {
  g.save();
  g.translate(cx, cy); g.scale(size / 24, size / 24);
  g.globalAlpha *= o.alpha ?? 1;
  const sh = () => { if (o.shadow !== false) dropShadow(g, "rgba(0,0,0,.35)", 2, 1); };
  const noSh = () => { g.shadowColor = "transparent"; };
  const shine = (x, y, w, h) => {
    noSh(); g.beginPath(); g.ellipse(x, y, w, h, 0, 0, Math.PI * 2);
    g.fillStyle = lin(g, 0, y - h, 0, y + h, [[0, "rgba(255,255,255,.8)"], [1, "rgba(255,255,255,0)"]]); g.fill();
  };
  switch (id) {
    case "wallet":
      rr(g, -8, -11, 12, 8, 1.5); g.fillStyle = "#3d8bff"; g.fill();
      rr(g, -3, -12.5, 12, 8, 1.5); g.fillStyle = "#ffd34d"; g.fill();
      sh(); rr(g, -11, -6, 22, 16, 3.5); g.fillStyle = lin(g, 0, -6, 0, 10, [[0, "#d08a45"], [1, "#6b3410"]]); g.fill();
      noSh();
      g.setLineDash([1.2, 1.1]); rr(g, -9.6, -4.6, 19.2, 13.2, 2.4); g.strokeStyle = "rgba(255,225,180,.6)"; g.lineWidth = .6; g.stroke(); g.setLineDash([]);
      rr(g, 3, -1.5, 9.5, 7.5, [2.5, 0, 0, 2.5]); g.fillStyle = lin(g, 0, -1.5, 0, 6, [[0, "#9a5220"], [1, "#5a2a0a"]]); g.fill();
      g.beginPath(); g.arc(8.5, 2.2, 1.9, 0, Math.PI * 2); g.fillStyle = rad(g, 8, 1.6, .2, 2.2, [[0, "#fff6c0"], [1, "#c99a20"]]); g.fill();
      g.fillStyle = "rgba(255,255,255,.35)"; g.fillRect(-9, -5.4, 18, .8);
      break;
    case "bt":
      sh(); g.beginPath(); g.arc(0, 0, 11, 0, Math.PI * 2);
      g.fillStyle = rad(g, -2, -5, 1, 15, [[0, "#9cd2ff"], [.5, "#2f7bf0"], [1, "#0a3a9e"]]); g.fill();
      noSh();
      g.beginPath(); g.moveTo(-4.6, -4.8); g.lineTo(4.4, 4.4); g.lineTo(0, 8.8); g.lineTo(0, -8.8); g.lineTo(4.4, -4.4); g.lineTo(-4.6, 4.8);
      g.strokeStyle = "#ffffff"; g.lineWidth = 2; g.lineJoin = "round"; g.lineCap = "round"; g.stroke();
      shine(0, -6, 7.5, 4.2);
      g.beginPath(); g.arc(0, 0, 10.6, 0, Math.PI * 2); g.strokeStyle = "rgba(255,255,255,.35)"; g.lineWidth = .8; g.stroke();
      break;
    case "air": {
      sh(); rr(g, -10.5, -10.5, 21, 21, 2.5); g.fillStyle = lin(g, 0, -10.5, 0, 10.5, [[0, "#ffffff"], [1, "#d9e2ec"]]); g.fill();
      noSh(); g.strokeStyle = "rgba(0,0,0,.25)"; g.lineWidth = .6; g.stroke();
      const c = 17 / 13;
      g.fillStyle = "#141a24";
      QR_ROWS.forEach((row, y) => [...row].forEach((ch, x) => { if (ch === "#") g.fillRect(-8.5 + x * c, -8.5 + y * c, c + .05, c + .05); }));
      break;
    }
    case "games": {
      sh();
      const body = new Path2D();
      body.roundRect(-11.5, -6, 23, 10, 5);
      body.moveTo(-2.4, 3.5); body.arc(-7, 3.5, 4.6, 0, Math.PI * 2);
      body.moveTo(11.6, 3.5); body.arc(7, 3.5, 4.6, 0, Math.PI * 2);
      g.fillStyle = lin(g, 0, -6, 0, 8.5, [[0, "#f4f6fa"], [1, "#7d879a"]]); g.fill(body);
      noSh();
      g.fillStyle = "#2a2f3a"; g.fillRect(-9.7, -1.9, 6, 2.2); g.fillRect(-7.8, -3.8, 2.2, 6);
      for (const [x, y, c] of [[5, -3.6, "#ff4d4d"], [7.6, -1, "#3ccf5a"], [5, 1.6, "#3d8bff"], [2.4, -1, "#ffcc33"]]) {
        g.beginPath(); g.arc(x, y, 1.35, 0, Math.PI * 2); g.fillStyle = c; g.fill();
      }
      shine(0, -4.2, 9, 1.8);
      break;
    }
    case "settings": {
      sh();
      const p = new Path2D();
      for (let k = 0; k < 8; k++) {
        const a = k * Math.PI / 4;
        for (const [da, r] of [[-.25, 8.2], [-.14, 11], [.14, 11], [.25, 8.2]]) {
          const x = Math.cos(a + da) * r, y = Math.sin(a + da) * r;
          if (k === 0 && da < -.2) p.moveTo(x, y); else p.lineTo(x, y);
        }
      }
      p.closePath(); p.moveTo(4, 0); p.arc(0, 0, 4, 0, Math.PI * 2);
      g.fillStyle = rad(g, -3, -4, 1, 14, [[0, "#ffffff"], [.55, "#b9c3d2"], [1, "#5c6a80"]]); g.fill(p, "evenodd");
      noSh(); g.strokeStyle = "rgba(0,0,0,.35)"; g.lineWidth = .6; g.stroke(p);
      g.beginPath(); g.arc(0, 0, 6.4, 0, Math.PI * 2); g.strokeStyle = "rgba(255,255,255,.45)"; g.lineWidth = .8; g.stroke();
      break;
    }
    case "lock":
      g.beginPath(); g.arc(0, -3.5, 5.2, Math.PI, 0); g.lineTo(5.2, 0); g.moveTo(-5.2, 0); g.lineTo(-5.2, -3.5);
      g.strokeStyle = lin(g, -6, 0, 6, 0, [[0, "#9aa4b4"], [.5, "#f2f5fa"], [1, "#8a94a6"]]); g.lineWidth = 2.4; g.stroke();
      sh(); rr(g, -8, -1, 16, 12, 2.5); g.fillStyle = lin(g, 0, -1, 0, 11, [[0, "#ffe48a"], [1, "#c98a10"]]); g.fill();
      noSh();
      g.fillStyle = "#5a3a00"; g.beginPath(); g.arc(0, 4, 1.7, 0, Math.PI * 2); g.fill(); g.fillRect(-.7, 4, 1.4, 4);
      shine(0, 1.4, 6, 1.6);
      break;
    // ── not on the design page: the games menu's own three, in the same style ──
    case "maze": {
      sh(); rr(g, -10.5, -10.5, 21, 21, 4); g.fillStyle = rad(g, -3, -6, 1, 19, [[0, "#c58aff"], [.5, "#7a1fff"], [1, "#30008a"]]); g.fill();
      noSh();
      g.strokeStyle = "#ffffff"; g.lineWidth = 1.5; g.lineJoin = "round"; g.lineCap = "round";
      g.beginPath();
      g.moveTo(-3.6, -7.4); g.lineTo(7.4, -7.4); g.lineTo(7.4, 7.4); g.lineTo(-7.4, 7.4); g.lineTo(-7.4, -7.4);
      g.moveTo(-3.6, -7.4); g.lineTo(-3.6, -.2); g.moveTo(-7.4, 3.6); g.lineTo(-.2, 3.6); g.lineTo(-.2, -3.6); g.lineTo(3.8, -3.6);
      g.moveTo(3.8, 7.4); g.lineTo(3.8, .2);
      g.stroke();
      g.beginPath(); g.arc(1.9, 5.4, 1.35, 0, Math.PI * 2); g.fillStyle = "#d7ff00"; g.fill();
      shine(0, -7, 8.6, 3.2);
      break;
    }
    case "snake": {
      const p = new Path2D("M-8 8.2H3.6A4 4 0 0 0 3.6 .2H-3.6A4 4 0 0 1 -3.6 -7.8H4.6");
      g.lineCap = "round"; g.lineJoin = "round";
      sh(); g.strokeStyle = "#5c7000"; g.lineWidth = 5.6; g.stroke(p); noSh();
      g.strokeStyle = lin(g, 0, -11, 0, 11, [[0, "#f2ffa8"], [.5, "#d0f000"], [1, "#8fae00"]]); g.lineWidth = 4.3; g.stroke(p);
      g.save(); g.translate(0, -1); g.strokeStyle = "rgba(255,255,255,.55)"; g.lineWidth = 1; g.stroke(p); g.restore();
      g.fillStyle = "#1a2000"; g.beginPath(); g.arc(5, -8.6, .85, 0, Math.PI * 2); g.fill();
      g.beginPath(); g.arc(9.6, -2.6, 2.4, 0, Math.PI * 2); g.fillStyle = rad(g, 9, -3.5, .2, 3, [[0, "#ffb0a0"], [.5, "#fe4648"], [1, "#a01018"]]); g.fill();
      break;
    }
    // seen from the front, three quarters down: a red racer
    case "car": {
      g.fillStyle = "#14161c";
      for (const x of [-10.8, 6.4]) { rr(g, x, 2.5, 4.4, 7.5, 1.6); g.fill(); }
      sh();
      const cabin = new Path2D("M-6.6 -1.5L-4.6 -7.6Q-4.1 -9 -2.6 -9H2.6Q4.1 -9 4.6 -7.6L6.6 -1.5Z");
      g.fillStyle = lin(g, 0, -9, 0, -1, [[0, "#ff6a5c"], [1, "#b80f1c"]]); g.fill(cabin);
      rr(g, -11, -2.2, 22, 9.4, 3.6); g.fillStyle = lin(g, 0, -2.2, 0, 7.2, [[0, "#ff5a4e"], [.5, "#e01224"], [1, "#7a0410"]]); g.fill();
      noSh();
      g.fillStyle = lin(g, 0, -7.6, 0, -2, [[0, "#dff1ff"], [1, "#3f6fa8"]]); g.fill(new Path2D("M-5 -2.2L-3.6 -6.9Q-3.4 -7.6 -2.6 -7.6H2.6Q3.4 -7.6 3.6 -6.9L5 -2.2Z"));
      for (const x of [-7.6, 7.6]) {
        g.beginPath(); g.arc(x, 1.6, 1.9, 0, Math.PI * 2); g.fillStyle = rad(g, x, 1.2, .2, 2, [[0, "#ffffff"], [1, "#ffd34d"]]); g.fill();
      }
      rr(g, -4.6, 2.4, 9.2, 2.8, 1.2); g.fillStyle = "#1c0608"; g.fill();
      g.fillStyle = "rgba(255,255,255,.4)"; g.fillRect(-8, -1.6, 16, .9);
      break;
    }
    case "back":
      sh(); g.beginPath(); g.arc(0, 0, 11, 0, Math.PI * 2);
      g.fillStyle = rad(g, -2, -5, 1, 15, [[0, "#ffffff"], [.5, "#a9b4c8"], [1, "#4c586e"]]); g.fill();
      noSh();
      g.beginPath(); g.moveTo(5.6, 0); g.lineTo(-5, 0); g.moveTo(-.6, -4.8); g.lineTo(-5.4, 0); g.lineTo(-.6, 4.8);
      g.strokeStyle = "#181a1f"; g.lineWidth = 2.4; g.lineJoin = "round"; g.lineCap = "round"; g.stroke();
      shine(0, -6, 7.5, 4.2);
      break;
    default: throw new Error(`vicon: no icon "${id}"`);
  }
  g.restore();
}

// ── the grid itself, for comparison only ──
const FONT = "Selawik";
function sans(g, str, x, y, o = {}) {
  g.save(); g.font = `${o.weight || 400} ${o.size}px ${FONT}`; g.textAlign = "center";
  if (o.shadow) dropShadow(g, o.shadow, o.blur, 0);
  g.fillStyle = o.color; g.fillText(str, x, y); g.restore();
}
function burst(g, cx, cy, c, reach) {
  g.save(); g.translate(cx, cy);
  for (let i = 0; i < 7; i++) {
    g.rotate(Math.PI * 2 / 7); g.fillStyle = lin(g, 0, 0, reach, 0, [[0, `rgba(${c},.24)`], [1, `rgba(${c},0)`]]);
    g.beginPath(); g.moveTo(0, 0); g.lineTo(reach + 10, -20 - 10 * Math.sin(i)); g.lineTo(reach + 10, 20); g.closePath(); g.fill();
  }
  g.restore();
  g.fillStyle = rad(g, cx, cy, 0, reach * .68, [[0, `rgba(${c},.5)`], [1, `rgba(${c},0)`]]); g.fillRect(0, 0, W, H);
}
function glassBar(g, y, h, top) {
  const x = -2, w = 244, tint = "24,26,31";
  g.save(); g.beginPath(); g.rect(x, y, w, h); g.clip();
  g.fillStyle = lin(g, 0, y, 0, y + h, [[0, `rgba(${tint},.55)`], [1, `rgba(${tint},.78)`]]); g.fillRect(x, y, w, h);
  g.fillStyle = "rgba(255,255,255,.10)";
  for (const [a, b] of [[.08, .17], [.3, .34], [.52, .68], [.8, .85]]) {
    g.beginPath(); g.moveTo(x + w * a, y); g.lineTo(x + w * b, y); g.lineTo(x + w * b - h * .6, y + h); g.lineTo(x + w * a - h * .6, y + h); g.fill();
  }
  g.fillStyle = lin(g, 0, y, 0, y + h * .45, [[0, "rgba(255,255,255,.3)"], [1, "rgba(255,255,255,0)"]]); g.fillRect(x, y, w, h * .45);
  g.restore();
  g.lineWidth = 1; g.strokeStyle = "rgba(0,0,0,.6)"; g.strokeRect(x + .5, y + .5, w - 1, h - 1);
  g.strokeStyle = "rgba(255,255,255,.45)"; g.strokeRect(x + 1.5, y + 1.5, w - 3, h - 3);
  g.fillStyle = "rgba(175,80,255,.95)"; g.fillRect(0, top ? y + h - 1 : y, W, 1);
}
function tile(g, x, y, on) {
  const w = 72, h = 80;
  if (!on) {
    rr(g, x + .5, y + .5, w - 1, h - 1, 6); g.fillStyle = "rgba(255,255,255,.06)"; g.fill();
    g.strokeStyle = "rgba(255,255,255,.18)"; g.lineWidth = 1; g.stroke(); return;
  }
  g.save(); rr(g, x, y, w, h, 6); g.clip();
  g.fillStyle = lin(g, 0, y, 0, y + h, [[0, "rgba(255,255,255,.34)"], [.5, "rgba(255,255,255,.1)"], [1, "rgba(255,255,255,.06)"]]); g.fillRect(x, y, w, h);
  g.fillStyle = rad(g, x + w / 2, y + h + 4, 0, w * .8, [[0, "rgba(215,255,0,.9)"], [1, "rgba(215,255,0,0)"]]); g.fillRect(x, y, w, h);
  g.fillStyle = lin(g, 0, y, 0, y + h * .45, [[0, "rgba(255,255,255,.4)"], [1, "rgba(255,255,255,0)"]]); g.fillRect(x, y, w, h * .45);
  g.restore();
  rr(g, x - .5, y - .5, w + 1, h + 1, 7); g.strokeStyle = "rgba(0,0,0,.55)"; g.lineWidth = 1; g.stroke();
  rr(g, x + .5, y + .5, w - 1, h - 1, 6); g.strokeStyle = "rgba(255,255,255,.8)"; g.stroke();
}
function drawGrid(g) {
  g.fillStyle = lin(g, 0, 0, 0, H, [[0, "#22242c"], [.6, "#181a1f"], [1, "#0b0c10"]]); g.fillRect(0, 0, W, H);
  burst(g, 180, 110, "120,40,255", 230); burst(g, 30, 250, "56,113,255", 150);
  glassBar(g, 0, 22, true); glassBar(g, 292, 28, false);
  ["wallet", "bt", "air", "games", "settings", null].forEach((id, i) => {
    const x = 6 + (i % 3) * 78, y = 30 + Math.floor(i / 3) * 88;
    tile(g, x, y, i === 1);
    if (id) vicon(g, id, x + 36, y + 36, 50, { alpha: id === "air" ? .45 : 1 });
    if (id === "air") vicon(g, "lock", x + 59, y + 64, 17);
  });
  const ink = { color: "#dce2f2", weight: 700 };
  sans(g, "Ambire Ice", 120, 16, { ...ink, size: 12, shadow: "rgba(0,0,0,.85)", blur: 3 });
  sans(g, "Bluetooth", 120, 238, { ...ink, size: 20, shadow: "rgba(0,0,0,.9)", blur: 4 });
  sans(g, "Live", 120, 262, { color: "#d7ff00", size: 11.5, shadow: "rgba(0,0,0,.9)", blur: 3 });
  sans(g, "Select", 120, 311, { ...ink, size: 12.5, shadow: "rgba(0,0,0,.85)", blur: 3 });
}
