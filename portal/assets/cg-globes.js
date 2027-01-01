/* cg-globes.js — Dual Cinematic Globe Stage · GovRisk ExecCom */
(function () {
  'use strict';

  // ── Region metadata ──────────────────────────────────────────────────────
  var CG_REGIONS = [
    { slug: 'uk',              label: 'United Kingdom',    color: '#3b82f6' },
    { slug: 'europe',          label: 'Europe',            color: '#6366f1' },
    { slug: 'north-america',   label: 'North America',     color: '#22c55e' },
    { slug: 'latin-america',   label: 'Latin America',     color: '#86efac' },
    { slug: 'central-america', label: 'Central America',   color: '#a3e635' },
    { slug: 'caribbean',       label: 'Caribbean',         color: '#67e8f9' },
    { slug: 'north-africa',    label: 'North Africa',      color: '#fb923c' },
    { slug: 'west-africa',     label: 'West Africa',       color: '#fbbf24' },
    { slug: 'east-africa',     label: 'East Africa',       color: '#fcd34d' },
    { slug: 'southern-africa', label: 'Southern Africa',   color: '#d97706' },
    { slug: 'central-africa',  label: 'Central Africa',    color: '#ea580c' },
    { slug: 'middle-east',     label: 'Middle East',       color: '#f43f5e' },
    { slug: 'south-asia',      label: 'South Asia',        color: '#14b8a6' },
    { slug: 'southeast-asia',  label: 'Southeast Asia',    color: '#0ea5e9' },
    { slug: 'asia-pacific',    label: 'Asia-Pacific',      color: '#38bdf8' },
    { slug: 'eastern-europe',  label: 'Eastern Europe',    color: '#a78bfa' },
    { slug: 'nordic-baltic',   label: 'Nordic & Baltic',   color: '#818cf8' },
    { slug: 'central-asia',    label: 'Central Asia',      color: '#c084fc' },
    { slug: 'caucasus',        label: 'Caucasus',          color: '#e879f9' },
    { slug: 'indian-ocean',    label: 'Indian Ocean',      color: '#2dd4bf' },
    { slug: 'oceania',         label: 'Oceania',           color: '#34d399' },
    { slug: 'pacific-islands', label: 'Pacific Islands',   color: '#6ee7b7' },
    { slug: 'africa',          label: 'Africa (General)',  color: '#f97316' },
  ];

  // ── Countries per region ─────────────────────────────────────────────────
  var REGION_COUNTRIES = {
    'uk':              { regs: 'FCA · PRA · Bank of England · CASS · SM&CR', countries: ['England', 'Scotland', 'Wales', 'Northern Ireland', 'Isle of Man', 'Jersey', 'Guernsey'] },
    'north-america':   { regs: 'Fed · SEC · OCC · FinCEN · OFAC · OSFI · FINTRAC', countries: ['United States', 'Canada'] },
    'latin-america':   { regs: 'BCB · CVM · BANXICO · CNBV · SFC · CMF · GAFILAT', countries: ['Brazil', 'Mexico', 'Argentina', 'Chile', 'Colombia', 'Peru', 'Uruguay', 'Venezuela', 'Bolivia', 'Paraguay', 'Ecuador'] },
    'europe':          { regs: 'ESMA · ECB · EBA · AMLA · BaFin · AMF · DORA · CSSF · CBI · FINMA', countries: ['Germany', 'France', 'Netherlands', 'Italy', 'Spain', 'Belgium', 'Ireland', 'Luxembourg', 'Switzerland', 'Austria', 'Portugal', 'Sweden', 'Finland', 'Denmark', 'Romania', 'Hungary', 'Czech Republic', 'Poland', 'Slovakia', 'Croatia', 'Slovenia'] },
    'africa':          { regs: 'FSCA · CBN · CBK · CMA · GIABA · ESAAMLG', countries: ['South Africa', 'Nigeria', 'Kenya', 'Ghana', 'Egypt', 'Ethiopia', 'Tanzania', 'Uganda', 'Rwanda', "Côte d'Ivoire", 'Senegal'] },
    'middle-east':     { regs: 'CBUAE · SCA · DFSA · SAMA · QCB · QFCRA · CBB · Bank of Israel · CBRT', countries: ['UAE', 'Saudi Arabia', 'Qatar', 'Kuwait', 'Bahrain', 'Oman', 'Israel', 'Jordan', 'Lebanon', 'Iraq', 'Turkey'] },
    'south-asia':      { regs: 'RBI · SEBI · IFSCA · SBP · SECP · Bangladesh Bank · CBSL', countries: ['India', 'Pakistan', 'Bangladesh', 'Sri Lanka', 'Nepal', 'Maldives', 'Bhutan', 'Afghanistan'] },
    'southeast-asia':  { regs: 'MAS · BNM · SC Malaysia · BI · OJK · BOT · BSP · SBV · NBC Cambodia', countries: ['Singapore', 'Malaysia', 'Indonesia', 'Thailand', 'Philippines', 'Vietnam', 'Cambodia', 'Myanmar', 'Laos', 'Brunei'] },
    'asia-pacific':    { regs: 'HKMA · FSA Japan · ASIC · APRA · FSS Korea · RBNZ · SFC Hong Kong', countries: ['China', 'Japan', 'South Korea', 'Hong Kong', 'Australia', 'New Zealand', 'Taiwan', 'Macau'] },
    'eastern-europe':  { regs: 'KNF Poland · CNB Czech · BNR Romania · NBU Ukraine · NBS Serbia', countries: ['Poland', 'Czech Republic', 'Romania', 'Ukraine', 'Hungary', 'Slovakia', 'Bulgaria', 'Serbia', 'Croatia', 'Slovenia', 'Bosnia & Herzegovina', 'North Macedonia', 'Albania'] },
    'nordic-baltic':   { regs: 'Finanstilsynet (NO/DK) · Finansinspektionen (SE) · Fin-FSA (FI) · FSA Iceland', countries: ['Norway', 'Sweden', 'Denmark', 'Finland', 'Iceland', 'Estonia', 'Latvia', 'Lithuania'] },
    'caribbean':       { regs: 'ECCB · ECSRC · CIMA · BMA · SCB Bahamas · BVIFSC · TTSEC · CFATF', countries: ['Cayman Islands', 'British Virgin Islands', 'Bermuda', 'Bahamas', 'Jamaica', 'Trinidad & Tobago', 'Barbados', 'St Kitts & Nevis', 'Turks & Caicos', 'Anguilla', 'Antigua & Barbuda'] },
    'oceania':         { regs: 'ASIC · APRA · RBA · AUSTRAC · RBNZ · FMA NZ', countries: ['Australia', 'New Zealand', 'Papua New Guinea'] },
    'central-america': { regs: 'SSF El Salvador · SBP Panama · SUGEF Costa Rica · CNBS Honduras · SIB Guatemala', countries: ['Panama', 'Guatemala', 'El Salvador', 'Honduras', 'Costa Rica', 'Nicaragua', 'Belize'] },
    'north-africa':    { regs: 'CBE · FRA Egypt · BAM Morocco · AMMC · BCT Tunisia · Bank of Algeria', countries: ['Egypt', 'Morocco', 'Tunisia', 'Algeria', 'Libya', 'Mauritania', 'Sudan'] },
    'west-africa':     { regs: 'CBN · SEC Nigeria · BoG · SEC Ghana · BCEAO · AMF-UMOA · GIABA', countries: ['Nigeria', 'Ghana', 'Senegal', "Côte d'Ivoire", 'Mali', 'Burkina Faso', 'Guinea', 'Sierra Leone', 'Liberia', 'Benin', 'Togo', 'Gambia', 'Guinea-Bissau', 'Cape Verde'] },
    'east-africa':     { regs: 'CBK · CMA Kenya · BNR Rwanda · NBE Ethiopia · BoU · BoT · CMSA Tanzania', countries: ['Kenya', 'Rwanda', 'Ethiopia', 'Uganda', 'Tanzania', 'Burundi', 'South Sudan', 'Somalia', 'Eritrea', 'Djibouti'] },
    'southern-africa': { regs: 'SARB · PA · FSCA · BNA Angola · BoB Botswana · BoN · RBZ', countries: ['South Africa', 'Botswana', 'Namibia', 'Zimbabwe', 'Zambia', 'Angola', 'Mozambique', 'Malawi', 'Lesotho', 'Eswatini', 'Madagascar'] },
    'central-africa':  { regs: 'BEAC · COBAC · COSUMAF · BCC (DRC)', countries: ['DRC', 'Republic of Congo', 'Gabon', 'Cameroon', 'Central African Republic', 'Chad', 'Equatorial Guinea', 'São Tomé & Príncipe'] },
    'central-asia':    { regs: 'NBK · ARDFM · AFSA (AIFC) · CBU Uzbekistan · NBKR · NBT Tajikistan', countries: ['Kazakhstan', 'Uzbekistan', 'Kyrgyzstan', 'Tajikistan', 'Turkmenistan'] },
    'caucasus':        { regs: 'NBG Georgia · CBA Armenia · CBAR Azerbaijan', countries: ['Georgia', 'Armenia', 'Azerbaijan'] },
    'indian-ocean':    { regs: 'BOM · FSC Mauritius · CBS Seychelles · BCC Comoros · MMA Maldives', countries: ['Mauritius', 'Seychelles', 'Maldives', 'Comoros', 'Réunion'] },
    'pacific-islands': { regs: 'RBF Fiji · BPNG · RBV Vanuatu · CBSI · CBS Samoa · NRBT Tonga', countries: ['Fiji', 'Papua New Guinea', 'Samoa', 'Tonga', 'Vanuatu', 'Solomon Islands', 'Cook Islands', 'Palau', 'Marshall Islands', 'Kiribati'] },
  };

  // ── Build region dots around globe perimeter ─────────────────────────────
  function buildDots(ringEl, size) {
    var half = size / 2;
    var r    = half * 0.88;
    CG_REGIONS.forEach(function (region, i) {
      var angle = (i / CG_REGIONS.length) * Math.PI * 2 - Math.PI / 2;
      var x = Math.round(Math.cos(angle) * r);
      var y = Math.round(Math.sin(angle) * r);
      var btn = document.createElement('button');
      btn.className    = 'cg-region-dot';
      btn.dataset.slug = region.slug;
      btn.title        = region.label;
      btn.style.left   = (half + x - 4.5) + 'px';
      btn.style.top    = (half + y - 4.5) + 'px';
      btn.style.background = region.color;
      btn.style.color      = region.color;
      btn.addEventListener('click', function (e) {
        e.stopPropagation();
        selectRegion(region.slug);
      });
      ringEl.appendChild(btn);
    });
  }

  // ── Select region — update dots, report titles, country panel ────────────
  function selectRegion(slug) {
    // Sync all region dots on both globes
    document.querySelectorAll('.cg-region-dot').forEach(function (d) {
      d.classList.toggle('cg-active', d.dataset.slug === slug);
    });

    // Drive the existing region selector (rs-pill) so renderCards() fires
    var pill = document.querySelector('.rs-pill[data-slug="' + slug + '"]');
    if (pill) {
      pill.click();
    } else {
      // Fallback: set global and re-render directly
      if (typeof selectedRegion !== 'undefined') {
        // selectedRegion is a var in app.js's outer scope — same script context
        try { selectedRegion = slug; } catch (e) {}
      }
      if (typeof renderCards === 'function') renderCards();
    }

    // Show country panel
    showCountryPanel(slug);
  }

  // ── Country panel ─────────────────────────────────────────────────────────
  function showCountryPanel(slug) {
    var data   = REGION_COUNTRIES[slug];
    var region = CG_REGIONS.find(function (r) { return r.slug === slug; });
    if (!data || !region) return;

    var nameEl      = document.getElementById('cg-cp-name');
    var regsEl      = document.getElementById('cg-cp-regs');
    var countriesEl = document.getElementById('cg-cp-countries');
    var panel       = document.getElementById('cg-country-panel');
    if (!panel) return;

    nameEl.textContent = region.label.toUpperCase();
    regsEl.textContent = data.regs;
    countriesEl.innerHTML = data.countries.map(function (c) {
      return '<span class="cg-cp-ctry">' + c + '</span>';
    }).join('');

    panel.setAttribute('aria-hidden', 'false');
  }

  function closePanel() {
    var panel = document.getElementById('cg-country-panel');
    if (panel) panel.setAttribute('aria-hidden', 'true');
  }

  // ── Orbit card click — filter + scroll to reports ────────────────────────
  function initOrbitCards() {
    document.querySelectorAll('.cg-card').forEach(function (card) {
      card.addEventListener('click', function () {
        var href   = card.dataset.href;
        var filter = card.dataset.filter;

        if (href) { window.location.href = href; return; }

        // Apply category filter via existing filter button
        if (filter) {
          var btn = document.querySelector('.filter-btn[data-cat="' + filter + '"]');
          if (btn) btn.click();
        }

        // Smooth scroll to report suite section
        var target = document.getElementById('reports-grid') ||
                     document.getElementById('reports-section') ||
                     document.getElementById('world-hub');
        if (target) {
          setTimeout(function () {
            target.scrollIntoView({ behavior: 'smooth', block: 'start' });
          }, 80);
        }
      });
    });
  }

  // ── Init ──────────────────────────────────────────────────────────────────
  document.addEventListener('DOMContentLoaded', function () {
    var leftUnit  = document.getElementById('cg-globe-left-unit');
    var rightUnit = document.getElementById('cg-globe-right-unit');
    var ringLeft  = document.getElementById('cg-ring-left');
    var ringRight = document.getElementById('cg-ring-right');
    var closeBtn  = document.getElementById('cg-cp-close');

    if (!leftUnit || !rightUnit) return;

    // Wait one frame for layout so offsetWidth is accurate
    requestAnimationFrame(function () {
      var sizeL = leftUnit.offsetWidth  || 320;
      var sizeR = rightUnit.offsetWidth || 320;
      buildDots(ringLeft,  sizeL);
      buildDots(ringRight, sizeR);
      initOrbitCards();
      if (closeBtn) closeBtn.addEventListener('click', closePanel);

      // Close panel on click outside
      document.addEventListener('click', function (e) {
        var panel = document.getElementById('cg-country-panel');
        if (!panel || panel.getAttribute('aria-hidden') === 'true') return;
        if (!panel.contains(e.target) && !e.target.closest('.cg-region-dot')) {
          closePanel();
        }
      });
    });
  });

})();
