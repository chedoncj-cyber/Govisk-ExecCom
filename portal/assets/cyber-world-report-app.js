'use strict';
/* global Chart */ // Chart.js loaded via CDN <script> tag in cyber_world_report.html

// ── Cyber Region Configuration ────────────────────────────────────────────────
const CYBER_REGIONS = {
  'uk': {
    flag: '🇬🇧',
    name: 'United Kingdom',
    accent: '#06B6D4',
    accentDim: 'rgba(6,182,212,0.12)',
    countries: 'United Kingdom',
    apiUrl: '/api/cyber-updates/uk',
    regulators: 'BoE · PRA · FCA · PSR · OPBAS · HMRC · OFSI · OTSI · CMA · NCA · SFO · JFSC · GFSC-GG · IOMFSA · GFSC-GI · NCSC · FCA/CBEST · ICO · Ofcom · NPSA',
    flagSvg: `<svg class="rg-flag-svg" viewBox="0 0 60 60" fill="none" xmlns="http://www.w3.org/2000/svg" style="clip-path:circle(50%)"><rect width="60" height="60" fill="#012169"/><polygon points="0,0 7,0 60,54 60,60 53,60 0,6" fill="white"/><polygon points="53,0 60,0 60,6 7,60 0,60 0,54" fill="white"/><polygon points="0,0 3,0 30,28 30,32 0,7" fill="#C8102E"/><polygon points="57,0 60,0 60,7 30,32 30,28" fill="#C8102E"/><polygon points="0,53 0,60 3,60 30,32 30,28" fill="#C8102E"/><polygon points="57,60 60,60 60,53 30,28 30,32" fill="#C8102E"/><rect x="22" y="0" width="16" height="60" fill="white"/><rect x="0" y="21" width="60" height="18" fill="white"/><rect x="25" y="0" width="10" height="60" fill="#C8102E"/><rect x="0" y="25" width="60" height="10" fill="#C8102E"/><circle cx="22" cy="17" r="13" fill="rgba(255,255,255,0.10)"/></svg>`,
  },
  'north-america': {
    flag: '🌎',
    name: 'North America',
    accent: '#3B82F6',
    accentDim: 'rgba(59,130,246,0.12)',
    countries: 'USA · Canada',
    apiUrl: '/api/cyber-updates/north-america',
    regulators: 'CISA · FBI Cyber · NSA/CNMF · CCCS · CSE · SEC · FRB · OCC · CFTC · CFPB · FINRA · FinCEN · FDIC · OSFI · OSC · FINTRAC',
  },
  'latin-america': {
    flag: '🌎',
    name: 'Latin America',
    accent: '#F59E0B',
    accentDim: 'rgba(245,158,11,0.12)',
    countries: 'Brazil · Mexico · Colombia · Chile · Peru',
    apiUrl: '/api/cyber-updates/latin-america',
    regulators: 'CERT.br · ANPD · UNAM-CERT · BCB · CVM · CMF Chile · SFC Colombia · BCRA · BCP Paraguay · BCU Uruguay · GAFILAT',
  },
  'europe': {
    flag: '🇪🇺',
    name: 'Europe',
    accent: '#8B5CF6',
    accentDim: 'rgba(139,92,246,0.12)',
    countries: 'EU · Germany · France · Netherlands · Spain',
    apiUrl: '/api/cyber-updates/europe',
    regulators: 'ENISA · CERT-EU · BSI · ANSSI · Europol EC3 · ECB/SSM · EBA · ESMA · BaFin · AMF · ACPR · CONSOB · CNMV · CSSF · CBI Ireland · FINMA · MFSA · CySEC · MNB · HNB',
    flagSvg: `<svg class="rg-flag-svg" viewBox="0 0 60 60" xmlns="http://www.w3.org/2000/svg" style="clip-path:circle(50%)"><rect width="60" height="60" fill="#003399"/><g fill="#FFCC00" text-anchor="middle" dominant-baseline="central" font-size="6" font-family="serif"><text x="30" y="15">★</text><text x="37.5" y="17">★</text><text x="43" y="22.5">★</text><text x="45" y="30">★</text><text x="43" y="37.5">★</text><text x="37.5" y="43">★</text><text x="30" y="45">★</text><text x="22.5" y="43">★</text><text x="17" y="37.5">★</text><text x="15" y="30">★</text><text x="17" y="22.5">★</text><text x="22.5" y="17">★</text></g><circle cx="22" cy="17" r="13" fill="rgba(255,255,255,0.08)"/></svg>`,
  },
  'asia-pacific': {
    flag: '🌏',
    name: 'Asia-Pacific',
    accent: '#14B8A6',
    accentDim: 'rgba(20,184,166,0.12)',
    countries: 'Singapore · Japan · India · Australia · China',
    apiUrl: '/api/cyber-updates/asia-pacific',
    regulators: 'CSA · JPCERT/CC · ASD/ACSC · CNCERT · JFSA · BOJ · HKMA · SFC HK · FSC Korea · FSS · CSRC · NFRA · APRA · RBNZ · FMA NZ',
  },
  'africa': {
    flag: '🌍',
    name: 'Africa',
    accent: '#EF4444',
    accentDim: 'rgba(239,68,68,0.12)',
    countries: 'South Africa · Nigeria · Kenya',
    apiUrl: '/api/cyber-updates/africa',
    regulators: 'ngCERT · CSIRT-SA · KE-CIRT/CC · AFRIPOL · SARB · CBN · FSCA · CBK · BoG · GIABA · EASRA · WASRA',
  },
  'middle-east': {
    flag: '🌙',
    name: 'Middle East & North Africa',
    accent: '#c2860a',
    accentDim: 'rgba(194,134,10,0.12)',
    countries: 'UAE · Saudi Arabia · Bahrain · Qatar · Israel · Kuwait',
    apiUrl: '/api/cyber-updates/middle-east',
    regulators: 'UAECTRA · NESA · NCA Saudi · CBUAE · SCA · DFSA · FSRA · SAMA · CMA Saudi · QCB · QFCRA · CBB · CBK Kuwait · CBO Oman · Bank of Israel · ISA · CBRT · BDDK · MENAFATF',
  },
  'south-asia': {
    flag: '🌏',
    name: 'South Asia',
    accent: '#f97316',
    accentDim: 'rgba(249,115,22,0.12)',
    countries: 'India · Pakistan · Bangladesh · Sri Lanka · Nepal',
    apiUrl: '/api/cyber-updates/south-asia',
    regulators: 'CERT-In · C3i Hub · PakCERT · BGD e-GOV CIRT · RBI · SEBI · IFSCA · SBP · SECP · BB · BSEC · CBSL · NRB Nepal · MMA',
  },
  'southeast-asia': {
    flag: '🌏',
    name: 'Southeast Asia',
    accent: '#10b981',
    accentDim: 'rgba(16,185,129,0.12)',
    countries: 'Singapore · Malaysia · Indonesia · Thailand · Philippines · Vietnam',
    apiUrl: '/api/cyber-updates/southeast-asia',
    regulators: 'CSA · MyCERT · ID-SIRTII/CC · ThaiCERT · DICT-CIRT · MAS · BNM · SC Malaysia · Labuan FSA · BI · OJK · BOT · BSP · SBV · NBC Cambodia',
  },
  'eastern-europe': {
    flag: '🌍',
    name: 'Eastern Europe & CIS',
    accent: '#6366f1',
    accentDim: 'rgba(99,102,241,0.12)',
    countries: 'Russia · Ukraine · Kazakhstan · Georgia · Belarus',
    apiUrl: '/api/cyber-updates/eastern-europe',
    regulators: 'CERT-UA · BI.ZONE · KZ-CERT · Europol EC3 · KNF Poland · CNB Czech · BNR Romania · NBU · Bank of Russia · NBS Serbia · Bank of Albania · CBBH · CBK Kosovo · NBM Moldova · CBCG',
  },
  'nordic-baltic': {
    flag: '🇸🇪',
    name: 'Nordic & Baltic',
    accent: '#0ea5e9',
    accentDim: 'rgba(14,165,233,0.12)',
    countries: 'Sweden · Norway · Denmark · Finland · Iceland · Estonia · Latvia · Lithuania',
    apiUrl: '/api/cyber-updates/nordic-baltic',
    regulators: 'NCSC-NO · NCSC-SE · NCSC-FI · CERT-EE · CERT-LV · CERT-LT · Finanstilsynet (NO) · Finanstilsynet (DK) · Finansinspektionen (SE) · Fin-FSA · CB Iceland · Finantsinspektsioon (EE)',
  },
  'caribbean': {
    flag: '🌊',
    name: 'Caribbean & Offshore Centers',
    accent: '#06b6d4',
    accentDim: 'rgba(6,182,212,0.12)',
    countries: 'Cayman Islands · BVI · Bermuda · Bahamas · Trinidad & Tobago · Jamaica',
    apiUrl: '/api/cyber-updates/caribbean',
    regulators: 'EC-CERT · CIRT-TT · OAS/CICTE · ECCB · ECSRC · CIMA · BMA · SCB Bahamas · BVIFSC · FSC Jamaica · CBTT · TTSEC · CFATF',
  },
  'oceania': {
    flag: '🦘',
    name: 'Oceania & Pacific',
    accent: '#84cc16',
    accentDim: 'rgba(132,204,22,0.12)',
    countries: 'Australia · New Zealand · Fiji · Papua New Guinea · Pacific Islands',
    apiUrl: '/api/cyber-updates/oceania',
    regulators: 'ASD/ACSC · CERT NZ · GCSB · AFP Cyber · ASIC · APRA · RBA · AUSTRAC · RBNZ · FMA NZ',
  },
  'central-america': {
    flag: '🌿',
    name: 'Central America',
    accent: '#16a34a',
    accentDim: 'rgba(22,163,74,0.12)',
    countries: 'Costa Rica · Guatemala · Honduras · El Salvador · Nicaragua · Panama · Belize',
    apiUrl: '/api/cyber-updates/central-america',
    regulators: 'MICITT CSIRT · CIRT-Panama · OAS/CICTE · CNBV · Banxico · SSF El Salvador · SBP Panama · SUGEF · CNBS Honduras · SIB Guatemala · SIBOIF',
  },
  'north-africa': {
    flag: '🌍',
    name: 'North Africa',
    accent: '#d97706',
    accentDim: 'rgba(217,119,6,0.12)',
    countries: 'Egypt · Morocco · Tunisia · Algeria · Libya',
    apiUrl: '/api/cyber-updates/north-africa',
    regulators: 'CERT-EG (NTRA) · maCERT (DGSSI) · ANSI Tunisia · DZ-CERT · CBE · FRA Egypt · BAM Morocco · AMMC · BCT · Bank of Algeria · COSOB · CBL Libya',
  },
  'west-africa': {
    flag: '🌍',
    name: 'West Africa',
    accent: '#059669',
    accentDim: 'rgba(5,150,105,0.12)',
    countries: "Nigeria · Ghana · Senegal · Côte d'Ivoire · Sierra Leone · Liberia · Mali",
    apiUrl: '/api/cyber-updates/west-africa',
    regulators: 'NGCERT · CERT-GH · CI-CERT · GIABA · CBN · SEC Nigeria · BoG · SEC Ghana · BCEAO · CB-UMOA · AMF-UMOA',
  },
  'east-africa': {
    flag: '🌍',
    name: 'East Africa',
    accent: '#7c3aed',
    accentDim: 'rgba(124,58,237,0.12)',
    countries: 'Kenya · Tanzania · Uganda · Rwanda · Ethiopia · Somalia · South Sudan',
    apiUrl: '/api/cyber-updates/east-africa',
    regulators: 'KE-CIRT/CC · ETHCERT · TZNCERT · NITA-U · CBK · CMA Kenya · NBE · ECMA Ethiopia · BNR Rwanda · BoT · CMSA Tanzania · BoU',
  },
  'southern-africa': {
    flag: '🌍',
    name: 'Southern Africa',
    accent: '#dc2626',
    accentDim: 'rgba(220,38,38,0.12)',
    countries: 'South Africa · Namibia · Botswana · Zimbabwe · Zambia · Mozambique · Malawi',
    apiUrl: '/api/cyber-updates/southern-africa',
    regulators: 'CSIRT-SA · SARB Prudential · NAMCERT · SARB · PA · FSCA · BNA Angola · BoB Botswana · NBFIRA · BoN · NAMFISA · RBZ · SECZ · BoZ',
  },
  'central-africa': {
    flag: '🌿',
    name: 'Central Africa',
    accent: '#78350f',
    accentDim: 'rgba(120,53,15,0.12)',
    countries: 'DRC · Cameroon · Chad · CAR · Gabon · Republic of Congo · Equatorial Guinea',
    apiUrl: '/api/cyber-updates/central-africa',
    regulators: 'COBAC Cyber · ANTIC Cameroon · BCC Fintech Unit · BEAC · COBAC · COSUMAF · BCC DRC',
  },
  'central-asia': {
    flag: '🏔',
    name: 'Central Asia',
    accent: '#0369a1',
    accentDim: 'rgba(3,105,161,0.12)',
    countries: 'Kazakhstan · Uzbekistan · Kyrgyzstan · Tajikistan · Turkmenistan',
    apiUrl: '/api/cyber-updates/central-asia',
    regulators: 'KZ-CERT · AFSA CyberLab · UzCERT · NBK · ARDFM · AFSA · CBU · NAPP · NBKR · FMRSS · NBT',
  },
  'caucasus': {
    flag: '🏔',
    name: 'Caucasus',
    accent: '#9333ea',
    accentDim: 'rgba(147,51,234,0.12)',
    countries: 'Georgia · Armenia · Azerbaijan',
    apiUrl: '/api/cyber-updates/caucasus',
    regulators: 'CERT-GE · CERT-AM · AzCERT · CBAR CyberUnit · NBG Georgia · CBA Armenia · CBAR Azerbaijan',
  },
  'indian-ocean': {
    flag: '🏝',
    name: 'Indian Ocean Islands',
    accent: '#0891b2',
    accentDim: 'rgba(8,145,178,0.12)',
    countries: 'Mauritius · Seychelles · Maldives · Comoros · Madagascar',
    apiUrl: '/api/cyber-updates/indian-ocean',
    regulators: 'CERT-MU · FSC CyberUnit · FSA-SC Cyber · BOM Mauritius · FSC Mauritius · CBS Seychelles · FSA Seychelles · MMA · CMDA · BCC Comoros · BFM Madagascar',
  },
  'pacific-islands': {
    flag: '🌊',
    name: 'Pacific Islands',
    accent: '#0e7490',
    accentDim: 'rgba(14,116,144,0.12)',
    countries: 'Fiji · Papua New Guinea · Vanuatu · Solomon Islands · Samoa · Tonga',
    apiUrl: '/api/cyber-updates/pacific-islands',
    regulators: 'PIRT · RBF CyberUnit · BPNG Cyber · RBF Fiji · BPNG · SCPNG · RBV · VFSC · CBSI · CBS Samoa · SIFA · NRBT Tonga · FSC Cook Islands',
  },
};

