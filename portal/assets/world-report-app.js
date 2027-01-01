'use strict';
/* global Chart */ // Chart.js loaded via CDN <script> tag in world_report.html

// ── Region configuration ──────────────────────────────────────────────────────
const WR_REGIONS = {
  'uk': {
    flag: '🇬🇧',
    name: 'United Kingdom',
    accent: '#1d6bb5',
    accentDim: 'rgba(29,107,181,0.12)',
    regulators: 'BoE · PRA · FCA · PSR · OPBAS · HMRC · OFSI · OTSI · CMA · NCA · SFO · NCSC · ICO · Ofcom · JFSC · GFSC-GG · IOMFSA · GFSC-GI',
    countries: 'United Kingdom',
    apiUrl: '/api/fca-updates',
    briefingRegion: 'UK',
    isUK: true,
    flagSvg: `<svg class="rg-flag-svg" viewBox="0 0 60 60" fill="none" xmlns="http://www.w3.org/2000/svg" style="clip-path:circle(50%)"><rect width="60" height="60" fill="#012169"/><polygon points="0,0 7,0 60,54 60,60 53,60 0,6" fill="white"/><polygon points="53,0 60,0 60,6 7,60 0,60 0,54" fill="white"/><polygon points="0,0 3,0 30,28 30,32 0,7" fill="#C8102E"/><polygon points="57,0 60,0 60,7 30,32 30,28" fill="#C8102E"/><polygon points="0,53 0,60 3,60 30,32 30,28" fill="#C8102E"/><polygon points="57,60 60,60 60,53 30,28 30,32" fill="#C8102E"/><rect x="22" y="0" width="16" height="60" fill="white"/><rect x="0" y="21" width="60" height="18" fill="white"/><rect x="25" y="0" width="10" height="60" fill="#C8102E"/><rect x="0" y="25" width="60" height="10" fill="#C8102E"/><circle cx="22" cy="17" r="13" fill="rgba(255,255,255,0.10)"/></svg>`,
  },
  'north-america': {
    flag: '🌎',
    name: 'North America',
    accent: '#1a6b3c',
    accentDim: 'rgba(26,107,60,0.12)',
    regulators: 'SEC · CFTC · FRB · OCC · FDIC · CFPB · FINRA · FinCEN · OSFI · CSA · OSC · AMF-QC · FINTRAC',
    countries: 'USA · Canada',
    apiUrl: '/api/regional-updates/north-america',
    briefingRegion: 'North America',
  },
  'latin-america': {
    flag: '🌎',
    name: 'Latin America',
    accent: '#8b6914',
    accentDim: 'rgba(139,105,20,0.12)',
    regulators: 'BCB · CVM · CMF Chile · SFC Colombia · SBS Peru · SMV-PE · BCRA · CNV-AR · BCU Uruguay · BCP Paraguay · GAFILAT',
    countries: 'Brazil · Mexico · Colombia · Chile · Peru · Argentina',
    apiUrl: '/api/regional-updates/latin-america',
    briefingRegion: 'Latin America',
  },
  'europe': {
    flag: '🇪🇺',
    name: 'Europe',
    accent: '#1a4fa8',
    accentDim: 'rgba(26,79,168,0.12)',
    regulators: 'ECB/SSM · EBA · ESMA · EIOPA · BaFin · Bundesbank · AMF · ACPR · CONSOB · Bank of Italy · Banco de España · CNMV · AFM · DNB · CSSF · CBI Ireland · FINMA · MFSA · CySEC · MNB · HNB · HANFA · NBS Slovakia · NBS Serbia',
    countries: 'EU · Germany · France · Netherlands · Italy · Spain',
    apiUrl: '/api/regional-updates/europe',
    briefingRegion: 'Europe',
    flagSvg: `<svg class="rg-flag-svg" viewBox="0 0 60 60" xmlns="http://www.w3.org/2000/svg" style="clip-path:circle(50%)"><rect width="60" height="60" fill="#003399"/><g fill="#FFCC00" text-anchor="middle" dominant-baseline="central" font-size="6" font-family="serif"><text x="30" y="15">★</text><text x="37.5" y="17">★</text><text x="43" y="22.5">★</text><text x="45" y="30">★</text><text x="43" y="37.5">★</text><text x="37.5" y="43">★</text><text x="30" y="45">★</text><text x="22.5" y="43">★</text><text x="17" y="37.5">★</text><text x="15" y="30">★</text><text x="17" y="22.5">★</text><text x="22.5" y="17">★</text></g><circle cx="22" cy="17" r="13" fill="rgba(255,255,255,0.08)"/></svg>`,
  },
  'asia-pacific': {
    flag: '🌏',
    name: 'Asia-Pacific',
    accent: '#0e7490',
    accentDim: 'rgba(14,116,144,0.12)',
    regulators: 'JFSA · BOJ · HKMA · SFC HK · FSC Korea · FSS · BOK · PBOC · NFRA · CSRC · FSC Taiwan · CBC Taiwan · AMCM · APRA · ASIC · RBA · RBNZ · FMA NZ',
    countries: 'Singapore · Hong Kong · China · Japan · India · Australia',
    apiUrl: '/api/regional-updates/asia-pacific',
    briefingRegion: 'Asia',
  },
  'africa': {
    flag: '🌍',
    name: 'Africa',
    accent: '#9a3412',
    accentDim: 'rgba(154,52,18,0.12)',
    regulators: 'SARB · PA · FSCA · CBN · CBK · BoG · AfDB · CISNA · EASRA · WASRA',
    countries: 'South Africa · Nigeria · Kenya',
    apiUrl: '/api/regional-updates/africa',
    briefingRegion: 'Africa',
  },
  'middle-east': {
    flag: '🌙',
    name: 'Middle East & North Africa',
    accent: '#c2860a',
    accentDim: 'rgba(194,134,10,0.12)',
    regulators: 'CBUAE · SCA · DFSA · FSRA · SAMA · CMA Saudi · QCB · QFCRA · CBB Bahrain · CBK Kuwait · CMA Kuwait · CBO Oman · Bank of Israel · ISA · CBJ Jordan · BDL Lebanon · CBRT · BDDK · CMB Turkey · QCB Qatar',
    countries: 'UAE · Saudi Arabia · Bahrain · Qatar · Israel · Kuwait',
    apiUrl: '/api/regional-updates/middle-east',
    briefingRegion: 'Middle East',
  },
  'south-asia': {
    flag: '🌏',
    name: 'South Asia',
    accent: '#f97316',
    accentDim: 'rgba(249,115,22,0.12)',
    regulators: 'RBI · SEBI · IFSCA · SBP · SECP · Bangladesh Bank · BSEC · CBSL · SEC Sri Lanka · NRB Nepal · SEBON · MMA · CMDA Maldives · RMA Bhutan',
    countries: 'India · Pakistan · Bangladesh · Sri Lanka · Nepal',
    apiUrl: '/api/regional-updates/south-asia',
    briefingRegion: 'South Asia',
  },
  'southeast-asia': {
    flag: '🌏',
    name: 'Southeast Asia',
    accent: '#10b981',
    accentDim: 'rgba(16,185,129,0.12)',
    regulators: 'MAS · BNM · SC Malaysia · Labuan FSA · BI · OJK · BOT · SEC Thailand · BSP · SEC Philippines · SBV · SSC Vietnam · NBC Cambodia · OJK Indonesia · BDCB Brunei',
    countries: 'Singapore · Malaysia · Indonesia · Thailand · Philippines · Vietnam',
    apiUrl: '/api/regional-updates/southeast-asia',
    briefingRegion: 'Southeast Asia',
  },
  'eastern-europe': {
    flag: '🌍',
    name: 'Eastern Europe & CIS',
    accent: '#6366f1',
    accentDim: 'rgba(99,102,241,0.12)',
    regulators: 'KNF Poland · CNB Czech · NBS Slovakia · BNR Romania · ASF Romania · NBU Ukraine · NSSMC · Bank of Russia · NBS Serbia · Bank of Albania · AFSA Albania · CBBH · CBK Kosovo · NBM Moldova · CNPF · CBCG Montenegro · NBRNM',
    countries: 'Russia · Ukraine · Kazakhstan · Georgia · Belarus',
    apiUrl: '/api/regional-updates/eastern-europe',
    briefingRegion: 'Eastern Europe',
  },
  'nordic-baltic': {
    flag: '🇸🇪',
    name: 'Nordic & Baltic',
    accent: '#0ea5e9',
    accentDim: 'rgba(14,165,233,0.12)',
    regulators: 'Finanstilsynet (NO) · Finanstilsynet (DK) · Finansinspektionen (SE) · Fin-FSA (FI) · CB Iceland · Finantsinspektsioon (EE) · Bank of Latvia · Bank of Lithuania',
    countries: 'Sweden · Norway · Denmark · Finland · Iceland · Estonia · Latvia · Lithuania',
    apiUrl: '/api/regional-updates/nordic-baltic',
    briefingRegion: 'Nordic-Baltic',
  },
  'caribbean': {
    flag: '🌊',
    name: 'Caribbean & Offshore Centers',
    accent: '#06b6d4',
    accentDim: 'rgba(6,182,212,0.12)',
    regulators: 'ECCB · ECSRC · CIMA · BMA · SCB Bahamas · BVIFSC · FSC Jamaica · BOJ Jamaica · CBTT · TTSEC · CBA Aruba · CBCS · SIMV DR · TCIFSC',
    countries: 'Cayman Islands · BVI · Bermuda · Bahamas · Trinidad & Tobago · Jamaica',
    apiUrl: '/api/regional-updates/caribbean',
    briefingRegion: 'Caribbean',
  },
  'oceania': {
    flag: '🦘',
    name: 'Oceania & Pacific',
    accent: '#84cc16',
    accentDim: 'rgba(132,204,22,0.12)',
    regulators: 'ASIC · APRA · RBA · AUSTRAC · RBNZ · FMA NZ',
    countries: 'Australia · New Zealand · Fiji · Papua New Guinea · Pacific Islands',
    apiUrl: '/api/regional-updates/oceania',
    briefingRegion: 'Oceania',
  },
  'central-america': {
    flag: '🌿',
    name: 'Central America',
    accent: '#16a34a',
    accentDim: 'rgba(22,163,74,0.12)',
    regulators: 'CNBV · Banxico · SIB Guatemala · BdG · SSF El Salvador · BCR · CNBS Honduras · SUGEF · SUGEVAL · CONASSIF · SBP Panama · SMV Panama · SIBOIF · Central Bank of Belize · FSC Belize',
    countries: 'Costa Rica · Guatemala · Honduras · El Salvador · Nicaragua · Panama · Belize',
    apiUrl: '/api/regional-updates/central-america',
    briefingRegion: 'Central America',
  },
  'north-africa': {
    flag: '🌍',
    name: 'North Africa',
    accent: '#d97706',
    accentDim: 'rgba(217,119,6,0.12)',
    regulators: 'CBE · FRA Egypt · BAM Morocco · AMMC · BCT Tunisia · CMF Tunisia · Bank of Algeria · COSOB · CBL Libya · BCM Mauritania · CBOS Sudan',
    countries: 'Egypt · Morocco · Tunisia · Algeria · Libya',
    apiUrl: '/api/regional-updates/north-africa',
    briefingRegion: 'North Africa',
  },
  'west-africa': {
    flag: '🌍',
    name: 'West Africa',
    accent: '#059669',
    accentDim: 'rgba(5,150,105,0.12)',
    regulators: 'CBN · SEC Nigeria · BoG · SEC Ghana · BCEAO · CB-UMOA · AMF-UMOA · BCV Cabo Verde · CBG Gambia · BCRG Guinea · CBL Liberia · BSL Sierra Leone',
    countries: "Nigeria · Ghana · Senegal · Côte d'Ivoire · Sierra Leone · Liberia · Mali",
    apiUrl: '/api/regional-updates/west-africa',
    briefingRegion: 'West Africa',
  },
  'east-africa': {
    flag: '🌍',
    name: 'East Africa',
    accent: '#7c3aed',
    accentDim: 'rgba(124,58,237,0.12)',
    regulators: 'CBK · CMA Kenya · BNR Rwanda · CMA Rwanda · NBE · ECMA Ethiopia · BoU · CMA Uganda · BoT · CMSA Tanzania · BRB Burundi · BCD Djibouti · CBS Somalia · BoSS',
    countries: 'Kenya · Tanzania · Uganda · Rwanda · Ethiopia · Somalia · South Sudan',
    apiUrl: '/api/regional-updates/east-africa',
    briefingRegion: 'East Africa',
  },
  'southern-africa': {
    flag: '🌍',
    name: 'Southern Africa',
    accent: '#dc2626',
    accentDim: 'rgba(220,38,38,0.12)',
    regulators: 'SARB · PA · FSCA · BNA Angola · CMC Angola · BoB Botswana · NBFIRA · CBE Eswatini · FSRA · CBL Lesotho · RBM Malawi · BM Mozambique · BoN · NAMFISA · BoZ · SEC Zambia · RBZ · SECZ',
    countries: 'South Africa · Namibia · Botswana · Zimbabwe · Zambia · Mozambique · Malawi',
    apiUrl: '/api/regional-updates/southern-africa',
    briefingRegion: 'Southern Africa',
  },
  'central-africa': {
    flag: '🌿',
    name: 'Central Africa',
    accent: '#78350f',
    accentDim: 'rgba(120,53,15,0.12)',
    regulators: 'BEAC · COBAC · COSUMAF · BCC (DRC) · BCSTP',
    countries: 'DRC · Cameroon · Chad · CAR · Gabon · Republic of Congo · Equatorial Guinea',
    apiUrl: '/api/regional-updates/central-africa',
    briefingRegion: 'Central Africa',
  },
  'central-asia': {
    flag: '🏔',
    name: 'Central Asia',
    accent: '#0369a1',
    accentDim: 'rgba(3,105,161,0.12)',
    regulators: 'NBK · ARDFM · AFSA (AIFC) · CBU Uzbekistan · NAPP · NBKR · FMRSS · NBT Tajikistan · CBT Turkmenistan',
    countries: 'Kazakhstan · Uzbekistan · Kyrgyzstan · Tajikistan · Turkmenistan',
    apiUrl: '/api/regional-updates/central-asia',
    briefingRegion: 'Central Asia',
  },
  'caucasus': {
    flag: '🏔',
    name: 'Caucasus',
    accent: '#9333ea',
    accentDim: 'rgba(147,51,234,0.12)',
    regulators: 'NBG Georgia · CBA Armenia · CBAR Azerbaijan',
    countries: 'Georgia · Armenia · Azerbaijan',
    apiUrl: '/api/regional-updates/caucasus',
    briefingRegion: 'Caucasus',
  },
  'indian-ocean': {
    flag: '🏝',
    name: 'Indian Ocean Islands',
    accent: '#0891b2',
    accentDim: 'rgba(8,145,178,0.12)',
    regulators: 'BOM Mauritius · FSC Mauritius · CBS Seychelles · FSA Seychelles · MMA Maldives · CMDA · BCC Comoros · BFM Madagascar · CSBF Madagascar',
    countries: 'Mauritius · Seychelles · Maldives · Comoros · Madagascar',
    apiUrl: '/api/regional-updates/indian-ocean',
    briefingRegion: 'Indian Ocean Islands',
  },
  'pacific-islands': {
    flag: '🌊',
    name: 'Pacific Islands',
    accent: '#0e7490',
    accentDim: 'rgba(14,116,144,0.12)',
    regulators: 'RBF Fiji · BPNG · SCPNG · RBV · VFSC · CBSI · CBS Samoa · SIFA · NRBT Tonga · FSC Cook Islands · FIC Palau',
    countries: 'Fiji · Papua New Guinea · Vanuatu · Solomon Islands · Samoa · Tonga',
    apiUrl: '/api/regional-updates/pacific-islands',
    briefingRegion: 'Pacific Islands',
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

// ── Static FATF Fallback Data ─────────────────────────────────────────────────
const FATF_STATIC = {
  updated: 'October 2026',
  black_list: [
    {
      country: 'Democratic People\'s Republic of Korea',
      iso: 'KP', flag: '🇰🇵',
      listed_since: 'February 2011',
      risk_level: 'CRITICAL',
      reason: 'Failure to address significant AML/CFT deficiencies. Presents an ongoing money laundering and terrorism financing risk. UNSC sanctions apply. No bilateral engagement with FATF.'
    },
    {
      country: 'Iran',
      iso: 'IR', flag: '🇮🇷',
      listed_since: 'June 2016',
      risk_level: 'CRITICAL',
      reason: 'Persistent failure to implement FATF recommendations and address terrorism financing risks. Extensive UNSC/OFAC/OFSI sanctions regime. Transactions with Iranian entities present severe regulatory exposure.'
    },
    {
      country: 'Myanmar',
      iso: 'MM', flag: '🇲🇲',
      listed_since: 'February 2023',
      risk_level: 'HIGH',
      reason: 'Significant AML/CFT deficiencies identified following military takeover. Failure to progress FATF action plan. Increased monitoring for drug trafficking proceeds and cross-border illicit finance flows.'
    },
  ],
  grey_list: [
    { country: 'Algeria',              flag: '🇩🇿' },
    { country: 'Angola',               flag: '🇦🇴' },
    { country: 'Burkina Faso',         flag: '🇧🇫' },
    { country: 'Cameroon',             flag: '🇨🇲' },
    { country: 'Côte d\'Ivoire',       flag: '🇨🇮' },
    { country: 'DR Congo',             flag: '🇨🇩' },
    { country: 'Haiti',                flag: '🇭🇹' },
    { country: 'Kenya',                flag: '🇰🇪' },
    { country: 'Laos',                 flag: '🇱🇦' },
    { country: 'Lebanon',              flag: '🇱🇧' },
    { country: 'Mali',                 flag: '🇲🇱' },
    { country: 'Monaco',               flag: '🇲🇨' },
    { country: 'Mozambique',           flag: '🇲🇿' },
    { country: 'Nigeria',              flag: '🇳🇬' },
    { country: 'Philippines',          flag: '🇵🇭' },
    { country: 'Senegal',              flag: '🇸🇳' },
    { country: 'South Sudan',          flag: '🇸🇸' },
    { country: 'Syria',                flag: '🇸🇾' },
    { country: 'Tanzania',             flag: '🇹🇿' },
    { country: 'Vietnam',              flag: '🇻🇳' },
    { country: 'Yemen',                flag: '🇾🇪' },
  ],
};

// ── State ─────────────────────────────────────────────────────────────────────
let _charts = {};
let _reportState = { generated: false };
const _regionFeedState = {};

// ── Init ──────────────────────────────────────────────────────────────────────
function _init() {
  const genBtn = document.getElementById('wr-generate-btn');
  if (genBtn) genBtn.addEventListener('click', generateReport);

  const pdfBtn = document.getElementById('wr-export-pdf-btn');
  if (pdfBtn) pdfBtn.addEventListener('click', () => window.print());

  const wordBtn = document.getElementById('wr-export-word-btn');
  if (wordBtn) wordBtn.addEventListener('click', downloadWord);

  const dateEl = document.getElementById('wr-date-input');
  if (dateEl) {
    const today = new Date();
    dateEl.value = today.toISOString().slice(0, 10);
  }

  const tickerDate = document.getElementById('ticker-date');
  if (tickerDate) {
    const today = new Date();
    tickerDate.textContent = today.toLocaleDateString('en-GB', { day: '2-digit', month: 'short', year: 'numeric' });
  }

  if (typeof Chart !== 'undefined') {
    Chart.defaults.color = '#94A3B8';
    Chart.defaults.font.family = "'IBM Plex Sans', -apple-system, system-ui, sans-serif";
    Chart.defaults.font.size = 11;
  }

  // Auto-generate on page load — feeds should be live without requiring a manual click
  setTimeout(() => generateReport(), 300);

  // Load cyber ticker immediately on page open — independent of Generate
  _loadCyberTicker();

  document.addEventListener('click', function(e) {
    const btn = e.target.closest('.wr-filter-btn');
    if (!btn) return;
    const filterEl = btn.closest('[id^="wr-filter-"]');
    if (!filterEl) return;
    const slug = filterEl.id.replace('wr-filter-', '');
    filterFeed(slug, btn.dataset.sev, btn);
  });

  // Drill-down card click delegation (CSP-safe — replaces inline onclick on KPI cards)
  const _wrGrid = document.getElementById('wr-exec-grid');
  if (_wrGrid) _wrGrid.addEventListener('click', e => {
    const card = e.target.closest('.wr-drill-card[data-drill]');
    if (card) wrShowDrillModal(card.dataset.drill);
  });

  // Overlay and modal button wiring (CSP-safe)
  const _wrOverlay = document.getElementById('wr-drill-overlay');
  if (_wrOverlay) {
    _wrOverlay.addEventListener('click', e => { if (e.target === _wrOverlay) wrCloseDrillModal(); });
    const _wrModal = _wrOverlay.querySelector('.wr-drill-modal');
    if (_wrModal) _wrModal.addEventListener('click', e => e.stopPropagation());
    const _wrClose = _wrOverlay.querySelector('.wr-drill-close');
    if (_wrClose) _wrClose.addEventListener('click', wrCloseDrillModal);
    const _wrWord  = _wrOverlay.querySelector('.wr-drill-btn-word');
    if (_wrWord)  _wrWord.addEventListener('click', wrDrillExportWord);
    const _wrPdf   = _wrOverlay.querySelector('.wr-drill-btn-pdf');
    if (_wrPdf)   _wrPdf.addEventListener('click', wrDrillExportPDF);
  }
}

// Script is at bottom of <body> so DOM is already complete — wire immediately
if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', _init);
} else {
  _init();
}

// ── Helper: format date ───────────────────────────────────────────────────────
function _fmtDate(d) {
  return new Date(d).toLocaleDateString('en-GB', { day: '2-digit', month: 'long', year: 'numeric' });
}

// ── Helper: escape HTML ───────────────────────────────────────────────────────
function _esc(s) {
  return String(s ?? '').replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');
}

// ── Helper: animated counter ──────────────────────────────────────────────────
function _animateCount(el, target, suffix = '') {
  if (!el) return;
  const dur = 900;
  const start = performance.now();
  const from  = parseInt(el.textContent) || 0;
  const step  = (now) => {
    const t = Math.min((now - start) / dur, 1);
    const ease = 1 - Math.pow(1 - t, 3);
    el.textContent = Math.round(from + (target - from) * ease) + suffix;
    if (t < 1) requestAnimationFrame(step);
  };
  requestAnimationFrame(step);
}

// ── Helper: destroy chart ─────────────────────────────────────────────────────
function _destroyChart(id) {
  if (_charts[id]) { _charts[id].destroy(); delete _charts[id]; }
}

// ── Loading steps ─────────────────────────────────────────────────────────────
const STEPS = [
  'Connecting to intelligence feeds…',
  'Fetching FATF blacklist data…',
  'Scanning live regulatory news worldwide…',
  'Loading regional MI feeds…',
  'Retrieving enforcement actions…',
  'Pulling daily intelligence briefing…',
  'Building charts and analytics…',
  'Finalising report…',
];
let _stepIdx = 0;
let _stepTimer = null;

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

// ── Main: generate report ─────────────────────────────────────────────────────
async function generateReport() {
  const dateVal   = document.getElementById('wr-date-input').value;
  const regionVal = document.getElementById('wr-region-select').value;
  const btn       = document.getElementById('wr-generate-btn');

  if (!dateVal) { _toast('Please select a report date.', 'amber'); return; }

  // Show loading
  btn.disabled = true;
  document.getElementById('wr-empty').style.display    = 'none';
  document.getElementById('wr-report').style.display   = 'none';
  document.getElementById('wr-report').classList.remove('active');
  document.getElementById('wr-loading').classList.add('active');
  document.getElementById('wr-export-pdf-btn').style.display  = 'none';
  document.getElementById('wr-export-word-btn').style.display = 'none';
  const _hpdf = document.getElementById('wr-export-pdf-btn-footer');
  const _hword = document.getElementById('wr-export-word-btn-footer');
  if (_hpdf)  _hpdf.style.display  = 'none';
  if (_hword) _hword.style.display = 'none';
  _startLoadingSteps();

  const regions = regionVal === 'all' ? REGION_ORDER : [regionVal];

  try {
    // Parallel fetch all needed data
    const [fatfData, briefingData, ...regionResults] = await Promise.allSettled([
      _fetchFATF(),
      _fetchBriefing(),
      ...regions.map(r => _fetchRegionData(r)),
    ]);

    const fatf     = fatfData.status === 'fulfilled' ? fatfData.value : FATF_STATIC;
    const briefing = briefingData.status === 'fulfilled' ? briefingData.value : null;
    const regionData = {};
    regions.forEach((r, i) => {
      regionData[r] = regionResults[i].status === 'fulfilled' ? regionResults[i].value : null;
    });

    // Parallel fetch enforcement, live world news, and report-type intel feeds
    const [enfResults, liveResults, intelItems] = await Promise.all([
      Promise.allSettled(regions.map(r => _fetchEnforcement(r))),
      Promise.allSettled(regions.map(r => _fetchLiveWorldNews(r))),
      _fetchIntelReportFeeds(['gc_risk_intelligence', 'threat_intelligence', 'fca_incident_response', 'idr_regulatory_risk', 'cyber_threat_assessment']),
    ]);
    const enfData = {};
    regions.forEach((r, i) => {
      enfData[r] = enfResults[i].status === 'fulfilled' ? enfResults[i].value : null;
    });
    // Merge live + intel items (prepend) into each region's news feed
    regions.forEach((r, i) => {
      const liveItems  = liveResults[i].status === 'fulfilled' ? liveResults[i].value : [];
      const extraItems = r === 'uk' ? intelItems : [];
      const allNew = [...extraItems, ...liveItems];
      if (allNew.length && regionData[r]) {
        regionData[r].news = [...allNew, ...(regionData[r].news || [])];
      } else if (allNew.length) {
        regionData[r] = { news: allNew, slug: r };
      }
    });

    _stopLoadingSteps();
    _renderReport(dateVal, regionVal, regions, fatf, briefing, regionData, enfData);

  } catch (err) {
    _stopLoadingSteps();
    try {
      _renderReport(dateVal, regionVal, regions, FATF_STATIC, null, {}, {});
    } catch (_renderErr) {
      // Last resort: force the report visible even if render fails entirely
      document.getElementById('wr-report').style.display = 'block';
      document.getElementById('wr-report').classList.add('active');
    }
  } finally {
    btn.disabled = false;
    document.getElementById('wr-loading').classList.remove('active');
  }
}

// ── API Fetchers ──────────────────────────────────────────────────────────────
function _handle401(r) {
  if (r.status === 401) {
    window.location.href = '/login?next=/world-report';
    throw new Error('Session expired — redirecting to login');
  }
}

async function _fetchFATF() {
  const r = await fetch('/api/fatf-blacklist', { credentials: 'same-origin' });
  _handle401(r);
  if (!r.ok) throw new Error('FATF offline');
  return r.json();
}

async function _fetchBriefing() {
  const r = await fetch('/api/daily-briefing', { credentials: 'same-origin' });
  _handle401(r);
  if (!r.ok) throw new Error('Briefing offline');
  return r.json();
}

async function _fetchRegionData(slug) {
  const cfg = WR_REGIONS[slug];
  const r = await fetch(cfg.apiUrl, { credentials: 'same-origin' });
  _handle401(r);
  if (!r.ok) throw new Error(`Region ${slug} offline`);
  const data = await r.json();
  return { slug, news: data.news || data[cfg.newsKey] || [], sourced_date: data.sourced_date || '' };
}

async function _fetchEnforcement(slug) {
  const r = await fetch(`/api/enforcement/region/${slug}`, { credentials: 'same-origin' });
  _handle401(r);
  if (!r.ok) throw new Error(`Enforcement ${slug} offline`);
  return r.json();
}

async function _fetchLiveWorldNews(slug) {
  try {
    const r = await fetch(`/api/world-live-news/${slug}`, { credentials: 'same-origin' });
    if (!r.ok) return [];
    const data = await r.json();
    return (data.items || []).map(item => ({ ...item, _live: true }));
  } catch { return []; }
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
  const seen = new Set();
  return items.filter(item => {
    const key = (item.headline || '').slice(0, 60).toLowerCase();
    if (seen.has(key)) return false;
    seen.add(key); return true;
  });
}

// ── Render Report ─────────────────────────────────────────────────────────────
function _renderReport(dateVal, regionVal, regions, fatf, briefing, regionData, enfData) {

  // Compute global stats
  let totalIntel = 0, totalHigh = 0, totalEnf = 0;
  regions.forEach(r => {
    const d = regionData[r];
    if (d && d.news) {
      totalIntel += d.news.length;
      totalHigh  += d.news.filter(n => n.severity === 'RED').length;
    }
    const e = enfData[r];
    if (e && e.cases) totalEnf += e.cases.length;
  });
  const totalFATF = (fatf.black_list || []).length + (fatf.grey_list || []).length;

  // Header
  document.getElementById('wr-meta-date').textContent      = _fmtDate(dateVal);
  document.getElementById('wr-meta-scope').textContent     = regionVal === 'all' ? 'All Regions (Global)' : WR_REGIONS[regions[0]]?.name || regionVal;
  document.getElementById('wr-meta-generated').textContent = new Date().toLocaleString('en-GB', { day:'2-digit', month:'short', year:'numeric', hour:'2-digit', minute:'2-digit' });

  // Exec stats
  _animateCount(document.getElementById('wr-stat-total'),   totalIntel);
  _animateCount(document.getElementById('wr-stat-high'),    totalHigh);
  _animateCount(document.getElementById('wr-stat-enf'),     totalEnf);
  _animateCount(document.getElementById('wr-stat-fatf'),    totalFATF);
  _animateCount(document.getElementById('wr-stat-regions'), regions.length);

  // Show report — do this BEFORE any sub-renders so the page is never blank
  document.getElementById('wr-report').style.display = 'block';
  document.getElementById('wr-report').classList.add('active');
  document.getElementById('wr-export-pdf-btn').style.display  = 'flex';
  document.getElementById('wr-export-word-btn').style.display = 'flex';
  // Footer download buttons
  const _fpdf = document.getElementById('wr-export-pdf-btn-footer');
  const _fword = document.getElementById('wr-export-word-btn-footer');
  if (_fpdf)  _fpdf.style.display  = 'flex';
  if (_fword) _fword.style.display = 'flex';

  // Charts — isolated so a Chart.js failure never hides the report
  try { _buildCharts(regions, regionData, enfData, fatf); } catch (_e) {}

  // FATF
  try { _renderFATF(fatf); } catch (_e) {}

  // Regions
  try { _renderAllRegions(regions, regionData, enfData, briefing); } catch (_e) {}

  // Update ticker
  try { _updateTicker(regions, regionData, enfData); } catch (_e) {}

  // Badge
  const badgeEl = document.getElementById('wr-chart1-badge');
  if (badgeEl) badgeEl.textContent = totalHigh > 0 ? `${totalHigh} HIGH RISK` : 'ALL CLEAR';

  // Populate drill-down store so modal cards work immediately
  try { _storeDrillData(regions, regionData, enfData, fatf); } catch (_e) {}

  _reportState.generated = true;
  setTimeout(() => window.scrollTo({ top: 0, behavior: 'smooth' }), 100);
}

// ── Charts ────────────────────────────────────────────────────────────────────
function _buildCharts(regions, regionData, enfData, fatf) {
  if (typeof Chart === 'undefined') return;
  // Collect per-region stats
  const rLabels = regions.map(r => WR_REGIONS[r]?.name || r);
  const rHigh   = regions.map(r => regionData[r]?.news?.filter(n => n.severity === 'RED').length    || 0);
  const rMed    = regions.map(r => regionData[r]?.news?.filter(n => n.severity === 'AMBER').length  || 0);
  const rLow    = regions.map(r => regionData[r]?.news?.filter(n => n.severity === 'GREEN').length  || 0);
  const rTotal  = regions.map(r => regionData[r]?.news?.length || 0);
  const rEnf    = regions.map(r => enfData[r]?.cases?.length || 0);

  const totHigh = rHigh.reduce((a,b) => a+b, 0);
  const totMed  = rMed.reduce((a,b) => a+b, 0);
  const totLow  = rLow.reduce((a,b) => a+b, 0);

  // 1. Global Risk Doughnut
  _destroyChart('risk-dist');
  _charts['risk-dist'] = new Chart(document.getElementById('wr-chart-risk-dist'), {
    type: 'doughnut',
    data: {
      labels: ['High Risk', 'Medium Risk', 'Low Risk'],
      datasets: [{
        data: [totHigh, totMed, totLow],
        backgroundColor: ['rgba(239,68,68,0.85)', 'rgba(245,158,11,0.85)', 'rgba(34,197,94,0.75)'],
        borderColor:     ['rgba(239,68,68,0.3)',   'rgba(245,158,11,0.3)',  'rgba(34,197,94,0.3)'],
        borderWidth: 1,
        borderRadius: 3,
      }]
    },
    options: {
      responsive: true, maintainAspectRatio: false,
      cutout: '60%',
      plugins: {
        legend: { display: false },
        tooltip: { callbacks: { label: ctx => ` ${ctx.label}: ${ctx.raw} items` } },
      },
    },
  });
  // Legend
  const legend = document.getElementById('wr-risk-legend');
  if (legend) {
    legend.innerHTML = [
      { label: 'High Risk',   val: totHigh, c: '#EF4444' },
      { label: 'Medium Risk', val: totMed,  c: '#F59E0B' },
      { label: 'Low Risk',    val: totLow,  c: '#22C55E' },
    ].map(l => `<div style="display:flex;align-items:center;gap:6px;">
      <span style="width:9px;height:9px;border-radius:50%;background:${l.c};flex-shrink:0;"></span>
      <span style="color:var(--text-2)">${l.label}</span>
      <strong style="color:${l.c}">${l.val}</strong>
    </div>`).join('');
  }

  // 2. Regional Bar Chart (stacked)
  _destroyChart('region-bar');
  _charts['region-bar'] = new Chart(document.getElementById('wr-chart-region-bar'), {
    type: 'bar',
    data: {
      labels: rLabels,
      datasets: [
        { label: 'High Risk',   data: rHigh, backgroundColor: 'rgba(239,68,68,0.75)',  borderRadius: 3 },
        { label: 'Medium Risk', data: rMed,  backgroundColor: 'rgba(245,158,11,0.75)', borderRadius: 3 },
        { label: 'Low Risk',    data: rLow,  backgroundColor: 'rgba(34,197,94,0.65)',  borderRadius: 3 },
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

  // 3. Enforcement Bar
  _destroyChart('enf-bar');
  _charts['enf-bar'] = new Chart(document.getElementById('wr-chart-enf-bar'), {
    type: 'bar',
    data: {
      labels: rLabels,
      datasets: [{
        label: 'Enforcement Actions',
        data: rEnf,
        backgroundColor: regions.map(r => `${WR_REGIONS[r]?.accent || '#14B8A6'}CC`),
        borderColor:     regions.map(r => WR_REGIONS[r]?.accent || '#14B8A6'),
        borderWidth: 1,
        borderRadius: 4,
      }]
    },
    options: {
      responsive: true, maintainAspectRatio: false,
      scales: {
        x: { grid: { color: 'rgba(255,255,255,0.04)' }, ticks: { font: { size: 10 } } },
        y: { grid: { color: 'rgba(255,255,255,0.04)' }, beginAtZero: true, ticks: { stepSize: 1 } },
      },
      plugins: {
        legend: { display: false },
        tooltip: { callbacks: { label: ctx => ` ${ctx.raw} enforcement case${ctx.raw !== 1 ? 's' : ''}` } },
      },
    },
  });

  // 4. FATF Doughnut
  _destroyChart('fatf');
  const blackN = (fatf.black_list || []).length;
  const greyN  = (fatf.grey_list  || []).length;
  _charts['fatf'] = new Chart(document.getElementById('wr-chart-fatf'), {
    type: 'doughnut',
    data: {
      labels: ['Black List', 'Grey List', 'Compliant'],
      datasets: [{
        data: [blackN, greyN, 195 - blackN - greyN],
        backgroundColor: ['rgba(239,68,68,0.85)','rgba(245,158,11,0.75)','rgba(20,184,166,0.5)'],
        borderColor:     ['rgba(239,68,68,0.3)',  'rgba(245,158,11,0.3)', 'rgba(20,184,166,0.2)'],
        borderWidth: 1, borderRadius: 3,
      }]
    },
    options: {
      responsive: true, maintainAspectRatio: false,
      cutout: '58%',
      plugins: {
        legend: { display: false },
        tooltip: { callbacks: { label: ctx => ` ${ctx.label}: ${ctx.raw} jurisdictions` } },
      },
    },
  });
  const fatfLeg = document.getElementById('wr-fatf-legend');
  if (fatfLeg) {
    fatfLeg.innerHTML = [
      { label: `Black List (${blackN})`, c: '#EF4444' },
      { label: `Grey List (${greyN})`,   c: '#F59E0B' },
      { label: `Compliant (${195 - blackN - greyN})`, c: '#14B8A6' },
    ].map(l => `<div style="display:flex;align-items:center;gap:7px;">
      <span style="width:8px;height:8px;border-radius:50%;background:${l.c};flex-shrink:0;"></span>
      <span style="font-size:0.65rem;color:var(--text-2)">${l.label}</span>
    </div>`).join('');
  }

  // 5. Radar (risk ratio per region)
  _destroyChart('radar');
  const rRatio = rTotal.map((t, i) => t ? Math.round((rHigh[i] / t) * 100) : 0);
  _charts['radar'] = new Chart(document.getElementById('wr-chart-radar'), {
    type: 'radar',
    data: {
      labels: rLabels,
      datasets: [{
        label: 'High Risk %',
        data: rRatio,
        backgroundColor: 'rgba(239,68,68,0.15)',
        borderColor: '#EF4444',
        borderWidth: 2,
        pointBackgroundColor: '#EF4444',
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
        tooltip: { callbacks: { label: ctx => ` High Risk: ${ctx.raw}%` } },
      },
    },
  });
}

// ── Render FATF ───────────────────────────────────────────────────────────────
function _renderFATF(fatf) {
  const blackList = fatf.black_list || FATF_STATIC.black_list;
  const greyList  = fatf.grey_list  || FATF_STATIC.grey_list;
  const updated   = fatf.updated    || fatf.sourced_date || FATF_STATIC.updated;

  document.getElementById('wr-fatf-updated').textContent = updated;
  document.getElementById('wr-fatf-badge').textContent =
    `${blackList.length} BLACK · ${greyList.length} GREY`;
  document.getElementById('wr-fatf-black-count').textContent = `${blackList.length} countries`;
  document.getElementById('wr-fatf-grey-count').textContent  = `${greyList.length} countries`;

  // Black list
  const blackEl = document.getElementById('wr-fatf-black-list');
  blackEl.innerHTML = blackList.map(c => `
    <div class="wr-fatf-country">
      <div class="wr-fatf-flag">${_esc(c.flag || '🏴')}</div>
      <div class="wr-fatf-country-info">
        <div class="wr-fatf-country-name">${_esc(c.country)}</div>
        <div class="wr-fatf-country-since">Listed since ${_esc(c.listed_since || c.since || '—')}</div>
        <div class="wr-fatf-country-reason">${_esc(c.reason || c.detail || '')}</div>
      </div>
      <span style="font-size:0.6rem;font-weight:700;padding:2px 8px;border-radius:4px;background:var(--red-dim);color:var(--red);font-family:'IBM Plex Mono',monospace;flex-shrink:0;align-self:flex-start">${_esc(c.risk_level || 'HIGH')}</span>
    </div>`).join('');

  // Grey list
  const greyEl = document.getElementById('wr-fatf-grey-list');
  greyEl.innerHTML = greyList.map(c => `
    <div class="wr-fatf-grey-item">
      <span class="flag">${_esc(c.flag || '🏳')}</span>
      <span class="name" title="${_esc(c.country)}">${_esc(c.country)}</span>
    </div>`).join('');
}

// ── Render All Regions ────────────────────────────────────────────────────────
function _renderAllRegions(regions, regionData, enfData, briefing) {
  const container = document.getElementById('wr-regions-container');
  container.innerHTML = '';

  regions.forEach(slug => {
    const cfg  = WR_REGIONS[slug];
    const data = regionData[slug];
    const enf  = enfData[slug];
    const news = data?.news || [];

    const el = document.createElement('div');
    el.className = 'wr-region-block';
    el.id = `wr-region-${slug}`;

    el.innerHTML = `
      <!-- Region Section Header -->
      <div class="wr-section-header">
        <div class="wr-section-label">${_esc(cfg.flag)} ${_esc(cfg.name)}</div>
        <div class="wr-section-line"></div>
        <span style="font-size:0.6rem;font-weight:700;padding:2px 10px;border-radius:4px;border:1px solid;font-family:'IBM Plex Mono',monospace;white-space:nowrap;color:${cfg.accent};border-color:${cfg.accent};background:${cfg.accentDim}">${_esc(cfg.countries)}</span>
      </div>

      <!-- Region Hero -->
      <div class="wr-region-hero" style="--region-accent:${cfg.accent};--region-accent-dim:${cfg.accentDim}">
        <div class="wr-region-flag">${cfg.flagSvg || _esc(cfg.flag)}</div>
        <div class="wr-region-body">
          <div class="wr-region-kicker">Regional Intelligence</div>
          <div class="wr-region-name">${_esc(cfg.name)}</div>
          <div class="wr-region-regulators">${_esc(cfg.regulators)}</div>
        </div>
        <div class="wr-region-tags">
          <span class="wr-region-tag" style="color:${cfg.accent};border-color:${cfg.accent};background:${cfg.accentDim}">MI Dashboard</span>
          ${data?.sourced_date ? `<span style="font-size:0.6rem;color:var(--text-3);font-family:'IBM Plex Mono',monospace">${_esc(data.sourced_date)}</span>` : ''}
        </div>
      </div>

      <!-- MI Stats -->
      ${_buildMIStats(news)}

      <!-- Risk Distribution -->
      ${_buildRiskBar(news)}

      <!-- Active Regulators -->
      ${_buildRegulatorCloud(slug, news)}

      <!-- Intel Feed -->
      <div style="margin-bottom:14px">
        <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:10px;flex-wrap:wrap;gap:8px;">
          <div style="font-size:0.75rem;font-weight:700;color:var(--text-1)">Reference Intelligence Feed</div>
          <div class="wr-feed-filter" id="wr-filter-${slug}">
            <button class="wr-filter-btn active" data-sev="ALL">All</button>
            <button class="wr-filter-btn" data-sev="RED">High Risk</button>
            <button class="wr-filter-btn" data-sev="AMBER">Medium</button>
            <button class="wr-filter-btn" data-sev="GREEN">Low Risk</button>
          </div>
        </div>
        <div class="wr-feed" id="wr-feed-${slug}">${_buildFeedItems(news, 'ALL')}</div>
      </div>

      <!-- Enforcement -->
      ${_buildEnforcement(enf, cfg)}

      <!-- Daily Intelligence -->
      ${_buildBriefing(briefing, cfg)}
    `;

    container.appendChild(el);
    _regionFeedState[slug] = { news, activeSev: 'ALL' };
  });
}

// ── MI Stats ──────────────────────────────────────────────────────────────────
function _buildMIStats(news) {
  const high   = news.filter(n => n.severity === 'RED').length;
  const medium = news.filter(n => n.severity === 'AMBER').length;
  const low    = news.filter(n => n.severity === 'GREEN').length;
  const regs   = new Set(news.map(n => n.regulator).filter(Boolean)).size;

  const cards = [
    { val: news.length, label: 'Intel Items',  c: '#3B82F6',  icon: '📊' },
    { val: high,        label: 'High Risk',    c: '#EF4444',  icon: '🔴' },
    { val: medium,      label: 'Medium Risk',  c: '#F59E0B',  icon: '🟡' },
    { val: low,         label: 'Low Risk',     c: '#22C55E',  icon: '🟢' },
    { val: regs || news.length, label: 'Regulators', c: '#14B8A6', icon: '🏛' },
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
  const total  = news.length || 1;
  const high   = news.filter(n => n.severity === 'RED').length;
  const medium = news.filter(n => n.severity === 'AMBER').length;
  const low    = news.filter(n => n.severity === 'GREEN').length;
  const pct    = n => Math.round((n / total) * 100);
  return `<div class="wr-risk-panel">
    <div class="wr-risk-row">
      <span class="wr-risk-lbl" style="color:var(--red)">HIGH</span>
      <div class="wr-risk-track"><div class="wr-risk-fill" style="background:var(--red);width:${pct(high)}%"></div></div>
      <span class="wr-risk-num" style="color:var(--red)">${high}</span>
      <span class="wr-risk-pct">${pct(high)}%</span>
    </div>
    <div class="wr-risk-row">
      <span class="wr-risk-lbl" style="color:var(--amber)">MED</span>
      <div class="wr-risk-track"><div class="wr-risk-fill" style="background:var(--amber);width:${pct(medium)}%"></div></div>
      <span class="wr-risk-num" style="color:var(--amber)">${medium}</span>
      <span class="wr-risk-pct">${pct(medium)}%</span>
    </div>
    <div class="wr-risk-row">
      <span class="wr-risk-lbl" style="color:var(--green)">LOW</span>
      <div class="wr-risk-track"><div class="wr-risk-fill" style="background:var(--green);width:${pct(low)}%"></div></div>
      <span class="wr-risk-num" style="color:var(--green)">${low}</span>
      <span class="wr-risk-pct">${pct(low)}%</span>
    </div>
  </div>`;
}

// ── Regulator Cloud ───────────────────────────────────────────────────────────
function _buildRegulatorCloud(slug, news) {
  const cfg = WR_REGIONS[slug];
  const uniqueRegs = [...new Set(news.map(n => n.regulator).filter(Boolean))];
  const regs = uniqueRegs.length
    ? uniqueRegs
    : (cfg.regulators || '').split(' · ').filter(Boolean).slice(0, 8);
  return `<div style="display:flex;align-items:center;gap:7px;flex-wrap:wrap;margin-bottom:14px;padding:14px 18px;background:var(--surface);border:1px solid var(--border);border-radius:var(--r-lg)">
    <span style="font-size:0.6rem;font-weight:700;letter-spacing:0.1em;text-transform:uppercase;color:var(--text-3);font-family:'IBM Plex Mono',monospace;width:100%;margin-bottom:4px">Active Regulators</span>
    ${regs.map(r => `<span style="font-size:0.65rem;font-weight:600;padding:3px 10px;border-radius:12px;border:1px solid ${cfg.accent};color:${cfg.accent};background:${cfg.accentDim};font-family:'IBM Plex Mono',monospace;white-space:nowrap">${_esc(r)}</span>`).join('')}
  </div>`;
}

// ── Feed Items ────────────────────────────────────────────────────────────────
function _buildFeedItems(news, filterSev) {
  const items = filterSev && filterSev !== 'ALL'
    ? news.filter(n => n.severity === filterSev)
    : news;

  if (!items.length) {
    return `<div class="wr-callout">No intelligence items for this filter — try All or check API connectivity.</div>`;
  }

  return items.slice(0, 20).map((n, idx) => {
    const ref = n.reference || n.rule_ref || n.ref || (n.type ? `[${n.type}]` : `[${idx + 1}]`);
    const srcUrl = n.url || n.source_url || '';
    const country = n.country ? `<span class="wr-feed-type">${_esc(n.country)}</span>` : '';
    const regBadge = n.regulator ? `<span class="wr-feed-regulator">${_esc(n.regulator)}</span>` : '';
    const tags = (n.tags || []).map(t => `<span class="wr-feed-tag">${_esc(t)}</span>`).join('');
    const refBadge = srcUrl
      ? `<a class="wr-feed-ref" href="${_esc(srcUrl)}" target="_blank" rel="noopener noreferrer" title="Source: ${_esc(srcUrl)}">${_esc(ref)} ↗</a>`
      : `<span class="wr-feed-ref" title="Intelligence Reference">${_esc(ref)}</span>`;
    const liveBadge = n._intel
      ? `<span style="background:#d97706;color:#fff;font-size:0.6rem;font-weight:800;padding:1px 5px;border-radius:3px;letter-spacing:0.05em;margin-right:5px">INTEL</span>`
      : n._live ? `<span style="background:#0891b2;color:#fff;font-size:0.6rem;font-weight:800;padding:1px 5px;border-radius:3px;letter-spacing:0.05em;margin-right:5px">LIVE</span>` : '';
    return `<div class="wr-feed-item sev-${n.severity || 'GREEN'}">
      <div class="wr-feed-dot"></div>
      <div class="wr-feed-body">
        <div class="wr-feed-meta">
          <span class="wr-feed-date">${_esc(n.date || '')}</span>
          ${regBadge}${country}
          ${n.type ? `<span class="wr-feed-type">${_esc(n.type)}</span>` : ''}
          ${refBadge}
        </div>
        <div class="wr-feed-headline">${liveBadge}${_esc(n.headline || n.title || '')}</div>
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

// ── Enforcement ───────────────────────────────────────────────────────────────
function _buildEnforcement(enf, cfg) {
  const cases = enf?.cases || [];
  const title = enf?.title || `${cfg.name} — Enforcement Actions`;
  if (!cases.length) {
    return `<div style="margin-bottom:14px">
      <div style="font-size:0.75rem;font-weight:700;color:var(--text-1);margin-bottom:8px">${_esc(title)}</div>
      <div class="wr-callout">No enforcement actions recorded for this region in the current reporting period.</div>
    </div>`;
  }
  return `<div style="margin-bottom:20px">
    <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:10px;flex-wrap:wrap;gap:8px;">
      <div style="font-size:0.75rem;font-weight:700;color:var(--text-1)">${_esc(title)}</div>
      <span style="font-size:0.6rem;font-weight:700;padding:2px 9px;border-radius:4px;background:var(--red-dim);color:var(--red);font-family:'IBM Plex Mono',monospace">${cases.length} recent action${cases.length !== 1 ? 's' : ''}</span>
    </div>
    <div class="wr-enf-grid">
      ${cases.map(c => {
        const enfSrc = c.url || c.source_url || '';
        const enfFirm = enfSrc
          ? `<a href="${_esc(enfSrc)}" target="_blank" rel="noopener noreferrer" class="wr-enf-firm" style="color:inherit;text-decoration:none" title="Open source article">${_esc(c.firm)} ↗</a>`
          : `<div class="wr-enf-firm">${_esc(c.firm)}</div>`;
        return `<div class="wr-enf-card">
          <div class="wr-enf-top">
            ${enfFirm}
            <div class="wr-enf-fine">${_esc(c.fine)}</div>
          </div>
          <div class="wr-enf-summary">${_esc(c.summary)}</div>
          <div class="wr-enf-footer">
            <span>${_esc(c.date)}</span>
            <span class="wr-enf-regulator">${_esc(c.regulator)}</span>
            ${enfSrc ? `<a href="${_esc(enfSrc)}" target="_blank" rel="noopener noreferrer" style="font-size:0.65rem;color:var(--accent,#14B8A6);text-decoration:none;margin-left:auto">Source ↗</a>` : ''}
          </div>
        </div>`;
      }).join('')}
    </div>
  </div>`;
}

// ── Daily Briefing ────────────────────────────────────────────────────────────
function _buildBriefing(briefing, cfg) {
  if (!briefing) {
    return `<div style="margin-bottom:20px">
      <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:8px;flex-wrap:wrap;gap:8px">
        <div style="font-size:0.75rem;font-weight:700;color:var(--text-1)">Live Daily Intelligence</div>
        <button id="wr-daily-run-btn" onclick="wrRunDailyUpdate(this)" style="font-size:0.65rem;font-weight:700;padding:4px 12px;border-radius:4px;background:var(--accent-dim,rgba(99,102,241,0.15));color:var(--accent,#6366f1);border:1px solid var(--accent,#6366f1);cursor:pointer;font-family:'IBM Plex Mono',monospace;letter-spacing:0.04em">&#x27F3; Run Update</button>
      </div>
      <div id="wr-daily-log" style="display:none;font-size:0.65rem;font-family:'IBM Plex Mono',monospace;color:var(--text-3);margin-bottom:8px;max-height:80px;overflow-y:auto;line-height:1.6"></div>
      <div class="wr-callout info">No daily intelligence yet — click Run Update to fetch live regulatory signals across all regions.</div>
    </div>`;
  }
  const targetRegion = cfg.briefingRegion.toLowerCase();
  const topics = (briefing.topics || []).filter(t => {
    const r = (t.region || '').toLowerCase();
    return r === targetRegion;
  });
  if (!topics.length) {
    return `<div style="margin-bottom:20px">
      <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:8px;flex-wrap:wrap;gap:8px">
        <div style="font-size:0.75rem;font-weight:700;color:var(--text-1)">Live Daily Intelligence — ${_esc(cfg.name)}</div>
        <button id="wr-daily-run-btn" onclick="wrRunDailyUpdate(this)" style="font-size:0.65rem;font-weight:700;padding:4px 12px;border-radius:4px;background:var(--accent-dim,rgba(99,102,241,0.15));color:var(--accent,#6366f1);border:1px solid var(--accent,#6366f1);cursor:pointer;font-family:'IBM Plex Mono',monospace;letter-spacing:0.04em">&#x27F3; Run Update</button>
      </div>
      <div id="wr-daily-log" style="display:none;font-size:0.65rem;font-family:'IBM Plex Mono',monospace;color:var(--text-3);margin-bottom:8px;max-height:80px;overflow-y:auto;line-height:1.6"></div>
      <div class="wr-callout info">No live intelligence yet for ${_esc(cfg.name)} — click Run Update to generate.</div>
    </div>`;
  }

  const RISK_CLS = { HIGH: 'HIGH', MEDIUM: 'MEDIUM', LOW: 'LOW' };
  const cards = topics.map(t => {
    const lines = (t.summary || 'No data.').split('\n').filter(l => l.trim()).map(l =>
      l.startsWith('•') || l.startsWith('-') || l.startsWith('*')
        ? `<li>${_esc(l.replace(/^[•\-*]\s*/, ''))}</li>`
        : `<p>${_esc(l)}</p>`
    ).join('');
    const cites = (t.citations || []).slice(0, 4).map((_, i) =>
      `<span class="wr-cite" title="Reference [${i+1}]">[${i+1}]</span>`
    ).join('');
    const actions = t.key_actions?.length
      ? `<ul class="wr-briefing-actions">${t.key_actions.slice(0,3).map(a => `<li>${_esc(a)}</li>`).join('')}</ul>` : '';
    const risk = t.risk_level
      ? `<span class="wr-briefing-risk ${RISK_CLS[t.risk_level] || ''}">${_esc(t.risk_level)}</span>` : '';
    return `<div class="wr-briefing-card">
      <div class="wr-briefing-head">
        <span class="wr-briefing-icon">${_esc(t.icon || '●')}</span>
        <div class="wr-briefing-title-grp">
          <div class="wr-briefing-title">${_esc(t.title)}</div>
          ${risk}
          ${t.compliance_deadline ? `<div style="font-size:0.6rem;color:var(--amber);font-family:'IBM Plex Mono',monospace;margin-top:3px">Deadline: ${_esc(t.compliance_deadline)}</div>` : ''}
          <div class="wr-status-row">
            <span class="wr-status-label">Status</span>
            <span class="wr-status-chip">⏱ ${_esc(t.status || 'Ongoing')}</span>
          </div>
        </div>
        ${cites ? `<div class="wr-citations">${cites}</div>` : ''}
      </div>
      ${actions}
      <div class="wr-briefing-body">${lines || _esc(t.summary || '')}</div>
    </div>`;
  }).join('');

  const ts = briefing.generated_date
    ? `Updated ${_esc(briefing.generated_date)} ${_esc(briefing.generated_time || '')}` : '';

  return `<div style="margin-bottom:20px">
    <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:10px;flex-wrap:wrap;gap:8px;">
      <div style="font-size:0.75rem;font-weight:700;color:var(--text-1)">Live Daily Intelligence — ${_esc(cfg.name)}</div>
      ${ts ? `<span style="font-size:0.65rem;color:var(--text-3);font-family:'IBM Plex Mono',monospace">${ts}</span>` : ''}
    </div>
    <div class="wr-briefing-grid">${cards}</div>
  </div>`;
}

// ── Update Ticker ─────────────────────────────────────────────────────────────
let _cyberTickerItems = [];  // populated by _loadCyberTicker(), used by _updateTicker()

async function _loadCyberTicker() {
  try {
    const r = await fetch('/api/cyber-ticker', { credentials: 'same-origin' });
    if (r.status === 401) return;
    if (!r.ok) return;
    const data = await r.json();
    _cyberTickerItems = data.items || [];
    _renderCyberTickerItems();
  } catch {}
}

function _renderCyberTickerItems() {
  const tickerEl = document.getElementById('ticker-scroll');
  if (!tickerEl || !_cyberTickerItems.length) return;
  // Build cyber spans — prepend before existing static items
  const SEV_CLS = { RED: 't-red', AMBER: 't-amber', GREEN: 't-teal' };
  const cyberHtml = _cyberTickerItems.map(item => {
    const cls = SEV_CLS[item.severity] || 't-amber';
    const typeIcon = item.type === 'Ransomware' ? '🔒' : item.type === 'Data Breach' ? '💀' : item.type === 'APT' ? '🎯' : '🛡';
    return `<span class="ticker-item ${cls}">${typeIcon} ${_esc(item.region)}: ${_esc(item.headline)}</span>`;
  }).join('');
  // Replace static placeholder content, preserve any report-generated items already there
  const existing = tickerEl.innerHTML;
  const hasReport = existing.includes('Generated');
  if (hasReport) {
    // Report already rendered — inject cyber items after first item
    const parts = existing.split('</span>');
    parts.splice(1, 0, cyberHtml);
    tickerEl.innerHTML = parts.join('</span>');
  } else {
    tickerEl.innerHTML = cyberHtml + existing;
  }
}

function _updateTicker(regions, regionData, enfData) {
  const tickerEl = document.getElementById('ticker-scroll');
  if (!tickerEl) return;
  const items = [];

  // Cyber attack items (pre-fetched by _loadCyberTicker)
  const SEV_CLS = { RED: 't-red', AMBER: 't-amber', GREEN: 't-teal' };
  _cyberTickerItems.forEach(item => {
    const cls = SEV_CLS[item.severity] || 't-amber';
    const typeIcon = item.type === 'Ransomware' ? '🔒' : item.type === 'Data Breach' ? '💀' : item.type === 'APT' ? '🎯' : '🛡';
    items.push(`<span class="ticker-item ${cls}">${typeIcon} ${_esc(item.region)}: ${_esc(item.headline)}</span>`);
  });

  // Regulatory risk + enforcement items from report data
  regions.forEach(r => {
    const cfg  = WR_REGIONS[r];
    const news = regionData[r]?.news || [];
    const high = news.filter(n => n.severity === 'RED').length;
    const enf  = enfData[r]?.cases || [];
    if (high > 0) items.push(`<span class="ticker-item t-red">🔴 ${cfg.name}: ${high} HIGH risk signal${high!==1?'s':''}</span>`);
    if (enf.length > 0) items.push(`<span class="ticker-item t-amber">⚡ ${cfg.name}: ${enf.length} enforcement action${enf.length!==1?'s':''} — ${_esc(enf[0]?.firm || '')}</span>`);
  });

  items.push('<span class="ticker-item t-teal">🌐 GovRisk ExecCom Region World Report — Generated ' +
    new Date().toLocaleTimeString('en-GB', { hour: '2-digit', minute: '2-digit' }) + '</span>');
  tickerEl.innerHTML = items.join('');
}

// ── Download Word ─────────────────────────────────────────────────────────────
function downloadWord() {
  if (!_reportState.generated) { _toast('Generate a report first.', 'amber'); return; }

  const dateVal   = document.getElementById('wr-date-input').value;
  const regionVal = document.getElementById('wr-region-select').value;
  const scopeLabel = regionVal === 'all'
    ? 'All Regions'
    : (WR_REGIONS[regionVal]?.name || regionVal);

  // Grab the visible report HTML
  const reportEl = document.getElementById('wr-report');
  if (!reportEl) return;

  // Build a Word-compatible HTML document (application/msword trick)
  // Charts are excluded in the word export (canvas elements won't render)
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
        h1   { font-size: 20pt; color: #0d4a6e; border-bottom: 2pt solid #14B8A6; padding-bottom: 6pt; margin-top: 0; }
        h2   { font-size: 15pt; color: #0d4a6e; margin-top: 16pt; border-bottom: 1pt solid #cbd5e1; padding-bottom: 4pt; page-break-before: auto; }
        h3   { font-size: 13pt; color: #1a4fa8; margin-top: 12pt; }
        table { border-collapse: collapse; width: 100%; margin: 10pt 0; font-size: 10pt; }
        th   { background: #0d4a6e; color: white; padding: 6pt 8pt; text-align: left; -webkit-print-color-adjust: exact; }
        td   { border: 1pt solid #cbd5e1; padding: 5pt 8pt; vertical-align: top; word-break: break-word; }
        tr:nth-child(even) td { background: #f1f5f9; }
        tr   { page-break-inside: avoid; }
        .kicker { font-size: 8pt; font-weight: bold; color: #14B8A6; text-transform: uppercase; margin-bottom: 6pt; }
        .meta   { font-size: 9pt; color: #64748b; margin-bottom: 4pt; }
        .badge-red    { background: #fee2e2; color: #991b1b; padding: 1pt 5pt; font-size: 8pt; font-weight: bold; }
        .badge-amber  { background: #fef3c7; color: #92400e; padding: 1pt 5pt; font-size: 8pt; font-weight: bold; }
        .badge-green  { background: #dcfce7; color: #166534; padding: 1pt 5pt; font-size: 8pt; font-weight: bold; }
        .badge-blue   { background: #dbeafe; color: #1e40af; padding: 1pt 5pt; font-size: 8pt; font-weight: bold; }
        .badge-teal   { background: #ccfbf1; color: #0f766e; padding: 1pt 5pt; font-size: 8pt; font-weight: bold; }
        .badge-purple { background: #ede9fe; color: #5b21b6; padding: 1pt 5pt; font-size: 8pt; font-weight: bold; }
        .section-rule { border: none; border-top: 1pt solid #e2e8f0; margin: 12pt 0; }
        .confidential { font-size: 8pt; color: #64748b; border-top: 1pt solid #e2e8f0; margin-top: 20pt; padding-top: 8pt; }
        .fatf-black { background: #fee2e2; border-left: 4pt solid #ef4444; padding: 6pt 10pt; margin-bottom: 6pt; }
        .fatf-grey  { display: inline-block; background: #fef3c7; padding: 2pt 6pt; margin: 2pt; font-size: 9pt; }
        .enf-card   { border-left: 3pt solid #ef4444; padding: 6pt 10pt; margin-bottom: 6pt; background: #fafafa; }
        .enf-fine   { font-size: 14pt; font-weight: bold; color: #ef4444; }
        .intel-item { border-left: 3pt solid #cbd5e1; padding: 5pt 10pt; margin-bottom: 5pt; }
        .intel-item.RED   { border-left-color: #ef4444; background: #fff5f5; }
        .intel-item.AMBER { border-left-color: #f59e0b; background: #fffbeb; }
        .intel-item.GREEN { border-left-color: #22c55e; background: #f0fdf4; }
        .ref-tag { font-size: 8pt; color: #2563eb; font-weight: bold; }
        p  { margin: 4pt 0 8pt; }
        strong { font-weight: bold; }
      </style>
    </head>
    <body>
    <div class="page-wrap">
      <div class="kicker">CONFIDENTIAL &mdash; GovRisk ExecCom Intelligence Reports</div>
      <h1>ExecCom Region World Report</h1>
      <div class="meta">
        <strong>Report Date:</strong> ${_fmtDate(dateVal)} &nbsp;|&nbsp;
        <strong>Scope:</strong> ${_escWord(scopeLabel)} &nbsp;|&nbsp;
        <strong>Generated:</strong> ${new Date().toLocaleString('en-GB', {day:'2-digit',month:'short',year:'numeric',hour:'2-digit',minute:'2-digit'})}
      </div>
      <hr class="section-rule"/>
      ${_buildWordFATF()}
      ${_buildWordRegions()}
      <div class="confidential">
        CONFIDENTIAL &mdash; For authorised use only. Prepared by GovRisk ExecCom Intelligence Reports.
        This report does not constitute legal or regulatory advice.
        Verify material findings at source regulators before action.
        &copy; ${new Date().getFullYear()} GovRisk ExecCom Intelligence.
      </div>
    </div>
    </body>
    </html>`;

  const blob = new Blob([wordHtml], { type: 'application/octet-stream' });
  const url  = URL.createObjectURL(blob);
  const link = document.createElement('a');
  const datePart = dateVal.replace(/-/g, '');
  const regionPart = regionVal === 'all' ? 'World' : (WR_REGIONS[regionVal]?.name || regionVal).replace(/\s+/g, '_');
  link.href     = url;
  link.download = `GovRisk_ExecCom_World_Report_${regionPart}_${datePart}.doc`;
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

function _buildWordFATF() {
  const fatf = FATF_STATIC;
  const blackList = fatf.black_list || [];
  const greyList  = fatf.grey_list  || [];
  return `
    <h2>🚨 FATF Blacklist &amp; Grey List</h2>
    <p class="meta">Source: FATF — fatf-gafi.org · ${_escWord(fatf.updated || 'October 2026')}</p>
    <h3>High-Risk Jurisdictions — Call to Action (Black List)</h3>
    ${blackList.map(c => `
      <div class="fatf-black">
        <strong>${_escWord(c.flag || '')} ${_escWord(c.country)}</strong>
        <span class="badge-red">BLACK LIST</span>
        <div class="meta">Listed since: ${_escWord(c.listed_since || '—')}</div>
        <div>${_escWord(c.reason || '')}</div>
      </div>`).join('')}
    <h3>Increased Monitoring — Grey List (${greyList.length} Jurisdictions)</h3>
    <div>${greyList.map(c => `<span class="fatf-grey">${_escWord(c.flag || '')} ${_escWord(c.country)}</span>`).join('')}</div>
    <hr class="section-rule"/>`;
}

function _buildWordRegions() {
  const regionVal = document.getElementById('wr-region-select').value;
  const regions   = regionVal === 'all' ? REGION_ORDER : [regionVal];
  const container = document.getElementById('wr-regions-container');
  if (!container) return '';

  let html = '';
  regions.forEach(slug => {
    const cfg  = WR_REGIONS[slug];
    // Extract intel feed items
    const feedEl = document.getElementById(`wr-feed-${slug}`);
    const feedItems = feedEl ? Array.from(feedEl.querySelectorAll('.wr-feed-item')) : [];

    // Extract enforcement cards
    const enfCards = Array.from(document.querySelectorAll(`#wr-region-${slug} .wr-enf-card`));

    html += `<h2>${_escWord(cfg.flag)} ${_escWord(cfg.name)}</h2>
    <p class="meta">Regulators: ${_escWord(cfg.regulators)}</p>`;

    // Intel feed as table
    if (feedItems.length) {
      html += `<h3>Reference Intelligence Feed (${feedItems.length} items)</h3>
      <table>
        <tr><th>Severity</th><th>Date</th><th>Regulator</th><th>Headline</th><th>Reference</th></tr>
        ${feedItems.map(el => {
          const sev = el.classList.contains('sev-RED') ? 'HIGH' : el.classList.contains('sev-AMBER') ? 'MEDIUM' : 'LOW';
          const date = _wordText(el.querySelector('.wr-feed-date'));
          const reg  = _wordText(el.querySelector('.wr-feed-regulator'));
          const hl   = _wordText(el.querySelector('.wr-feed-headline'));
          const refEl = el.querySelector('.wr-feed-ref');
          const ref  = _wordText(refEl).replace(/\s*↗\s*$/, '');
          const refHref = refEl?.getAttribute('href') || '';
          const cls  = sev === 'HIGH' ? 'badge-red' : sev === 'MEDIUM' ? 'badge-amber' : 'badge-green';
          const refCell = refHref
            ? `<a href="${_escWord(refHref)}" style="color:#2563eb;text-decoration:underline">${_escWord(ref)}</a>`
            : _escWord(ref);
          return `<tr>
            <td><span class="${cls}">${_escWord(sev)}</span></td>
            <td>${_escWord(date)}</td>
            <td>${_escWord(reg)}</td>
            <td>${_escWord(hl)}</td>
            <td class="ref-tag">${refCell}</td>
          </tr>`;
        }).join('')}
      </table>`;
    } else {
      html += '<p class="meta"><em>No intelligence data available for this report type in the current period.</em></p>';
    }

    // Enforcement
    if (enfCards.length) {
      html += `<h3>Enforcement Actions</h3>`;
      enfCards.forEach(card => {
        const firm    = _wordText(card.querySelector('.wr-enf-firm'));
        const fine    = _wordText(card.querySelector('.wr-enf-fine'));
        const summary = _wordText(card.querySelector('.wr-enf-summary'));
        const date    = _wordText(card.querySelector('.wr-enf-footer span:first-child'));
        const reg     = _wordText(card.querySelector('.wr-enf-regulator'));
        html += `<div class="enf-card">
          <strong>${_escWord(firm)}</strong>
          <div class="enf-fine">${_escWord(fine)}</div>
          <div>${_escWord(summary)}</div>
          <div class="meta">${_escWord(date)} · ${_escWord(reg)}</div>
        </div>`;
      });
    }
    html += '<hr class="section-rule"/>';
  });
  return html;
}

// ── Inline Daily Update ───────────────────────────────────────────────────────
let _wrDailyRunning = false;
async function wrRunDailyUpdate(btn) {
  if (_wrDailyRunning) return;
  _wrDailyRunning = true;
  const logEl = document.getElementById('wr-daily-log');
  if (btn) { btn.disabled = true; btn.textContent = 'Updating…'; }
  if (logEl) { logEl.style.display = 'block'; logEl.innerHTML = ''; }

  const _line = (type, msg) => {
    if (!logEl) return;
    const d = document.createElement('div');
    d.style.color = type === 'error' ? 'var(--red,#ef4444)' : type === 'complete' ? 'var(--green,#22c55e)' : 'var(--text-3)';
    d.textContent = msg;
    logEl.appendChild(d);
    logEl.scrollTop = logEl.scrollHeight;
  };

  try {
    const res = await fetch('/api/daily-update', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ no_scan: false }),
    });
    const reader = res.body.getReader();
    const dec = new TextDecoder();
    let buf = '';
    while (true) {
      const { value, done } = await reader.read();
      if (done) break;
      buf += dec.decode(value, { stream: true });
      const lines = buf.split('\n');
      buf = lines.pop();
      for (const line of lines) {
        if (!line.startsWith('data: ')) continue;
        try {
          const ev = JSON.parse(line.slice(6));
          if (ev.type === 'log' || ev.type === 'progress') _line('log', ev.message);
          if (ev.type === 'error') { _line('error', ev.message); _toast(ev.message, 'error'); }
          if (ev.type === 'complete') {
            _line('complete', 'Done — reloading intelligence…');
            _toast('Daily intelligence updated', 'success');
            setTimeout(() => window.location.reload(), 1500);
          }
        } catch {}
      }
    }
  } catch (err) {
    _line('error', 'Connection error: ' + err.message);
    _toast('Daily update failed', 'error');
  } finally {
    _wrDailyRunning = false;
    if (btn) { btn.disabled = false; btn.textContent = '⟳ Run Update'; }
  }
}

// ── Drill-Down Data Store ─────────────────────────────────────────────────────
// Populated after each _renderReport() call so modal can access the live data.
let _drill = null;

function _storeDrillData(regions, regionData, enfData, fatf) {
  const allNews = [];
  const enfCases = [];
  regions.forEach(r => {
    const cfg  = WR_REGIONS[r];
    const news = regionData[r]?.news || [];
    news.forEach(n => allNews.push({ ...n, _region: cfg?.name || r, _regionSlug: r }));
    (enfData[r]?.cases || []).forEach(c => enfCases.push({ ...c, _region: cfg?.name || r }));
  });
  _drill = { allNews, enfCases, fatf, regions };
}

// ── Drill-Down Modal ──────────────────────────────────────────────────────────
function wrShowDrillModal(type) {
  if (!_drill) { _toast('Generate a report first, then click the card.', 'amber'); return; }
  const overlay = document.getElementById('wr-drill-overlay');
  const titleEl = document.getElementById('wr-drill-title');
  const metaEl  = document.getElementById('wr-drill-meta');
  const bodyEl  = document.getElementById('wr-drill-body');
  if (!overlay) return;

  overlay._drillType = type;

  if (type === 'total') {
    titleEl.textContent = 'All Intelligence Items';
    metaEl.textContent  = `${_drill.allNews.length} items across ${_drill.regions.length} region(s)`;
    bodyEl.innerHTML    = _drillTableNews(_drill.allNews);

  } else if (type === 'high') {
    const high = _drill.allNews.filter(n => n.severity === 'RED');
    titleEl.textContent = 'High Risk Signals';
    metaEl.textContent  = `${high.length} HIGH severity items requiring immediate attention`;
    bodyEl.innerHTML    = _drillTableNews(high);

  } else if (type === 'enforcement') {
    titleEl.textContent = 'Enforcement Actions';
    metaEl.textContent  = `${_drill.enfCases.length} enforcement case(s) across all regions`;
    bodyEl.innerHTML    = _drillTableEnf(_drill.enfCases);

  } else if (type === 'fatf') {
    const black = _drill.fatf?.black_list || FATF_STATIC.black_list;
    const grey  = _drill.fatf?.grey_list  || FATF_STATIC.grey_list;
    titleEl.textContent = 'FATF Listed Jurisdictions';
    metaEl.textContent  = `${black.length} Black List · ${grey.length} Grey List · Updated ${_drill.fatf?.updated || FATF_STATIC.updated}`;
    bodyEl.innerHTML    = _drillTableFATF(black, grey);

  } else if (type === 'regions') {
    titleEl.textContent = 'Regions Covered';
    metaEl.textContent  = `${_drill.regions.length} regulatory jurisdiction(s) in this report`;
    bodyEl.innerHTML    = _drillTableRegions(_drill.regions, _drill.allNews, _drill.enfCases);
  }

  overlay.style.display = 'flex';
  document.body.style.overflow = 'hidden';
}

function wrCloseDrillModal() {
  const overlay = document.getElementById('wr-drill-overlay');
  if (overlay) overlay.style.display = 'none';
  document.body.style.overflow = '';
}

// Close on Escape
document.addEventListener('keydown', e => {
  if (e.key === 'Escape') wrCloseDrillModal();
});

// ── Drill Table Builders ──────────────────────────────────────────────────────
function _drillTableNews(items) {
  if (!items.length) return `<div class="wr-drill-empty">No items to display.</div>`;
  const rows = items.map((n, i) => {
    const sev = n.severity || 'GREEN';
    const src = n.url || n.source_url || '';
    const srcLink = src
      ? `<a class="wr-drill-src-link" href="${_esc(src)}" target="_blank" rel="noopener noreferrer">Source ↗</a>`
      : '—';
    return `<tr>
      <td style="color:var(--text-3);font-size:0.68rem;width:28px">${i + 1}</td>
      <td><span class="wr-sev-badge wr-sev-${sev}">${sev}</span></td>
      <td style="font-weight:600">${_esc(n.headline || n.title || '—')}<br>
        <span style="font-size:0.68rem;color:var(--text-3)">${_esc(n.detail || n.summary || '')}</span>
      </td>
      <td style="white-space:nowrap">${_esc(n._region || '—')}</td>
      <td style="white-space:nowrap">${_esc(n.date || '—')}</td>
      <td>${_esc(n.regulator || '—')}</td>
      <td>${srcLink}</td>
    </tr>`;
  }).join('');
  return `<table class="wr-drill-table">
    <thead><tr>
      <th>#</th><th>Risk</th><th>Headline / Detail</th><th>Region</th><th>Date</th><th>Regulator</th><th>Source</th>
    </tr></thead>
    <tbody>${rows}</tbody>
  </table>`;
}

function _drillTableEnf(cases) {
  if (!cases.length) return `<div class="wr-drill-empty">No enforcement actions in current report scope.</div>`;
  const rows = cases.map((c, i) => {
    const src = c.url || c.source_url || '';
    const srcLink = src
      ? `<a class="wr-drill-src-link" href="${_esc(src)}" target="_blank" rel="noopener noreferrer">Source ↗</a>`
      : '—';
    return `<tr>
      <td style="color:var(--text-3);font-size:0.68rem;width:28px">${i + 1}</td>
      <td style="font-weight:700;color:var(--red)">${_esc(c.fine || '—')}</td>
      <td style="font-weight:600">${_esc(c.firm || '—')}<br>
        <span style="font-size:0.68rem;color:var(--text-3)">${_esc(c.summary || '')}</span>
      </td>
      <td>${_esc(c.regulator || '—')}</td>
      <td>${_esc(c._region || '—')}</td>
      <td style="white-space:nowrap">${_esc(c.date || '—')}</td>
      <td>${srcLink}</td>
    </tr>`;
  }).join('');
  return `<table class="wr-drill-table">
    <thead><tr>
      <th>#</th><th>Fine</th><th>Firm / Summary</th><th>Regulator</th><th>Region</th><th>Date</th><th>Source</th>
    </tr></thead>
    <tbody>${rows}</tbody>
  </table>`;
}

function _drillTableFATF(black, grey) {
  const blackRows = black.map((c, i) => `<tr>
    <td style="width:28px;color:var(--text-3);font-size:0.68rem">${i + 1}</td>
    <td>${_esc(c.flag || '🏴')}</td>
    <td style="font-weight:700">${_esc(c.country)}</td>
    <td><span class="wr-sev-badge wr-sev-RED">BLACK LIST</span></td>
    <td>${_esc(c.listed_since || c.since || '—')}</td>
    <td style="font-size:0.72rem">${_esc(c.reason || c.detail || '—')}</td>
  </tr>`).join('');
  const greyRows = grey.map((c, i) => `<tr>
    <td style="width:28px;color:var(--text-3);font-size:0.68rem">${black.length + i + 1}</td>
    <td>${_esc(c.flag || '🏳')}</td>
    <td style="font-weight:700">${_esc(c.country)}</td>
    <td><span class="wr-sev-badge wr-sev-AMBER">GREY LIST</span></td>
    <td>${_esc(c.listed_since || c.since || '—')}</td>
    <td style="font-size:0.72rem">${_esc(c.reason || c.detail || '—')}</td>
  </tr>`).join('');
  return `<table class="wr-drill-table">
    <thead><tr><th>#</th><th></th><th>Jurisdiction</th><th>FATF Status</th><th>Listed Since</th><th>Reason</th></tr></thead>
    <tbody>${blackRows}${greyRows}</tbody>
  </table>`;
}

function _drillTableRegions(regions, allNews, enfCases) {
  const rows = regions.map((r, i) => {
    const cfg   = WR_REGIONS[r];
    const news  = allNews.filter(n => n._regionSlug === r);
    const high  = news.filter(n => n.severity === 'RED').length;
    const enf   = enfCases.filter(c => c._region === cfg?.name).length;
    return `<tr>
      <td style="width:28px;color:var(--text-3);font-size:0.68rem">${i + 1}</td>
      <td style="font-size:1.2rem">${_esc(cfg?.flag || '🌐')}</td>
      <td style="font-weight:700">${_esc(cfg?.name || r)}</td>
      <td style="font-size:0.72rem;color:var(--text-3)">${_esc(cfg?.countries || '—')}</td>
      <td style="text-align:center">${news.length}</td>
      <td style="text-align:center;color:var(--red);font-weight:700">${high}</td>
      <td style="text-align:center;color:var(--amber)">${enf}</td>
      <td style="font-size:0.68rem;color:var(--text-3)">${_esc(cfg?.regulators || '—')}</td>
    </tr>`;
  }).join('');
  return `<table class="wr-drill-table">
    <thead><tr>
      <th>#</th><th></th><th>Region</th><th>Countries</th>
      <th style="text-align:center">Intel Items</th>
      <th style="text-align:center">High Risk</th>
      <th style="text-align:center">Enforcement</th>
      <th>Regulators</th>
    </tr></thead>
    <tbody>${rows}</tbody>
  </table>`;
}

// ── Drill Export — Word ───────────────────────────────────────────────────────
function wrDrillExportWord() {
  const overlay = document.getElementById('wr-drill-overlay');
  const type    = overlay?._drillType;
  const title   = document.getElementById('wr-drill-title')?.textContent || 'Intelligence List';
  const meta    = document.getElementById('wr-drill-meta')?.textContent  || '';
  const bodyHtml = document.getElementById('wr-drill-body')?.innerHTML   || '';
  const dateStr  = new Date().toLocaleString('en-GB', { day:'2-digit', month:'short', year:'numeric', hour:'2-digit', minute:'2-digit' });

  const wordHtml = `<!DOCTYPE html>
<html xmlns:o="urn:schemas-microsoft-com:office:office"
      xmlns:w="urn:schemas-microsoft-com:office:word"
      xmlns="http://www.w3.org/TR/REC-html40">
<head><meta charset="UTF-8"/>
<style>
  body  { font-family:Calibri,Arial,sans-serif; font-size:11pt; color:#1a1a2e; margin:2cm; }
  h1    { font-size:18pt; color:#0d4a6e; border-bottom:2pt solid #14B8A6; padding-bottom:6pt; }
  h2    { font-size:13pt; color:#0d4a6e; margin-top:14pt; }
  p     { font-size:9pt; color:#64748b; margin:2pt 0 10pt; }
  table { border-collapse:collapse; width:100%; margin:10pt 0; font-size:9.5pt; }
  th    { background:#0d4a6e; color:white; padding:5pt 7pt; text-align:left; font-size:8pt; }
  td    { border:1pt solid #cbd5e1; padding:4pt 7pt; vertical-align:top; }
  tr:nth-child(even) td { background:#f8fafc; }
  a     { color:#2563eb; }
  .wr-sev-badge  { font-size:7.5pt; font-weight:bold; padding:1pt 4pt; }
  .wr-sev-RED    { background:#fee2e2; color:#991b1b; }
  .wr-sev-AMBER  { background:#fef3c7; color:#92400e; }
  .wr-sev-GREEN  { background:#dcfce7; color:#166534; }
  .wr-drill-src-link { color:#2563eb; font-size:8.5pt; }
  .confidential  { font-size:8pt; color:#94a3b8; border-top:1pt solid #e2e8f0; margin-top:16pt; padding-top:6pt; }
</style>
</head>
<body>
  <div style="font-size:8pt;font-weight:bold;color:#14B8A6;letter-spacing:1pt;text-transform:uppercase;margin-bottom:4pt">CONFIDENTIAL — GOVISK EXECCOM INTELLIGENCE REPORTS</div>
  <h1>${_esc(title)}</h1>
  <p>${_esc(meta)}<br>Generated: ${dateStr}</p>
  <hr style="border:none;border-top:1pt solid #e2e8f0;margin:10pt 0"/>
  ${bodyHtml.replace(/class="wr-drill-table"/g,'style="border-collapse:collapse;width:100%;margin:10pt 0;font-size:9.5pt"')}
  <div class="confidential">CONFIDENTIAL · GovRisk ExecCom Intelligence Reports · ${dateStr} · Not for external distribution</div>
</body></html>`;

  const blob = new Blob([wordHtml], { type: 'application/octet-stream' });
  const url  = URL.createObjectURL(blob);
  const a    = document.createElement('a');
  a.href     = url;
  a.download = `govisk_${(type || 'list')}_${new Date().toISOString().slice(0,10)}.doc`;
  document.body.appendChild(a);
  a.click();
  document.body.removeChild(a);
  URL.revokeObjectURL(url);
  _toast('Word document downloaded.', 'teal');
}

// ── Drill Export — PDF (browser print) ───────────────────────────────────────
function wrDrillExportPDF() {
  document.body.classList.add('print-drill');
  window.print();
  setTimeout(() => document.body.classList.remove('print-drill'), 500);
}

// ── Toast ─────────────────────────────────────────────────────────────────────
function _toast(msg, type = 'info') {
  const stack = document.getElementById('toast-stack');
  if (!stack) return;
  const el = document.createElement('div');
  el.className = `toast toast-${type}`;
  el.textContent = msg;
  el.style.cssText = `
    padding: 10px 18px; border-radius: 8px; font-size: 0.78rem; font-weight: 600;
    background: var(--surface-2); border: 1px solid var(--border-2);
    color: var(--text-1); box-shadow: 0 4px 20px rgba(0,0,0,0.5);
    animation: fadeInUp 0.2s ease;
  `;
  stack.appendChild(el);
  setTimeout(() => el.remove(), 3200);
}