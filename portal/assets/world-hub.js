/* world-hub.js — World Intelligence Hub · Region Globe + Report Suite · GovRisk ExecCom */
(function () {
  'use strict';

  // ── 23 Regions ────────────────────────────────────────────────────────────
  const REGIONS = [
    { slug: 'uk',              label: 'UK',            lat: 54,  lon:  -2,  color: '#3b82f6', r: 1.4 },
    { slug: 'europe',          label: 'EUROPE',        lat: 50,  lon:  10,  color: '#6366f1', r: 1.3 },
    { slug: 'north-america',   label: 'N.AMERICA',     lat: 45,  lon: -100, color: '#22c55e', r: 1.4 },
    { slug: 'latin-america',   label: 'LATAM',         lat: -15, lon:  -60, color: '#86efac', r: 1.0 },
    { slug: 'central-america', label: 'C.AMERICA',     lat: 12,  lon:  -85, color: '#a3e635', r: 0.8 },
    { slug: 'caribbean',       label: 'CARIBBEAN',     lat: 18,  lon:  -68, color: '#67e8f9', r: 0.8 },
    { slug: 'north-africa',    label: 'N.AFRICA',      lat: 25,  lon:  15,  color: '#fb923c', r: 1.0 },
    { slug: 'west-africa',     label: 'W.AFRICA',      lat: 10,  lon:   0,  color: '#fbbf24', r: 1.0 },
    { slug: 'east-africa',     label: 'E.AFRICA',      lat:  0,  lon:  37,  color: '#fcd34d', r: 1.0 },
    { slug: 'southern-africa', label: 'S.AFRICA',      lat: -28, lon:  25,  color: '#d97706', r: 1.0 },
    { slug: 'central-africa',  label: 'C.AFRICA',      lat:  0,  lon:  20,  color: '#ea580c', r: 0.9 },
    { slug: 'middle-east',     label: 'MIDDLE EAST',   lat: 25,  lon:  45,  color: '#f43f5e', r: 1.2 },
    { slug: 'south-asia',      label: 'S.ASIA',        lat: 20,  lon:  78,  color: '#14b8a6', r: 1.1 },
    { slug: 'southeast-asia',  label: 'SE ASIA',       lat:  5,  lon: 110,  color: '#0ea5e9', r: 1.1 },
    { slug: 'asia-pacific',    label: 'ASIA-PAC',      lat: 35,  lon: 130,  color: '#38bdf8', r: 1.3 },
    { slug: 'eastern-europe',  label: 'E.EUROPE',      lat: 50,  lon:  25,  color: '#a78bfa', r: 1.0 },
    { slug: 'nordic-baltic',   label: 'NORDIC',        lat: 62,  lon:  15,  color: '#818cf8', r: 0.9 },
    { slug: 'central-asia',    label: 'C.ASIA',        lat: 45,  lon:  65,  color: '#c084fc', r: 0.9 },
    { slug: 'caucasus',        label: 'CAUCASUS',      lat: 42,  lon:  44,  color: '#e879f9', r: 0.8 },
    { slug: 'indian-ocean',    label: 'INDIAN OCEAN',  lat: -18, lon:  73,  color: '#2dd4bf', r: 0.8 },
    { slug: 'oceania',         label: 'OCEANIA',       lat: -25, lon: 150,  color: '#34d399', r: 1.1 },
    { slug: 'pacific-islands', label: 'PACIFIC IS.',   lat: -16, lon: 178,  color: '#6ee7b7', r: 0.8 },
    { slug: 'africa',          label: 'AFRICA',        lat:  -2, lon:  22,  color: '#f97316', r: 0.7 },
  ];

  // ── 12 Report Types ───────────────────────────────────────────────────────
  const REPORTS = [
    { key: 'cass_health_check',     label: 'CASS Health Check',    sub: 'CASS 6 & 7 compliance',      cat: 'cass',  col: '#3b82f6' },
    { key: 'cass_resolution_pack',  label: 'Resolution Pack',       sub: 'CASS 10 readiness',          cat: 'cass',  col: '#6366f1' },
    { key: 'client_money_audit',    label: 'Client Money Audit',    sub: 'Segregation · CASS 7',       cat: 'cass',  col: '#8b5cf6' },
    { key: 'cass_breach_log',       label: 'Breach Log',            sub: 'Remediation tracking',       cat: 'cass',  col: '#a855f7' },
    { key: 'cass_oversight',        label: 'CASS Oversight',        sub: 'COOF · oversight function',  cat: 'cass',  col: '#d946ef' },
    { key: 'threat_intelligence',   label: 'Threat Intelligence',   sub: 'Fraud · insider · sanctions',cat: 'intel', col: '#14b8a6' },
    { key: 'cyber_assessment',      label: 'Cyber Assessment',      sub: 'CBEST · PS21/3 · DORA',      cat: 'cyber', col: '#06b6d4' },
    { key: 'fca_incident_response', label: 'FCA Incident Response', sub: '72hr breach notification',   cat: 'fca',   col: '#ef4444' },
    { key: 'due_diligence',         label: 'Due Diligence',         sub: 'Fit & Proper · third-party', cat: 'risk',  col: '#f59e0b' },
    { key: 'country_risk',          label: 'Country Risk',          sub: 'Sanctions · cross-border',   cat: 'risk',  col: '#f97316' },
    { key: 'executive_protection',  label: 'Exec. Protection',      sub: 'SM&CR · senior manager',     cat: 'exec',  col: '#22c55e' },
    { key: 'physical_security',     label: 'Physical Security',     sub: 'Branch · data centre audit', cat: 'phys',  col: '#10b981' },
  ];

  // ── Globe constants ───────────────────────────────────────────────────────
  const TILT      = 23.5 * Math.PI / 180;
  const ROT_SPEED = (Math.PI * 2) / 60;   // 1 rev / 60 s — faster than main globe
  const WIRE_COL  = 'rgba(62,189,250,';
  const SEG       = 60;

  let canvas, ctx, W, H, R, cx, cy, rot = 0, lastTs = 0;
  const _rPos = REGIONS.map(() => ({ sx: 0, sy: 0, z: -1, vis: false }));
  let _hovered = -1;

  // ── Projection ────────────────────────────────────────────────────────────
  function project(lat, lon) {
    const x  = Math.cos(lat) * Math.sin(lon + rot);
    const y0 = Math.sin(lat);
    const z0 = Math.cos(lat) * Math.cos(lon + rot);
    const y  = y0 * Math.cos(TILT) - z0 * Math.sin(TILT);
    const z  = y0 * Math.sin(TILT) + z0 * Math.cos(TILT);
    return { sx: cx + R * x, sy: cy - R * y, z };
  }
  function projectDeg(latD, lonD) {
    return project(latD * Math.PI / 180, lonD * Math.PI / 180);
  }

  // ── Wireframe grid ────────────────────────────────────────────────────────
  function drawGrid() {
    ctx.strokeStyle = '#3EBDFA';
    // Latitude rings
    for (const deg of [-60, -30, 0, 30, 60]) {
      const lat    = deg * Math.PI / 180;
      const isEq   = deg === 0;
      ctx.lineWidth   = isEq ? 1.2 : 0.4;
      ctx.shadowBlur  = isEq ? 14 : 4;
      ctx.shadowColor = WIRE_COL + (isEq ? '0.9)' : '0.4)');
      let prev = null;
      for (let i = 0; i <= SEG; i++) {
        const lon = (i / SEG) * Math.PI * 2;
        const p   = project(lat, lon);
        if (p.z < -0.3) { prev = null; continue; }
        const alpha = Math.max(0, (p.z + 0.42) / 0.72);
        ctx.globalAlpha = alpha * (isEq ? 0.85 : 0.35);
        if (prev) { ctx.beginPath(); ctx.moveTo(prev.sx, prev.sy); ctx.lineTo(p.sx, p.sy); ctx.stroke(); }
        prev = p;
      }
    }
    // Meridians (12)
    ctx.lineWidth  = 0.4;
    ctx.shadowBlur = 3;
    ctx.shadowColor = WIRE_COL + '0.3)';
    for (let j = 0; j < 12; j++) {
      const lon  = (j / 12) * Math.PI * 2;
      let prev   = null;
      for (let i = 0; i <= SEG; i++) {
        const lat = -Math.PI / 2 + (i / SEG) * Math.PI;
        const p   = project(lat, lon);
        if (p.z < -0.3) { prev = null; continue; }
        ctx.globalAlpha = Math.max(0, (p.z + 0.42) / 0.72) * 0.3;
        if (prev) { ctx.beginPath(); ctx.moveTo(prev.sx, prev.sy); ctx.lineTo(p.sx, p.sy); ctx.stroke(); }
        prev = p;
      }
    }
    // Outer limb glow
    ctx.globalAlpha = 0.6;
    ctx.lineWidth   = 1.4;
    ctx.strokeStyle = '#3EBDFA';
    ctx.shadowBlur  = 24;
    ctx.shadowColor = WIRE_COL + '0.9)';
    ctx.beginPath(); ctx.arc(cx, cy, R, 0, Math.PI * 2); ctx.stroke();
    // Dark depth fill
    ctx.shadowBlur = 0;
    const fill = ctx.createRadialGradient(cx, cy, 0, cx, cy, R);
    fill.addColorStop(0,    'rgba(2,8,22,0.00)');
    fill.addColorStop(0.65, 'rgba(2,8,22,0.08)');
    fill.addColorStop(1,    'rgba(2,8,22,0.45)');
    ctx.globalAlpha = 1;
    ctx.fillStyle   = fill;
    ctx.beginPath(); ctx.arc(cx, cy, R, 0, Math.PI * 2); ctx.fill();
    // Atm halo
    const atm = ctx.createRadialGradient(cx, cy, R * 0.9, cx, cy, R * 1.18);
    atm.addColorStop(0, WIRE_COL + '0.10)');
    atm.addColorStop(1, WIRE_COL + '0.00)');
    ctx.fillStyle = atm;
    ctx.beginPath(); ctx.arc(cx, cy, R * 1.18, 0, Math.PI * 2); ctx.fill();
  }

  // ── Region dots ───────────────────────────────────────────────────────────
  function drawRegions(ts) {
    ctx.shadowBlur = 0;
    REGIONS.forEach((reg, i) => {
      const p   = projectDeg(reg.lat, reg.lon);
      const vis = p.z >= -0.1;
      _rPos[i]  = { sx: p.sx, sy: p.sy, z: p.z, vis };
      if (!vis) return;

      const depth   = Math.max(0, p.z);
      const hov     = i === _hovered;
      const pulse   = 0.5 + 0.5 * Math.sin(ts * 0.0025 + i * 0.7);
      const dotR    = reg.r * (hov ? 6.5 : 4.5);
      const col     = reg.color;

      // Glow halo
      ctx.globalAlpha = depth * (hov ? 0.50 : 0.22) * (0.8 + 0.2 * pulse);
      ctx.fillStyle = col;
      ctx.shadowBlur  = hov ? 28 : 12;
      ctx.shadowColor = col;
      ctx.beginPath(); ctx.arc(p.sx, p.sy, dotR * 2.8, 0, Math.PI * 2); ctx.fill();

      // Core dot
      ctx.globalAlpha = depth * 0.90 + 0.1;
      ctx.shadowBlur  = hov ? 20 : 8;
      ctx.shadowColor = col;
      ctx.fillStyle   = hov ? '#ffffff' : col;
      ctx.beginPath(); ctx.arc(p.sx, p.sy, dotR, 0, Math.PI * 2); ctx.fill();

      // Pulse ring
      if (hov || pulse > 0.85) {
        ctx.globalAlpha = depth * 0.5 * pulse;
        ctx.strokeStyle = col;
        ctx.lineWidth   = 0.8;
        ctx.shadowBlur  = 6;
        ctx.shadowColor = col;
        ctx.beginPath(); ctx.arc(p.sx, p.sy, dotR + 5 + pulse * 6, 0, Math.PI * 2); ctx.stroke();
      }

      // Label
      if (depth > 0.12) {
        const la  = Math.min(1, (depth - 0.12) / 0.3);
        const szF = Math.max(8, R * 0.056);
        const lY  = p.sy + dotR + 4;
        ctx.save();
        ctx.font         = (hov ? '700' : '600') + ' ' + szF + 'px \'IBM Plex Mono\',monospace';
        ctx.textAlign    = 'center';
        ctx.textBaseline = 'top';
        ctx.shadowColor  = 'rgba(0,6,18,0.98)';
        ctx.shadowBlur   = 6;
        ctx.fillStyle    = hov ? '#ffffff' : col;
        ctx.globalAlpha  = la * (hov ? 0.95 : 0.78);
        ctx.fillText(reg.label, p.sx, lY);
        if (hov) {
          // "→ REGION MI" link cue
          ctx.font         = '500 ' + (szF * 0.75) + 'px \'IBM Plex Mono\',monospace';
          ctx.fillStyle    = 'rgba(62,189,250,0.90)';
          ctx.globalAlpha  = la * 0.80;
          ctx.fillText('↗ OPEN REGION', p.sx, lY + szF + 3);
        }
        ctx.restore();
      }
    });
  }

  // ── Frame ─────────────────────────────────────────────────────────────────
  function frame(ts) {
    if (!canvas) return;
    const dt = Math.min((ts - lastTs) / 1000, 0.05);
    lastTs = ts;
    rot   += ROT_SPEED * dt;
    const s = window.devicePixelRatio || 1;
    ctx.clearRect(0, 0, canvas.width / s, canvas.height / s);
    ctx.globalAlpha = 1;
    ctx.shadowBlur  = 0;
    drawGrid();
    drawRegions(ts);
    requestAnimationFrame(frame);
  }

  // ── Hit test ──────────────────────────────────────────────────────────────
  const HIT_R = 46;
  function regionAtPoint(x, y) {
    // Pick the NEAREST visible region to the pointer.
    let best = -1, bestD = Infinity;
    for (let i = 0; i < _rPos.length; i++) {
      const p = _rPos[i];
      if (!p.vis) continue;
      const d = (x - p.sx) ** 2 + (y - p.sy) ** 2;
      if (d < bestD) { bestD = d; best = i; }
    }
    if (best < 0) return -1;
    // Register a hit if the pointer is within a generous radius of a dot OR
    // anywhere inside the globe disc — so clicking the globe always opens the
    // nearest region instead of needing a pixel-perfect hit on a small,
    // constantly-rotating dot (which made clicks feel like they did nothing).
    const inDisc = (x - cx) ** 2 + (y - cy) ** 2 <= (R * 1.05) ** 2;
    if (bestD <= HIT_R * HIT_R || inDisc) return best;
    return -1;
  }

  // ── Resize ────────────────────────────────────────────────────────────────
  function resize() {
    if (!canvas) return;
    const wrap = canvas.parentElement;
    const side = Math.min(wrap.clientWidth || 400, 500);
    canvas.style.width  = side + 'px';
    canvas.style.height = side + 'px';
    const s = window.devicePixelRatio || 1;
    canvas.width  = side * s;
    canvas.height = side * s;
    ctx.setTransform(s, 0, 0, s, 0, 0);
    W = side; H = side;
    R  = side * 0.38;
    cx = W * 0.5;
    cy = H * 0.48;
  }

  // ── Build report cards ────────────────────────────────────────────────────
  function buildReportCards() {
    const wrap = document.getElementById('world-hub-reports');
    if (!wrap) return;
    wrap.innerHTML = REPORTS.map(r => `
      <div class="wh-report-card" data-cat="${r.cat}" data-key="${r.key}"
           style="--wh-col:${r.col}" tabindex="0" role="button"
           aria-label="Open ${r.label} report suite">
        <div class="wh-rc-top">
          <span class="wh-rc-cat" style="color:${r.col};border-color:${r.col}20">${r.cat.toUpperCase()}</span>
          <span class="wh-rc-arr">↗</span>
        </div>
        <div class="wh-rc-name">${r.label}</div>
        <div class="wh-rc-sub">${r.sub}</div>
        <div class="wh-rc-bar" style="background:${r.col}"></div>
      </div>
    `).join('');

    wrap.querySelectorAll('.wh-report-card').forEach(card => {
      const open = () => {
        wrap.querySelectorAll('.wh-report-card.nk-active').forEach(c => c.classList.remove('nk-active'));
        card.classList.add('nk-active');
        openRSOverlay(card.dataset.cat, card.dataset.key);
      };
      card.addEventListener('click',   open);
      card.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') open(); });
    });
  }

  // ── RS Overlay ────────────────────────────────────────────────────────────
  function openRSOverlay(filterCat, highlightKey) {
    const overlay = document.getElementById('rs-overlay');
    if (!overlay) return;
    buildRSGrid(filterCat, highlightKey);
    overlay.classList.add('rs-overlay--open');
    overlay.setAttribute('aria-hidden', 'false');
    document.body.style.overflow = 'hidden';
  }
  function closeRSOverlay() {
    const overlay = document.getElementById('rs-overlay');
    if (!overlay) return;
    overlay.classList.remove('rs-overlay--open');
    overlay.setAttribute('aria-hidden', 'true');
    document.body.style.overflow = '';
  }

  function buildRSGrid(activeCat, highlightKey) {
    const grid = document.getElementById('rs-overlay-grid');
    if (!grid) return;
    grid.innerHTML = REPORTS.map(r => `
      <div class="rso-card${r.key === highlightKey ? ' rso-card--active' : ''}"
           data-cat="${r.cat}" data-key="${r.key}"
           style="--rso-col:${r.col}" tabindex="0" role="button"
           aria-label="Generate ${r.label}">
        <div class="rso-card-accent" style="background:${r.col}"></div>
        <div class="rso-cat" style="color:${r.col}">${r.cat.toUpperCase()}</div>
        <div class="rso-name">${r.label}</div>
        <div class="rso-sub">${r.sub}</div>
        <button class="rso-gen-btn" style="border-color:${r.col}30;color:${r.col}">
          <svg width="11" height="11" fill="none" stroke="currentColor" stroke-width="2.2" viewBox="0 0 24 24">
            <polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"/>
          </svg>
          Generate
        </button>
      </div>
    `).join('');

    grid.querySelectorAll('.rso-gen-btn').forEach(btn => {
      btn.addEventListener('click', e => {
        e.stopPropagation();
        const card = btn.closest('[data-key]');
        navigateToReport(card.dataset.cat, card.dataset.key);
      });
    });
    grid.querySelectorAll('.rso-card').forEach(card => {
      card.addEventListener('click', () => navigateToReport(card.dataset.cat, card.dataset.key));
      card.addEventListener('keydown', e => {
        if (e.key === 'Enter' || e.key === ' ') navigateToReport(card.dataset.cat, card.dataset.key);
      });
    });
  }

  function navigateToReport(cat, key) {
    closeRSOverlay();
    // Click the category filter in the main report suite
    const filterBtn = document.querySelector(`.filter-btn[data-cat="${cat}"]`);
    if (filterBtn) filterBtn.click();
    // Try to find the specific report card and click it
    const reportCard = document.querySelector(`[data-type="${key}"], [data-report="${key}"], .report-card[data-key="${key}"]`);
    if (reportCard) {
      setTimeout(() => {
        reportCard.scrollIntoView({ behavior: 'smooth', block: 'center' });
        reportCard.click();
      }, 200);
    } else {
      // Fallback: scroll to report suite section
      const suite = document.querySelector('.section-video-zone, #reports-grid');
      if (suite) suite.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }
  }

  // ── Boot (safe for bottom-of-body script position) ───────────────────────
  function init() {
    canvas = document.getElementById('region-globe');
    if (!canvas) return;
    ctx = canvas.getContext('2d');

    resize();
    window.addEventListener('resize', resize);

    // Mouse events on region globe
    canvas.addEventListener('mousemove', e => {
      const rect = canvas.getBoundingClientRect();
      const s    = canvas.width / parseInt(canvas.style.width || canvas.offsetWidth);
      const hi   = regionAtPoint(
        (e.clientX - rect.left),
        (e.clientY - rect.top)
      );
      if (hi !== _hovered) {
        _hovered = hi;
        canvas.style.cursor = hi >= 0 ? 'pointer' : 'default';
      }
    });
    canvas.addEventListener('mouseleave', () => { _hovered = -1; canvas.style.cursor = 'default'; });
    canvas.addEventListener('click', e => {
      const rect = canvas.getBoundingClientRect();
      const hi   = regionAtPoint(e.clientX - rect.left, e.clientY - rect.top);
      if (hi >= 0) window.location.href = '/region/' + REGIONS[hi].slug;
    });
    // Touch
    canvas.addEventListener('touchend', e => {
      const t    = e.changedTouches[0];
      const rect = canvas.getBoundingClientRect();
      const hi   = regionAtPoint(t.clientX - rect.left, t.clientY - rect.top);
      if (hi >= 0) window.location.href = '/region/' + REGIONS[hi].slug;
    }, { passive: true });

    // RS overlay close
    const closeBtn = document.getElementById('rs-close-btn');
    if (closeBtn) closeBtn.addEventListener('click', closeRSOverlay);
    document.getElementById('rs-overlay')?.addEventListener('click', e => {
      if (e.target.id === 'rs-overlay') closeRSOverlay();
    });
    document.addEventListener('keydown', e => {
      if (e.key === 'Escape') closeRSOverlay();
    });

    buildReportCards();

    requestAnimationFrame(ts => { lastTs = ts; requestAnimationFrame(frame); });
  }

  // Fire immediately if DOM is ready, otherwise wait
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }

}());