const REGION_ORDER = [
  'uk','north-america','latin-america','europe','asia-pacific',
  'africa','middle-east','south-asia','southeast-asia',
  'eastern-europe','nordic-baltic','caribbean','oceania',
  'central-america','north-africa','west-africa','east-africa',
  'southern-africa','central-africa','central-asia','caucasus',
  'indian-ocean','pacific-islands',
];

// ── State ─────────────────────────────────────────────────────────────────────
let _charts = {};
let _reportState = { generated: false };
const _regionFeedState = {};

// ── Init ──────────────────────────────────────────────────────────────────────
document.addEventListener('DOMContentLoaded', () => {
  // Wire buttons FIRST — CSP blocks inline onclick; must succeed even if Chart.js CDN fails
  document.getElementById('wr-generate-btn').addEventListener('click', generateReport);
  document.getElementById('wr-export-pdf-btn').addEventListener('click', () => window.print());
  document.getElementById('wr-export-word-btn').addEventListener('click', downloadWord);
  const _cFpdf = document.getElementById('wr-export-pdf-btn-footer');
  const _cFword = document.getElementById('wr-export-word-btn-footer');
  if (_cFpdf)  _cFpdf.addEventListener('click',  () => window.print());
  if (_cFword) _cFword.addEventListener('click', downloadWord);

  const dateEl = document.getElementById('wr-date-input');
  const today  = new Date();
  dateEl.value = today.toISOString().slice(0, 10);
  document.getElementById('ticker-date').textContent =
    today.toLocaleDateString('en-GB', { day: '2-digit', month: 'short', year: 'numeric' });
  if (typeof Chart !== 'undefined') {
    Chart.defaults.color = '#94A3B8';
    Chart.defaults.font.family = "'IBM Plex Sans', -apple-system, system-ui, sans-serif";
    Chart.defaults.font.size = 11;
  }

  // Event delegation for filter buttons injected via innerHTML
  document.addEventListener('click', function(e) {
    const btn = e.target.closest('.wr-filter-btn');
    if (!btn) return;
    const filterEl = btn.closest('[id^="wr-filter-"]');
    if (!filterEl) return;
    const slug = filterEl.id.replace('wr-filter-', '');
    filterFeed(slug, btn.dataset.sev, btn);
  });

  // Drill-down card click delegation (CSP-safe — replaces inline onclick on KPI cards)
  const _cwrGrid = document.getElementById('wr-exec-grid');
  if (_cwrGrid) _cwrGrid.addEventListener('click', e => {
    const card = e.target.closest('.cwr-drill-card[data-drill]');
    if (card) cwrShowDrillModal(card.dataset.drill);
  });

  // Overlay and modal button wiring (CSP-safe)
  const _cwrOverlay = document.getElementById('cwr-drill-overlay');
  if (_cwrOverlay) {
    _cwrOverlay.addEventListener('click', e => { if (e.target === _cwrOverlay) cwrCloseDrillModal(); });
    const _cwrModal = _cwrOverlay.querySelector('.cwr-drill-modal');
    if (_cwrModal) _cwrModal.addEventListener('click', e => e.stopPropagation());
    const _cwrClose = _cwrOverlay.querySelector('.cwr-drill-close');
    if (_cwrClose) _cwrClose.addEventListener('click', cwrCloseDrillModal);
    const _cwrWord  = _cwrOverlay.querySelector('.cwr-drill-btn-word');
    if (_cwrWord)  _cwrWord.addEventListener('click', cwrDrillExportWord);
    const _cwrPdf   = _cwrOverlay.querySelector('.cwr-drill-btn-pdf');
    if (_cwrPdf)   _cwrPdf.addEventListener('click', cwrDrillExportPDF);
  }

  // Live intel ticker — load on page open and refresh every 10 minutes
  _loadLiveIntelTicker();
  setInterval(_loadLiveIntelTicker, 10 * 60 * 1000);
});

// ── Live Intel Ticker — fetches real attack headlines for all regions ─────────
const _ALL_SLUGS = ['uk', 'north-america', 'europe', 'asia-pacific', 'africa', 'latin-america'];
const _SLUG_FLAG = {
  'uk':            '🇬🇧',
  'north-america': '🌎',
  'europe':        '🇪🇺',
  'asia-pacific':  '🌏',
  'africa':        '🌍',
  'latin-america': '🌎',
};
const _SEV_CLASS = { RED: 't-red', AMBER: 't-amber', GREEN: 't-teal' };
const _SEV_DOT   = { RED: '🔴', AMBER: '⚠️', GREEN: '🟢' };

async function _loadLiveIntelTicker() {
  const tickerEl = document.getElementById('ticker-scroll');
  if (!tickerEl) return;

  const results = await Promise.allSettled(
    _ALL_SLUGS.map(slug =>
      fetch(`/api/cyber-live-news/${slug}`)
        .then(r => r.ok ? r.json() : null)
        .catch(() => null)
    )
  );

  const html = [];
  results.forEach((res, i) => {
    const slug  = _ALL_SLUGS[i];
    const flag  = _SLUG_FLAG[slug];
    const data  = res.status === 'fulfilled' ? res.value : null;
    const items = data?.items || [];
    items.slice(0, 3).forEach(item => {
      const sev   = (item.severity || 'AMBER').toUpperCase();
      const cls   = _SEV_CLASS[sev] || 't-amber';
      const dot   = _SEV_DOT[sev]  || '⚠️';
      const src   = item.regulator ? ` [${_esc(item.regulator)}]` : '';
      html.push(
        `<span class="ticker-item ${cls}">${dot} ${flag}${src} ${_esc(item.headline)}</span>`
      );
    });
  });

  if (!html.length) {
    // Keep static fallback if all fetches failed
    return;
  }

  // Always append a live-updated timestamp at the end
  html.push(
    `<span class="ticker-item t-teal">🔐 GovRisk Cyber Intelligence — Live Global Feed · Updated ` +
    new Date().toLocaleTimeString('en-GB', { hour: '2-digit', minute: '2-digit' }) +
    ` UTC</span>`
  );

  tickerEl.innerHTML = html.join('');
}

