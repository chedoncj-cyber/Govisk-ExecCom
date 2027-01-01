/* globe.js — cinematic wireframe Earth · GovRisk ExecCom */
(function () {
  'use strict';

  const canvas = document.getElementById('globe-canvas');
  if (!canvas) return;
  const ctx = canvas.getContext('2d');

  // ── Config ────────────────────────────────────────────────────────────────
  const TILT        = 23.5 * Math.PI / 180;   // Earth axial tilt
  const ROT_SPEED   = (Math.PI * 2) / 90;     // 1 full rotation per 90 s
  const SEG         = 80;                      // arc segments
  const LON_COUNT   = 18;                      // meridian lines (every 20°)
  const WIRE        = '#3EBDFA';
  const TEAL        = '#14B8A6';
  const GLOW        = 'rgba(62,189,250,';
  const TEAL_GLOW   = 'rgba(20,184,166,';

  // Financial intelligence hubs — pulsing dots + arcs
  const HUBS = [
    { lat: 51.5,  lon:   0.1, label: 'LONDON',    region: '/region/uk'             },
    { lat: 40.7,  lon: -74.0, label: 'NEW YORK',  region: '/region/north-america'  },
    { lat: 25.2,  lon:  55.3, label: 'DUBAI',     region: '/region/middle-east'    },
    { lat:  1.3,  lon: 103.8, label: 'SINGAPORE', region: '/region/southeast-asia' },
    { lat: 50.1,  lon:   8.7, label: 'FRANKFURT', region: '/region/europe'         },
    { lat: -33.8, lon: 151.2, label: 'SYDNEY',    region: '/region/asia-pacific'   },
    { lat: 35.7,  lon: 139.7, label: 'TOKYO',     region: '/region/asia-pacific'   },
  ];

  // Projected screen positions updated each frame — used for hit-testing
  const _hubPos = HUBS.map(() => ({ sx: -999, sy: -999, z: -1, visible: false }));
  let   _hoveredHub = -1;
  const ARCS = [[0,1],[0,4],[0,2],[1,3],[2,3],[4,2],[3,6],[5,3]];
  const ARC_PHASES = ARCS.map((_, i) => i * 0.13);

  let W, H, R, cx, cy, rot = 0, lastTs = 0;
  const STARS = [];

  // ── Resize ────────────────────────────────────────────────────────────────
  function resize() {
    W = canvas.width  = window.innerWidth;
    H = canvas.height = window.innerHeight;
    R  = Math.min(W, H) * 0.40;
    cx = W * 0.5;
    cy = H * 0.47;   // slightly above centre for cinematic headroom
    buildStars(420);
  }

  function buildStars(n) {
    STARS.length = 0;
    for (let i = 0; i < n; i++) {
      STARS.push({
        x  : Math.random() * W,
        y  : Math.random() * H,
        r  : Math.random() * 1.5 + 0.1,
        a  : Math.random() * 0.55 + 0.07,
        tw : Math.random() * 5 + 2,
        tp : Math.random() * Math.PI * 2,
      });
    }
  }

  // ── 3-D projection ────────────────────────────────────────────────────────
  // lat ∈ [−π/2, π/2]   lon ∈ [0, 2π]
  function project(lat, lon) {
    const x  = Math.cos(lat) * Math.sin(lon + rot);
    const y0 = Math.sin(lat);
    const z0 = Math.cos(lat) * Math.cos(lon + rot);
    // axial tilt — rotate around x-axis
    const y  = y0 * Math.cos(TILT) - z0 * Math.sin(TILT);
    const z  = y0 * Math.sin(TILT) + z0 * Math.cos(TILT);
    return { sx: cx + R * x, sy: cy - R * y, z };
  }

  function projectDeg(latDeg, lonDeg) {
    return project(latDeg * Math.PI / 180, lonDeg * Math.PI / 180);
  }

  function arcSeg(lat1, lon1, lat2, lon2, baseAlpha) {
    const a = project(lat1, lon1);
    const b = project(lat2, lon2);
    if (a.z < -0.28 && b.z < -0.28) return;
    const vis = Math.max(0, (Math.min(a.z, b.z) + 0.42) / 0.68);
    ctx.globalAlpha = baseAlpha * vis;
    ctx.beginPath();
    ctx.moveTo(a.sx, a.sy);
    ctx.lineTo(b.sx, b.sy);
    ctx.stroke();
  }

  // ── Slerp for great-circle arcs ───────────────────────────────────────────
  function latLonToVec(latDeg, lonDeg) {
    const lat = latDeg * Math.PI / 180;
    const lon = lonDeg * Math.PI / 180;
    return { x: Math.cos(lat)*Math.cos(lon), y: Math.sin(lat), z: Math.cos(lat)*Math.sin(lon) };
  }
  function slerp(a, b, t) {
    const dot = Math.min(1, Math.max(-1, a.x*b.x + a.y*b.y + a.z*b.z));
    const om  = Math.acos(dot);
    if (om < 1e-6) return { ...a };
    const s = Math.sin(om);
    const f0 = Math.sin((1-t)*om)/s, f1 = Math.sin(t*om)/s;
    return { x: f0*a.x+f1*b.x, y: f0*a.y+f1*b.y, z: f0*a.z+f1*b.z };
  }
  function projectVec(v) {
    // rotate around y-axis by 'rot', then apply tilt
    const x  =  v.x * Math.cos(rot) + v.z * Math.sin(rot);
    const z0 = -v.x * Math.sin(rot) + v.z * Math.cos(rot);
    const y  = v.y * Math.cos(TILT) - z0 * Math.sin(TILT);
    const z  = v.y * Math.sin(TILT) + z0 * Math.cos(TILT);
    return { sx: cx + R * x, sy: cy - R * y, z };
  }

  // ── Stars ─────────────────────────────────────────────────────────────────
  function drawStars(t) {
    ctx.shadowBlur = 0;
    ctx.fillStyle  = '#ffffff';
    for (const s of STARS) {
      ctx.globalAlpha = s.a * (0.76 + 0.24 * Math.sin(t / s.tw + s.tp));
      ctx.beginPath();
      ctx.arc(s.x, s.y, s.r, 0, Math.PI * 2);
      ctx.fill();
    }
  }

  // ── Wireframe grid ────────────────────────────────────────────────────────
  function drawGrid() {
    ctx.strokeStyle = WIRE;

    // Latitude rings
    const latDefs = [
      { deg: -60, w: 0.45, blur: 5,  a: 0.35 },
      { deg: -30, w: 0.60, blur: 7,  a: 0.45 },
      { deg:   0, w: 1.30, blur: 18, a: 0.90 }, // equator
      { deg:  30, w: 0.60, blur: 7,  a: 0.45 },
      { deg:  60, w: 0.45, blur: 5,  a: 0.35 },
      { deg: -75, w: 0.30, blur: 3,  a: 0.20 },
      { deg:  75, w: 0.30, blur: 3,  a: 0.20 },
    ];
    for (const ll of latDefs) {
      const lat = ll.deg * Math.PI / 180;
      ctx.lineWidth   = ll.w;
      ctx.shadowBlur  = ll.blur;
      ctx.shadowColor = ll.deg === 0 ? GLOW + '0.95)' : GLOW + '0.52)';
      for (let i = 0; i < SEG; i++) {
        arcSeg(lat, (i/SEG)*Math.PI*2, lat, ((i+1)/SEG)*Math.PI*2, ll.a);
      }
    }

    // Tropics (teal accent, matching portal teal)
    ctx.strokeStyle = TEAL;
    for (const deg of [-23.5, 23.5]) {
      const lat = deg * Math.PI / 180;
      ctx.lineWidth  = 0.50;
      ctx.shadowBlur = 5;
      ctx.shadowColor = TEAL_GLOW + '0.65)';
      for (let i = 0; i < SEG; i++) {
        arcSeg(lat, (i/SEG)*Math.PI*2, lat, ((i+1)/SEG)*Math.PI*2, 0.42);
      }
    }
    ctx.strokeStyle = WIRE;

    // Meridians
    ctx.lineWidth  = 0.50;
    ctx.shadowBlur = 6;
    ctx.shadowColor = GLOW + '0.42)';
    for (let j = 0; j < LON_COUNT; j++) {
      const lon = (j / LON_COUNT) * Math.PI * 2;
      for (let i = 0; i < SEG; i++) {
        const lat1 = -Math.PI/2 + (i/SEG)*Math.PI;
        const lat2 = -Math.PI/2 + ((i+1)/SEG)*Math.PI;
        arcSeg(lat1, lon, lat2, lon, 0.40);
      }
    }

    // Prime meridian highlight
    ctx.lineWidth  = 1.0;
    ctx.shadowBlur = 10;
    ctx.shadowColor = GLOW + '0.75)';
    for (let i = 0; i < SEG; i++) {
      arcSeg(-Math.PI/2+(i/SEG)*Math.PI, 0, -Math.PI/2+((i+1)/SEG)*Math.PI, 0, 0.62);
    }
  }

  // ── Hub dots + arcs ───────────────────────────────────────────────────────
  function drawHubs(ts) {
    const STEPS = 60;

    // Connection arcs with animated packet
    ARCS.forEach(([ai, bi], idx) => {
      const A = latLonToVec(HUBS[ai].lat, HUBS[ai].lon);
      const B = latLonToVec(HUBS[bi].lat, HUBS[bi].lon);

      // Static arc
      let prev = null;
      for (let i = 0; i <= STEPS; i++) {
        const v = slerp(A, B, i / STEPS);
        const p = projectVec(v);
        if (p.z < -0.1) { prev = null; continue; }
        if (prev) {
          const vis = Math.max(0, (Math.min(prev.z, p.z) + 0.25) / 0.6);
          ctx.globalAlpha = vis * 0.28;
          ctx.strokeStyle = WIRE;
          ctx.lineWidth   = 0.8;
          ctx.shadowBlur  = 4;
          ctx.shadowColor = GLOW + '0.5)';
          ctx.beginPath();
          ctx.moveTo(prev.sx, prev.sy);
          ctx.lineTo(p.sx, p.sy);
          ctx.stroke();
        }
        prev = p;
      }

      // Packet + trail
      const tPkt  = ((ts * 0.00018) + ARC_PHASES[idx]) % 1;
      const TRAIL = 8;
      for (let ti = TRAIL; ti >= 0; ti--) {
        const tT = (tPkt - ti * 0.014 + 1) % 1;
        const v  = slerp(A, B, tT);
        const p  = projectVec(v);
        if (p.z < 0) continue;
        const depth = Math.max(0, p.z);
        const frac  = 1 - ti / (TRAIL + 1);
        if (ti === 0) {
          // leading glow halo
          const halo = ctx.createRadialGradient(p.sx, p.sy, 0, p.sx, p.sy, 14);
          halo.addColorStop(0, GLOW + (depth * 0.6).toFixed(3) + ')');
          halo.addColorStop(1, GLOW + '0)');
          ctx.globalAlpha = 1;
          ctx.shadowBlur  = 0;
          ctx.fillStyle   = halo;
          ctx.beginPath();
          ctx.arc(p.sx, p.sy, 14, 0, Math.PI * 2);
          ctx.fill();
        }
        ctx.globalAlpha = depth * frac * (ti === 0 ? 0.95 : 0.45);
        ctx.shadowBlur  = ti === 0 ? 8 : 0;
        ctx.shadowColor = GLOW + '0.9)';
        ctx.fillStyle   = ti === 0 ? '#ffffff' : WIRE;
        ctx.beginPath();
        ctx.arc(p.sx, p.sy, ti === 0 ? 3.5 : 1.8 * frac, 0, Math.PI * 2);
        ctx.fill();
      }
    });

    // Hub dots + labels
    ctx.shadowBlur = 0;
    HUBS.forEach((hub, hi) => {
      const p = projectDeg(hub.lat, hub.lon);
      const visible = p.z >= -0.08;
      _hubPos[hi] = { sx: p.sx, sy: p.sy, z: p.z, visible };
      if (!visible) return;
      const depth   = Math.max(0, p.z);
      const pulse   = 0.5 + 0.5 * Math.sin(ts * 0.0022 + hub.lat);
      const hovered = hi === _hoveredHub;

      // Hover extra bloom
      if (hovered) {
        const hg = ctx.createRadialGradient(p.sx, p.sy, 0, p.sx, p.sy, 28);
        hg.addColorStop(0, 'rgba(62,189,250,0.22)');
        hg.addColorStop(1, 'rgba(62,189,250,0)');
        ctx.globalAlpha = 1;
        ctx.fillStyle   = hg;
        ctx.beginPath();
        ctx.arc(p.sx, p.sy, 28, 0, Math.PI * 2);
        ctx.fill();
      }

      // Pulse ring
      ctx.globalAlpha = depth * (hovered ? 0.70 : 0.45);
      ctx.strokeStyle = hovered ? '#ffffff' : WIRE;
      ctx.lineWidth   = hovered ? 1.2 : 0.9;
      ctx.shadowBlur  = 0;
      ctx.beginPath();
      ctx.arc(p.sx, p.sy, 6 + pulse * 7, 0, Math.PI * 2);
      ctx.stroke();

      // Outer glow
      const g = ctx.createRadialGradient(p.sx, p.sy, 0, p.sx, p.sy, 16);
      g.addColorStop(0, GLOW + (depth * 0.65).toFixed(3) + ')');
      g.addColorStop(1, GLOW + '0)');
      ctx.globalAlpha = 1;
      ctx.fillStyle   = g;
      ctx.beginPath();
      ctx.arc(p.sx, p.sy, 16, 0, Math.PI * 2);
      ctx.fill();

      // Core dot
      ctx.globalAlpha = depth * 0.95 + 0.05;
      ctx.shadowBlur  = hovered ? 18 : 10;
      ctx.shadowColor = GLOW + '0.9)';
      ctx.fillStyle   = hovered ? '#ffffff' : '#ffffff';
      ctx.beginPath();
      ctx.arc(p.sx, p.sy, hovered ? 4.0 : 3.0, 0, Math.PI * 2);
      ctx.fill();

      // City label + region link arrow
      if (depth > 0.14) {
        const la  = Math.min(1, (depth - 0.14) / 0.22);
        const sz  = Math.max(9, R * 0.030);
        const szS = Math.max(7, R * 0.023);
        const lY  = p.sy + 9;
        ctx.save();

        // Label text
        ctx.font         = '700 ' + sz + 'px \'IBM Plex Sans\',\'Inter\',sans-serif';
        ctx.textAlign    = 'center';
        ctx.textBaseline = 'top';
        ctx.shadowColor  = 'rgba(0,8,24,0.98)';
        ctx.shadowBlur   = 7;
        ctx.fillStyle    = 'rgba(255,255,255,' + la.toFixed(3) + ')';
        ctx.fillText(hub.label, p.sx, lY);
        ctx.shadowBlur   = 0;
        const labelColor = hovered ? 'rgba(255,255,255,' : 'rgba(190,230,255,';
        ctx.fillStyle    = labelColor + la.toFixed(3) + ')';
        ctx.fillText(hub.label, p.sx, lY);

        // Hover underline
        if (hovered) {
          const tw = ctx.measureText(hub.label).width;
          ctx.strokeStyle = 'rgba(62,189,250,' + la.toFixed(3) + ')';
          ctx.lineWidth   = 0.9;
          ctx.beginPath();
          ctx.moveTo(p.sx - tw / 2, lY + sz + 2);
          ctx.lineTo(p.sx + tw / 2, lY + sz + 2);
          ctx.stroke();
        }

        // "→ REGION" link badge below the label
        const badgeY = lY + sz + 5;
        ctx.font         = '500 ' + szS + 'px \'IBM Plex Mono\',monospace';
        ctx.textAlign    = 'center';
        ctx.textBaseline = 'top';
        ctx.shadowBlur   = 0;
        const badgeAlpha = la * (hovered ? 0.95 : 0.52);
        ctx.fillStyle    = hovered
          ? 'rgba(62,189,250,' + badgeAlpha.toFixed(3) + ')'
          : 'rgba(20,184,166,' + badgeAlpha.toFixed(3) + ')';
        ctx.fillText('↗ REGION INTEL', p.sx, badgeY);

        ctx.restore();
      }
    });
  }

  // ── Globe shell & atmosphere ───────────────────────────────────────────────
  function drawShell() {
    // Outer limb — bright glowing ring
    ctx.globalAlpha = 0.72;
    ctx.lineWidth   = 1.6;
    ctx.strokeStyle = WIRE;
    ctx.shadowBlur  = 30;
    ctx.shadowColor = GLOW + '0.95)';
    ctx.beginPath();
    ctx.arc(cx, cy, R, 0, Math.PI * 2);
    ctx.stroke();

    // Second pass — wider outer bloom
    ctx.globalAlpha = 0.28;
    ctx.lineWidth   = 4;
    ctx.shadowBlur  = 55;
    ctx.shadowColor = GLOW + '0.5)';
    ctx.beginPath();
    ctx.arc(cx, cy, R, 0, Math.PI * 2);
    ctx.stroke();

    // Atmospheric halo
    ctx.shadowBlur  = 0;
    ctx.globalAlpha = 1;
    const atm = ctx.createRadialGradient(cx, cy, R * 0.87, cx, cy, R * 1.24);
    atm.addColorStop(0,    GLOW + '0.13)');
    atm.addColorStop(0.35, GLOW + '0.06)');
    atm.addColorStop(0.72, GLOW + '0.02)');
    atm.addColorStop(1,    GLOW + '0.00)');
    ctx.fillStyle = atm;
    ctx.beginPath();
    ctx.arc(cx, cy, R * 1.24, 0, Math.PI * 2);
    ctx.fill();

    // Polar aurora (teal at poles)
    for (const [off, str] of [[-0.97, 0.08], [0.97, 0.05]]) {
      const py = cy - R * off;
      const pg = ctx.createRadialGradient(cx, py, 0, cx, py, R * 0.38);
      pg.addColorStop(0, TEAL_GLOW + str + ')');
      pg.addColorStop(1, TEAL_GLOW + '0)');
      ctx.fillStyle = pg;
      ctx.beginPath();
      ctx.arc(cx, py, R * 0.38, 0, Math.PI * 2);
      ctx.fill();
    }

    // Dark volume shading — sells the spherical depth
    const inner = ctx.createRadialGradient(
      cx - R * 0.1, cy - R * 0.14, 0,
      cx, cy, R
    );
    inner.addColorStop(0,    'rgba(2,6,20,0.00)');
    inner.addColorStop(0.52, 'rgba(2,6,20,0.05)');
    inner.addColorStop(0.82, 'rgba(2,6,20,0.20)');
    inner.addColorStop(1,    'rgba(2,6,20,0.52)');
    ctx.fillStyle = inner;
    ctx.beginPath();
    ctx.arc(cx, cy, R, 0, Math.PI * 2);
    ctx.fill();
  }

  // ── Frame ─────────────────────────────────────────────────────────────────
  function frame(ts) {
    const dt = Math.min((ts - lastTs) / 1000, 0.05);
    lastTs = ts;
    rot   += ROT_SPEED * dt;

    ctx.clearRect(0, 0, W, H);
    ctx.globalAlpha = 1;
    ctx.shadowBlur  = 0;

    drawStars(ts / 1000);
    drawGrid();
    drawHubs(ts);
    drawShell();

    ctx.globalAlpha = 1;
    ctx.shadowBlur  = 0;

    requestAnimationFrame(frame);
  }

  // ── Hub hit-test helper ───────────────────────────────────────────────────
  const HIT_R = 36; // px radius for click/hover target
  function hubAtPoint(x, y) {
    for (let i = 0; i < _hubPos.length; i++) {
      const h = _hubPos[i];
      if (!h.visible) continue;
      const dx = x - h.sx, dy = y - h.sy;
      if (dx * dx + dy * dy < HIT_R * HIT_R) return i;
    }
    return -1;
  }

  // ── Mouse interactions ────────────────────────────────────────────────────
  canvas.addEventListener('mousemove', e => {
    const rect = canvas.getBoundingClientRect();
    const hi = hubAtPoint(e.clientX - rect.left, e.clientY - rect.top);
    if (hi !== _hoveredHub) {
      _hoveredHub = hi;
      canvas.style.cursor = hi >= 0 ? 'pointer' : 'default';
    }
  });

  canvas.addEventListener('click', e => {
    const rect = canvas.getBoundingClientRect();
    const hi   = hubAtPoint(e.clientX - rect.left, e.clientY - rect.top);
    if (hi >= 0 && HUBS[hi].region) {
      window.location.href = HUBS[hi].region;
    }
  });

  canvas.addEventListener('mouseleave', () => {
    _hoveredHub = -1;
    canvas.style.cursor = 'default';
  });

  // ── Boot ──────────────────────────────────────────────────────────────────
  window.addEventListener('resize', resize);
  resize();
  requestAnimationFrame(ts => { lastTs = ts; requestAnimationFrame(frame); });

}());
