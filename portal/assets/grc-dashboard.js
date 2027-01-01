/* ── Stakeholder Lens tabs ── */
function initLensTabs() {
  const tabs   = document.querySelectorAll('.lens-tab');
  const panels = document.querySelectorAll('.lens-panel');

  tabs.forEach(tab => {
    tab.addEventListener('click', () => {
      tabs.forEach(t => t.classList.remove('active'));
      panels.forEach(p => p.classList.remove('active'));
      tab.classList.add('active');
      const target = document.getElementById('lens-' + tab.dataset.lens);
      if (target) target.classList.add('active');
    });
  });

  document.querySelectorAll('.lens-gen-btn').forEach(btn => {
    btn.addEventListener('click', () => {
      const lens      = btn.dataset.lens;
      const lensLabel = { 'head-of-compliance': 'Head of Compliance', 'head-of-risk': 'Head of Risk', 'auditor': 'Auditor' }[lens] || lens;
      const toast     = document.getElementById('lens-toast');

      btn.disabled = true;
      btn.textContent = 'Generating…';

      // Try the live portal generate endpoint; fall back to a helpful redirect
      const payload = {
        firm_name:  'Meridian Capital Partners Ltd',
        frn:        '814207',
        region:     'uk',
        governance_board_oversight:              'adequate',
        governance_policy_doc_current:           true,
        governance_policy_comprehension_rate:    78,
        governance_decision_framework:           'formal',
        risk_appetite_defined:                   true,
        risk_register_maintained:                true,
        risk_register_last_reviewed:             new Date().toISOString().slice(0,10),
        risk_critical_items:                     2,
        risk_open_items:                         12,
        risk_identification_process:             'manual',
        third_party_risk_assessed:               true,
        compliance_regulatory_monitoring:        'manual',
        compliance_training_completion_rate:     91,
        compliance_control_effectiveness:        83,
        compliance_audit_findings_open:          2,
        fca_regulatory_changes_tracked:          true,
        grc_platform_in_use:                     false,
        grc_adhoc_lens:                          lens,
      };

      fetch('/api/generate/grc_report', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
        credentials: 'include',
      })
      .then(res => {
        if (res.status === 401) throw new Error('auth');
        if (!res.ok)            throw new Error('api');
        // Consume SSE stream and watch for complete event
        const reader  = res.body.getReader();
        const decoder = new TextDecoder();
        function read() {
          reader.read().then(({ done, value }) => {
            if (done) return;
            const chunk = decoder.decode(value);
            const lines = chunk.split('\n');
            lines.forEach(line => {
              if (!line.startsWith('data:')) return;
              try {
                const evt = JSON.parse(line.slice(5).trim());
                if (evt.type === 'complete') {
                  showToast(
                    `${lensLabel} Report Ready`,
                    `${evt.filename || 'Report'} generated. Download it from the portal reports section.`,
                    'teal'
                  );
                  btn.disabled    = false;
                  btn.textContent = `Generate ${lensLabel} Report`;
                }
                if (evt.type === 'error') {
                  showToast('Generation Error', evt.message || 'Report generation failed.', 'red');
                  btn.disabled    = false;
                  btn.textContent = `Generate ${lensLabel} Report`;
                }
              } catch (_) {}
            });
            read();
          });
        }
        read();
      })
      .catch(err => {
        btn.disabled    = false;
        btn.textContent = `Generate ${lensLabel} Report`;
        if (err.message === 'auth') {
          showToast('Sign In Required', 'Log in to the GovRisk portal to generate stakeholder reports.', 'amber');
          setTimeout(() => { window.location.href = '/login?next=/grc_dashboard.html'; }, 2000);
        } else {
          showToast(`${lensLabel} Report`, 'Report generation is available in the live GovRisk portal.', 'teal');
        }
      });
    });
  });
}