// ── Helpers ───────────────────────────────────────────────────────────────────
function _fmtDate(d) {
  return new Date(d).toLocaleDateString('en-GB', { day: '2-digit', month: 'long', year: 'numeric' });
}
// Format a feed item date — handles YYYY-MM-DD (full) and YYYY-MM (month-only)
function _fmtItemDate(d) {
  if (!d) return '';
  const parts = d.split('-');
  if (parts.length === 3) {
    const dt = new Date(d + 'T00:00:00Z');
    return dt.toLocaleDateString('en-GB', { day: '2-digit', month: 'short', year: 'numeric', timeZone: 'UTC' });
  }
  if (parts.length === 2) {
    const months = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'];
    return `${months[parseInt(parts[1], 10) - 1]} ${parts[0]}`;
  }
  return d;
}
function _esc(s) {
  return String(s ?? '').replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');
}
function _animateCount(el, target, suffix = '') {
  if (!el) return;
  const dur = 900, start = performance.now(), from = parseInt(el.textContent) || 0;
  const step = (now) => {
    const t = Math.min((now - start) / dur, 1), ease = 1 - Math.pow(1 - t, 3);
    el.textContent = Math.round(from + (target - from) * ease) + suffix;
    if (t < 1) requestAnimationFrame(step);
  };
  requestAnimationFrame(step);
}
function _destroyChart(id) {
  if (_charts[id]) { _charts[id].destroy(); delete _charts[id]; }
}

// ── Loading Steps ─────────────────────────────────────────────────────────────
const STEPS = [
  'Connecting to cyber intelligence feeds…',
  'Scanning worldwide newspapers for cyber incidents…',
  'Querying NCSC & CISA live advisories…',
  'Fetching live threat intelligence via AI…',
  'Scanning BBC, Reuters, FT for global hacking news…',
  'Fetching ENISA threat landscape…',
  'Scanning Asian & Pacific news sources…',
  'Pulling ACSC & JPCERT/CC incident reports…',
  'Scanning African cyber security news…',
  'Aggregating worldwide hacking incidents…',
  'Building threat matrix and charts…',
  'Finalising report…',
];
let _stepIdx = 0, _stepTimer = null;

function _startLoadingSteps() {
  _stepIdx = 0;
  const el = document.getElementById('wr-loading-step');
  if (el) el.textContent = STEPS[0];
  _stepTimer = setInterval(() => {
    _stepIdx = (_stepIdx + 1) % STEPS.length;
    if (el) el.textContent = STEPS[_stepIdx];
  }, 900);
}
function _stopLoadingSteps() {
  if (_stepTimer) { clearInterval(_stepTimer); _stepTimer = null; }
}

// ── Toast ─────────────────────────────────────────────────────────────────────
function _toast(msg, type = 'teal') {
  const stack = document.getElementById('toast-stack');
  if (!stack) return;
  const t = document.createElement('div');
  t.className = `toast toast-${type}`;
  t.textContent = msg;
  t.style.cssText = `
    padding: 10px 18px; border-radius: 8px; font-size: 0.78rem; font-weight: 600;
    background: var(--surface-2); border: 1px solid var(--border-2);
    color: var(--text-1); box-shadow: 0 4px 20px rgba(0,0,0,0.5);
    animation: fadeInUp 0.2s ease;
  `;
  stack.appendChild(t);
  setTimeout(() => t.remove(), 3200);
}

// ── Main: generate report ─────────────────────────────────────────────────────
async function generateReport() {
  const dateVal   = document.getElementById('wr-date-input').value;
  const regionVal = document.getElementById('wr-region-select').value;
  const btn       = document.getElementById('wr-generate-btn');

  if (!dateVal) { _toast('Please select a report date.', 'amber'); return; }

  btn.disabled = true;
  document.getElementById('wr-empty').style.display    = 'none';
  document.getElementById('wr-report').style.display   = 'none';
  document.getElementById('wr-report').classList.remove('active');
  document.getElementById('wr-loading').classList.add('active');
  document.getElementById('wr-export-pdf-btn').style.display  = 'none';
  document.getElementById('wr-export-word-btn').style.display = 'none';
  const _chpdf = document.getElementById('wr-export-pdf-btn-footer');
  const _chword = document.getElementById('wr-export-word-btn-footer');
  if (_chpdf)  _chpdf.style.display  = 'none';
  if (_chword) _chword.style.display = 'none';
  _startLoadingSteps();

  const regions = regionVal === 'all' ? REGION_ORDER : [regionVal];

  try {
    const [regionResults, liveResults, intelItems] = await Promise.all([
      Promise.allSettled(regions.map(r => _fetchCyberData(r))),
      Promise.allSettled(regions.map(r => _fetchLiveCyberNews(r))),
      _fetchIntelReportFeeds(['cyber_threat_assessment', 'threat_intelligence', 'gc_risk_intelligence']),
    ]);
    const regionData = {};
    regions.forEach((r, i) => {
      const staticData = regionResults[i].status === 'fulfilled' ? regionResults[i].value : null;
      const liveItems  = liveResults[i].status  === 'fulfilled' ? liveResults[i].value  : [];
      // Prepend report-type intel feeds into UK region only
      const extraItems = r === 'uk' ? intelItems : [];
      const allLive = [...extraItems, ...liveItems];
      if (staticData) {
        // Dedup: live items first so they win over any static/intel duplicate of
        // the same incident. Without this the same attack showed twice.
        regionData[r] = { ...staticData, news: _dedupeNews([...allLive, ...staticData.news]) };
      } else if (allLive.length) {
        regionData[r] = { slug: r, news: _dedupeNews(allLive), bodies: [], meta: {}, sourced_date: '' };
      } else {
        regionData[r] = null;
      }
    });
    _stopLoadingSteps();
    _renderReport(dateVal, regionVal, regions, regionData);
  } catch (err) {
    _stopLoadingSteps();
    _renderReport(dateVal, regionVal, regions, {});
  } finally {
    btn.disabled = false;
    document.getElementById('wr-loading').classList.remove('active');
  }
}

// ── API Fetch ─────────────────────────────────────────────────────────────────
async function _fetchCyberData(slug) {
  const r = await fetch(`/api/cyber-updates/${slug}`, { credentials: 'same-origin' });
  if (r.status === 401) { window.location.href = '/login?next=/cyber-world-report'; throw new Error('auth'); }
  if (!r.ok) throw new Error(`Cyber ${slug} offline`);
  const data = await r.json();
  return {
    slug,
    news:         data.news    || [],
    bodies:       data.bodies  || [],
    meta:         data.meta    || {},
    sourced_date: data.sourced_date || '',
  };
}

async function _fetchLiveCyberNews(slug) {
  try {
    const r = await fetch(`/api/cyber-live-news/${slug}`, { credentials: 'same-origin' });
    if (!r.ok) return [];
    const data = await r.json();
    return (data.items || []).map(item => ({ ...item, _live: true }));
  } catch {
    return [];
  }
}

async function _fetchIntelReportFeeds(types) {
  const results = await Promise.allSettled(
    types.map(t => fetch(`/api/report-live-news/${t}`, { credentials: 'same-origin' })
      .then(r => r.ok ? r.json() : null).catch(() => null))
  );
  const items = [];
  results.forEach(r => {
    if (r.status === 'fulfilled' && r.value?.items) {
      r.value.items.forEach(item => items.push({ ...item, _live: true, _intel: true }));
    }
  });
  // Deduplicate by headline prefix
  const seen = new Set();
  return items.filter(item => {
    const key = (item.headline || '').slice(0, 60).toLowerCase();
    if (seen.has(key)) return false;
    seen.add(key); return true;
  });
}

// Remove duplicate news items (same incident reported by live + static/intel
// sources). Keeps the FIRST occurrence, so callers that put live items first
// keep the live copy. Key = normalised headline prefix; falls back to url.
function _dedupeNews(list) {
  // Remove only TRUE duplicates (exact same story twice). Key = fully normalised
  // headline; URL used only when there is no headline. Deliberately NO 60-char
  // truncation and NO URL cross-match — those merged distinct incidents and cut
  // the item count roughly in half.
  const _norm = s => (s || '').toString().toLowerCase().replace(/[^a-z0-9]+/g, ' ').trim();
  const seen = new Set();
  const out = [];
  (list || []).forEach(item => {
    const h = _norm(item && (item.headline || item.title));
    const key = h || _norm(item && (item.url || item.source_url));
    if (!key) { out.push(item); return; }   // nothing to key on — keep it
    if (seen.has(key)) return;
    seen.add(key);
    out.push(item);
  });
  return out;
}

// ── Render Report ─────────────────────────────────────────────────────────────
function _renderReport(dateVal, regionVal, regions, regionData) {
  // Compute global stats
  let totalItems = 0, totalCritical = 0, totalRansomware = 0, totalCVE = 0, totalBodies = 0;
  regions.forEach(r => {
    const d = regionData[r];
    if (d && d.news) {
      totalItems      += d.news.length;
      totalCritical   += d.news.filter(n => n.severity === 'RED').length;
      totalRansomware += d.news.filter(n =>
        (n.tags || []).some(t => t.toLowerCase().includes('ransomware')) ||
        (n.headline || '').toLowerCase().includes('ransomware')
      ).length;
      totalCVE += d.news.filter(n =>
        (n.tags || []).some(t => /cve/i.test(t)) ||
        /vulnerab/i.test(n.type || '') ||
        /cve/i.test(n.headline || '')
      ).length;
    }
    if (d && d.bodies) totalBodies += d.bodies.length;
  });

  // Header
  document.getElementById('wr-meta-date').textContent      = _fmtDate(dateVal);
  document.getElementById('wr-meta-scope').textContent     = regionVal === 'all' ? 'All Regions (Global)' : (CYBER_REGIONS[regions[0]]?.name || regionVal);
  document.getElementById('wr-meta-generated').textContent = new Date().toLocaleString('en-GB', { day:'2-digit', month:'short', year:'numeric', hour:'2-digit', minute:'2-digit' });
  document.getElementById('wr-matrix-updated').textContent = dateVal;

  // KPI counters
  _animateCount(document.getElementById('wr-stat-total'),     totalItems);
  _animateCount(document.getElementById('wr-stat-critical'),  totalCritical);
  _animateCount(document.getElementById('wr-stat-ransomware'),totalRansomware);
  _animateCount(document.getElementById('wr-stat-cve'),       totalCVE);
  _animateCount(document.getElementById('wr-stat-bodies'),    totalBodies);

  // Show report
  document.getElementById('wr-report').style.display = 'block';
  document.getElementById('wr-report').classList.add('active');
  document.getElementById('wr-export-pdf-btn').style.display  = 'flex';
  document.getElementById('wr-export-word-btn').style.display = 'flex';
  const _cfpdf = document.getElementById('wr-export-pdf-btn-footer');
  const _cfword = document.getElementById('wr-export-word-btn-footer');
  if (_cfpdf)  _cfpdf.style.display  = 'flex';
  if (_cfword) _cfword.style.display = 'flex';

  // Build charts
  _buildCharts(regions, regionData);

  // Active Threat Matrix
  _renderThreatMatrix(regions, regionData);

  // Per-region sections
  _renderAllRegions(regions, regionData);

  // AI banking-fraud typologies (global — all regions & bodies)
  _renderAIFraud();

  // Update ticker
  _updateTicker(regions, regionData);

  // Chart1 badge
  document.getElementById('wr-chart1-badge').textContent =
    totalCritical > 0 ? `${totalCritical} CRITICAL` : 'ALL CLEAR';

  // Populate drill-down store so modal cards work immediately
  try { _storeCyberDrillData(regions, regionData); } catch (_e) {}

  _reportState.generated = true;
  setTimeout(() => window.scrollTo({ top: 0, behavior: 'smooth' }), 100);
}

