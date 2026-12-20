/**
 * hud.js — HUD DOM overlay untuk Life Journey
 * Mengimplementasikan gaya Status Dashboard Harvest Moon sesuai referensi gambar:
 * - Tab hari di atas (RABU, SENIN, dst.)
 * - Kotak dial langit dinamis dengan marker matahari/bulan di kiri
 * - Kolom informasi inset: Tanggal, Jam Digital, Kas, dan Tabungan
 * - Bar Bensin/Energi visual persentase langsung di bawah kotak
 * - Tombol navigasi Buku Kas, Anggaran, & Pengaturan di sisi kanan atas
 * Anti-XSS: textContent only, no innerHTML.
 */

import { getCash, getSavings } from '../domain/ledger.js';
import { subscribe, DOMAIN_EVENTS } from '../domain/events.js';

function makeIcon(src, alt = '') {
  const img = document.createElement('img');
  img.className = 'hm-icon-img';
  img.src = src;
  img.alt = alt;
  return img;
}

function makeBtnIcon(src) {
  const img = document.createElement('img');
  img.className = 'btn-icon-img';
  img.src = src;
  img.alt = '';
  return img;
}

export function createHUD(container, store, onOpenCashbook, onOpenBudget, onOpenSettings, onToggleVehicle, onOpenProfile, onOpenRelations) {
  const hudElement = document.createElement('header');
  hudElement.className = 'lj-hud';
  hudElement.setAttribute('role', 'region');
  hudElement.setAttribute('aria-label', 'Status Permainan');

  // ================= 1. HARVEST MOON STATUS DASHBOARD (KIRI ATAS) =================
  const statusWidget = document.createElement('div');
  statusWidget.className = 'hm-status-widget';
  statusWidget.setAttribute('role', 'status');

  // Tab Hari di bagian atas (seperti tab 'Rabu' di referensi)
  const dayTab = document.createElement('div');
  dayTab.className = 'hm-day-tab';
  const dayPill = document.createElement('span');
  dayPill.className = 'hm-day-text';
  dayPill.textContent = 'SENIN';
  dayTab.appendChild(dayPill);
  statusWidget.appendChild(dayTab);

  // Main Box (kotak oranye/kayu)
  const mainBox = document.createElement('div');
  mainBox.className = 'hm-main-box';

  // Kolom Kiri: Dial Langit / Waktu (Sky Dial Box)
  const skyBox = document.createElement('div');
  skyBox.className = 'hm-sky-box sky-pagi';
  const skyMarker = document.createElement('span');
  skyMarker.className = 'hm-sky-marker';
  skyMarker.textContent = '☀️';
  const skyArrow = document.createElement('div');
  skyArrow.className = 'hm-sky-arrow';
  skyArrow.textContent = '▲';
  skyBox.appendChild(skyMarker);
  skyBox.appendChild(skyArrow);
  mainBox.appendChild(skyBox);

  // Kolom Kanan: 4 Kotak Inset (Tanggal, Jam, Kas, Tabungan)
  const infoCol = document.createElement('div');
  infoCol.className = 'hm-info-column';

  // Row 1: Tanggal (misal: "Hari 1 · Bln 1")
  const dateBox = document.createElement('div');
  dateBox.className = 'hm-inset-box hm-date-box';
  const dateText = document.createElement('span');
  dateText.className = 'hm-date-text';
  dateText.textContent = 'Hari 1 · Bln 1';
  dateBox.appendChild(dateText);
  infoCol.appendChild(dateBox);

  // Row 2: Jam Digital (Icon Jam + HH:MM + Tag Periode)
  const timeBox = document.createElement('div');
  timeBox.className = 'hm-inset-box hm-time-box';
  const timeIcon = makeIcon('assets/icons/icon_jam.png', 'Jam');
  const digitalVal = document.createElement('span');
  digitalVal.className = 'hm-time-text hud-val-clock'; // preserves selector for tests
  digitalVal.textContent = '08:00';
  const periodBadge = document.createElement('span');
  periodBadge.className = 'hm-period-badge';
  periodBadge.textContent = 'PAGI';
  timeBox.appendChild(timeIcon);
  timeBox.appendChild(digitalVal);
  timeBox.appendChild(periodBadge);
  infoCol.appendChild(timeBox);

  // Row 3: Kas (Icon Koin + Jumlah Kas)
  const cashBox = document.createElement('div');
  cashBox.className = 'hm-inset-box hm-cash-box';
  const cashIcon = makeIcon('assets/icons/icon_coin.png', 'Kas');
  const cashVal = document.createElement('span');
  cashVal.className = 'hm-cash-text hud-val-cash'; // preserves selector for tests
  cashVal.textContent = 'Rp1.000.000';
  cashBox.appendChild(cashIcon);
  cashBox.appendChild(cashVal);
  infoCol.appendChild(cashBox);

  // Row 4: Tabungan (Icon Celengan + Jumlah Tabungan)
  const savingsBox = document.createElement('div');
  savingsBox.className = 'hm-inset-box hm-savings-box';
  const savingsIcon = makeIcon('assets/icons/icon_celengan.png', 'Tabungan');
  const savingsVal = document.createElement('span');
  savingsVal.className = 'hm-savings-text hud-val-savings'; // preserves selector for tests
  savingsVal.textContent = 'Rp0';
  savingsBox.appendChild(savingsIcon);
  savingsBox.appendChild(savingsVal);
  infoCol.appendChild(savingsBox);

  mainBox.appendChild(infoCol);
  statusWidget.appendChild(mainBox);

  // Bagian Bawah: Bar Bensin / Energi (Visual Bar Hijau 100%)
  const fuelContainer = document.createElement('div');
  fuelContainer.className = 'hm-fuel-bar-container';
  const fuelIcon = makeIcon('assets/icons/icon_bensin.png', 'Bensin');
  fuelIcon.className = 'hm-fuel-icon';
  const fuelTrack = document.createElement('div');
  fuelTrack.className = 'hm-fuel-track';
  const fuelFill = document.createElement('div');
  fuelFill.className = 'hm-fuel-fill';
  fuelFill.style.width = '100%';
  const fuelText = document.createElement('span');
  fuelText.className = 'hm-fuel-text hud-val-gas'; // preserves selector for tests
  fuelText.textContent = '100%';
  fuelFill.appendChild(fuelText);
  fuelTrack.appendChild(fuelFill);
  fuelContainer.appendChild(fuelIcon);
  fuelContainer.appendChild(fuelTrack);
  statusWidget.appendChild(fuelContainer);

  // Bar Energi (Rule 74 §2: Visual Bar Hijau, <= 25% Terracotta)
  const energyContainer = document.createElement('div');
  energyContainer.className = 'hm-energy-bar-container';
  const energyIcon = makeIcon('assets/icons/icon_energi.png', 'Energi');
  energyIcon.className = 'hm-energy-icon';
  const energyTrack = document.createElement('div');
  energyTrack.className = 'hm-energy-track';
  const energyFill = document.createElement('div');
  energyFill.className = 'hm-energy-fill';
  energyFill.style.width = '100%';
  const energyText = document.createElement('span');
  energyText.className = 'hm-energy-text hud-val-energy'; // selector for tests
  energyText.textContent = '100%';
  energyFill.appendChild(energyText);
  energyTrack.appendChild(energyFill);
  energyContainer.appendChild(energyIcon);
  energyContainer.appendChild(energyTrack);
  statusWidget.appendChild(energyContainer);

  // v7 Status Badges Row: Umur/Tahap + Active Masjid Buff
  const v7BadgesRow = document.createElement('div');
  v7BadgesRow.className = 'hm-v7-badges-row';
  const stageBadge = document.createElement('span');
  stageBadge.className = 'hm-v7-stage-badge hud-val-stage';
  stageBadge.textContent = '17 Thn · SMA';
  const buffBadge = document.createElement('span');
  buffBadge.className = 'hm-v7-buff-badge hud-val-buff hidden';
  buffBadge.textContent = '';
  v7BadgesRow.appendChild(stageBadge);
  v7BadgesRow.appendChild(buffBadge);
  statusWidget.appendChild(v7BadgesRow);

  hudElement.appendChild(statusWidget);

  // ================= 2. MISI AKTIF (TENGAH ATAS) =================
  const missionBadge = document.createElement('div');
  missionBadge.className = 'hud-mission-badge';
  const missionIcon = document.createElement('img');
  missionIcon.className = 'hm-icon-img';
  missionIcon.src = 'assets/icons/icon_misi.png';
  missionIcon.alt = 'Misi';
  const missionTag = document.createElement('span');
  missionTag.className = 'hud-tag tag-mission';
  missionTag.textContent = 'MISI';
  const missionTitle = document.createElement('span');
  missionTitle.className = 'hud-val-mission';
  missionTitle.textContent = '...';
  missionBadge.appendChild(missionIcon);
  missionBadge.appendChild(missionTag);
  missionBadge.appendChild(missionTitle);
  hudElement.appendChild(missionBadge);

  // ================= 3. TOMBOL NAVIGASI & MENU (KANAN ATAS) =================
  const navGroup = document.createElement('div');
  navGroup.className = 'hud-group hud-nav';

  const vehicleBtn = document.createElement('button');
  vehicleBtn.type = 'button';
  vehicleBtn.className = 'lj-btn secondary btn-sm hud-btn hud-btn-vehicle';
  vehicleBtn.appendChild(makeBtnIcon('assets/icons/icon_motor.png'));
  const vLabel = document.createElement('span');
  vLabel.textContent = 'Motor [V]';
  vehicleBtn.appendChild(vLabel);
  if (onToggleVehicle) {
    vehicleBtn.addEventListener('click', onToggleVehicle);
  }

  const cashbookBtn = document.createElement('button');
  cashbookBtn.type = 'button';
  cashbookBtn.className = 'lj-btn secondary btn-sm hud-btn';
  cashbookBtn.appendChild(makeBtnIcon('assets/icons/icon_buku.png'));
  const cbLabel = document.createElement('span');
  cbLabel.textContent = 'Buku Kas';
  cashbookBtn.appendChild(cbLabel);
  cashbookBtn.addEventListener('click', onOpenCashbook);

  const budgetBtn = document.createElement('button');
  budgetBtn.type = 'button';
  budgetBtn.className = 'lj-btn secondary btn-sm hud-btn';
  budgetBtn.appendChild(makeBtnIcon('assets/icons/icon_wallet.png'));
  const bgLabel = document.createElement('span');
  bgLabel.textContent = 'Anggaran';
  budgetBtn.appendChild(bgLabel);
  budgetBtn.addEventListener('click', onOpenBudget);

  const settingsBtn = document.createElement('button');
  settingsBtn.type = 'button';
  settingsBtn.className = 'lj-btn secondary btn-sm hud-btn';
  settingsBtn.appendChild(makeBtnIcon('assets/icons/icon_gamepad.png'));
  const stLabel = document.createElement('span');
  stLabel.textContent = 'Pengaturan';
  settingsBtn.appendChild(stLabel);
  if (onOpenSettings) {
    settingsBtn.addEventListener('click', onOpenSettings);
  }

  const profileBtn = document.createElement('button');
  profileBtn.type = 'button';
  profileBtn.className = 'lj-btn secondary btn-sm hud-btn hud-btn-profile';
  const pfLabel = document.createElement('span');
  pfLabel.textContent = '👤 Status [C]';
  profileBtn.appendChild(pfLabel);
  if (onOpenProfile) {
    profileBtn.addEventListener('click', onOpenProfile);
  }

  const relBtn = document.createElement('button');
  relBtn.type = 'button';
  relBtn.className = 'lj-btn secondary btn-sm hud-btn hud-btn-rel';
  const rlLabel = document.createElement('span');
  rlLabel.textContent = '♥ Relasi [R]';
  relBtn.appendChild(rlLabel);
  if (onOpenRelations) {
    relBtn.addEventListener('click', onOpenRelations);
  }

  navGroup.appendChild(profileBtn);
  navGroup.appendChild(relBtn);
  navGroup.appendChild(vehicleBtn);
  navGroup.appendChild(cashbookBtn);
  navGroup.appendChild(budgetBtn);
  navGroup.appendChild(settingsBtn);
  hudElement.appendChild(navGroup);

  container.appendChild(hudElement);

  const rupiahFormatter = new Intl.NumberFormat('id-ID', {
    style: 'currency',
    currency: 'IDR',
    maximumFractionDigits: 0
  });

  const DAY_NAMES = ['Senin', 'Selasa', 'Rabu', 'Kamis', 'Jumat', 'Sabtu', 'Minggu'];

  function updateUI(state) {
    if (!state) return;

    // Financial updates
    const cash = getCash(state.ledger);
    const savings = getSavings(state.ledger);
    cashVal.textContent = rupiahFormatter.format(cash);
    savingsVal.textContent = rupiahFormatter.format(savings);

    // Fuel bar updates
    const gasPercent = Math.max(0, Math.min(100, Math.round(state.gasoline ?? 100)));
    fuelText.textContent = `${gasPercent}%`;
    fuelFill.style.width = `${gasPercent}%`;
    fuelFill.className = 'hm-fuel-fill';
    if (gasPercent < 30) {
      fuelFill.classList.add('danger');
    } else if (gasPercent < 60) {
      fuelFill.classList.add('warning');
    }

    // Energy bar updates (Rule 74 §2)
    const energyState = state.energy || { current: 100, max: 100 };
    const energyCur = energyState.current ?? 100;
    const energyMax = energyState.max ?? 100;
    const energyPct = energyMax > 0 ? Math.max(0, Math.min(100, Math.round((energyCur / energyMax) * 100))) : 0;
    energyText.textContent = `${energyPct}%`;
    energyFill.style.width = `${energyPct}%`;
    if (energyPct <= 25) {
      energyFill.style.backgroundColor = '#C0654A';
      energyFill.classList.add('danger');
    } else {
      energyFill.style.backgroundColor = '#6F9262';
      energyFill.classList.remove('danger');
    }

    // Time & Calendar updates
    const clock = state.clock || {};
    const day = clock.day || 1;
    const month = clock.month || 1;
    const totalMin = (clock.gameMinutes !== undefined) ? (clock.gameMinutes % 1440) : (clock.timeOfDay ?? (6 * 60));

    const hours = Math.floor(totalMin / 60) % 24;
    const mins = Math.floor(totalMin % 60);
    const hh = String(hours).padStart(2, '0');
    const mm = String(mins).padStart(2, '0');

    const dayName = DAY_NAMES[(day - 1) % 7] || 'Senin';
    dayPill.textContent = dayName.toUpperCase();
    dateText.textContent = `Hari ${day} · Bln ${month}`;
    digitalVal.textContent = `${hh}:${mm}`;

    // Period of day & sky theme (Rule 72 §2: Pagi 06-12, Siang 12-17, Sore 17-19, Malam 19-06)
    let period = 'PAGI';
    let skyClass = 'sky-pagi';
    let markerEmoji = '🌅';

    if (hours >= 6 && hours < 12) {
      period = 'PAGI';
      skyClass = 'sky-pagi';
      markerEmoji = '🌅';
    } else if (hours >= 12 && hours < 17) {
      period = 'SIANG';
      skyClass = 'sky-siang';
      markerEmoji = '☀️';
    } else if (hours >= 17 && hours < 19) {
      period = 'SORE';
      skyClass = 'sky-sore';
      markerEmoji = '🌇';
    } else {
      period = 'MALAM';
      skyClass = 'sky-malam';
      markerEmoji = '🌙';
    }

    periodBadge.textContent = period;
    skyBox.className = `hm-sky-box ${skyClass}`;
    skyMarker.textContent = markerEmoji;

    // Arrow positioning based on time of day (0 to 1440 minutes)
    const progressFraction = Math.max(0, Math.min(1, totalMin / 1440));
    const arrowOffsetPx = Math.round((progressFraction - 0.5) * 28);
    skyArrow.style.transform = `translateX(${arrowOffsetPx}px)`;

    // Active mission title
    const activeM = state.missions?.find(m => !m.completed);
    missionTitle.textContent = activeM ? activeM.title : 'Semua Selesai';

    // v7 Age / Life Stage badge & Active Masjid Buff indicator
    const ls = state.lifeStage || { stage: 'sma', age: 17 };
    const stageShort = ls.stage === 'post_sma'
      ? (ls.pathway === 'kuliah' ? 'Kuliah' : (ls.pathway === 'kerja' ? 'Kerja' : 'Pasca-SMA'))
      : 'SMA';
    stageBadge.textContent = `${ls.age || 17} Thn · ${stageShort}`;
    stageBadge.classList.toggle('post-sma', ls.stage === 'post_sma');

    const bless = state.blessing || {};
    if (bless.statBoostCharges > 0) {
      buffBadge.textContent = `✨ 2× Stat (${bless.statBoostCharges}/3)`;
      buffBadge.classList.remove('hidden');
    } else if (bless.pendingRezeki) {
      buffBadge.textContent = '🤲 Rezeki di Rumah';
      buffBadge.classList.remove('hidden');
    } else {
      buffBadge.classList.add('hidden');
    }

    // Vehicle active button styling (Rule 75 §1)
    if (state.vehicle?.mounted) {
      vehicleBtn.classList.add('active');
      vehicleBtn.style.borderColor = '#D9A441';
      vehicleBtn.style.backgroundColor = '#2A3654';
    } else {
      vehicleBtn.classList.remove('active');
      vehicleBtn.style.borderColor = '';
      vehicleBtn.style.backgroundColor = '';
    }
  }

  // Initial render
  if (store) {
    updateUI(store.getState());
    store.subscribe(updateUI);
  }

  // Typed Domain Event Subscriptions (Rule 78 §4)
  subscribe(DOMAIN_EVENTS.FUEL_CHANGED, (payload) => {
    const gasPercent = Math.max(0, Math.min(100, Math.round(payload.gasoline ?? 100)));
    fuelText.textContent = `${gasPercent}%`;
    fuelFill.style.width = `${gasPercent}%`;
    fuelFill.className = 'hm-fuel-fill';
    if (gasPercent < 30) {
      fuelFill.classList.add('danger');
    } else if (gasPercent < 60) {
      fuelFill.classList.add('warning');
    }
  });

  subscribe(DOMAIN_EVENTS.ENERGY_CHANGED, (payload) => {
    const current = typeof payload === 'number' ? payload : (payload?.current ?? 100);
    const max = (typeof payload === 'object' && payload?.max !== undefined) ? payload.max : 100;
    const energyPct = max > 0 ? Math.max(0, Math.min(100, Math.round((current / max) * 100))) : 0;
    energyText.textContent = `${energyPct}%`;
    energyFill.style.width = `${energyPct}%`;
    if (energyPct <= 25) {
      energyFill.style.backgroundColor = '#C0654A';
      energyFill.classList.add('danger');
    } else {
      energyFill.style.backgroundColor = '#6F9262';
      energyFill.classList.remove('danger');
    }
  });

  subscribe(DOMAIN_EVENTS.CASH_CHANGED, (payload) => {
    if (payload.cash !== undefined) {
      cashVal.textContent = rupiahFormatter.format(payload.cash);
    }
  });

  subscribe(DOMAIN_EVENTS.SAVINGS_CHANGED, (payload) => {
    if (payload.savings !== undefined) {
      savingsVal.textContent = rupiahFormatter.format(payload.savings);
    }
  });

  subscribe(DOMAIN_EVENTS.MISSION_CHANGED, (payload) => {
    const missions = payload.missions || [];
    const activeM = missions.find(m => !m.completed);
    missionTitle.textContent = activeM ? activeM.title : 'Semua Selesai';
  });

  subscribe(DOMAIN_EVENTS.TIME_CHANGED, (payload) => {
    const clock = payload.clock || payload;
    const day = clock.day || 1;
    const month = clock.month || 1;
    const totalMin = (clock.gameMinutes !== undefined) ? (clock.gameMinutes % 1440) : (clock.timeOfDay ?? (6 * 60));
    const hours = Math.floor(totalMin / 60) % 24;
    const mins = Math.floor(totalMin % 60);
    const hh = String(hours).padStart(2, '0');
    const mm = String(mins).padStart(2, '0');
    const dayName = DAY_NAMES[(day - 1) % 7] || 'Senin';
    dayPill.textContent = dayName.toUpperCase();
    dateText.textContent = `Hari ${day} · Bln ${month}`;
    digitalVal.textContent = `${hh}:${mm}`;

    let period = 'PAGI';
    let skyClass = 'sky-pagi';
    let markerEmoji = '🌅';
    if (hours >= 6 && hours < 12) {
      period = 'PAGI'; skyClass = 'sky-pagi'; markerEmoji = '🌅';
    } else if (hours >= 12 && hours < 17) {
      period = 'SIANG'; skyClass = 'sky-siang'; markerEmoji = '☀️';
    } else if (hours >= 17 && hours < 19) {
      period = 'SORE'; skyClass = 'sky-sore'; markerEmoji = '🌇';
    } else {
      period = 'MALAM'; skyClass = 'sky-malam'; markerEmoji = '🌙';
    }
    periodBadge.textContent = period;
    skyBox.className = `hm-sky-box ${skyClass}`;
    skyMarker.textContent = markerEmoji;
    const progressFraction = Math.max(0, Math.min(1, totalMin / 1440));
    const arrowOffsetPx = Math.round((progressFraction - 0.5) * 28);
    skyArrow.style.transform = `translateX(${arrowOffsetPx}px)`;
  });

  return hudElement;
}
