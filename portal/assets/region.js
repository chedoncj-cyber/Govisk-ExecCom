/* ===== GovRisk ExecCom — Regional MI Page ===== */
'use strict';

// ── Region configuration ──────────────────────────────────────────────────────
const REGION_CONFIG = {
  'uk': {
    flag: '🇬🇧',
    name: 'United Kingdom',
    accent: '#1d6bb5',
    accentDim: 'rgba(29,107,181,0.12)',
    regulators: 'FCA · CASS · SM&CR · Bank of England · PRA · CBEST · OFSI · FRC',
    countries: 'United Kingdom',
    apiUrl: '/api/fca-updates',
    newsKey: 'news',
    briefingRegion: 'UK',
    isUK: true,
    flagSvg: `<svg class="rg-flag-svg rg-flag-lg" viewBox="0 0 60 60" fill="none" xmlns="http://www.w3.org/2000/svg" style="clip-path:circle(50%)"><rect width="60" height="60" fill="#012169"/><polygon points="0,0 7,0 60,54 60,60 53,60 0,6" fill="white"/><polygon points="53,0 60,0 60,6 7,60 0,60 0,54" fill="white"/><polygon points="0,0 3,0 30,28 30,32 0,7" fill="#C8102E"/><polygon points="57,0 60,0 60,7 30,32 30,28" fill="#C8102E"/><polygon points="0,53 0,60 3,60 30,32 30,28" fill="#C8102E"/><polygon points="57,60 60,60 60,53 30,28 30,32" fill="#C8102E"/><rect x="22" y="0" width="16" height="60" fill="white"/><rect x="0" y="21" width="60" height="18" fill="white"/><rect x="25" y="0" width="10" height="60" fill="#C8102E"/><rect x="0" y="25" width="60" height="10" fill="#C8102E"/><circle cx="22" cy="17" r="13" fill="rgba(255,255,255,0.10)"/></svg>`,
  },
  'north-america': {
    flag: '🌎',
    name: 'North America',
    accent: '#1a6b3c',
    accentDim: 'rgba(26,107,60,0.12)',
    regulators: 'Fed · SEC · OCC · FDIC · CFTC · FinCEN · OFAC · OSFI · OSC · AMF · FINTRAC',
    countries: 'USA · Canada',
    apiUrl: '/api/regional-updates/north-america',
    newsKey: 'news',
    briefingRegion: 'North America',
  },
  'latin-america': {
    flag: '🌎',
    name: 'Latin America',
    accent: '#8b6914',
    accentDim: 'rgba(139,105,20,0.12)',
    regulators: 'BCB · CVM · BANXICO · CNBV · SFC · CMF · SBS · BCRA · CNV · GAFILAT',
    countries: 'Brazil · Mexico · Colombia · Chile · Peru · Argentina',
    apiUrl: '/api/regional-updates/latin-america',
    newsKey: 'news',
    briefingRegion: 'Latin America',
  },
  'asia-pacific': {
    flag: '🌏',
    name: 'Asia-Pacific',
    accent: '#0e7490',
    accentDim: 'rgba(14,116,144,0.12)',
    regulators: 'MAS · HKMA · SFC · NFRA · CSRC · PBOC · FSA · RBI · SEBI · ASIC · APRA · AUSTRAC · APG',
    countries: 'Singapore · Hong Kong · China · Japan · India · Australia',
    apiUrl: '/api/regional-updates/asia-pacific',
    newsKey: 'news',
    briefingRegion: 'Asia',
  },
  'africa': {
    flag: '🌍',
    name: 'Africa',
    accent: '#9a3412',
    accentDim: 'rgba(154,52,18,0.12)',
    regulators: 'PA/SARB · FSCA · CBN · CBK · CMA · GIABA · ESAAMLG · GABAC',
    countries: 'South Africa · Nigeria · Kenya',
    apiUrl: '/api/regional-updates/africa',
    newsKey: 'news',
    briefingRegion: 'Africa',
  },
  'europe': {
    flag: '🇪🇺',
    name: 'Europe',
    accent: '#1a4fa8',
    accentDim: 'rgba(26,79,168,0.12)',
    regulators: 'ESMA · ECB/SSM · EBA · AMLA · BaFin · AMF · DNB · CONSOB · CNMV · AFM · CSSF · CBI · FINMA · MFSA · CySEC',
    countries: 'EU · Germany · France · Netherlands · Italy · Spain · Luxembourg · Ireland · Switzerland',
    apiUrl: '/api/regional-updates/europe',
    newsKey: 'news',
    briefingRegion: 'Europe',
    flagSvg: `<svg class="rg-flag-svg rg-flag-lg" viewBox="0 0 60 60" xmlns="http://www.w3.org/2000/svg" style="clip-path:circle(50%)"><rect width="60" height="60" fill="#003399"/><g fill="#FFCC00" text-anchor="middle" dominant-baseline="central" font-size="6" font-family="serif"><text x="30" y="15">★</text><text x="37.5" y="17">★</text><text x="43" y="22.5">★</text><text x="45" y="30">★</text><text x="43" y="37.5">★</text><text x="37.5" y="43">★</text><text x="30" y="45">★</text><text x="22.5" y="43">★</text><text x="17" y="37.5">★</text><text x="15" y="30">★</text><text x="17" y="22.5">★</text><text x="22.5" y="17">★</text></g><circle cx="22" cy="17" r="13" fill="rgba(255,255,255,0.08)"/></svg>`,
  },
  'middle-east': {
    flag: '🌍',
    name: 'Middle East',
    accent: '#92400e',
    accentDim: 'rgba(146,64,14,0.12)',
    regulators: 'CBUAE · SCA · DFSA · FSRA · SAMA · CMA Saudi · QCB · QFCRA · CBB Bahrain · CBK Kuwait · CBO Oman · Bank of Israel · ISA · CBJ Jordan · CBRT · BDDK · MENAFATF',
    countries: 'UAE · Saudi Arabia · Qatar · Bahrain · Kuwait · Oman · Israel · Jordan · Lebanon · Turkey · Iraq · Iran',
    apiUrl: '/api/regional-updates/middle-east',
    newsKey: 'news',
    briefingRegion: 'Middle East',
  },
  'south-asia': {
    flag: '🌏',
    name: 'South Asia',
    accent: '#065f46',
    accentDim: 'rgba(6,95,70,0.12)',
    regulators: 'RBI · SEBI · IFSCA · SBP · SECP · Bangladesh Bank · BSEC · CBSL · SEC Sri Lanka · NRB Nepal · SEBON · MMA Maldives · RMA Bhutan',
    countries: 'India · Pakistan · Bangladesh · Sri Lanka · Nepal · Maldives · Bhutan · Afghanistan',
    apiUrl: '/api/regional-updates/south-asia',
    newsKey: 'news',
    briefingRegion: 'South Asia',
  },
  'southeast-asia': {
    flag: '🌏',
    name: 'Southeast Asia',
    accent: '#0d6b8c',
    accentDim: 'rgba(13,107,140,0.12)',
    regulators: 'MAS · BNM · SC Malaysia · Labuan FSA · BI · OJK · BOT · SEC Thailand · BSP · SEC Philippines · SBV · SSC Vietnam · NBC Cambodia · BDCB Brunei',
    countries: 'Singapore · Malaysia · Indonesia · Thailand · Philippines · Vietnam · Cambodia · Myanmar · Brunei · Laos · Timor-Leste',
    apiUrl: '/api/regional-updates/southeast-asia',
    newsKey: 'news',
    briefingRegion: 'Southeast Asia',
  },
  'eastern-europe': {
    flag: '🌍',
    name: 'Eastern Europe',
    accent: '#3b2f8a',
    accentDim: 'rgba(59,47,138,0.12)',
    regulators: 'KNF Poland · CNB Czech · NBS Slovakia · BNR Romania · ASF Romania · NBU Ukraine · Bank of Russia · NBS Serbia · Bank of Albania · AFSA · CBBH · CBK Kosovo · NBM Moldova · CBCG Montenegro',
    countries: 'Poland · Czech Republic · Romania · Ukraine · Russia · Serbia · Albania · Belarus · Bosnia · Kosovo · Moldova · Montenegro · North Macedonia',
    apiUrl: '/api/regional-updates/eastern-europe',
    newsKey: 'news',
    briefingRegion: 'Eastern Europe',
  },
  'nordic-baltic': {
    flag: '🌍',
    name: 'Nordic & Baltic',
    accent: '#1d4ed8',
    accentDim: 'rgba(29,78,216,0.12)',
    regulators: 'Finanstilsynet (NO) · Finanstilsynet (DK) · Finansinspektionen (SE) · Fin-FSA (FI) · CB Iceland · Finantsinspektsioon (EE) · Bank of Latvia · Bank of Lithuania',
    countries: 'Norway · Denmark · Sweden · Finland · Iceland · Estonia · Latvia · Lithuania',
    apiUrl: '/api/regional-updates/nordic-baltic',
    newsKey: 'news',
    briefingRegion: 'Nordic & Baltic',
  },
  'caribbean': {
    flag: '🌎',
    name: 'Caribbean & Offshore',
    accent: '#0e7490',
    accentDim: 'rgba(14,116,144,0.12)',
    regulators: 'ECCB · ECSRC · CIMA · BMA · SCB Bahamas · BVIFSC · FSC Jamaica · CBTT · TTSEC · CBA Aruba · CBCS · CFATF',
    countries: 'Cayman Islands · BVI · Bermuda · Bahamas · Jamaica · Trinidad & Tobago · Barbados · Aruba · Curaçao',
    apiUrl: '/api/regional-updates/caribbean',
    newsKey: 'news',
    briefingRegion: 'Caribbean',
  },
  'oceania': {
    flag: '🌏',
    name: 'Oceania & Pacific',
    accent: '#065f46',
    accentDim: 'rgba(6,95,70,0.12)',
    regulators: 'ASIC · APRA · RBA · AUSTRAC · RBNZ · FMA NZ',
    countries: 'Australia · New Zealand',
    apiUrl: '/api/regional-updates/oceania',
    newsKey: 'news',
    briefingRegion: 'Oceania',
  },
  'central-america': {
    flag: '🌎',
    name: 'Central America',
    accent: '#065f46',
    accentDim: 'rgba(6,95,70,0.12)',
    regulators: 'CNBV · Banxico · SSF El Salvador · SBP Panama · SMV Panama · SUGEF · CNBS Honduras · SIB Guatemala · SIBOIF · Central Bank of Belize · FSC Belize',
    countries: 'Mexico · Guatemala · El Salvador · Honduras · Costa Rica · Panama · Nicaragua · Belize',
    apiUrl: '/api/regional-updates/central-america',
    newsKey: 'news',
    briefingRegion: 'Central America',
  },
  'north-africa': {
    flag: '🌍',
    name: 'North Africa',
    accent: '#78350f',
    accentDim: 'rgba(120,53,15,0.12)',
    regulators: 'CBE · FRA Egypt · BAM Morocco · AMMC · BCT Tunisia · CMF Tunisia · Bank of Algeria · COSOB · CBL Libya · BCM Mauritania · CBOS Sudan',
    countries: 'Egypt · Morocco · Tunisia · Algeria · Libya · Mauritania · Sudan',
    apiUrl: '/api/regional-updates/north-africa',
    newsKey: 'news',
    briefingRegion: 'North Africa',
  },
  'west-africa': {
    flag: '🌍',
    name: 'West Africa',
    accent: '#7c2d12',
    accentDim: 'rgba(124,45,18,0.12)',
    regulators: 'CBN · SEC Nigeria · BoG · SEC Ghana · BCEAO · CB-UMOA · AMF-UMOA · BCV Cabo Verde · CBG Gambia · BCRG Guinea · CBL Liberia · BSL Sierra Leone',
    countries: 'Nigeria · Ghana · Senegal · Côte d\'Ivoire · Burkina Faso · Mali · Guinea · Cabo Verde · Gambia · Liberia · Sierra Leone',
    apiUrl: '/api/regional-updates/west-africa',
    newsKey: 'news',
    briefingRegion: 'West Africa',
  },
  'east-africa': {
    flag: '🌍',
    name: 'East Africa',
    accent: '#14532d',
    accentDim: 'rgba(20,83,45,0.12)',
    regulators: 'CBK · CMA Kenya · BNR Rwanda · CMA Rwanda · NBE · ECMA Ethiopia · BoU · CMA Uganda · BoT · CMSA Tanzania · BRB Burundi · BCD Djibouti · CBS Somalia · BoSS',
    countries: 'Kenya · Tanzania · Uganda · Rwanda · Ethiopia · Burundi · Djibouti · Somalia · South Sudan · Eritrea',
    apiUrl: '/api/regional-updates/east-africa',
    newsKey: 'news',
    briefingRegion: 'East Africa',
  },
  'southern-africa': {
    flag: '🌍',
    name: 'Southern Africa',
    accent: '#7f1d1d',
    accentDim: 'rgba(127,29,29,0.12)',
    regulators: 'SARB · PA · FSCA · BNA Angola · BoB Botswana · NBFIRA · CBE Eswatini · FSRA · CBL Lesotho · RBM Malawi · BM Mozambique · BoN · NAMFISA · BoZ · SEC Zambia · RBZ · SECZ',
    countries: 'South Africa · Angola · Botswana · Eswatini · Lesotho · Malawi · Mozambique · Namibia · Zambia · Zimbabwe',
    apiUrl: '/api/regional-updates/southern-africa',
    newsKey: 'news',
    briefingRegion: 'Southern Africa',
  },
  'central-africa': {
    flag: '🌍',
    name: 'Central Africa',
    accent: '#713f12',
    accentDim: 'rgba(113,63,18,0.12)',
    regulators: 'BEAC · COBAC · COSUMAF · BCC (DRC) · BCSTP',
    countries: 'DRC · Cameroon · Congo · CAR · Chad · Gabon · Equatorial Guinea · São Tomé',
    apiUrl: '/api/regional-updates/central-africa',
    newsKey: 'news',
    briefingRegion: 'Central Africa',
  },
  'central-asia': {
    flag: '🌏',
    name: 'Central Asia',
    accent: '#3f4b1a',
    accentDim: 'rgba(63,75,26,0.12)',
    regulators: 'NBK · ARDFM · AFSA (AIFC) · CBU Uzbekistan · NAPP · NBKR · FMRSS · NBT Tajikistan · CBT Turkmenistan',
    countries: 'Kazakhstan · Uzbekistan · Kyrgyzstan · Tajikistan · Turkmenistan',
    apiUrl: '/api/regional-updates/central-asia',
    newsKey: 'news',
    briefingRegion: 'Central Asia',
  },
  'caucasus': {
    flag: '🌍',
    name: 'Caucasus',
    accent: '#7c3aed',
    accentDim: 'rgba(124,58,237,0.12)',
    regulators: 'NBG Georgia · CBA Armenia · CBAR Azerbaijan',
    countries: 'Georgia · Armenia · Azerbaijan',
    apiUrl: '/api/regional-updates/caucasus',
    newsKey: 'news',
    briefingRegion: 'Caucasus',
  },
  'indian-ocean': {
    flag: '🌊',
    name: 'Indian Ocean Islands',
    accent: '#0369a1',
    accentDim: 'rgba(3,105,161,0.12)',
    regulators: 'BOM Mauritius · FSC Mauritius · CBS Seychelles · FSA Seychelles · MMA Maldives · CMDA · BCC Comoros · BFM Madagascar · CSBF Madagascar',
    countries: 'Mauritius · Seychelles · Maldives · Comoros · Madagascar · Réunion · Mayotte',
    apiUrl: '/api/regional-updates/indian-ocean',
    newsKey: 'news',
    briefingRegion: 'Indian Ocean',
  },
  'pacific-islands': {
    flag: '🏝️',
    name: 'Pacific Islands',
    accent: '#0c4a6e',
    accentDim: 'rgba(12,74,110,0.12)',
    regulators: 'RBF Fiji · BPNG · SCPNG · RBV · VFSC · CBSI · CBS Samoa · SIFA · NRBT Tonga · FSC Cook Islands · FIC Palau',
    countries: 'Fiji · PNG · Vanuatu · Solomon Islands · Samoa · Tonga · Cook Islands · Kiribati · Marshall Islands · Palau · Micronesia · Nauru · Tuvalu',
    apiUrl: '/api/regional-updates/pacific-islands',
    newsKey: 'news',
    briefingRegion: 'Pacific Islands',
  },
};