// ── Charts ────────────────────────────────────────────────────────────────────
function _buildCharts(regions, regionData) {
  const rLabels  = regions.map(r => CYBER_REGIONS[r]?.name || r);
  const rHigh    = regions.map(r => regionData[r]?.news?.filter(n => n.severity === 'RED').length   || 0);
  const rMed     = regions.map(r => regionData[r]?.news?.filter(n => n.severity === 'AMBER').length || 0);
  const rLow     = regions.map(r => regionData[r]?.news?.filter(n => n.severity === 'GREEN').length || 0);
  const rTotal   = regions.map(r => regionData[r]?.news?.length || 0);
  const rBodies  = regions.map(r => regionData[r]?.bodies?.length || 0);

  // Aggregate type distribution across all regions
  const typeCounts = {};
  regions.forEach(r => {
    (regionData[r]?.news || []).forEach(n => {
      const t = n.type || 'Unknown';
      typeCounts[t] = (typeCounts[t] || 0) + 1;
    });
  });
  const typeLabels = Object.keys(typeCounts);
  const typeVals   = typeLabels.map(k => typeCounts[k]);
  const typeColors = [
    'rgba(239,68,68,0.85)','rgba(245,158,11,0.85)','rgba(34,197,94,0.75)',
    'rgba(59,130,246,0.85)','rgba(139,92,246,0.75)','rgba(6,182,212,0.80)',
    'rgba(249,115,22,0.75)','rgba(20,184,166,0.75)',
  ];

  // Aggregate tag categories
  const tagCounts = {};
  const TOP_TAGS = ['Ransomware','APT','Phishing','Vulnerability','State Actors','Critical Infrastructure','Data Breach','Enforcement'];
  regions.forEach(r => {
    (regionData[r]?.news || []).forEach(n => {
      (n.tags || []).forEach(tag => {
        const matchedTop = TOP_TAGS.find(t => tag.toLowerCase().includes(t.toLowerCase()));
        if (matchedTop) tagCounts[matchedTop] = (tagCounts[matchedTop] || 0) + 1;
      });
    });
  });
  const catLabels = Object.keys(tagCounts).sort((a, b) => tagCounts[b] - tagCounts[a]).slice(0, 7);
  const catVals   = catLabels.map(k => tagCounts[k]);

  // 1. Threat Type Doughnut
  _destroyChart('threat-dist');
  _charts['threat-dist'] = new Chart(document.getElementById('wr-chart-threat-dist'), {
    type: 'doughnut',
    data: {
      labels: typeLabels,
      datasets: [{
        data: typeVals,
        backgroundColor: typeColors.slice(0, typeLabels.length),
        borderColor:     typeColors.slice(0, typeLabels.length).map(c => c.replace('0.85)','0.3)').replace('0.75)','0.3)').replace('0.80)','0.3)')),
        borderWidth: 1, borderRadius: 3,
      }]
    },
    options: {
      responsive: true, maintainAspectRatio: false, cutout: '60%',
      plugins: {
        legend: { display: false },
        tooltip: { callbacks: { label: ctx => ` ${ctx.label}: ${ctx.raw} items` } },
      },
    },
  });
  const legend = document.getElementById('wr-threat-legend');
  if (legend) {
    legend.innerHTML = typeLabels.map((l, i) =>
      `<div style="display:flex;align-items:center;gap:6px;">
        <span style="width:9px;height:9px;border-radius:50%;background:${typeColors[i] || '#94A3B8'};flex-shrink:0;"></span>
        <span style="color:var(--text-2)">${l}</span>
        <strong style="color:var(--text-1)">${typeVals[i]}</strong>
      </div>`
    ).join('');
  }

  // 2. Severity by Region Stacked Bar
  _destroyChart('sev-bar');
  _charts['sev-bar'] = new Chart(document.getElementById('wr-chart-sev-bar'), {
    type: 'bar',
    data: {
      labels: rLabels,
      datasets: [
        { label: 'Critical', data: rHigh, backgroundColor: 'rgba(239,68,68,0.75)',  borderRadius: 3 },
        { label: 'Elevated', data: rMed,  backgroundColor: 'rgba(245,158,11,0.75)', borderRadius: 3 },
        { label: 'Low',      data: rLow,  backgroundColor: 'rgba(34,197,94,0.65)',  borderRadius: 3 },
      ]
    },
    options: {
      responsive: true, maintainAspectRatio: false,
      scales: {
        x: { stacked: true, grid: { color: 'rgba(255,255,255,0.04)' }, ticks: { font: { size: 10 } } },
        y: { stacked: true, grid: { color: 'rgba(255,255,255,0.04)' }, beginAtZero: true },
      },
      plugins: {
        legend: { position: 'bottom', labels: { boxWidth: 10, padding: 10 } },
        tooltip: { mode: 'index', intersect: false },
      },
    },
  });

  // 3. Top Threat Categories Bar
  _destroyChart('categories');
  _charts['categories'] = new Chart(document.getElementById('wr-chart-categories'), {
    type: 'bar',
    data: {
      labels: catLabels.length ? catLabels : ['No data'],
      datasets: [{
        label: 'Intel Items',
        data: catVals.length ? catVals : [0],
        backgroundColor: 'rgba(6,182,212,0.7)',
        borderColor:     'rgba(6,182,212,1)',
        borderWidth: 1, borderRadius: 4,
      }]
    },
    options: {
      indexAxis: 'y',
      responsive: true, maintainAspectRatio: false,
      scales: {
        x: { grid: { color: 'rgba(255,255,255,0.04)' }, beginAtZero: true, ticks: { stepSize: 1 } },
        y: { grid: { color: 'rgba(255,255,255,0.04)' }, ticks: { font: { size: 9 } } },
      },
      plugins: {
        legend: { display: false },
        tooltip: { callbacks: { label: ctx => ` ${ctx.raw} intelligence item${ctx.raw !== 1 ? 's' : ''}` } },
      },
    },
  });

  // 4. Body Coverage Doughnut (per region)
  _destroyChart('bodies');
  const bodyColors = regions.map(r => `${CYBER_REGIONS[r]?.accent || '#06B6D4'}CC`);
  _charts['bodies'] = new Chart(document.getElementById('wr-chart-bodies'), {
    type: 'doughnut',
    data: {
      labels: rLabels,
      datasets: [{
        data: rBodies,
        backgroundColor: bodyColors,
        borderColor:     regions.map(r => CYBER_REGIONS[r]?.accent || '#06B6D4'),
        borderWidth: 1, borderRadius: 2,
      }]
    },
    options: {
      responsive: true, maintainAspectRatio: false, cutout: '55%',
      plugins: {
        legend: { display: false },
        tooltip: { callbacks: { label: ctx => ` ${ctx.label}: ${ctx.raw} bodies` } },
      },
    },
  });
  const bodiesLeg = document.getElementById('wr-bodies-legend');
  if (bodiesLeg) {
    bodiesLeg.innerHTML = rLabels.map((l, i) =>
      `<div style="display:flex;align-items:center;gap:7px;">
        <span style="width:8px;height:8px;border-radius:50%;background:${bodyColors[i] || '#06B6D4'};flex-shrink:0;"></span>
        <span style="font-size:0.65rem;color:var(--text-2)">${l} (${rBodies[i]})</span>
      </div>`
    ).join('');
  }

  // 5. Radar (critical ratio per region)
  _destroyChart('radar');
  const rRatio = rTotal.map((t, i) => t ? Math.round((rHigh[i] / t) * 100) : 0);
  _charts['radar'] = new Chart(document.getElementById('wr-chart-radar'), {
    type: 'radar',
    data: {
      labels: rLabels,
      datasets: [{
        label: 'Critical %',
        data: rRatio,
        backgroundColor: 'rgba(6,182,212,0.15)',
        borderColor: '#06B6D4',
        borderWidth: 2,
        pointBackgroundColor: '#06B6D4',
        pointRadius: 4,
      }]
    },
    options: {
      responsive: true, maintainAspectRatio: false,
      scales: {
        r: {
          min: 0, max: 100,
          ticks: { stepSize: 25, color: '#475569', font: { size: 9 } },
          grid: { color: 'rgba(255,255,255,0.05)' },
          angleLines: { color: 'rgba(255,255,255,0.05)' },
          pointLabels: { color: '#94A3B8', font: { size: 10 } },
        }
      },
      plugins: {
        legend: { display: false },
        tooltip: { callbacks: { label: ctx => ` Critical: ${ctx.raw}%` } },
      },
    },
  });
}

// ── Active Threat Matrix ──────────────────────────────────────────────────────
// ── AI Banking Fraud Typologies (global, all regions & bodies) ────────────────
const _SEV_COLOR = { RED: 'var(--red)', AMBER: 'var(--amber)', GREEN: 'var(--green)' };
const _SEV_DIM   = { RED: 'var(--red-dim)', AMBER: 'var(--amber-dim)', GREEN: 'var(--green-dim)' };

