/* ===== Govisk ExecCom — Cyber Binary Globe ===== */
(function () {
  'use strict';

  const canvas = document.getElementById('cyber-globe-canvas');
  if (!canvas) return;
  const ctx = canvas.getContext('2d');

  const SIZE   = 320;
  const CX     = SIZE / 2;
  const CY     = SIZE / 2;
  const R      = 142;

  canvas.width  = SIZE;
  canvas.height = SIZE;

  const BINARY = '10101010111100001101010101111110';
  let rotDeg = 0;

  // ── Math helpers ──────────────────────────────────────────────────────────────
  function toSphere(lat, lng) {
    const phi   = (90 - lat)  * Math.PI / 180;
    const theta = (lng + rotDeg) * Math.PI / 180;
    return {
      x: Math.sin(phi) * Math.cos(theta),
      y: Math.cos(phi),
      z: Math.sin(phi) * Math.sin(theta)
    };
  }

  function proj(lat, lng) {
    const p = toSphere(lat, lng);
    return { sx: CX + p.x * R, sy: CY - p.y * R, z: p.z };
  }

  function clipHemi(pts) {
    if (!pts.length) return [];
    const out = [];
    for (let i = 0, n = pts.length; i < n; i++) {
      const a = pts[i], b = pts[(i + 1) % n];
      if (a.z >= 0) out.push(a);
      if ((a.z >= 0) !== (b.z >= 0)) {
        const t = a.z / (a.z - b.z);
        out.push({ sx: a.sx + t * (b.sx - a.sx), sy: a.sy + t * (b.sy - a.sy), z: 0 });
      }
    }
    return out;
  }

  // ── Continent polygon data ────────────────────────────────────────────────────
  const CONTINENTS = [
    {
      label: 'AFRICA',
      coords: [
        [35.8,-5.9],[34.0,-6.8],[31.0,-9.8],[28.5,-12.5],[23.0,-16.5],
        [21.0,-17.0],[15.0,-17.5],[12.5,-16.8],[10.5,-15.0],[9.0,-13.5],
        [7.0,-11.5],[5.0,-5.5],[4.5,1.5],[4.0,2.5],[6.5,3.0],
        [4.0,6.5],[4.0,8.5],[2.0,9.5],[0.5,8.5],[0.0,9.0],
        [-1.0,9.3],[-3.0,10.0],[-5.0,12.0],[-6.0,12.2],[-8.5,13.0],
        [-15.0,12.0],[-17.0,11.8],[-22.5,14.5],[-28.5,16.5],
        [-33.5,18.5],[-34.5,20.0],[-34.0,26.0],[-30.0,30.5],
        [-26.0,32.5],[-22.0,35.5],[-18.0,37.5],[-15.0,40.5],
        [-10.0,40.5],[-7.0,39.5],[-4.5,39.5],[-2.0,41.0],
        [0.0,41.5],[2.0,41.0],[5.0,43.0],[10.0,44.0],[11.5,43.5],
        [15.0,41.5],[18.0,39.5],[20.0,37.5],[22.0,36.5],[24.0,35.0],
        [27.0,34.0],[30.0,32.5],[31.2,30.0],[31.0,25.0],[32.5,13.5],
        [37.0,10.0],[37.5,9.0],[36.5,5.0],[36.0,1.0],[35.8,-5.9]
      ]
    },
    {
      label: 'EUROPE',
      coords: [
        [36.0,-9.0],[38.5,-1.5],[40.0,-0.5],[43.5,3.2],[43.5,7.5],
        [44.0,8.0],[44.5,12.0],[43.5,13.5],[40.5,14.5],[38.0,15.5],
        [40.0,18.5],[42.0,19.5],[42.0,22.0],[42.0,26.5],[42.0,28.0],
        [43.5,28.5],[44.0,28.8],[45.5,29.5],[46.5,30.5],[47.0,37.5],
        [42.0,43.5],[45.5,49.5],[47.5,53.5],[55.0,59.0],[60.0,28.0],
        [60.5,24.5],[65.0,25.5],[68.5,28.0],[70.5,28.0],[71.5,25.5],
        [71.5,22.0],[70.5,18.5],[68.0,14.0],[63.5,9.5],[62.0,5.5],
        [57.5,8.0],[56.0,10.5],[57.5,11.5],[55.5,12.5],[54.5,12.0],
        [54.0,10.0],[53.5,8.0],[52.5,5.0],[51.0,2.0],[50.5,0.0],
        [51.0,-2.0],[50.0,-5.5],[53.5,-10.0],[51.5,-10.0],[50.0,-10.0],
        [48.5,-4.5],[47.0,-2.0],[45.5,-1.0],[43.5,-1.5],[43.5,-4.0],
        [41.5,-8.5],[37.0,-7.5],[36.0,-9.0]
      ]
    },
    {
      label: 'ASIA',
      coords: [
        [41,28],[41,36],[42,41],[43,47],[40,50],
        [37,54],[22,59],[23,57],[26,57],[23,68],
        [22,70],[20,73],[8,77],[8,80],[12,80],
        [16,82],[21,87],[22,92],[18,100],[5,100],
        [1,104],[11,107],[20,107],[22,114],[30,122],
        [35,120],[38,122],[42,130],[48,140],[52,141],
        [56,140],[60,162],[64,170],[68,162],[70,150],
        [73,120],[73,90],[73,73],[67,64],[60,60],
        [55,60],[50,58],[44,50],[42,41],[41,28]
      ]
    },
    {
      label: 'N. AMERICA',
      coords: [
        [71,-141],[65,-168],[57,-153],[58,-137],[55,-130],
        [49,-124],[40,-124],[37,-122],[32,-117],[22,-106],
        [15,-93],[9,-79],[10,-75],[12,-72],[18,-66],
        [25,-77],[25,-80],[30,-81],[35,-76],[41,-70],
        [44,-63],[47,-53],[52,-56],[58,-62],[62,-78],
        [65,-83],[68,-87],[72,-80],[76,-82],[80,-95],
        [80,-115],[72,-128],[70,-135],[71,-141]
      ]
    },
    {
      label: 'L. AMERICA',
      coords: [
        [12,-72],[11,-64],[6,-61],[4,-52],[0,-51],
        [-3,-39],[-8,-35],[-13,-38],[-20,-40],[-23,-43],
        [-29,-50],[-33,-53],[-38,-57],[-41,-63],[-47,-66],
        [-52,-69],[-55,-67],[-50,-68],[-46,-75],[-38,-73],
        [-30,-71],[-22,-70],[-18,-70],[-8,-80],[-2,-81],
        [0,-80],[4,-77],[8,-77],[10,-75],[12,-72]
      ]
    },
    {
      label: 'AUSTRALIA',
      coords: [
        [-14,130],[-14.5,129],[-15,128.5],[-14.5,127],[-15.5,124.5],
        [-16.5,123.5],[-19.5,122],[-20.5,120],[-22,114],
        [-25.5,113.5],[-26.5,114],[-29.5,115],[-32,115.5],
        [-34.5,116],[-35.5,117.5],[-34.5,119],[-34,122.5],[-33.5,124],
        [-33,126],[-33.5,134.5],[-33.5,135.5],[-32.5,137],
        [-35,138.5],[-37.5,140],[-38.5,141.5],[-39,146.5],
        [-37,149.5],[-36.5,150.5],[-34,151.5],[-31,153],
        [-27.5,153.5],[-24.5,151.5],[-22,150],[-20.5,149],
        [-18.5,146.5],[-16.5,145.5],[-15,145.5],[-13.5,143.5],
        [-13,141],[-13.5,136.5],[-14,135.5],[-14.5,135],[-14,133.5],
        [-14,130]
      ]
    }
  ];

  // ── Draw a continent with binary code fill ────────────────────────────────────
  function drawContinent(visible) {
    if (visible.length < 3) return;

    let minX = Infinity, maxX = -Infinity, minY = Infinity, maxY = -Infinity;
    for (const p of visible) {
      if (p.sx < minX) minX = p.sx;
      if (p.sx > maxX) maxX = p.sx;
      if (p.sy < minY) minY = p.sy;
      if (p.sy > maxY) maxY = p.sy;
    }

    ctx.save();

    // Clip to the projected polygon
    ctx.beginPath();
    ctx.moveTo(visible[0].sx, visible[0].sy);
    for (let i = 1; i < visible.length; i++) ctx.lineTo(visible[i].sx, visible[i].sy);
    ctx.closePath();
    ctx.clip();

    // Dark land background
    ctx.fillStyle = 'rgba(0, 18, 8, 0.72)';
    ctx.fillRect(minX - 1, minY - 1, maxX - minX + 2, maxY - minY + 2);

    // Binary text fill — rows of characters, shifted by rotation
    const FONT_H  = 6;
    const LINE_H  = 7.5;
    const CHAR_W  = 4.2;
    ctx.font = `${FONT_H}px "IBM Plex Mono", "Courier New", monospace`;
    ctx.textBaseline = 'top';

    const rowOffset  = (rotDeg * 1.4) % LINE_H;
    const colOffset  = (rotDeg * 0.9) % CHAR_W;
    let baseCharIdx  = Math.floor(rotDeg * 2.3) % BINARY.length;

    for (let y = minY - rowOffset; y < maxY + LINE_H; y += LINE_H) {
      let charIdx = (baseCharIdx + Math.floor((y - minY) * 1.7)) % BINARY.length;
      let x = minX - colOffset;
      while (x < maxX + CHAR_W) {
        const ch = BINARY[((charIdx % BINARY.length) + BINARY.length) % BINARY.length];
        // '1' brighter, '0' dimmer — gives matrix depth
        ctx.fillStyle = ch === '1'
          ? 'rgba(0, 255, 110, 0.75)'
          : 'rgba(0, 200, 80,  0.28)';
        ctx.fillText(ch, x, y);
        charIdx++;
        x += CHAR_W;
      }
      baseCharIdx = (baseCharIdx + 5) % BINARY.length;
    }

    ctx.restore();

    // Continent outline — bright cyber green
    ctx.beginPath();
    ctx.moveTo(visible[0].sx, visible[0].sy);
    for (let i = 1; i < visible.length; i++) ctx.lineTo(visible[i].sx, visible[i].sy);
    ctx.closePath();
    ctx.strokeStyle = 'rgba(0, 255, 110, 0.70)';
    ctx.lineWidth   = 1.1;
    ctx.stroke();
  }

  // ── Lat / lng grid ────────────────────────────────────────────────────────────
  function drawGrid() {
    ctx.strokeStyle = 'rgba(0, 255, 110, 0.055)';
    ctx.lineWidth   = 0.6;

    // Latitude rings
    for (let lat = -60; lat <= 60; lat += 30) {
      ctx.beginPath();
      let first = true;
      for (let lng = 0; lng <= 360; lng += 3) {
        const p = proj(lat, lng);
        if (p.z >= -0.05) {
          if (first) { ctx.moveTo(p.sx, p.sy); first = false; }
          else ctx.lineTo(p.sx, p.sy);
        } else { first = true; }
      }
      ctx.stroke();
    }

    // Meridian lines
    for (let lng = 0; lng < 360; lng += 30) {
      ctx.beginPath();
      let first = true;
      for (let lat = -80; lat <= 80; lat += 4) {
        const p = proj(lat, lng);
        if (p.z >= -0.05) {
          if (first) { ctx.moveTo(p.sx, p.sy); first = false; }
          else ctx.lineTo(p.sx, p.sy);
        } else { first = true; }
      }
      ctx.stroke();
    }
  }

  // ── Main draw ─────────────────────────────────────────────────────────────────
  function draw() {
    ctx.clearRect(0, 0, SIZE, SIZE);

    // ── Globe sphere background ──
    const bg = ctx.createRadialGradient(CX - R * 0.28, CY - R * 0.32, R * 0.08, CX, CY, R);
    bg.addColorStop(0, 'rgba(0, 28, 14, 0.97)');
    bg.addColorStop(0.6, 'rgba(0, 15,  8, 0.98)');
    bg.addColorStop(1,   'rgba(0,  6,  3, 0.99)');

    ctx.beginPath();
    ctx.arc(CX, CY, R, 0, Math.PI * 2);
    ctx.fillStyle = bg;
    ctx.fill();

    // Clip all rendering to the sphere
    ctx.save();
    ctx.beginPath();
    ctx.arc(CX, CY, R, 0, Math.PI * 2);
    ctx.clip();

    drawGrid();

    for (const cont of CONTINENTS) {
      const pts     = cont.coords.map(([lat, lng]) => proj(lat, lng));
      const visible = clipHemi(pts);
      drawContinent(visible);
    }

    ctx.restore();

    // ── Outer glow ──
    const glow = ctx.createRadialGradient(CX, CY, R * 0.82, CX, CY, R * 1.22);
    glow.addColorStop(0,   'rgba(0, 255, 110, 0.00)');
    glow.addColorStop(0.35,'rgba(0, 255, 110, 0.14)');
    glow.addColorStop(0.7, 'rgba(0, 255, 110, 0.06)');
    glow.addColorStop(1,   'rgba(0, 255, 110, 0.00)');

    ctx.beginPath();
    ctx.arc(CX, CY, R * 1.1, 0, Math.PI * 2);
    ctx.strokeStyle = glow;
    ctx.lineWidth   = 18;
    ctx.stroke();

    // ── Crisp edge ring ──
    ctx.beginPath();
    ctx.arc(CX, CY, R, 0, Math.PI * 2);
    ctx.strokeStyle = 'rgba(0, 255, 110, 0.38)';
    ctx.lineWidth   = 1.2;
    ctx.stroke();

    // ── Specular highlight ──
    const spec = ctx.createRadialGradient(
      CX - R * 0.38, CY - R * 0.42, 0,
      CX - R * 0.38, CY - R * 0.42, R * 0.52
    );
    spec.addColorStop(0,   'rgba(0, 255, 110, 0.07)');
    spec.addColorStop(1,   'rgba(0, 255, 110, 0.00)');
    ctx.beginPath();
    ctx.arc(CX, CY, R, 0, Math.PI * 2);
    ctx.fillStyle = spec;
    ctx.fill();
  }

  // ── Render loop ───────────────────────────────────────────────────────────────
  let lastTs = 0;
  function loop(ts) {
    const dt  = Math.min(ts - lastTs, 50);
    lastTs    = ts;
    rotDeg    = (rotDeg + dt * 0.012) % 360;
    draw();
    requestAnimationFrame(loop);
  }
  requestAnimationFrame(loop);

})();