// ── Slug from URL (/region/uk → 'uk') ─────────────────────────────────────────
const _slug = window.location.pathname.replace(/^\/region\//, '').replace(/\/$/, '');
const _cfg  = REGION_CONFIG[_slug];

if (!_cfg) {
  window.location.replace('/');
  throw new Error('Unknown region');
}

// ── Apply accent theme ────────────────────────────────────────────────────────
document.documentElement.style.setProperty('--rp-accent',     _cfg.accent);
document.documentElement.style.setProperty('--rp-accent-dim', _cfg.accentDim);

// ── Animate counter ───────────────────────────────────────────────────────────
function _animateStat(el, target) {
  if (!el || isNaN(target)) return;
  const dur = 700, step = 16;
  const start = parseInt(el.textContent) || 0;
  let t = 0;
  const tick = () => {
    t += step;
    const p = Math.min(t / dur, 1);
    const ease = 1 - Math.pow(1 - p, 3);
    el.textContent = Math.round(start + (target - start) * ease);
    if (p < 1) requestAnimationFrame(tick);
  };
  requestAnimationFrame(tick);
}

// ── Render hero ───────────────────────────────────────────────────────────────
function renderHero(cfg) {
  const intelligenceLabel = _slug === 'uk' ? 'GovRisk ExecCom' : 'Regulatory Intelligence';
  document.title = `${cfg.name} — ${intelligenceLabel}`;
  document.getElementById('page-title').textContent = `${cfg.name} — ${intelligenceLabel}`;
  document.getElementById('rp-breadcrumb').textContent = cfg.name;
  const _flagEl = document.getElementById('rp-flag');
  if (cfg.flagSvg) _flagEl.innerHTML = cfg.flagSvg; else _flagEl.textContent = cfg.flag;
  document.getElementById('rp-title').textContent = cfg.name + ' — Regulatory Intelligence';
  document.getElementById('rp-regulators-subtitle').textContent = cfg.regulators;
  document.getElementById('rp-updated').textContent = cfg.countries;
}

// ── Populate MI stats ─────────────────────────────────────────────────────────
function renderMI(news) {
  const high   = news.filter(n => n.severity === 'RED').length;
  const medium = news.filter(n => n.severity === 'AMBER').length;
  const low    = news.filter(n => n.severity === 'GREEN').length;
  const total  = news.length;
  const regs   = new Set(news.map(n => n.regulator).filter(Boolean)).size;

  _animateStat(document.getElementById('mi-total'),     total);
  _animateStat(document.getElementById('mi-high'),      high);
  _animateStat(document.getElementById('mi-medium'),    medium);
  _animateStat(document.getElementById('mi-low'),       low);
  _animateStat(document.getElementById('mi-regulators'), regs || news.length);

  // Risk bars
  const pct = (n) => total ? Math.round((n / total) * 100) : 0;
  setTimeout(() => {
    document.getElementById('rbar-high').style.width   = pct(high) + '%';
    document.getElementById('rbar-med').style.width    = pct(medium) + '%';
    document.getElementById('rbar-low').style.width    = pct(low) + '%';
    document.getElementById('rbar-high-n').textContent = high;
    document.getElementById('rbar-med-n').textContent  = medium;
    document.getElementById('rbar-low-n').textContent  = low;
    document.getElementById('rbar-high-p').textContent = pct(high) + '%';
    document.getElementById('rbar-med-p').textContent  = pct(medium) + '%';
    document.getElementById('rbar-low-p').textContent  = pct(low) + '%';
  }, 200);

  // Regulator cloud
  const cloud = document.getElementById('rp-reg-cloud');
  const uniqueRegs = [...new Set(news.map(n => n.regulator).filter(Boolean))];
  if (uniqueRegs.length) {
    cloud.innerHTML = `<span class="rp-reg-label">Active Regulators</span>` +
      uniqueRegs.map(r => `<span class="rp-reg-chip">${r}</span>`).join('');
  } else {
    // For UK (FCA news has no regulator field) — show fixed list
    const ukRegs = ['FCA', 'PRA', 'Bank of England', 'CBEST', 'OFSI'];
    cloud.innerHTML = `<span class="rp-reg-label">Active Regulators</span>` +
      ukRegs.map(r => `<span class="rp-reg-chip">${r}</span>`).join('');
  }
}

// ── Render reference feed ─────────────────────────────────────────────────────
let _allNews = [];
let _activeSev = 'ALL';
let _showNewBadge = false;

const _FEED_TS_KEY = `govisk_feed_ts_${_slug}`;

function _checkNewFeedData(sourcedDate) {
  if (!sourcedDate) return;
  const prev = localStorage.getItem(_FEED_TS_KEY) || '';
  if (sourcedDate !== prev) {
    _showNewBadge = true;
    localStorage.setItem(_FEED_TS_KEY, sourcedDate);
  }
}

function renderRefFeed(news, filterSev) {
  const feed = document.getElementById('rp-ref-feed');
  if (!feed) return;
  const items = filterSev && filterSev !== 'ALL'
    ? news.filter(n => n.severity === filterSev)
    : news;
  if (!items.length) {
    feed.innerHTML = '<div class="reg-item"><div class="reg-dot"></div><div class="reg-body"><div class="reg-headline" style="color:var(--text-3)">No items for this filter.</div></div></div>';
    return;
  }
  const newBadge = _showNewBadge ? '<span class="reg-new-badge">NEW</span>' : '';
  feed.innerHTML = items.map(n => {
    const country = n.country ? `<span class="reg-country">${n.country}</span>` : '';
    const regBadge = n.regulator ? `<span class="reg-type">${n.regulator}</span>` : '';
    return `
    <div class="reg-item sev-${n.severity}">
      <div class="reg-dot"></div>
      <div class="reg-body">
        <div class="reg-meta">
          ${newBadge}<span class="reg-date">${n.date || ''}</span>
          ${regBadge}${country}
          <span class="reg-type">${n.type || ''}</span>
        </div>
        <div class="reg-headline">${n.headline}</div>
        <div class="reg-detail">${n.detail}</div>
        <div class="reg-tags">${(n.tags || []).map(t => `<span class="reg-tag">${t}</span>`).join('')}</div>
      </div>
    </div>`;
  }).join('');
}

// ── Severity filter bar ───────────────────────────────────────────────────────
function initFilterBar() {
  document.getElementById('rp-filter-bar')?.addEventListener('click', e => {
    const btn = e.target.closest('.rp-filter-btn');
    if (!btn) return;
    document.querySelectorAll('.rp-filter-btn').forEach(b => b.classList.remove('active'));
    btn.classList.add('active');
    _activeSev = btn.dataset.sev;
    renderRefFeed(_allNews, _activeSev);
  });
}

// ── Render daily briefing cards for this region ───────────────────────────────
function renderBriefing(briefing) {
  const grid = document.getElementById('rp-briefing-grid');
  const ts   = document.getElementById('rp-briefing-ts');
  if (!grid) return;

  if (ts && briefing.generated_date) {
    ts.textContent = `Updated ${briefing.generated_date} ${briefing.generated_time || ''}`;
  }

  const topics = (briefing.topics || []).filter(t => {
    const r = (t.region || '').toLowerCase();
    const target = _cfg.briefingRegion.toLowerCase();
    return r === target;
  });

  if (!topics.length) {
    grid.innerHTML = '<div class="briefing-empty">No live intelligence available for this region yet — click <strong>Run Update</strong> on the main portal to generate.</div>';
    return;
  }

  const RISK_CLS = { HIGH: 'risk-high', MEDIUM: 'risk-medium', LOW: 'risk-low' };

  grid.innerHTML = topics.map(t => {
    const hasError = t.error && t.error !== 'no_scan';
    const provBadge = t.provider ? `<span class="briefing-provider">${t.provider}</span>` : '';
    const enrichBadge = t.enriched_by ? `<span class="briefing-provider enriched">+ ${t.enriched_by}</span>` : '';
    const riskBadge = t.risk_level ? `<span class="risk-badge ${RISK_CLS[t.risk_level] || ''}">${t.risk_level}</span>` : '';
    const deadline = t.compliance_deadline ? `<span class="briefing-deadline"><span class="briefing-deadline-label">Deadline</span> ${t.compliance_deadline}</span>` : '';
    const cites = (t.citations || []).slice(0, 3).map((_, i) => `<span class="briefing-citation">[${i+1}]</span>`).join('');

    const insightHtml = t.insight
      ? `<div class="briefing-insight">${t.insight}</div>` : '';
    const actionsHtml = t.key_actions?.length
      ? `<ul class="briefing-actions">${t.key_actions.map(a => `<li>${a}</li>`).join('')}</ul>` : '';

    const summary = t.summary || 'No data.';
    const lines = summary.split('\n').filter(l => l.trim()).map(l =>
      l.startsWith('•') || l.startsWith('-') || l.startsWith('*')
        ? `<li>${l.replace(/^[•\-*]\s*/, '')}</li>`
        : `<p>${l}</p>`
    ).join('');

    return `<div class="briefing-card${hasError ? ' briefing-card--error' : ''}">
      <div class="briefing-card-head">
        <span class="briefing-icon">${t.icon || '●'}</span>
        <div class="briefing-title-group">
          <span class="briefing-card-title">${t.title}</span>
          ${riskBadge ? `<div class="briefing-risk-row">${riskBadge}</div>` : ''}
          ${deadline ? `<div class="briefing-deadline-row">${deadline}</div>` : ''}
          <div class="briefing-status-row"><span class="briefing-status-label">Status</span><span class="briefing-status-chip">⏱ ${t.status || 'Ongoing'}</span></div>
        </div>
        <span class="briefing-card-meta">${cites}</span>
      </div>
      ${insightHtml}${actionsHtml}
      <div class="briefing-card-body${t.insight ? ' briefing-card-body--secondary' : ''}">${lines || summary}</div>
    </div>`;
  }).join('');
}

// ── Report Suite ─────────────────────────────────────────────────────────────
// UK: CASS suite  |  All other regions: GRC suite
const CASS_SUITE = [
  { id: 'cass_health_check',        icon: '📊', title: 'CASS Health Check',           tag: 'CASS 6 & 7', desc: 'Reconciliation gaps, pool compliance, CASS 7.13.4R RAG scoring.' },
  { id: 'cass_resolution_pack',     icon: '📋', title: 'CASS Resolution Pack',        tag: 'CASS 10',    desc: 'Client asset return readiness, 48-hour retrieval test.' },
  { id: 'client_money_segregation', icon: '🔒', title: 'Client Money Segregation',    tag: 'CASS 7',     desc: 'Segregation method, CMA reconciliation, daily compliance.' },
  { id: 'cass_breach_log',          icon: '⚠️', title: 'CASS Breach Log',            tag: 'BREACH',     desc: 'Breach documentation, root cause, regulator notification status.' },
  { id: 'cass_oversight',           icon: '👁', title: 'CASS Oversight (COOF)',       tag: 'COOF',       desc: 'Board reporting, oversight function compliance.' },
  { id: 'threat_intelligence',      icon: '🎯', title: 'Threat Intelligence',         tag: 'INTEL',      desc: 'Sector threat landscape, fraud typologies, insider risk.' },
  { id: 'cyber_threat_assessment',  icon: '🛡', title: 'Cyber Threat Assessment',     tag: 'CYBER',      desc: 'Pen test status, MFA, endpoint protection, CBEST/DORA scoring.' },
  { id: 'fca_incident_response',    icon: '🔔', title: 'Incident Response',           tag: '24HR',       desc: '24-hour operational incident reporting, breach procedures.' },
  { id: 'due_diligence',            icon: '🔍', title: 'Due Diligence',               tag: 'DD',         desc: 'Fit & Proper checks, third-party compliance, sanctions screening.' },
  { id: 'country_risk',             icon: '🌐', title: 'Country Risk',                tag: 'RISK',       desc: 'Sanctions, FATF status, AML risk rating, local custody.' },
  { id: 'executive_protection',     icon: '👤', title: 'Executive Protection',        tag: 'SM&CR',      desc: 'Senior Manager risk briefings, SM&CR mapping, travel risk.' },
  { id: 'physical_security_audit',  icon: '🏢', title: 'Physical Security Audit',     tag: 'PHYSICAL',   desc: 'Access control, CCTV, alarms, operational resilience.' },
  { id: 'grc_report',               icon: '📈', title: 'GRC Intelligence Report',     tag: 'GRC',        desc: 'Governance, Risk & Compliance maturity — OCEG/COSO methodology.' },
];

const GRC_SUITE = [
  // ── GOVERNANCE & CONTROL Operations ──────────────────────────────────────────
  { group: 'GOVERNANCE & CONTROL Operations',   id: 'gc_policy_governance',      icon: '📋', title: 'Policy Governance',          tag: 'POLICY GOV',  desc: 'Policy inventory, review cycles, compliance gaps, board approval status and staff attestation rates.' },
  { group: 'GOVERNANCE & CONTROL Operations',   id: 'gc_risk_operations',        icon: '⚙️', title: 'Risk Operations',            tag: 'RISK OPS',    desc: 'KRI/KPI monitoring, risk register status, appetite breaches, emerging risk scanning and trend analysis.' },
  { group: 'GOVERNANCE & CONTROL Operations',   id: 'gc_incident_oversight',     icon: '🚨', title: 'Incident Oversight',          tag: 'INCIDENT',    desc: 'Incident log, root cause analysis, remediation tracking, regulator notification and lessons learned.' },
  { group: 'GOVERNANCE & CONTROL Operations',   id: 'gc_risk_intelligence',      icon: '🔭', title: 'Risk Intelligence',           tag: 'RISK INTEL',  desc: 'Threat and regulatory intelligence feeds, emerging risk identification and regulatory change tracking.' },
  { group: 'GOVERNANCE & CONTROL Operations',   id: 'gc_control_monitoring',     icon: '👁',  title: 'Control Monitoring',          tag: 'CTRL MON',    desc: 'Control inventory, effectiveness testing, failed controls, testing coverage and remediation status.' },
  { group: 'GOVERNANCE & CONTROL Operations',   id: 'gc_control_automation',     icon: '🤖', title: 'Control Automation',          tag: 'CTRL AUTO',   desc: 'Automated control coverage, manual control migration programme and automation implementation KPIs.' },
  // ── IDENTITY, DATA & Third-Party Risk ─────────────────────────────────────────
  { group: 'IDENTITY, DATA & Third-Party Risk', id: 'idr_access_governance',     icon: '🔑', title: 'Access Governance',           tag: 'ACCESS GOV',  desc: 'User access lifecycle, access reviews, SoD conflict detection and recertification compliance.' },
  { group: 'IDENTITY, DATA & Third-Party Risk', id: 'idr_privileged_oversight',  icon: '🔒', title: 'Privileged Access Oversight', tag: 'PAM',         desc: 'PAM coverage, MFA enforcement, session recording and unmanaged privileged account tracking.' },
  { group: 'IDENTITY, DATA & Third-Party Risk', id: 'idr_third_party_risk',      icon: '👥', title: 'Third-Party Risk',            tag: 'TPRM',        desc: 'Vendor risk assessments, contract compliance, 4th-party dependencies and critical supplier monitoring.' },
  { group: 'IDENTITY, DATA & Third-Party Risk', id: 'idr_operational_risk',      icon: '⚠️', title: 'Operational Risk',            tag: 'OPS RISK',    desc: 'Operational risk events, loss events, BCP/DR testing status and RTO/RPO compliance tracking.' },
  { group: 'IDENTITY, DATA & Third-Party Risk', id: 'idr_data_governance',       icon: '🗄',  title: 'Data Governance',             tag: 'DATA GOV',    desc: 'Data classification coverage, retention compliance, GDPR/privacy incidents and DPO appointment.' },
  { group: 'IDENTITY, DATA & Third-Party Risk', id: 'idr_regulatory_risk',       icon: '🌐', title: 'Regulatory Risk',             tag: 'REG RISK',    desc: 'Regulatory obligation tracking, compliance gap monitoring, enforcement actions and change implementation.' },
  { group: 'IDENTITY, DATA & Third-Party Risk', id: 'world_report',              icon: '🌐', title: 'ExecCom Region World Report',      tag: 'EXEC · WORLD',  desc: 'Multi-region executive briefing — FATF blacklist, enforcement actions, regional MI feeds and live daily intelligence.', href: '/world-report' },
  { group: 'IDENTITY, DATA & Third-Party Risk', id: 'cyber_world_report',        icon: '🔐', title: 'Cyber Intelligence World Report',   tag: 'CYBER · WORLD', desc: 'Global cyber threat intelligence from NCSC, CISA, ENISA, JPCERT/CC, ASD/ACSC, ngCERT and partners across all six regions.', href: '/cyber-world-report' },
  // ── Governance Risk & Compliance ──────────────────────────────────────────────
  { group: 'Governance Risk & Compliance',      id: 'grc_enterprise_risk',       icon: '📈', title: 'Enterprise Risk Management',  tag: 'ERM',         desc: 'Enterprise risk register, strategic risk management, residual risk ratings and risk appetite compliance.' },
  { group: 'Governance Risk & Compliance',      id: 'grc_compliance_mgmt',       icon: '✅', title: 'Compliance Management',       tag: 'COMPLIANCE',  desc: 'Compliance obligations, gap analysis, regulatory fines, training completion and enforcement tracking.' },
  { group: 'Governance Risk & Compliance',      id: 'grc_policy_management',     icon: '🎯', title: 'Policy Management',           tag: 'POLICY MGMT', desc: 'Policy library governance, review schedule adherence, exception management and owner accountability.' },
  { group: 'Governance Risk & Compliance',      id: 'grc_third_party_oversight', icon: '👤', title: 'Third-Party Oversight',       tag: 'TPO',         desc: 'Critical supplier monitoring, 4th-party risk identification, outsourcing register and supply chain governance.' },
  { group: 'Governance Risk & Compliance',      id: 'grc_awareness_training',    icon: '🔔', title: 'Awareness & Training',        tag: 'TRAINING',    desc: 'Security & compliance training completion, phishing simulation results and mandatory training KRIs.' },
  { group: 'Governance Risk & Compliance',      id: 'grc_executive_reporting',   icon: '📊', title: 'Executive Reporting',         tag: 'EXEC REPORT', desc: 'Board-level GRC reporting, dashboard accuracy, KPI/KRI reporting cadence and exec pack delivery.' },
  // ── Security & Risk Intelligence (all regions) ───────────────────────────────
  { group: 'Security & Risk Intelligence',      id: 'threat_intelligence',       icon: '🎯', title: 'Threat Intelligence',         tag: 'INTEL',       desc: 'Sector threat landscape, fraud typologies, insider risk.' },
  { group: 'Security & Risk Intelligence',      id: 'cyber_threat_assessment',   icon: '🛡',  title: 'Cyber Threat Assessment',     tag: 'CYBER',       desc: 'Pen test status, MFA, endpoint protection, CBEST/DORA scoring.' },
  { group: 'Security & Risk Intelligence',      id: 'fca_incident_response',     icon: '🔔', title: 'Regulatory Incident Response',tag: '24HR',        desc: '24-hour operational incident reporting and regulator notification procedures.' },
  { group: 'Security & Risk Intelligence',      id: 'due_diligence',             icon: '🔍', title: 'Due Diligence',               tag: 'DD',          desc: 'Fit & Proper checks, third-party compliance, sanctions screening.' },
  { group: 'Security & Risk Intelligence',      id: 'country_risk',              icon: '🌐', title: 'Country Risk',                tag: 'RISK',        desc: 'Sanctions, FATF status, AML risk rating, local custody.' },
  { group: 'Security & Risk Intelligence',      id: 'executive_protection',      icon: '👤', title: 'Executive Protection',        tag: 'EXEC',        desc: 'Senior Manager risk briefings, accountability mapping, travel risk.' },
  { group: 'Security & Risk Intelligence',      id: 'physical_security_audit',   icon: '🏢', title: 'Physical Security Audit',     tag: 'PHYSICAL',    desc: 'Access control, CCTV, alarms, operational resilience.' },
  { group: 'Security & Risk Intelligence',      id: 'grc_report',                icon: '📈', title: 'GRC Intelligence Report',     tag: 'GRC',         desc: 'Governance, Risk & Compliance maturity — OCEG/COSO methodology.' },
];

const REPORT_SUITE = GRC_SUITE;

// ── Regional body overrides for GRC_SUITE FCA-branded reports + CASS reports ──
const _REGIONAL_REPORTS = {
  // ── fca_incident_response: localize "FCA" label per region ─────────────────
  fca_incident_response: {
    uk:               { title: 'FCA Regulatory Incident Response',           tag: 'FCA 24HR',    desc: 'FCA 72-hour breach notification, CASS breach procedures, operational incident log and SM&CR accountability.' },
    'north-america':  { title: 'SEC / FINRA Regulatory Incident Response',   tag: 'SEC 24HR',    desc: 'SEC 17a-11 / FINRA Rule 4530 incident reporting. 24-hour regulatory notification obligations for broker-dealers and investment advisers.' },
    'latin-america':  { title: 'BCB / CVM Regulatory Incident Response',     tag: 'BCB 24HR',    desc: 'BCB payment incident reporting, CVM operational incident obligations. FATF grey list incident documentation for fintech operators.' },
    'asia-pacific':   { title: 'MAS / ASIC Regulatory Incident Response',    tag: 'MAS 24HR',    desc: 'MAS Technology Risk Management incident reporting, ASIC breach notification. HKMA ORSO operational incident log and 24-hour regulator notification.' },
    africa:           { title: 'FSCA / CBN Regulatory Incident Response',    tag: 'FSCA 24HR',   desc: 'FSCA FSR Act incident reporting, CBN operational incident obligations. CBK breach notification and ESAAMLG incident documentation procedures.' },
    europe:           { title: 'DORA Operational Incident Response',         tag: 'DORA 24HR',   desc: 'DORA ICT incident classification, 4-hour initial notification, 72-hour detailed report. EBA/ESMA SREP incident reporting obligations.' },
    'middle-east':    { title: 'CBUAE / DFSA Regulatory Incident Response',  tag: 'CBUAE 24HR',  desc: 'CBUAE operational incident reporting, DFSA 72-hour notification. SAMA CSCA incident log and QFC/QFCRA breach notification procedures.' },
    'south-asia':     { title: 'RBI / SEBI Regulatory Incident Response',    tag: 'RBI 24HR',    desc: 'RBI cyber incident reporting, SEBI operational incident obligations. IFSCA incident log and SBP/SECP breach notification procedures.' },
    'southeast-asia': { title: 'MAS / BNM Regulatory Incident Response',     tag: 'MAS 24HR',    desc: 'MAS Notice MAS TRM incident reporting, BNM operational incident obligations. OJK breach notification and BOT/BSP incident documentation.' },
    'eastern-europe': { title: 'KNF / CNB Regulatory Incident Response',     tag: 'KNF 24HR',    desc: 'KNF operational incident reporting, CNB and BNR breach notification. NBU incident log and DORA-aligned ICT incident procedures for EEA candidates.' },
    'nordic-baltic':  { title: 'Finanstilsynet / FI Incident Response',      tag: 'FINANSTIL',   desc: 'Finanstilsynet (NO/DK) operational incident reporting, Finansinspektionen incident log. Fin-FSA breach notification and Finantsinspektsioon procedures.' },
    'caribbean':      { title: 'CIMA / ECCB Regulatory Incident Response',   tag: 'CIMA 24HR',   desc: 'CIMA operational incident reporting, ECCB breach notification. BMA and BVIFSC incident log and CFATF incident documentation procedures.' },
    'oceania':        { title: 'ASIC / RBNZ Regulatory Incident Response',   tag: 'ASIC 24HR',   desc: 'ASIC operational incident reporting, RBNZ breach notification. APRA CPS 234 cyber incident log and FMA NZ incident documentation procedures.' },
    'central-america':{ title: 'SUGEF / CNBS Regulatory Incident Response',  tag: 'SUGEF 24HR',  desc: 'SUGEF (Costa Rica) operational incident reporting, CNBS (Honduras) breach notification. SBP Panama and SSF El Salvador incident documentation.' },
    'north-africa':   { title: 'CBE / BAM Regulatory Incident Response',     tag: 'CBE 24HR',    desc: 'CBE (Egypt) operational incident reporting, BAM Morocco breach notification. AMMC incident log and BCT Tunisia incident documentation procedures.' },
    'west-africa':    { title: 'CBN / BCEAO Regulatory Incident Response',   tag: 'CBN 24HR',    desc: 'CBN operational incident reporting, BCEAO breach notification. BoG Ghana and GIABA incident log and AML incident documentation procedures.' },
    'east-africa':    { title: 'CBK / BNR Regulatory Incident Response',     tag: 'CBK 24HR',    desc: 'CBK (Kenya) operational incident reporting, BNR (Rwanda) breach notification. NBE Ethiopia and BoU incident log and ESAAMLG documentation.' },
    'southern-africa':{ title: 'SARB / FSCA Regulatory Incident Response',   tag: 'SARB 24HR',   desc: 'SARB operational incident reporting, FSCA breach notification. BNA Angola and BoB Botswana incident log and ESAAMLG documentation.' },
    'central-africa': { title: 'BEAC / COBAC Regulatory Incident Response',  tag: 'COBAC 24HR',  desc: 'BEAC operational incident reporting, COBAC breach notification. BCC (DRC) incident log and GABAC incident documentation procedures.' },
    'central-asia':   { title: 'NBK / AFSA Regulatory Incident Response',    tag: 'NBK 24HR',    desc: 'NBK (Kazakhstan) operational incident reporting, AFSA breach notification. CBU Uzbekistan and EAG incident documentation procedures.' },
    'caucasus':       { title: 'NBG / CBA Regulatory Incident Response',     tag: 'NBG 24HR',    desc: 'NBG (Georgia) operational incident reporting, CBA (Armenia) breach notification. CBAR Azerbaijan incident log and MONEYVAL documentation.' },
    'indian-ocean':   { title: 'BOM / FSC Regulatory Incident Response',     tag: 'BOM 24HR',    desc: 'BOM (Mauritius) operational incident reporting, FSC breach notification. CBS Seychelles incident log and ESAAMLG incident documentation.' },
    'pacific-islands':{ title: 'RBF / BPNG Regulatory Incident Response',   tag: 'RBF 24HR',    desc: 'RBF (Fiji) operational incident reporting, BPNG breach notification. RBNZ-aligned incident log and APG incident documentation procedures.' },
  },
  // ── executive_protection: localize SM&CR per region ────────────────────────
  executive_protection: {
    uk:               { title: 'Executive Protection (SM&CR)',               tag: 'SM&CR',       desc: 'Senior Manager accountability mapping, Conduct Rules obligations, travel risk briefings. FCA SM&CR Directory fitness and propriety.' },
    'north-america':  { title: 'Executive Protection (CCO / BSA)',           tag: 'CCO / BSA',   desc: 'Chief Compliance Officer accountability, SEC/BSA senior officer risk briefings. FINRA principal obligations and OFAC senior management screening.' },
    'latin-america':  { title: 'Executive Protection (BCB / CVM)',           tag: 'BCB / CVM',   desc: 'BCB senior officer accountability, CVM directorship obligations. FATF grey list enhanced due diligence for executive travel to high-risk jurisdictions.' },
    'asia-pacific':   { title: 'Executive Protection (MAS / ASIC)',          tag: 'MAS / ASIC',  desc: 'MAS senior manager accountability, ASIC director duties. HKMA manager-in-charge regime and SEBI KMP obligations.' },
    africa:           { title: 'Executive Protection (FSCA / CBN)',          tag: 'FSCA / CBN',  desc: 'FSCA fitness and propriety, CBN senior officer accountability. ESAAMLG executive travel risk and CBK KYC for board members.' },
    europe:           { title: 'Executive Protection (ESMA / EBA)',          tag: 'ESMA / EBA',  desc: 'ESMA/EBA senior manager accountability, ECB SSM fitness and propriety. AMLA beneficial owner obligations for executive directors.' },
    'middle-east':    { title: 'Executive Protection (CBUAE / DFSA)',        tag: 'CBUAE / DFSA',desc: 'CBUAE senior officer accountability, DFSA Authorised Individual obligations. SAMA fit and proper and QFC/QFCRA approved persons regime.' },
    'south-asia':     { title: 'Executive Protection (RBI / SEBI)',          tag: 'RBI / SEBI',  desc: 'RBI fit and proper criteria, SEBI KMP obligations. IFSCA approved individual regime and SBP/SECP senior officer accountability.' },
    'southeast-asia': { title: 'Executive Protection (MAS / BNM)',           tag: 'MAS / BNM',   desc: 'MAS fit and proper, BNM responsible person obligations. OJK senior officer framework and BOT/BSP approved individual regimes.' },
    'eastern-europe': { title: 'Executive Protection (KNF / CNB)',           tag: 'KNF / CNB',   desc: 'KNF fitness and propriety, CNB and BNR management board obligations. NBU senior officer accountability and DORA governance requirements.' },
    'nordic-baltic':  { title: 'Executive Protection (Finanstilsynet)',      tag: 'FINANSTIL',   desc: 'Finanstilsynet fitness and propriety, Finansinspektionen senior officer obligations. Fin-FSA management suitability and Finantsinspektsioon requirements.' },
    'caribbean':      { title: 'Executive Protection (CIMA / BMA)',          tag: 'CIMA / BMA',  desc: 'CIMA approved individuals, BMA fitness and propriety. BVIFSC and ECCB senior officer accountability and CFATF AML obligations.' },
    'oceania':        { title: 'Executive Protection (ASIC / APRA)',         tag: 'ASIC / APRA', desc: 'ASIC director duties, APRA senior manager accountability. RBNZ fit and proper and FMA NZ approved individual regime.' },
    'central-america':{ title: 'Executive Protection (SUGEF / SBP)',         tag: 'SUGEF / SBP', desc: 'SUGEF (Costa Rica) senior officer obligations, SBP Panama fitness criteria. CNBS and SSF El Salvador management suitability requirements.' },
    'north-africa':   { title: 'Executive Protection (CBE / BAM)',           tag: 'CBE / BAM',   desc: 'CBE (Egypt) senior officer obligations, BAM Morocco fitness criteria. AMMC and BCT Tunisia management suitability and MENAFATF AML obligations.' },
    'west-africa':    { title: 'Executive Protection (CBN / GIABA)',         tag: 'CBN / GIABA', desc: 'CBN senior officer accountability, BoG Ghana fitness and propriety. BCEAO management obligations and GIABA AML compliance for executive directors.' },
    'east-africa':    { title: 'Executive Protection (CBK / BNR)',           tag: 'CBK / BNR',   desc: 'CBK (Kenya) senior officer obligations, BNR Rwanda fit and proper. NBE Ethiopia and ESAAMLG AML obligations for executive directors.' },
    'southern-africa':{ title: 'Executive Protection (SARB / FSCA)',         tag: 'SARB / FSCA', desc: 'SARB fitness and propriety, FSCA senior officer obligations. BNA Angola and ESAAMLG executive AML accountability and travel risk.' },
    'central-africa': { title: 'Executive Protection (BEAC / COBAC)',        tag: 'BEAC / COBAC',desc: 'BEAC senior officer obligations, COBAC fitness and propriety. BCC (DRC) management suitability and GABAC AML obligations.' },
    'central-asia':   { title: 'Executive Protection (NBK / AFSA)',          tag: 'NBK / AFSA',  desc: 'NBK (Kazakhstan) senior officer accountability, AFSA approved individual regime. CBU Uzbekistan and EAG AML compliance for executive directors.' },
    'caucasus':       { title: 'Executive Protection (NBG / CBA)',           tag: 'NBG / CBA',   desc: 'NBG (Georgia) fitness and propriety, CBA Armenia senior officer obligations. CBAR Azerbaijan and MONEYVAL AML compliance for executive directors.' },
    'indian-ocean':   { title: 'Executive Protection (BOM / FSC)',           tag: 'BOM / FSC',   desc: 'BOM (Mauritius) fit and proper criteria, FSC approved persons regime. CBS Seychelles and ESAAMLG AML obligations for executive directors.' },
    'pacific-islands':{ title: 'Executive Protection (RBF / BPNG)',          tag: 'RBF / BPNG',  desc: 'RBF (Fiji) senior officer obligations, BPNG fitness criteria. APG AML compliance for executive directors and island jurisdiction travel risk.' },
  },
  // ── cyber_threat_assessment: localize CBEST/DORA cert references ───────────
  cyber_threat_assessment: {
    uk:               { title: 'Cyber Threat Assessment',  tag: 'CYBER', desc: 'Pen test status, MFA, endpoint protection, CBEST/DORA scoring. FCA PS21/3 operational resilience.' },
    'north-america':  { title: 'Cyber Threat Assessment',  tag: 'CYBER', desc: 'Pen test status, MFA, endpoint protection. NIST CSF / FFIEC CAT / CISA scoring.' },
    'latin-america':  { title: 'Cyber Threat Assessment',  tag: 'CYBER', desc: 'Pen test status, MFA, endpoint protection. BCB cyber framework / LACNIC CERT scoring.' },
    'asia-pacific':   { title: 'Cyber Threat Assessment',  tag: 'CYBER', desc: 'Pen test status, MFA, endpoint protection. MAS TRM / APRA CPS 234 / JPCERT-CC scoring.' },
    africa:           { title: 'Cyber Threat Assessment',  tag: 'CYBER', desc: 'Pen test status, MFA, endpoint protection. SARB / CBN / ngCERT / KE-CIRT scoring.' },
    europe:           { title: 'Cyber Threat Assessment',  tag: 'CYBER', desc: 'Pen test status, MFA, endpoint protection. DORA ICT risk / ENISA / BSI scoring.' },
    'middle-east':    { title: 'Cyber Threat Assessment',  tag: 'CYBER', desc: 'Pen test status, MFA, endpoint protection. CBUAE CSCA / SAMA CSCC / UAE NESA scoring.' },
    'south-asia':     { title: 'Cyber Threat Assessment',  tag: 'CYBER', desc: 'Pen test status, MFA, endpoint protection. RBI CERT-In / SEBI cyber / IFSCA cyber framework scoring.' },
    'southeast-asia': { title: 'Cyber Threat Assessment',  tag: 'CYBER', desc: 'Pen test status, MFA, endpoint protection. MAS TRM / BNM RMIT / ID-SIRTII / CERT-MY scoring.' },
    'eastern-europe': { title: 'Cyber Threat Assessment',  tag: 'CYBER', desc: 'Pen test status, MFA, endpoint protection. DORA ICT risk / KNF cyber / CERT-PL / CERT-UA scoring.' },
    'nordic-baltic':  { title: 'Cyber Threat Assessment',  tag: 'CYBER', desc: 'Pen test status, MFA, endpoint protection. DORA ICT risk / NCSC-FI / NSIC Norway / CERT-SE scoring.' },
    'caribbean':      { title: 'Cyber Threat Assessment',  tag: 'CYBER', desc: 'Pen test status, MFA, endpoint protection. CARICOM CIRT / CIMA cyber / BMA ORFS cyber scoring.' },
    'oceania':        { title: 'Cyber Threat Assessment',  tag: 'CYBER', desc: 'Pen test status, MFA, endpoint protection. APRA CPS 234 / ASD ACSC / CERT NZ scoring.' },
    'central-america':{ title: 'Cyber Threat Assessment',  tag: 'CYBER', desc: 'Pen test status, MFA, endpoint protection. SUGEF / CNBS cyber / CSIRT-CR / CERT-MX scoring.' },
    'north-africa':   { title: 'Cyber Threat Assessment',  tag: 'CYBER', desc: 'Pen test status, MFA, endpoint protection. CBE / MCIT Egypt / MA-CERT Morocco scoring.' },
    'west-africa':    { title: 'Cyber Threat Assessment',  tag: 'CYBER', desc: 'Pen test status, MFA, endpoint protection. CBN / ngCERT / GH-CERT / ECOWAS-CERT scoring.' },
    'east-africa':    { title: 'Cyber Threat Assessment',  tag: 'CYBER', desc: 'Pen test status, MFA, endpoint protection. CBK / KE-CIRT / BNR / RW-CSIRT scoring.' },
    'southern-africa':{ title: 'Cyber Threat Assessment',  tag: 'CYBER', desc: 'Pen test status, MFA, endpoint protection. SARB / CSIRT-SA / FSCA cyber / BNA scoring.' },
    'central-africa': { title: 'Cyber Threat Assessment',  tag: 'CYBER', desc: 'Pen test status, MFA, endpoint protection. BEAC / COBAC cyber / GABAC / BCC scoring.' },
    'central-asia':   { title: 'Cyber Threat Assessment',  tag: 'CYBER', desc: 'Pen test status, MFA, endpoint protection. NBK / KZ-CERT / CBU / CSTO cyber scoring.' },
    'caucasus':       { title: 'Cyber Threat Assessment',  tag: 'CYBER', desc: 'Pen test status, MFA, endpoint protection. NBG / CERT.GOV.GE / CBA / MONEYVAL cyber scoring.' },
    'indian-ocean':   { title: 'Cyber Threat Assessment',  tag: 'CYBER', desc: 'Pen test status, MFA, endpoint protection. BOM / FSC Mauritius / CBS / ESAAMLG cyber scoring.' },
    'pacific-islands':{ title: 'Cyber Threat Assessment',  tag: 'CYBER', desc: 'Pen test status, MFA, endpoint protection. RBF / BPNG / APG / Pacific CERT scoring.' },
  },
  // ── due_diligence: localize "Fit & Proper" per region ──────────────────────
  due_diligence: {
    uk:               { title: 'Due Diligence',  tag: 'DD', desc: 'FCA Fit & Proper checks, third-party compliance, sanctions screening. CASS 6 & 7 supplier assessments.' },
    'north-america':  { title: 'Due Diligence',  tag: 'DD', desc: 'SEC/FINRA suitability checks, third-party compliance, OFAC/FinCEN screening.' },
    'latin-america':  { title: 'Due Diligence',  tag: 'DD', desc: 'BCB/CVM suitability checks, third-party compliance, GAFILAT/OFAC screening.' },
    'asia-pacific':   { title: 'Due Diligence',  tag: 'DD', desc: 'MAS/ASIC fit and proper checks, third-party compliance, sanctions screening.' },
    africa:           { title: 'Due Diligence',  tag: 'DD', desc: 'FSCA/CBN fit and proper checks, third-party compliance, GIABA/OFAC screening.' },
    europe:           { title: 'Due Diligence',  tag: 'DD', desc: 'ESMA/EBA fitness and propriety, third-party compliance, EU sanctions screening.' },
    'middle-east':    { title: 'Due Diligence',  tag: 'DD', desc: 'CBUAE/DFSA fit and proper checks, third-party compliance, MENAFATF/OFAC screening.' },
    'south-asia':     { title: 'Due Diligence',  tag: 'DD', desc: 'RBI/SEBI fit and proper criteria, third-party compliance, sanctions screening.' },
    'southeast-asia': { title: 'Due Diligence',  tag: 'DD', desc: 'MAS/BNM fit and proper checks, third-party compliance, JAFIC/APG sanctions screening.' },
    'eastern-europe': { title: 'Due Diligence',  tag: 'DD', desc: 'KNF/CNB fitness and propriety, third-party compliance, MONEYVAL/EU sanctions screening.' },
    'nordic-baltic':  { title: 'Due Diligence',  tag: 'DD', desc: 'Finanstilsynet/FI fitness checks, third-party compliance, EU/FATF sanctions screening.' },
    'caribbean':      { title: 'Due Diligence',  tag: 'DD', desc: 'CIMA/BMA suitability checks, third-party compliance, CFATF/OFAC screening.' },
    'oceania':        { title: 'Due Diligence',  tag: 'DD', desc: 'ASIC/APRA fit and proper checks, third-party compliance, AUSTRAC/OFAC screening.' },
    'central-america':{ title: 'Due Diligence',  tag: 'DD', desc: 'SUGEF/CNBS suitability checks, third-party compliance, GAFILAT/OFAC screening.' },
    'north-africa':   { title: 'Due Diligence',  tag: 'DD', desc: 'CBE/BAM suitability checks, third-party compliance, MENAFATF/OFAC screening.' },
    'west-africa':    { title: 'Due Diligence',  tag: 'DD', desc: 'CBN/BoG fit and proper checks, third-party compliance, GIABA/OFAC screening.' },
    'east-africa':    { title: 'Due Diligence',  tag: 'DD', desc: 'CBK/BNR fit and proper checks, third-party compliance, ESAAMLG/OFAC screening.' },
    'southern-africa':{ title: 'Due Diligence',  tag: 'DD', desc: 'SARB/FSCA fit and proper checks, third-party compliance, ESAAMLG/OFAC screening.' },
    'central-africa': { title: 'Due Diligence',  tag: 'DD', desc: 'BEAC/COBAC suitability checks, third-party compliance, GABAC/OFAC screening.' },
    'central-asia':   { title: 'Due Diligence',  tag: 'DD', desc: 'NBK/AFSA fitness checks, third-party compliance, EAG/OFAC/UN sanctions screening.' },
    'caucasus':       { title: 'Due Diligence',  tag: 'DD', desc: 'NBG/CBA fitness checks, third-party compliance, MONEYVAL/OFAC sanctions screening.' },
    'indian-ocean':   { title: 'Due Diligence',  tag: 'DD', desc: 'BOM/FSC fit and proper checks, third-party compliance, ESAAMLG/OFAC screening.' },
    'pacific-islands':{ title: 'Due Diligence',  tag: 'DD', desc: 'RBF/BPNG fit and proper checks, third-party compliance, APG/OFAC screening.' },
  },
};

function injectSuiteStyles() {
  if (document.getElementById('rp-suite-styles')) return;
  const s = document.createElement('style');
  s.id = 'rp-suite-styles';
  s.textContent = `
    .rp-suite-section { margin-top: 32px; }
    .rp-suite-header { margin-bottom: 18px; }
    .rp-suite-title { font-size: 1.05rem; font-weight: 700; color: var(--text-1); letter-spacing: -0.02em; margin-bottom: 4px; }
    .rp-suite-sub { font-size: 0.72rem; color: var(--text-3); font-family: 'IBM Plex Mono', monospace; }
    .rp-suite-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(260px, 1fr)); gap: 12px; }
    .rp-suite-card {
      display: flex; flex-direction: column;
      padding: 16px 18px 14px 18px;
      border-radius: 8px;
      background: var(--surface-1);
      border: 1px solid var(--border-dim);
      border-left: 4px solid var(--rp-accent);
      text-decoration: none; color: inherit;
      box-shadow: 0 1px 4px rgba(0,0,0,0.06);
      transition: box-shadow 0.18s, border-color 0.18s;
    }
    .rp-suite-card:hover {
      box-shadow: 0 4px 18px rgba(29,107,181,0.13);
      border-color: var(--rp-accent);
    }
    .rp-suite-card-top {
      display: flex; align-items: center; justify-content: space-between;
      margin-bottom: 9px;
    }
    .rp-suite-icon { font-size: 1.1rem; line-height: 1; }
    .rp-suite-tag {
      display: inline-block; font-size: 0.57rem; font-weight: 700;
      letter-spacing: 0.09em; text-transform: uppercase; padding: 2px 7px;
      border-radius: 10px; border: 1px solid var(--rp-accent);
      color: var(--rp-accent); background: var(--rp-accent-dim);
      font-family: 'IBM Plex Mono', monospace;
    }
    .rp-suite-name { font-size: 0.84rem; font-weight: 700; color: var(--text-1); margin-bottom: 5px; line-height: 1.3; }
    .rp-suite-desc { font-size: 0.70rem; color: var(--text-3); line-height: 1.5; flex: 1; margin-bottom: 12px; }
    .rp-suite-card-foot {
      display: flex; align-items: center; justify-content: flex-end;
      margin-top: auto; padding-top: 9px;
      border-top: 1px solid var(--border-dim);
    }
    .rp-suite-arrow {
      font-size: 0.70rem; font-weight: 700; color: var(--rp-accent);
      font-family: 'IBM Plex Mono', monospace; letter-spacing: 0.04em;
      transition: letter-spacing 0.15s;
    }
    .rp-suite-card:hover .rp-suite-arrow { letter-spacing: 0.08em; }
    .rp-cat-header {
      grid-column: 1 / -1;
      font-size: 0.62rem; font-weight: 700; letter-spacing: 0.12em;
      text-transform: uppercase; color: var(--text-3);
      font-family: 'IBM Plex Mono', monospace;
      padding: 14px 0 6px;
      border-top: 1px solid var(--border-dim);
      margin-top: 4px;
    }
    .rp-cat-header:first-child { border-top: none; margin-top: 0; padding-top: 0; }
    .reg-new-badge {
      display: inline-block; font-size: 0.55rem; font-weight: 800;
      letter-spacing: 0.10em; text-transform: uppercase;
      padding: 1px 6px; border-radius: 8px;
      background: var(--accent, #22c55e); color: #000;
      font-family: 'IBM Plex Mono', monospace;
      margin-right: 5px; vertical-align: middle;
      animation: reg-new-pulse 1.8s ease-in-out infinite;
    }
    @keyframes reg-new-pulse {
      0%, 100% { opacity: 1; }
      50%       { opacity: 0.6; }
    }
  `;
  document.head.appendChild(s);
}

function renderReportSuite() {
  const section = document.getElementById('rp-report-suite');
  if (!section) return;

  // Sync app.js selectedRegion to the current region page slug so report
  // cards show the correct regional title/tag overrides and modal context.
  if (typeof selectedRegion !== 'undefined') selectedRegion = _slug;

  const total = typeof REPORTS !== 'undefined' ? REPORTS.length : REPORT_SUITE.length;

  section.innerHTML = `
    <div class="section-header" style="margin-top:0;border-top:1px solid var(--border-dim);padding-top:28px">
      <div class="section-title">Report Suite — ${_cfg.name}</div>
      <div class="filter-bar" id="rp-inline-filter-bar" role="group" aria-label="Filter reports by category">
        <button class="filter-btn active" data-cat="all" aria-pressed="true">All</button>
        <button class="filter-btn" data-cat="cass">CASS</button>
        <button class="filter-btn" data-cat="cyber">Cyber</button>
        <button class="filter-btn" data-cat="fca">FCA</button>
        <button class="filter-btn" data-cat="intel">Intel</button>
        <button class="filter-btn" data-cat="risk">Risk</button>
        <button class="filter-btn" data-cat="exec">Exec</button>
        <button class="filter-btn" data-cat="phys">Physical</button>
        <button class="filter-btn" data-cat="grc">GRC</button>
      </div>
    </div>
    <div class="reg-feed-subtitle" style="margin-bottom:16px">${_cfg.regulators}</div>
    <div class="reports-grid" id="reports-grid"></div>`;

  // Wire inline filter bar to app.js renderCards so filtering works on region page
  section.querySelectorAll('#rp-inline-filter-bar .filter-btn').forEach(btn => {
    btn.addEventListener('click', () => {
      section.querySelectorAll('#rp-inline-filter-bar .filter-btn').forEach(b => {
        b.classList.remove('active');
        b.setAttribute('aria-pressed', 'false');
      });
      btn.classList.add('active');
      btn.setAttribute('aria-pressed', 'true');
      const cat = btn.dataset.cat;
      document.querySelectorAll('#reports-grid .report-card').forEach(card => {
        card.style.display = (cat === 'all' || card.dataset.cat === cat) ? '' : 'none';
      });
    });
  });

  // Delegate to app.js renderCards — produces identical cards with modal & regional context
  if (typeof renderCards === 'function') {
    renderCards();
    if (typeof updateFilterBadges === 'function') updateFilterBadges();
  } else {
    // Fallback: simple link cards if app.js renderCards unavailable
    injectSuiteStyles();
    const grid = document.getElementById('reports-grid');
    if (!grid) return;
    grid.innerHTML = REPORT_SUITE.map(r => {
      const ov    = _REGIONAL_REPORTS[r.id]?.[_slug];
      const title = ov ? ov.title : r.title;
      const tag   = ov ? ov.tag   : r.tag;
      const desc  = ov ? ov.desc  : r.desc;
      return `<a class="rp-suite-card" href="/portal?region=${_slug}&report=${r.id}">
        <div class="rp-suite-card-top"><span class="rp-suite-icon">${r.icon}</span><span class="rp-suite-tag">${tag}</span></div>
        <div class="rp-suite-name">${title}</div>
        <div class="rp-suite-desc">${desc}</div>
        <div class="rp-suite-card-foot"><span class="rp-suite-arrow">Open →</span></div>
      </a>`;
    }).join('');
  }
}

// ── Main boot ─────────────────────────────────────────────────────────────────
async function init() {
  renderHero(_cfg);
  initFilterBar();

  // Set ref feed subtitle
  const sub = document.getElementById('rp-feed-subtitle');
  if (sub) sub.textContent = _cfg.regulators;
  const refTitle = document.getElementById('rp-ref-title');
  if (refTitle) refTitle.textContent = `${_cfg.name} — Reference Intelligence`;

  // Parallel data fetch
  const [newsRes, briefingRes] = await Promise.allSettled([
    fetch(_cfg.apiUrl, { credentials: 'same-origin' }),
    fetch('/api/daily-briefing', { credentials: 'same-origin' }),
  ]);

  // Reference news
  if (newsRes.status === 'fulfilled' && newsRes.value.ok) {
    try {
      const data   = await newsRes.value.json();
      const news   = data[_cfg.newsKey] || data.news || [];
      _allNews = news;

      // Updated date from sourced_date or most recent item
      const updated = data.sourced_date || (news[0] && news[0].date) || '';
      if (updated) document.getElementById('rp-updated').textContent = `${_cfg.countries} · ${updated}`;

      _checkNewFeedData(data.sourced_date || updated);
      renderMI(news);
      renderRefFeed(news, 'ALL');
    } catch { /* render will stay at loading placeholder */ }
  } else {
    document.getElementById('rp-ref-feed').innerHTML =
      '<div class="reg-item"><div class="reg-dot"></div><div class="reg-body"><div class="reg-headline" style="color:var(--text-3)">Intelligence feed unavailable — refresh to retry</div></div></div>';
  }

  // Daily briefing
  if (briefingRes.status === 'fulfilled' && briefingRes.value.ok) {
    try {
      const briefing = await briefingRes.value.json();
      renderBriefing(briefing);
    } catch {
      document.getElementById('rp-briefing-grid').innerHTML =
        '<div class="briefing-empty">No live briefing available.</div>';
    }
  } else {
    document.getElementById('rp-briefing-grid').innerHTML =
      '<div class="briefing-empty">Run Update on the main portal to generate live intelligence.</div>';
  }

  renderReportSuite();
  await renderEnforcement();
  renderControls();
  initTickerDate();
}

// ── Regulatory Controls & Blueprints (curated baseline + live updates) ─────────
async function renderControls() {
  const body = document.getElementById('rp-controls-body');
  if (!body) return;
  const esc = s => String(s == null ? '' : s).replace(/[&<>"]/g, c => (
    { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  let data;
  try {
    const r = await fetch(`/api/controls/${_slug}`, { credentials: 'same-origin' });
    if (r.status === 401) { window.location.href = '/login?next=/region/' + _slug; return; }
    if (!r.ok) throw new Error('offline');
    data = await r.json();
  } catch {
    body.innerHTML = `<div style="color:var(--text-3);font-size:0.82rem;padding:16px 0">Controls data unavailable.</div>`;
    return;
  }
  const chip = (t, col) => `<span style="font-size:0.72rem;font-weight:700;padding:2px 9px;border-radius:5px;background:var(--rp-accent-dim,rgba(255,255,255,0.06));color:${col || 'var(--rp-accent,#3EBDFA)'};font-family:'IBM Plex Mono',monospace;white-space:nowrap">${esc(t)}</span>`;

  const live = data.live_updates || [];
  const tsEl = document.getElementById('rp-controls-ts');
  if (tsEl) tsEl.textContent = live.length ? `${live.length} live update${live.length !== 1 ? 's' : ''}` : '';
  let liveHtml = '';
  if (live.length) {
    liveHtml = `<div style="margin-bottom:18px">
      <div style="font-size:0.78rem;font-weight:700;letter-spacing:0.04em;color:var(--rp-accent,#3EBDFA);margin-bottom:8px;font-family:'IBM Plex Mono',monospace">⚡ LATEST CONTROL-FRAMEWORK UPDATES — LIVE (${live.length})</div>
      <div style="display:flex;flex-direction:column;gap:8px">
        ${live.slice(0, 12).map(n => {
          const src = n.url ? `<a href="${esc(n.url)}" target="_blank" rel="noopener noreferrer" style="color:var(--rp-accent,#3EBDFA);text-decoration:none">${esc(n.regulator || 'Source')} ↗</a>` : esc(n.regulator || '');
          return `<div style="border:1px solid var(--border,rgba(255,255,255,0.08));border-left:3px solid var(--rp-accent,#3EBDFA);border-radius:7px;padding:11px 14px;background:rgba(255,255,255,0.02)">
            <div style="display:flex;gap:7px;align-items:center;flex-wrap:wrap;margin-bottom:3px">
              <span style="font-size:0.66rem;color:var(--text-3);font-family:'IBM Plex Mono',monospace">${esc(n.date || '')}</span>
              ${n.framework ? chip(n.framework) : ''}
            </div>
            <div style="font-size:0.9rem;font-weight:600;line-height:1.4;margin-bottom:2px">${esc(n.headline || '')}</div>
            <div style="font-size:0.8rem;color:var(--text-2);line-height:1.45">${esc(n.detail || n.summary || '')}</div>
            <div style="font-size:0.72rem;color:var(--text-3);margin-top:4px">${src}</div>
          </div>`;
        }).join('')}
      </div></div>`;
  }

  const bodies = data.bodies || [];
  const cards = bodies.map(b => {
    const fw   = (b.frameworks || []).map(f => chip(f)).join(' ');
    const bp   = (b.blueprint  || []).map(x => `<li style="margin-bottom:3px">${esc(x)}</li>`).join('');
    const link = b.url ? `<a href="${esc(b.url)}" target="_blank" rel="noopener noreferrer" style="color:var(--rp-accent,#3EBDFA);text-decoration:none;font-size:0.72rem">${esc(b.body)} ↗</a>` : `<span style="font-size:0.72rem;color:var(--text-2)">${esc(b.body)}</span>`;
    return `<div style="border:1px solid var(--border,rgba(255,255,255,0.08));border-radius:9px;padding:14px 16px;background:rgba(255,255,255,0.02)">
      <div style="display:flex;gap:8px;align-items:baseline;flex-wrap:wrap;margin-bottom:5px">
        <span style="font-size:0.98rem;font-weight:800">${esc(b.body)}</span>
        <span style="font-size:0.74rem;color:var(--text-3)">${esc(b.full || '')}</span>
      </div>
      <div style="font-size:0.8rem;color:var(--text-2);margin-bottom:8px">${esc(b.domain || '')}</div>
      <div style="margin-bottom:8px"><span style="font-size:0.66rem;font-weight:700;color:var(--text-3);font-family:'IBM Plex Mono',monospace">CONTROL FRAMEWORKS </span>${fw}</div>
      <div style="font-size:0.66rem;font-weight:700;color:var(--text-3);font-family:'IBM Plex Mono',monospace;margin-bottom:3px">COMPLIANCE BLUEPRINT</div>
      <ul style="font-size:0.8rem;color:var(--text-1);line-height:1.5;margin:0 0 6px 16px">${bp}</ul>
      <div>${link}</div>
    </div>`;
  }).join('');

  body.innerHTML = liveHtml +
    `<div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(340px,1fr));gap:12px">${cards}</div>`;
}

function initTickerDate() {
  const el = document.getElementById('ticker-date');
  if (el) el.textContent = new Date().toLocaleDateString('en-GB', {day:'2-digit',month:'short',year:'numeric'});
}

async function renderEnforcement() {
  const section = document.getElementById('enf-section');
  const titleEl = document.getElementById('enf-section-title');
  const badgeEl = document.getElementById('enf-badge');
  const cardsEl = document.getElementById('enf-cards');
  if (!section || !cardsEl) return;

  try {
    const resp = await fetch(`/api/enforcement/region/${_slug}`, { credentials: 'same-origin' });
    if (resp.status === 401) { window.location.href = '/login?next=/region/' + _slug; return; }
    if (!resp.ok) { section.style.display = 'none'; return; }
    const data = await resp.json();

    if (titleEl) titleEl.textContent = data.title || 'Enforcement Actions';
    const cases = data.cases || [];
    if (badgeEl) badgeEl.textContent = `${cases.length} recent action${cases.length !== 1 ? 's' : ''}`;

    if (!cases.length) {
      cardsEl.innerHTML = '<div style="color:var(--text-3);font-size:0.78rem;padding:20px 0;font-family:\'IBM Plex Mono\',monospace">No enforcement data available for this region.</div>';
      return;
    }

    cardsEl.innerHTML = cases.map(c => `
      <div class="enf-card">
        <div class="enf-card-top">
          <div class="enf-firm">${_esc(c.firm)}</div>
          <div class="enf-fine">${_esc(c.fine)}</div>
        </div>
        <div class="enf-summary">${_esc(c.summary)}</div>
        <div class="enf-footer">
          <span class="enf-date">${_esc(c.date)}</span>
          <span class="enf-regulator">${_esc(c.regulator)}</span>
        </div>
      </div>`).join('');

    // Populate region ticker with enforcement highlights
    const tickerEl = document.getElementById('ticker-scroll');
    if (tickerEl) {
      const cfg = _cfg || {};
      const items = [
        ...(cases.slice(0, 3).map(c => `<span class="ticker-item t-red">${_esc(c.regulator)} · ${_esc(c.firm)} — ${_esc(c.fine)} fine · ${_esc(c.date)}</span>`)),
        `<span class="ticker-item t-amber">${cfg.name || _slug.toUpperCase()} Regional Intelligence — ${cfg.regulators || ''}</span>`,
      ];
      tickerEl.innerHTML = items.join('');
    }
  } catch (e) {
    section.style.display = 'none';
  }
}

function _esc(s) {
  return String(s ?? '').replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');
}

// Scroll fade-in for region pages
const _sfio = new IntersectionObserver(entries => entries.forEach(e => { if(e.isIntersecting) e.target.classList.add('visible'); }), {threshold:0.08});
document.querySelectorAll('.fade-in').forEach(el => _sfio.observe(el));

document.addEventListener('DOMContentLoaded', init);