async function _renderAIFraud() {
  const host = document.getElementById('wr-aifraud-container');
  const liveHost = document.getElementById('wr-aifraud-live');
  const badge = document.getElementById('wr-aifraud-badge');
  if (!host) return;
  let data;
  try {
    const r = await fetch('/api/ai-fraud-methods', { credentials: 'same-origin' });
    if (!r.ok) throw new Error('offline');
    data = await r.json();
  } catch {
    host.innerHTML = `<div class="wr-callout">AI fraud knowledge base unavailable — check connectivity.</div>`;
    return;
  }

  if (badge) badge.textContent = `${data.total} METHODS · ${data.critical} CRITICAL`;

  // Chip helper
  const chip = (txt, color) => `<span style="font-size:0.58rem;font-weight:700;padding:1px 7px;border-radius:4px;background:var(--surface-3);color:${color || 'var(--text-3)'};font-family:'IBM Plex Mono',monospace;white-space:nowrap">${_esc(txt)}</span>`;

  // Live latest cases
  const live = data.live_cases || [];
  if (liveHost) {
    if (live.length) {
      const _now = Date.now();
      const cards = live.slice(0, 12).map(n => {
        const sev = (n.severity || 'AMBER').toUpperCase();
        const ts = (() => { const m = /(\d{4})-(\d{2})-(\d{2})/.exec(String(n.date || '')); return m ? Date.parse(m[0] + 'T00:00:00Z') : -Infinity; })();
        const isNew = ts !== -Infinity && (_now - ts) <= 3 * 864e5;
        const src = n.url
          ? `<a href="${_esc(n.url)}" target="_blank" rel="noopener noreferrer" style="color:var(--cyan);text-decoration:none">${_esc(n.regulator || 'Source')} ↗</a>`
          : _esc(n.regulator || '');
        return `<div style="border:1px solid var(--border);border-left:3px solid ${_SEV_COLOR[sev] || 'var(--amber)'};border-radius:7px;padding:10px 12px;background:var(--surface);min-width:240px;flex:1 1 260px">
          <div style="display:flex;gap:6px;align-items:center;margin-bottom:4px;flex-wrap:wrap">
            ${isNew ? `<span style="background:#16a34a;color:#fff;font-size:0.56rem;font-weight:800;padding:1px 5px;border-radius:3px">NEW</span>` : ''}
            <span style="background:#0891b2;color:#fff;font-size:0.56rem;font-weight:800;padding:1px 5px;border-radius:3px">LIVE</span>
            <span style="font-size:0.6rem;color:var(--text-3);font-family:'IBM Plex Mono',monospace">${_esc(_fmtItemDate(n.date) || '')}</span>
            ${n.method ? chip(n.method, _SEV_COLOR[sev]) : ''}
          </div>
          <div style="font-size:0.78rem;font-weight:600;line-height:1.35;margin-bottom:3px">${_esc(n.headline || '')}</div>
          <div style="font-size:0.68rem;color:var(--text-2);line-height:1.4">${_esc(n.detail || '')}</div>
          <div style="font-size:0.62rem;color:var(--text-3);margin-top:5px">${src}${n.country ? ' · ' + _esc(n.country) : ''}</div>
        </div>`;
      }).join('');
      liveHost.innerHTML = `<div style="font-size:0.7rem;font-weight:700;letter-spacing:0.04em;color:var(--cyan);margin-bottom:8px;font-family:'IBM Plex Mono',monospace">⚡ LATEST AI-FRAUD CASES — LIVE (${live.length})</div>
        <div style="display:flex;gap:10px;flex-wrap:wrap">${cards}</div>`;
    } else {
      liveHost.innerHTML = '';
    }
  }

  // Curated typologies, grouped by category
  const grouped = data.grouped || {};
  const sections = (data.categories || []).map(cat => {
    const methods = grouped[cat] || [];
    if (!methods.length) return '';
    const cards = methods.map(m => {
      const sev = (m.severity || 'AMBER').toUpperCase();
      const controls = (m.controls || []).map(c => chip(c, 'var(--green)')).join(' ');
      const regs = (m.regulations || []).map(r => chip(r, 'var(--cyan)')).join(' ');
      const tags = (m.tags || []).map(t => chip('#' + t)).join(' ');
      return `<div style="border:1px solid var(--border);border-left:3px solid ${_SEV_COLOR[sev]};border-radius:8px;padding:13px 15px;background:var(--surface)">
        <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap;margin-bottom:7px">
          <span style="font-size:0.96rem;font-weight:800">${_esc(m.method)}</span>
          <span style="font-size:0.56rem;font-weight:800;padding:2px 8px;border-radius:4px;background:${_SEV_DIM[sev]};color:${_SEV_COLOR[sev]};font-family:'IBM Plex Mono',monospace">${sev}</span>
          <span style="font-size:0.58rem;color:var(--text-3);font-family:'IBM Plex Mono',monospace">${_esc(m.attack_stage || '')}</span>
        </div>
        <div style="font-size:0.82rem;color:var(--text-1);line-height:1.55;margin-bottom:6px"><b style="color:var(--text-2)">How it works:</b> ${_esc(m.how_it_works)}</div>
        <div style="font-size:0.82rem;color:var(--text-1);line-height:1.55;margin-bottom:6px"><b style="color:var(--text-2)">AI's role:</b> ${_esc(m.ai_role)}</div>
        <div style="font-size:0.76rem;color:var(--text-2);line-height:1.5;margin-bottom:8px;font-style:italic"><b style="font-style:normal;color:var(--text-3)">Case:</b> ${_esc(m.real_case)}</div>
        <div style="margin-bottom:6px"><span style="font-size:0.6rem;font-weight:700;color:var(--green);font-family:'IBM Plex Mono',monospace">DEFENCES </span>${controls}</div>
        <div style="margin-bottom:6px"><span style="font-size:0.6rem;font-weight:700;color:var(--cyan);font-family:'IBM Plex Mono',monospace">BODIES / REGS </span>${regs}</div>
        <div style="display:flex;gap:4px;flex-wrap:wrap">${tags}</div>
      </div>`;
    }).join('');
    return `<div style="margin-bottom:20px">
      <div style="font-size:0.84rem;font-weight:800;letter-spacing:0.03em;color:var(--text-1);border-bottom:1px solid var(--border);padding-bottom:5px;margin-bottom:10px;font-family:'IBM Plex Mono',monospace">${_esc(cat)} <span style="color:var(--text-3);font-weight:600">(${methods.length})</span></div>
      <div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(390px,1fr));gap:12px">${cards}</div>
    </div>`;
  }).join('');

  host.innerHTML = sections +
    `<div style="font-size:0.64rem;color:var(--text-3);margin-top:8px;line-height:1.45">${_esc(data.sourced_note || '')}</div>`;
}

function _renderThreatMatrix(regions, regionData) {
  const tbody = document.getElementById('wr-threat-matrix-body');
  if (!tbody) return;

  const _redTs = n => {
    const m = /(\d{4})-(\d{2})-(\d{2})/.exec(String((n && n.date) || ''));
    return m ? Date.parse(m[0] + 'T00:00:00Z') : -Infinity;
  };

  // Critical threats are SECTIONED BY REGION — never mixed across regions.
  // Within each region they are deduped and sorted by date (newest first).
  let totalRed = 0;
  const sections = [];
  regions.forEach(r => {
    const cfg = CYBER_REGIONS[r];
    let red = (regionData[r]?.news || [])
      .filter(n => n.severity === 'RED')
      .map(n => ({ ...n, regionName: cfg.name, regionFlag: cfg.flag, regionAccent: cfg.accent }));
    red = _dedupeNews(red);
    red.sort((a, b) => _redTs(b) - _redTs(a));
    if (red.length) { totalRed += red.length; sections.push({ cfg, red }); }
  });

  document.getElementById('wr-matrix-badge').textContent =
    totalRed > 0 ? `${totalRed} CRITICAL THREAT${totalRed !== 1 ? 'S' : ''}` : 'NO CRITICAL THREATS';

  if (!totalRed) {
    tbody.innerHTML = `<tr><td colspan="6" style="padding:24px;text-align:center;color:var(--green);font-family:'IBM Plex Mono',monospace;font-size:0.72rem">✅ No critical threats identified across selected regions</td></tr>`;
    return;
  }

  const _rowHtml = n => {
    const srcUrl  = n.url || n.source_url || '';
    const srcLink = srcUrl
      ? `<a href="${_esc(srcUrl)}" target="_blank" rel="noopener noreferrer" style="color:var(--cyan);text-decoration:none;border-bottom:1px dashed var(--cyan);font-size:0.68rem">${_esc(n.regulator || 'Source')} ↗</a>`
      : `<span style="font-size:0.68rem;color:var(--text-3)">${_esc(n.regulator || '—')}</span>`;
    const headlineEl = srcUrl
      ? `<a href="${_esc(srcUrl)}" target="_blank" rel="noopener noreferrer" class="wr-threat-headline" style="color:inherit;text-decoration:none" title="Open article">${_esc(n.headline || '')}</a>`
      : `<div class="wr-threat-headline">${_esc(n.headline || '')}</div>`;
    return `<tr>
      <td>
        <span style="font-size:0.95rem">${_esc(n.regionFlag)}</span>
        <span style="font-size:0.65rem;color:${n.regionAccent};font-family:'IBM Plex Mono',monospace;font-weight:600;display:block">${_esc(n.regionName)}</span>
      </td>
      <td style="font-family:'IBM Plex Mono',monospace;font-size:0.65rem;color:var(--text-3)">${_esc(_fmtItemDate(n.date) || '—')}</td>
      <td>${srcLink}</td>
      <td>
        <span style="font-size:0.6rem;font-weight:700;padding:1px 7px;border-radius:4px;background:var(--surface-3);color:var(--text-3);font-family:'IBM Plex Mono',monospace;text-transform:uppercase">${_esc(n.type || '—')}</span>
      </td>
      <td>
        ${headlineEl}
        ${n.tags && n.tags.length ? `<div style="display:flex;gap:4px;flex-wrap:wrap;margin-top:4px">${n.tags.slice(0,3).map(t => `<span class="wr-feed-tag">${_esc(t)}</span>`).join('')}</div>` : ''}
      </td>
      <td>
        <span style="font-size:0.6rem;font-weight:700;padding:2px 8px;border-radius:4px;background:var(--red-dim);color:var(--red);font-family:'IBM Plex Mono',monospace">CRITICAL</span>
      </td>
    </tr>`;
  };

  // One section per region: a region header row, then that region's threats in
  // date order. Regions keep their selection order; threats never cross regions.
  tbody.innerHTML = sections.map(({ cfg, red }) => {
    const header = `<tr class="wr-threat-region-header">
      <td colspan="6" style="padding:7px 10px;background:var(--surface-2);border-left:3px solid ${cfg.accent};font-family:'IBM Plex Mono',monospace;font-weight:700;font-size:0.68rem;letter-spacing:0.04em;color:${cfg.accent}">
        ${_esc(cfg.flag)} ${_esc(cfg.name)} — ${red.length} CRITICAL
      </td>
    </tr>`;
    return header + red.map(_rowHtml).join('');
  }).join('');
}