function showToast(title, message, colour) {
  const toast = document.getElementById('lens-toast');
  if (!toast) return;
  toast.innerHTML = `<div class="lens-toast-title" style="color:var(--${colour})">${title}</div>${message}`;
  toast.classList.add('show');
  setTimeout(() => toast.classList.remove('show'), 5000);
}

/* ── Animated counters ── */
  function animateCount(el, target, suffix, duration) {
    const start = performance.now();
    function step(now) {
      const t = Math.min((now - start) / duration, 1);
      const ease = 1 - Math.pow(1 - t, 3);
      el.textContent = Math.round(ease * target) + suffix;
      if (t < 1) requestAnimationFrame(step);
    }
    requestAnimationFrame(step);
  }

  window.addEventListener('DOMContentLoaded', () => {
    animateCount(document.getElementById('gov-score'),     72, '%', 1200);
    animateCount(document.getElementById('risk-score'),    77, '%', 1200);
    animateCount(document.getElementById('comp-score'),    87, '%', 1200);
    animateCount(document.getElementById('overall-score'), 79, '%', 1200);

    /* Animate score bars */
    setTimeout(() => {
      document.querySelectorAll('.score-bar-fill[data-width]').forEach(el => {
        el.style.transition = 'width 1.2s ease';
        el.style.width = el.dataset.width;
      });
    }, 200);

    buildCharts();
    buildKPIs();
    initLensTabs();

    // Wire print button — CSP blocks inline onclick
    const printBtn = document.querySelector('.export-btn');
    if (printBtn) printBtn.addEventListener('click', () => window.print());
  });

  /* ── Chart.js defaults ── */
  Chart.defaults.color = '#94A3B8';
  Chart.defaults.font.family = "-apple-system, BlinkMacSystemFont, 'Segoe UI', system-ui, sans-serif";
  Chart.defaults.font.size = 11;

  function buildCharts() {
    /* ── Radar ── */
    new Chart(document.getElementById('radarChart'), {
      type: 'radar',
      data: {
        labels: ['Board Oversight', 'Policy Docs', 'Risk Appetite', 'Risk Register', 'Reg Monitoring', 'Training', 'Control Effectiveness', 'Audit Findings'],
        datasets: [{
          label: 'Meridian Capital',
          data: [90, 78, 85, 82, 88, 91, 83, 80],
          backgroundColor: 'rgba(20,184,166,0.15)',
          borderColor: '#14B8A6',
          borderWidth: 2,
          pointBackgroundColor: '#14B8A6',
          pointRadius: 4,
        }, {
          label: 'Industry Benchmark',
          data: [75, 80, 78, 75, 80, 85, 78, 75],
          backgroundColor: 'rgba(59,130,246,0.08)',
          borderColor: 'rgba(59,130,246,0.4)',
          borderWidth: 1.5,
          borderDash: [4,4],
          pointRadius: 3,
          pointBackgroundColor: '#3B82F6',
        }]
      },
      options: {
        responsive: true,
        scales: {
          r: {
            min: 0, max: 100,
            ticks: { stepSize: 25, color: '#475569', font: { size: 9 } },
            grid: { color: 'rgba(255,255,255,0.06)' },
            angleLines: { color: 'rgba(255,255,255,0.06)' },
            pointLabels: { color: '#94A3B8', font: { size: 10 } },
          }
        },
        plugins: {
          legend: { position: 'bottom', labels: { boxWidth: 10, padding: 12 } }
        }
      }
    });

    /* ── Trend Line ── */
    new Chart(document.getElementById('trendChart'), {
      type: 'line',
      data: {
        labels: ['Q3 2025', 'Q4 2025', 'Q1 2026', 'Q2 2026', 'Q3 2026'],
        datasets: [{
          label: 'Overall GRC Score',
          data: [61, 65, 70, 75, 79],
          borderColor: '#14B8A6',
          backgroundColor: 'rgba(20,184,166,0.1)',
          borderWidth: 2.5,
          tension: 0.4,
          fill: true,
          pointRadius: 5,
          pointBackgroundColor: '#14B8A6',
        }, {
          label: 'Governance',
          data: [58, 62, 66, 70, 72],
          borderColor: '#F59E0B',
          backgroundColor: 'transparent',
          borderWidth: 1.5,
          tension: 0.4,
          pointRadius: 3,
          borderDash: [4,4],
        }, {
          label: 'Compliance',
          data: [70, 74, 78, 83, 87],
          borderColor: '#22C55E',
          backgroundColor: 'transparent',
          borderWidth: 1.5,
          tension: 0.4,
          pointRadius: 3,
          borderDash: [4,4],
        }]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        scales: {
          x: { grid: { color: 'rgba(255,255,255,0.04)' } },
          y: {
            min: 40, max: 100,
            grid: { color: 'rgba(255,255,255,0.04)' },
            ticks: { callback: v => v + '%' }
          }
        },
        plugins: {
          legend: { position: 'bottom', labels: { boxWidth: 10, padding: 10 } },
          tooltip: {
            callbacks: { label: ctx => ` ${ctx.dataset.label}: ${ctx.raw}%` }
          }
        }
      }
    });

    /* ── Gauge (doughnut) ── */
    new Chart(document.getElementById('gaugeChart'), {
      type: 'doughnut',
      data: {
        datasets: [{
          data: [60, 40],
          backgroundColor: [
            'rgba(20,184,166,0.85)',
            'rgba(255,255,255,0.04)',
          ],
          borderWidth: 0,
          circumference: 180,
          rotation: 270,
        }]
      },
      options: {
        responsive: true,
        cutout: '72%',
        plugins: { legend: { display: false }, tooltip: { enabled: false } }
      }
    });

    /* ── RAG Doughnut ── */
    new Chart(document.getElementById('ragChart'), {
      type: 'doughnut',
      data: {
        labels: ['GREEN', 'AMBER', 'RED'],
        datasets: [{
          data: [12, 4, 1],
          backgroundColor: ['rgba(34,197,94,0.8)', 'rgba(245,158,11,0.8)', 'rgba(239,68,68,0.8)'],
          borderWidth: 0,
          borderRadius: 3,
        }]
      },
      options: {
        responsive: true,
        cutout: '65%',
        plugins: {
          legend: { display: false },
          tooltip: { callbacks: { label: ctx => ` ${ctx.label}: ${ctx.raw} checks` } }
        }
      }
    });
  }

  function buildKPIs() {
    const kpis = [
      { name: 'Policy Comprehension', val: '78%', target: '≥85%', status: 'amber' },
      { name: 'Training Completion',  val: '91%', target: '≥90%', status: 'green' },
      { name: 'Control Effectiveness',val: '83%', target: '≥80%', status: 'green' },
      { name: 'Open Audit Findings',  val: '2',   target: '≤5',   status: 'green' },
      { name: 'Risk Register Age',    val: '62d', target: '≤90d', status: 'green' },
      { name: 'Open Risk Items',      val: '12',  target: '≤15',  status: 'green' },
      { name: 'Critical Risk Items',  val: '2',   target: '≤1',   status: 'amber' },
      { name: 'FCA Changes Tracked',  val: '100%',target: '100%', status: 'green' },
      { name: 'GRC Platform',         val: 'No',  target: 'Yes',  status: 'red'   },
      { name: 'Board GRC Oversight',  val: 'Yes', target: 'Yes',  status: 'green' },
    ];

    const grid = document.getElementById('kpi-grid');
    kpis.forEach(k => {
      const el = document.createElement('div');
      el.className = 'kpi-row';
      el.innerHTML = `
        <span class="kpi-dot ${k.status}"></span>
        <span class="kpi-name">${k.name}</span>
        <span class="kpi-val">${k.val}</span>
        <span class="kpi-target">/ ${k.target}</span>
      `;
      grid.appendChild(el);
    });
  }