// ── Render All Regions ────────────────────────────────────────────────────────
function _renderAllRegions(regions, regionData) {
  const container = document.getElementById('wr-regions-container');
  container.innerHTML = '';

  regions.forEach(slug => {
    const cfg    = CYBER_REGIONS[slug];
    const data   = regionData[slug];
    const news   = data?.news   || [];
    const bodies = data?.bodies || [];

    const el = document.createElement('div');
    el.className = 'wr-region-block';
    el.id = `wr-region-${slug}`;

    el.innerHTML = `
      <div class="wr-section-header">
        <div class="wr-section-label">${_esc(cfg.flag)} ${_esc(cfg.name)}</div>
        <div class="wr-section-line"></div>
        <span style="font-size:0.6rem;font-weight:700;padding:2px 10px;border-radius:4px;border:1px solid;font-family:'IBM Plex Mono',monospace;white-space:nowrap;color:${cfg.accent};border-color:${cfg.accent};background:${cfg.accentDim}">${_esc(cfg.countries)}</span>
      </div>

      <div class="wr-region-hero" style="--region-accent:${cfg.accent};--region-accent-dim:${cfg.accentDim}">
        <div class="wr-region-flag">${cfg.flagSvg || _esc(cfg.flag)}</div>
        <div class="wr-region-body">
          <div class="wr-region-kicker">Cyber Intelligence</div>
          <div class="wr-region-name">${_esc(cfg.name)}</div>
          <div class="wr-region-regulators">${_esc(data?.meta?.bodies || bodies.map(b => b.name).join(' · ') || '—')}</div>
        </div>
        <div class="wr-region-tags">
          <span class="wr-region-tag" style="color:${cfg.accent};border-color:${cfg.accent};background:${cfg.accentDim}">Cyber Feed</span>
          ${data?.sourced_date ? `<span style="font-size:0.6rem;color:var(--text-3);font-family:'IBM Plex Mono',monospace">${_esc(data.sourced_date)}</span>` : ''}
        </div>
      </div>

      ${_buildMIStats(news)}
      ${_buildRiskBar(news)}
      ${_buildBodyBadges(bodies, cfg)}

      <div style="margin-bottom:14px">
        <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:10px;flex-wrap:wrap;gap:8px;">
          <div style="font-size:0.75rem;font-weight:700;color:var(--text-1)">Cyber Intelligence Feed</div>
          <div class="wr-feed-filter" id="wr-filter-${slug}">
            <button class="wr-filter-btn active" data-sev="ALL">All</button>
            <button class="wr-filter-btn" data-sev="RED">Critical</button>
            <button class="wr-filter-btn" data-sev="AMBER">Elevated</button>
            <button class="wr-filter-btn" data-sev="GREEN">Low</button>
          </div>
        </div>
        <div class="wr-feed" id="wr-feed-${slug}">${_buildFeedItems(news, 'ALL')}</div>
      </div>
    `;

    container.appendChild(el);
    _regionFeedState[slug] = { news, activeSev: 'ALL' };
  });
}

// ── MI Stats ──────────────────────────────────────────────────────────────────
function _buildMIStats(news) {
  const critical = news.filter(n => n.severity === 'RED').length;
  const elevated = news.filter(n => n.severity === 'AMBER').length;
  const low      = news.filter(n => n.severity === 'GREEN').length;
  const sources  = new Set(news.map(n => n.regulator).filter(Boolean)).size;
  const cards = [
    { val: news.length, label: 'Advisories',  c: '#06B6D4', icon: '🛡️' },
    { val: critical,    label: 'Critical',     c: '#EF4444', icon: '🔴' },
    { val: elevated,    label: 'Elevated',     c: '#F59E0B', icon: '🟡' },
    { val: low,         label: 'Low',          c: '#22C55E', icon: '🟢' },
    { val: sources || news.length, label: 'Sources', c: '#3B82F6', icon: '🏛️' },
  ];
  return `<div class="wr-mi-grid">
    ${cards.map(c => `<div class="wr-mi-card" style="--mi-c:${c.c}">
      <span class="wr-mi-icon">${c.icon}</span>
      <div class="wr-mi-value">${c.val}</div>
      <div class="wr-mi-label">${c.label}</div>
    </div>`).join('')}
  </div>`;
}

// ── Risk Bar ──────────────────────────────────────────────────────────────────
function _buildRiskBar(news) {
  const total    = news.length || 1;
  const critical = news.filter(n => n.severity === 'RED').length;
  const elevated = news.filter(n => n.severity === 'AMBER').length;
  const low      = news.filter(n => n.severity === 'GREEN').length;
  const pct      = n => Math.round((n / total) * 100);
  return `<div class="wr-risk-panel">
    <div class="wr-risk-row">
      <span class="wr-risk-lbl" style="color:var(--red)">CRIT</span>
      <div class="wr-risk-track"><div class="wr-risk-fill" style="background:var(--red);width:${pct(critical)}%"></div></div>
      <span class="wr-risk-num" style="color:var(--red)">${critical}</span>
      <span class="wr-risk-pct">${pct(critical)}%</span>
    </div>
    <div class="wr-risk-row">
      <span class="wr-risk-lbl" style="color:var(--amber)">ELEV</span>
      <div class="wr-risk-track"><div class="wr-risk-fill" style="background:var(--amber);width:${pct(elevated)}%"></div></div>
      <span class="wr-risk-num" style="color:var(--amber)">${elevated}</span>
      <span class="wr-risk-pct">${pct(elevated)}%</span>
    </div>
    <div class="wr-risk-row">
      <span class="wr-risk-lbl" style="color:var(--green)">LOW</span>
      <div class="wr-risk-track"><div class="wr-risk-fill" style="background:var(--green);width:${pct(low)}%"></div></div>
      <span class="wr-risk-num" style="color:var(--green)">${low}</span>
      <span class="wr-risk-pct">${pct(low)}%</span>
    </div>
  </div>`;
}

// ── Cyber Body Badges ─────────────────────────────────────────────────────────
function _buildBodyBadges(bodies, cfg) {
  if (!bodies || !bodies.length) return '';
  const extLinkIcon = `<svg width="10" height="10" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24"><path d="M18 13v6a2 2 0 01-2 2H5a2 2 0 01-2-2V8a2 2 0 012-2h6"/><polyline points="15 3 21 3 21 9"/><line x1="10" y1="14" x2="21" y2="3"/></svg>`;
  return `<div class="wr-body-grid">
    <span class="wr-body-label">Cyber Bodies Monitored</span>
    ${bodies.map(b => `
      <a class="wr-body-badge" href="${_esc(b.url || '#')}" target="_blank" rel="noopener noreferrer"
         title="${_esc(b.full)}"
         style="color:${cfg.accent};border-color:${cfg.accent};background:${cfg.accentDim}">
        ${_esc(b.name)} ${extLinkIcon}
      </a>`).join('')}
  </div>`;
}

// ── Feed Items ────────────────────────────────────────────────────────────────
function _buildFeedItems(news, filterSev) {
  let items = filterSev && filterSev !== 'ALL'
    ? news.filter(n => n.severity === filterSev)
    : news.slice();

  // Safety net: dedup again at render time so no duplicate can ever reach the
  // screen regardless of how items were assembled upstream.
  items = _dedupeNews(items);

  // Strict newest-first date ordering PER REGION so the latest attacks are
  // always at the top (the live + static merge upstream isn't date-ordered).
  // Items with no parseable date sort to the end.
  const _ts = n => {
    const m = /(\d{4})-(\d{2})-(\d{2})/.exec(String((n && n.date) || ''));
    return m ? Date.parse(m[0] + 'T00:00:00Z') : -Infinity;
  };
  items = items.sort((a, b) => _ts(b) - _ts(a));

  if (!items.length) {
    return `<div class="wr-callout">No intelligence items for this filter — try All or check API connectivity.</div>`;
  }

  const _NEW_MS = 3 * 24 * 3600 * 1000;  // items from the last 3 days are flagged NEW
  const _nowMs  = Date.now();
  return items.slice(0, 50).map((n, idx) => {
    const ref      = n.reference || n.rule_ref || n.ref || (n.type ? `[${n.type}]` : `[${idx + 1}]`);
    const srcUrl   = n.url || n.source_url || '';
    const liveBadge = n._intel
      ? `<span style="background:#d97706;color:#fff;font-size:0.6rem;font-weight:800;padding:1px 5px;border-radius:3px;letter-spacing:0.05em;margin-right:3px">INTEL</span>`
      : n._live ? `<span style="background:#0891b2;color:#fff;font-size:0.6rem;font-weight:800;padding:1px 5px;border-radius:3px;letter-spacing:0.05em">LIVE</span> ` : '';
    // NEW badge for items from the last 3 days so it's obvious what's new.
    const _isNew = _ts(n) !== -Infinity && (_nowMs - _ts(n)) <= _NEW_MS;
    const newBadge = _isNew
      ? `<span style="background:#16a34a;color:#fff;font-size:0.6rem;font-weight:800;padding:1px 5px;border-radius:3px;letter-spacing:0.05em;margin-right:3px">NEW</span>`
      : '';
    const country  = n.country   ? `<span class="wr-feed-type">${_esc(n.country)}</span>`        : '';
    const regBadge = n.regulator ? `<span class="wr-feed-regulator">${_esc(n.regulator)}</span>` : '';
    const tags     = (n.tags || []).map(t => `<span class="wr-feed-tag">${_esc(t)}</span>`).join('');
    const refBadge = srcUrl
      ? `<a class="wr-feed-ref" href="${_esc(srcUrl)}" target="_blank" rel="noopener noreferrer" title="Source: ${_esc(srcUrl)}">${_esc(ref)} ↗</a>`
      : `<span class="wr-feed-ref" title="Intelligence Reference">${_esc(ref)}</span>`;
    return `<div class="wr-feed-item sev-${n.severity || 'GREEN'}">
      <div class="wr-feed-dot"></div>
      <div class="wr-feed-body">
        <div class="wr-feed-meta">
          ${newBadge}${liveBadge}<span class="wr-feed-date">${_esc(_fmtItemDate(n.date))}</span>
          ${regBadge}${country}
          ${n.type ? `<span class="wr-feed-type">${_esc(n.type)}</span>` : ''}
          ${refBadge}
        </div>
        <div class="wr-feed-headline">${_esc(n.headline || n.title || '')}</div>
        <div class="wr-feed-detail">${_esc(n.detail || n.summary || '')}</div>
        ${tags ? `<div class="wr-feed-tags">${tags}</div>` : ''}
      </div>
    </div>`;
  }).join('');
}

// ── Filter Feed ───────────────────────────────────────────────────────────────
function filterFeed(slug, sev, btn) {
  const state = _regionFeedState[slug];
  if (!state) return;
  document.querySelectorAll(`#wr-filter-${slug} .wr-filter-btn`).forEach(b => b.classList.remove('active'));
  btn.classList.add('active');
  state.activeSev = sev;
  const feedEl = document.getElementById(`wr-feed-${slug}`);
  if (feedEl) feedEl.innerHTML = _buildFeedItems(state.news, sev);
}

// ── Update Ticker ─────────────────────────────────────────────────────────────
function _updateTicker(regions, regionData) {
  const tickerEl = document.getElementById('ticker-scroll');
  if (!tickerEl) return;
  const items = [];
  regions.forEach(r => {
    const cfg    = CYBER_REGIONS[r];
    const news   = regionData[r]?.news || [];
    const critical = news.filter(n => n.severity === 'RED').length;
    if (critical > 0) items.push(`<span class="ticker-item t-red">🔴 ${cfg.name}: ${critical} critical threat${critical!==1?'s':''}</span>`);
  });
  items.push('<span class="ticker-item t-teal">🔐 GovRisk Cyber Intelligence Report — Generated ' +
    new Date().toLocaleTimeString('en-GB', { hour: '2-digit', minute: '2-digit' }) + '</span>');
  tickerEl.innerHTML = items.join('');
}

// ── Word Export ───────────────────────────────────────────────────────────────
function downloadWord() {
  if (!_reportState.generated) { _toast('Generate a report first.', 'amber'); return; }

  const dateVal    = document.getElementById('wr-date-input').value;
  const regionVal  = document.getElementById('wr-region-select').value;
  const scopeLabel = regionVal === 'all'
    ? 'All Regions'
    : (CYBER_REGIONS[regionVal]?.name || regionVal);

  const wordHtml = `
    <!DOCTYPE html>
    <html xmlns:o="urn:schemas-microsoft-com:office:office"
          xmlns:w="urn:schemas-microsoft-com:office:word"
          xmlns="http://www.w3.org/TR/REC-html40">
    <head>
      <meta charset="UTF-8"/>
      <!--[if gte mso 9]>
      <xml><w:WordDocument><w:View>Print</w:View><w:Zoom>90</w:Zoom><w:DoNotOptimizeForBrowser/></w:WordDocument></xml>
      <![endif]-->
      <style>
        @page { size: A4; margin: 2.54cm; }
        body  { font-family: Calibri, Arial, sans-serif; font-size: 11pt; color: #1a1a2e;
                word-spacing: normal; letter-spacing: normal; line-height: 1.4; margin: 0; padding: 0; }
        .page-wrap { max-width: 17cm; margin: 0 auto; }
        h1   { font-size: 20pt; color: #0891b2; border-bottom: 2pt solid #06B6D4; padding-bottom: 6pt; margin-top: 0; }
        h2   { font-size: 15pt; color: #0891b2; margin-top: 16pt; border-bottom: 1pt solid #cbd5e1; padding-bottom: 4pt; page-break-before: auto; }
        h3   { font-size: 13pt; color: #0e7490; margin-top: 12pt; }
        table { border-collapse: collapse; width: 100%; margin: 10pt 0; font-size: 10pt; }
        th   { background: #0891b2; color: white; padding: 6pt 8pt; text-align: left; -webkit-print-color-adjust: exact; }
        td   { border: 1pt solid #cbd5e1; padding: 5pt 8pt; vertical-align: top; word-break: break-word; }
        tr:nth-child(even) td { background: #f0fdfe; }
        tr   { page-break-inside: avoid; }
        .kicker { font-size: 8pt; font-weight: bold; color: #0891b2; text-transform: uppercase; margin-bottom: 6pt; }
        .meta   { font-size: 9pt; color: #64748b; margin-bottom: 4pt; }
        .badge-red    { background: #fee2e2; color: #991b1b; padding: 1pt 5pt; font-size: 8pt; font-weight: bold; }
        .badge-amber  { background: #fef3c7; color: #92400e; padding: 1pt 5pt; font-size: 8pt; font-weight: bold; }
        .badge-green  { background: #dcfce7; color: #166534; padding: 1pt 5pt; font-size: 8pt; font-weight: bold; }
        .badge-cyan   { background: #cffafe; color: #0e7490; padding: 1pt 5pt; font-size: 8pt; font-weight: bold; }
        .section-rule { border: none; border-top: 1pt solid #e2e8f0; margin: 12pt 0; }
        .confidential { font-size: 8pt; color: #64748b; border-top: 1pt solid #e2e8f0; margin-top: 20pt; padding-top: 8pt; }
        .threat-row   { border-left: 4pt solid #ef4444; padding: 6pt 10pt; margin-bottom: 6pt; background: #fff5f5; }
        .intel-item   { border-left: 3pt solid #cbd5e1; padding: 5pt 10pt; margin-bottom: 5pt; }
        .intel-item.RED   { border-left-color: #ef4444; background: #fff5f5; }
        .intel-item.AMBER { border-left-color: #f59e0b; background: #fffbeb; }
        .intel-item.GREEN { border-left-color: #22c55e; background: #f0fdf4; }
        .ref-tag   { font-size: 8pt; color: #2563eb; font-weight: bold; }
        .body-badge { display: inline-block; background: #e0f2fe; color: #0369a1; padding: 2pt 6pt; margin: 2pt; font-size: 9pt; font-weight: bold; }
        p  { margin: 4pt 0 8pt; }
        strong { font-weight: bold; }
      </style>
    </head>
    <body>
    <div class="page-wrap">
      <div class="kicker">CONFIDENTIAL &mdash; GovRisk Cyber Intelligence Reports</div>
      <h1>Cyber Intelligence World Region Report</h1>
      <div class="meta">
        <strong>Report Date:</strong> ${_fmtDate(dateVal)} &nbsp;|&nbsp;
        <strong>Scope:</strong> ${_escWord(scopeLabel)} &nbsp;|&nbsp;
        <strong>Generated:</strong> ${new Date().toLocaleString('en-GB', {day:'2-digit',month:'short',year:'numeric',hour:'2-digit',minute:'2-digit'})}
      </div>
      <hr class="section-rule"/>
      ${_buildWordThreatMatrix()}
      ${_buildWordRegions()}
      <div class="confidential">
        CONFIDENTIAL &mdash; For authorised use only. Prepared by GovRisk ExecCom Intelligence Reports.
        Cyber intelligence sourced from NCSC, CISA, ENISA, JPCERT/CC, ASD/ACSC, ngCERT and regional partners.
        This report does not constitute legal or regulatory advice.
        Verify material findings at source agencies before action.
        &copy; ${new Date().getFullYear()} GovRisk ExecCom Intelligence.
      </div>
    </div>
    </body>
    </html>`;

  const blob = new Blob([wordHtml], { type: 'application/octet-stream' });
  const url  = URL.createObjectURL(blob);
  const link = document.createElement('a');
  const datePart   = dateVal.replace(/-/g, '');
  const regionPart = regionVal === 'all' ? 'World' : (CYBER_REGIONS[regionVal]?.name || regionVal).replace(/\s+/g, '_');
  link.href     = url;
  link.download = `GovRisk_Cyber_Intelligence_Report_${regionPart}_${datePart}.doc`;
  link.style.display = 'none';
  document.body.appendChild(link);
  link.click();
  setTimeout(() => { document.body.removeChild(link); URL.revokeObjectURL(url); }, 1000);
  _toast('Word document downloading…', 'green');
}

function _escWord(s) {
  return String(s ?? '')
    .replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;')
    .replace(/"/g,'&quot;').replace(/'/g,'&#39;');
}

function _wordText(el) {
  if (!el) return '';
  return (el.innerText || el.textContent || '').replace(/\s+/g, ' ').trim();
}

function _buildWordThreatMatrix() {
  const matrixBody = document.getElementById('wr-threat-matrix-body');
  if (!matrixBody) return '';
  const rows = Array.from(matrixBody.querySelectorAll('tr'));
  if (!rows.length) return '';

  let html = `<h2>🔴 Active Threat Matrix — Critical Threats</h2>
  <table>
    <thead><tr><th>Region</th><th>Date</th><th>Source</th><th>Type</th><th>Threat Headline</th><th>Severity</th></tr></thead>
    <tbody>`;

  rows.forEach(row => {
    const cells = Array.from(row.querySelectorAll('td'));
    if (cells.length < 5) return;
    const region    = _wordText(cells[0]);
    const date      = _wordText(cells[1]);
    const source    = _wordText(cells[2]);
    const type      = _wordText(cells[3]);
    const headline  = _wordText(cells[4]);
    const sevCls    = 'badge-red';
    html += `<tr><td>${_escWord(region)}</td><td>${_escWord(date)}</td><td>${_escWord(source)}</td><td>${_escWord(type)}</td><td>${_escWord(headline)}</td><td><span class="${sevCls}">CRITICAL</span></td></tr>`;
  });

  html += `</tbody></table><hr class="section-rule"/>`;
  return html;
}

function _buildWordRegions() {
  const regionVal = document.getElementById('wr-region-select').value;
  const regions   = regionVal === 'all' ? REGION_ORDER : [regionVal];
  let html = '';

  regions.forEach(slug => {
    const cfg    = CYBER_REGIONS[slug];
    const feedEl = document.getElementById(`wr-feed-${slug}`);
    const feedItems = feedEl ? Array.from(feedEl.querySelectorAll('.wr-feed-item')) : [];

    html += `<h2>${_escWord(cfg.flag)} ${_escWord(cfg.name)} — Cyber Intelligence</h2>
    <p class="meta">Countries: ${_escWord(cfg.countries)}</p>`;

    if (feedItems.length) {
      html += `<h3>Intelligence Feed (${feedItems.length} items)</h3>
      <table><thead><tr><th>Date</th><th>Source</th><th>Type</th><th>Headline</th><th>Detail</th><th>Severity</th><th>Reference</th></tr></thead><tbody>`;

      feedItems.forEach(el => {
        const sev     = el.className.includes('sev-RED') ? 'RED' : el.className.includes('sev-AMBER') ? 'AMBER' : 'GREEN';
        const sevCls  = sev === 'RED' ? 'badge-red' : sev === 'AMBER' ? 'badge-amber' : 'badge-green';
        const date    = _wordText(el.querySelector('.wr-feed-date'));
        const reg     = _wordText(el.querySelector('.wr-feed-regulator'));
        const type    = Array.from(el.querySelectorAll('.wr-feed-type')).map(e => _wordText(e)).join(', ');
        const headline = _wordText(el.querySelector('.wr-feed-headline'));
        const detail   = _wordText(el.querySelector('.wr-feed-detail'));
        const refEl    = el.querySelector('.wr-feed-ref');
        const ref      = _wordText(refEl).replace(/\s*↗\s*$/, '');
        const refCell  = refHref
          ? `<a href="${_escWord(refHref)}" style="color:#2563eb;text-decoration:underline">${_escWord(ref)}</a>`
          : _escWord(ref);

        html += `<tr class="intel-item ${sev}"><td>${_escWord(date)}</td><td>${_escWord(reg)}</td><td>${_escWord(type)}</td><td><strong>${_escWord(headline)}</strong></td><td>${_escWord(detail)}</td><td><span class="${sevCls}">${sev}</span></td><td>${refCell}</td></tr>`;
      });

      html += `</tbody></table>`;
    } else {
      html += `<p class="meta">No intelligence feed items loaded.</p>`;
    }
    html += `<hr class="section-rule"/>`;
  });
  return html;
}

// ── Cyber Drill-Down Data Store ───────────────────────────────────────────────
let _cyberDrill = null;

function _storeCyberDrillData(regions, regionData) {
  const allNews        = [];
  const criticalNews   = [];
  const ransomwareNews = [];
  const cveNews        = [];
  regions.forEach(r => {
    const cfg  = CYBER_REGIONS[r];
    const news = regionData[r]?.news || [];
    news.forEach(n => {
      const item = { ...n, _region: cfg?.name || r, _regionSlug: r };
      allNews.push(item);
      if (n.severity === 'RED') criticalNews.push(item);
      if ((n.tags || []).some(t => /ransomware/i.test(t)) || /ransomware/i.test(n.headline || ''))
        ransomwareNews.push(item);
      if ((n.tags || []).some(t => /cve/i.test(t)) || /cve|vulnerab/i.test(n.type || '') || /cve/i.test(n.headline || ''))
        cveNews.push(item);
    });
  });
  _cyberDrill = { allNews, criticalNews, ransomwareNews, cveNews, regions };
}

// ── Cyber Drill-Down Modal ────────────────────────────────────────────────────
function cwrShowDrillModal(type) {
  if (!_cyberDrill) { return; }
  const overlay = document.getElementById('cwr-drill-overlay');
  const titleEl = document.getElementById('cwr-drill-title');
  const metaEl  = document.getElementById('cwr-drill-meta');
  const bodyEl  = document.getElementById('cwr-drill-body');
  if (!overlay) return;

  overlay._drillType = type;

  if (type === 'total') {
    titleEl.textContent = 'All Threat Advisories';
    metaEl.textContent  = `${_cyberDrill.allNews.length} items across ${_cyberDrill.regions.length} region(s)`;
    bodyEl.innerHTML    = _cwrDrillTableNews(_cyberDrill.allNews);
  } else if (type === 'critical') {
    titleEl.textContent = 'Critical Threats';
    metaEl.textContent  = `${_cyberDrill.criticalNews.length} CRITICAL severity threats requiring immediate action`;
    bodyEl.innerHTML    = _cwrDrillTableNews(_cyberDrill.criticalNews);
  } else if (type === 'ransomware') {
    titleEl.textContent = 'Ransomware Alerts';
    metaEl.textContent  = `${_cyberDrill.ransomwareNews.length} active ransomware campaign(s)`;
    bodyEl.innerHTML    = _cwrDrillTableNews(_cyberDrill.ransomwareNews);
  } else if (type === 'cve') {
    titleEl.textContent = 'Active CVEs & Vulnerabilities';
    metaEl.textContent  = `${_cyberDrill.cveNews.length} vulnerability intelligence item(s)`;
    bodyEl.innerHTML    = _cwrDrillTableNews(_cyberDrill.cveNews);
  } else if (type === 'regions') {
    titleEl.textContent = 'Regions Monitored';
    metaEl.textContent  = `${_cyberDrill.regions.length} cyber jurisdiction(s) in this report`;
    bodyEl.innerHTML    = _cwrDrillTableRegions(_cyberDrill.regions, _cyberDrill.allNews);
  }

  overlay.style.display = 'flex';
  document.body.style.overflow = 'hidden';
}

function cwrCloseDrillModal() {
  const overlay = document.getElementById('cwr-drill-overlay');
  if (overlay) overlay.style.display = 'none';
  document.body.style.overflow = '';
}

document.addEventListener('keydown', e => {
  if (e.key === 'Escape') cwrCloseDrillModal();
});

function _cwrEsc(s) {
  return String(s || '').replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');
}

function _cwrDrillTableNews(items) {
  if (!items.length) return `<div class="cwr-drill-empty">No items to display.</div>`;
  const rows = items.map((n, i) => {
    const sev = n.severity || 'GREEN';
    const src = n.url || n.source_url || '';
    const srcLink = src
      ? `<a class="cwr-drill-src-link" href="${_cwrEsc(src)}" target="_blank" rel="noopener noreferrer">Source ↗</a>`
      : '—';
    return `<tr>
      <td style="color:#64748b;font-size:0.68rem;width:28px">${i + 1}</td>
      <td><span class="cwr-sev-badge cwr-sev-${sev}">${sev}</span></td>
      <td style="font-weight:600">${_cwrEsc(n.headline || n.title || '—')}<br>
        <span style="font-size:0.68rem;color:#64748b">${_cwrEsc(n.detail || n.summary || '')}</span>
      </td>
      <td style="white-space:nowrap">${_cwrEsc(n._region || '—')}</td>
      <td style="white-space:nowrap">${_cwrEsc(n.date || '—')}</td>
      <td>${_cwrEsc(n.type || '—')}</td>
      <td>${srcLink}</td>
    </tr>`;
  }).join('');
  return `<table class="cwr-drill-table">
    <thead><tr>
      <th>#</th><th>Risk</th><th>Headline / Detail</th><th>Region</th><th>Date</th><th>Type</th><th>Source</th>
    </tr></thead>
    <tbody>${rows}</tbody>
  </table>`;
}

function _cwrDrillTableRegions(regions, allNews) {
  const rows = regions.map((r, i) => {
    const cfg  = CYBER_REGIONS[r];
    const news = allNews.filter(n => n._regionSlug === r);
    const high = news.filter(n => n.severity === 'RED').length;
    return `<tr>
      <td style="width:28px;color:#64748b;font-size:0.68rem">${i + 1}</td>
      <td style="font-size:1.2rem">${_cwrEsc(cfg?.flag || '🌐')}</td>
      <td style="font-weight:700">${_cwrEsc(cfg?.name || r)}</td>
      <td style="font-size:0.72rem;color:#64748b">${_cwrEsc(cfg?.countries || '—')}</td>
      <td style="text-align:center">${news.length}</td>
      <td style="text-align:center;color:#ef4444;font-weight:700">${high}</td>
      <td style="font-size:0.68rem;color:#64748b">${_cwrEsc(cfg?.regulators || '—')}</td>
    </tr>`;
  }).join('');
  return `<table class="cwr-drill-table">
    <thead><tr>
      <th>#</th><th></th><th>Region</th><th>Countries</th>
      <th style="text-align:center">Advisories</th>
      <th style="text-align:center">Critical</th>
      <th>Cyber Bodies</th>
    </tr></thead>
    <tbody>${rows}</tbody>
  </table>`;
}

// ── Cyber Drill Export — Word ─────────────────────────────────────────────────
function cwrDrillExportWord() {
  const overlay  = document.getElementById('cwr-drill-overlay');
  const type     = overlay?._drillType;
  const title    = document.getElementById('cwr-drill-title')?.textContent || 'Cyber Intelligence List';
  const meta     = document.getElementById('cwr-drill-meta')?.textContent  || '';
  const bodyHtml = document.getElementById('cwr-drill-body')?.innerHTML    || '';
  const dateStr  = new Date().toLocaleString('en-GB', { day:'2-digit', month:'short', year:'numeric', hour:'2-digit', minute:'2-digit' });

  const wordHtml = `<!DOCTYPE html>
<html xmlns:o="urn:schemas-microsoft-com:office:office"
      xmlns:w="urn:schemas-microsoft-com:office:word"
      xmlns="http://www.w3.org/TR/REC-html40">
<head><meta charset="UTF-8"/>
<style>
  body  { font-family:Calibri,Arial,sans-serif; font-size:11pt; color:#1a1a2e; margin:2cm; }
  h1    { font-size:18pt; color:#06B6D4; border-bottom:2pt solid #06B6D4; padding-bottom:6pt; }
  p     { font-size:9pt; color:#64748b; margin:2pt 0 10pt; }
  table { border-collapse:collapse; width:100%; margin:10pt 0; font-size:9.5pt; }
  th    { background:#0e1a2b; color:white; padding:5pt 7pt; text-align:left; font-size:8pt; }
  td    { border:1pt solid #cbd5e1; padding:4pt 7pt; vertical-align:top; }
  tr:nth-child(even) td { background:#f8fafc; }
  a     { color:#2563eb; }
  .cwr-sev-badge { font-size:7.5pt; font-weight:bold; padding:1pt 4pt; }
  .cwr-sev-RED   { background:#fee2e2; color:#991b1b; }
  .cwr-sev-AMBER { background:#fef3c7; color:#92400e; }
  .cwr-sev-GREEN { background:#dcfce7; color:#166534; }
  .cwr-drill-src-link { color:#2563eb; font-size:8.5pt; }
  .confidential  { font-size:8pt; color:#94a3b8; border-top:1pt solid #e2e8f0; margin-top:16pt; padding-top:6pt; }
</style>
</head>
<body>
  <div style="font-size:8pt;font-weight:bold;color:#06B6D4;letter-spacing:1pt;text-transform:uppercase;margin-bottom:4pt">CONFIDENTIAL — GOVISK CYBER INTELLIGENCE WORLD REPORT</div>
  <h1>${_cwrEsc(title)}</h1>
  <p>${_cwrEsc(meta)}<br>Generated: ${dateStr}</p>
  <hr style="border:none;border-top:1pt solid #e2e8f0;margin:10pt 0"/>
  ${bodyHtml.replace(/class="cwr-drill-table"/g,'style="border-collapse:collapse;width:100%;margin:10pt 0;font-size:9.5pt"')}
  <div class="confidential">CONFIDENTIAL · GovRisk Cyber Intelligence World Report · ${dateStr} · Not for external distribution</div>
</body></html>`;

  const blob = new Blob([wordHtml], { type: 'application/octet-stream' });
  const url  = URL.createObjectURL(blob);
  const a    = document.createElement('a');
  a.href     = url;
  a.download = `govisk_cyber_${(type || 'list')}_${new Date().toISOString().slice(0,10)}.doc`;
  document.body.appendChild(a);
  a.click();
  document.body.removeChild(a);
  URL.revokeObjectURL(url);
}

function cwrDrillExportPDF() {
  document.body.classList.add('print-drill');
  window.print();
  setTimeout(() => document.body.classList.remove('print-drill'), 500);
}