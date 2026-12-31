/**
 * v7_domain_test.mjs — Comprehensive Node.js test suite for Life Journey v7 domain systems.
 * Tests: Ledger new accounts & invariants, CharacterStats & Masjid 2x boost,
 * Affinity Stage 3 default & Item Gifting, Blessing Rezeki/2x/Ketenangan,
 * LifeStage SMA->Post-SMA gate, Housing Kos vs Apartemen, Career eligibility, Schema v4 migration.
 */

import assert from 'node:assert/strict';
import {
  createLedger, addEntry, getCash, getTotalIncome, getTotalExpense,
  getInvestmentBalance, getNetWorth,
  createAllowanceEntry, createRezekiEntry, createSalaryEntry, createRentEntry,
  createTuitionEntry, createSavingsDepositEntry, createExpenseEntry,
  createInvestmentBuyEntry, createInvestmentSellEntry, createInvestmentReturnEntry,
  runInvariants
} from '../src/domain/ledger.js';
import {
  WEATHER_TYPES, getWeatherForDate, getTomorrowForecast, getWeatherActivityBonus
} from '../src/domain/weather.js';
import {
  INVESTMENT_INSTRUMENTS, createInvestmentState, buyInvestment, sellInvestment,
  settleMonthlyInvestments, getTotalPortfolioValue, getUnrealizedGain
} from '../src/domain/investment.js';
import {
  createCharacterStats, applyStatGain, ACTIVITY_STAT_GAINS, getEffectiveMaxEnergy
} from '../src/domain/characterStats.js';
import {
  createInitialAffinity, giveItemToNPC, addAffinityPoints, NPC_REGISTRY,
  FRIENDSHIP_PERKS, getShopDiscountRate, getShopBonusEnergy, getHousingDiscountRate,
  getWorkPayBonusRate, getExtraBlessingCharges, getHomeMealBonusEnergy,
  getGymEnergyDiscount, getCollegeBonusIntel, getMilestoneRewardForStage,
  getActiveFriendshipPerks
} from '../src/domain/affinity.js';
import {
  OUTFIT_CATALOG, createWardrobeState, normalizeWardrobe, equipOutfit,
  setAutoOutfit, applyMapWardrobeContext, getOutfitTextureKey
} from '../src/domain/wardrobe.js';
import { createInventory, addItem } from '../src/domain/inventory.js';
import { ITEMS_MAP } from '../src/domain/itemsCatalog.js';
import { createBlessingState, prayAtMasjid, claimPendingRezeki, consumeWorkBonus, REZEKI_COOLDOWN_DAYS } from '../src/domain/blessing.js';
import { createLifeStageState, canAccessLocation, graduateToPostSMA, buildGraduationClock, checkGraduationEligibility, POST_SMA_GATE_MESSAGE } from '../src/domain/lifeStage.js';
import { getHousingInfo, getPostSmaHousingOptions } from '../src/domain/housing.js';
import { getBestCollegeTier, FULL_TIME_JOBS, meetsRequirements, computeMonthlyBaseSalary, REQUIRED_MONTHLY_SHIFTS } from '../src/domain/career.js';
import { validateSave, migrateSave, SCHEMA_VERSION } from '../src/state/schema.js';
import { getNPCsAtMap, getNpcLocation, formatNpcWhereabouts, NPC_INTRO_GATES, MAP_LABELS, NPC_SCHEDULES } from '../src/domain/npcSchedule.js';
import { STORY_CHAPTERS, HEART_EVENT_BY_NPC, getHeartEventChapterForNpc, markChapterSeen, createStoryState } from '../src/domain/story.js';
import { LIFE_ENDINGS, checkEndingEligibility, evaluateLifeEnding } from '../src/domain/ending.js';
import { getAmbientCitizensAtMap, AMBIENT_CITIZEN_SCHEDULES } from '../src/domain/ambientCitizens.js';
import { NavigationGrid } from '../src/game/navigationGrid.js';
import fs from 'node:fs';
import path from 'node:path';
import { buildSkipTutorialPatch } from '../src/domain/tutorial.js';
import { getSavings } from '../src/domain/ledger.js';
import { canMountVehicle } from '../src/domain/vehicle.js';
import { computePhoneBadges } from '../src/ui/phoneApps/notificationBadges.js';
import { WORLD_AREAS, resolveAreaForMap } from '../src/domain/worldAtlas.js';
import {
  OJEK_FLAT_FARE, OJEK_RIDE_MINUTES, OJEK_DROPOFF_COORDS,
  getOjekAreaContext, canOrderOjek, createOjekExpense, pickOjekDriver
} from '../src/domain/ojekOnline.js';
import {
  CAMPUS_MAJORS, CAMPUS_UKMS, createAcademicsState, enrollUniversity,
  recordAcademicActivity, canTakeUts, canTakeUas, completeUts, completeSemesterUas,
  joinCampusUkm, recordUkmActivity, workOnSkripsi, checkWisudaEligibility, completeWisuda
} from '../src/domain/academics.js';
import { buildCampusPeerDialogue } from '../src/domain/livingWorldDialogues.js';
import {
  EQUIPMENT_CATALOG, BENGKEL_SERVICES, KLINIK_SERVICES,
  createEquipmentState, purchaseEquipment, getMotorFuelEfficiencyMultiplier,
  getEquipmentStatMultipliers, canUseClinicService, applyClinicService, applyBengkelService
} from '../src/domain/equipment.js';
import {
  UMKM_BOOTH_TYPES, createUmkmState, rentUmkmBooth, canRunUmkmDay, runUmkmDailySession
} from '../src/domain/umkm.js';
import {
  DEPOSIT_PLANS, LOAN_PRODUCTS, createBankState, openDeposit, withdrawDeposit,
  takeLoan, repayLoan, settleMonthlyBank, getTotalDepositsValue, getTotalLoanRemaining
} from '../src/domain/bank.js';
import {
  CAREER_RANKS, evaluatePromotionEligibility, promoteCareerRank, getSalaryMultiplierForRank
} from '../src/domain/promotion.js';
import {
  DREAM_HOME_CASH_PRICE, DREAM_HOME_KPR_DP, ROOM_THEMES, createOwnershipState,
  buyDreamHomeCash, buyDreamHomeKpr, payKprInstallment, unlockOrApplyTheme
} from '../src/domain/homeOwnership.js';
import {
  ANNUAL_FESTIVALS, createFestivalState, getActiveFestivalForClock,
  canCelebrateFestival, celebrateFestival
} from '../src/domain/festivals.js';
import { ENDGAME_MISSION_DEFS, syncEndgameMissions } from '../src/domain/endgameMissions.js';
import {
  createEventEngine, pickEvent, consumeEvent, serializeEngine, deserializeEngine
} from '../src/domain/eventEngine.js';
import { evaluateMonth, evaluateBudgetAdherence } from '../src/domain/evaluation.js';
import {
  createClock, advanceTime, getDayOfWeek, getMonthName, getDaysInMonth,
  formatCalendarDate, formatClock, isLocationOpen, isWeekend, getAbsoluteDayKey
} from '../src/domain/clock.js';
import { ACTIVITY_MOMENTS, mapActivityToMomentCategory, pickActivityMoment } from '../src/domain/activityMoments.js';
import { exportSaveCode, importSaveCode } from '../src/state/persistence.js';

let passed = 0;
function test(name, fn) {
  fn();
  passed++;
  console.log(`  PASS: ${name}`);
}

console.log('=== Life Journey v7 Domain Test Suite ===');

test('1. Ledger double-entry invariants with v7 accounts (rezeki, salary, part-time, rent)', () => {
  let l = createLedger();
  l = addEntry(l, createAllowanceEntry(1, 1, 360)).ledger;
  l = addEntry(l, createRezekiEntry(2, 1, 80000)).ledger;
  l = addEntry(l, createSalaryEntry(1, 2, 3200000, 'Gaji Marketing', 480, false)).ledger;
  l = addEntry(l, createSalaryEntry(5, 2, 75000, 'Shift Barista', 900, true)).ledger;
  l = addEntry(l, createRentEntry(1, 2, 1100000, 'Kos Eksklusif AC', 480)).ledger;

  assert.equal(getCash(l), 1000000 + 80000 + 3200000 + 75000 - 1100000);
  assert.equal(getTotalIncome(l), 1000000 + 80000 + 3200000 + 75000);
  assert.equal(getTotalExpense(l), 1100000);
  const inv = runInvariants(l);
  assert.equal(inv.pass, true, inv.failures.join('; '));
});

test('2. CharacterStats multi-stat gains (Perpustakaan > Belajar rumah) & Masjid 2x boost 3 charges', () => {
  assert.ok(ACTIVITY_STAT_GAINS.baca_perpustakaan.kecerdasan > ACTIVITY_STAT_GAINS.belajar_mandiri.kecerdasan);
  assert.ok(ACTIVITY_STAT_GAINS.main_game.kerjaTim > 0 && ACTIVITY_STAT_GAINS.main_game.komunikasi > 0 && ACTIVITY_STAT_GAINS.main_game.kecerdasan > 0);

  let stats = createCharacterStats('olahraga');
  assert.equal(stats.kekuatan, 21);

  let bless = createBlessingState();
  const prayRes = prayAtMasjid(bless, 'boost_kemampuan', 1, 1);
  assert.equal(prayRes.ok, true);
  assert.equal(prayRes.blessing.statBoostCharges, 3);
  bless = prayRes.blessing;

  // Attempt 1 (Gym beban: 6 * 2 = 12)
  let r1 = applyStatGain(stats, ACTIVITY_STAT_GAINS.gym_beban, bless, 0);
  assert.equal(r1.boostedByMasjid, true);
  assert.equal(r1.appliedGains.kekuatan, 12);
  assert.equal(r1.blessingState.statBoostCharges, 2);

  // Attempt 2 & 3
  let r2 = applyStatGain(r1.stats, ACTIVITY_STAT_GAINS.gym_beban, r1.blessingState, 0);
  let r3 = applyStatGain(r2.stats, ACTIVITY_STAT_GAINS.gym_beban, r2.blessingState, 0);
  assert.equal(r3.blessingState.statBoostCharges, 0);

  // Attempt 4 (no longer boosted)
  let r4 = applyStatGain(r3.stats, ACTIVITY_STAT_GAINS.gym_beban, r3.blessingState, 0);
  assert.equal(r4.boostedByMasjid, false);
  assert.equal(r4.appliedGains.kekuatan, 6);
});

test('3. Masjid Rezeki blessing triggers on returning home with realistic v14 Rupiah & weekly cooldown', () => {
  let bless = createBlessingState();
  const p = prayAtMasjid(bless, 'rezeki', { day: 2, month: 1, year: 1 }, 1, { lifeStage: 'sma' });
  assert.equal(p.ok, true);
  assert.equal(p.blessing.pendingRezeki, true);
  // Cannot pray twice same day
  const p2 = prayAtMasjid(p.blessing, 'ketenangan', { day: 2, month: 1, year: 1 }, 1);
  assert.equal(p2.ok, false);

  const claimed = claimPendingRezeki(p.blessing, 0.5);
  assert.equal(claimed.triggered, true);
  assert.ok(claimed.amount >= 30000 && claimed.amount <= 60000, `Expected Rp30rb-Rp60rb, got ${claimed.amount}`);
  assert.equal(claimed.blessing.pendingRezeki, false);

  // Cooldown: Day 4 (2 days later) MUST block Doa Rezeki, Day 9 (7 days later) unlocks!
  const pTooSoon = prayAtMasjid(claimed.blessing, 'rezeki', { day: 4, month: 1, year: 1 }, 1);
  assert.equal(pTooSoon.ok, false);
  const pNextWeek = prayAtMasjid(claimed.blessing, 'rezeki', { day: 2 + REZEKI_COOLDOWN_DAYS, month: 1, year: 1 }, 1, { lifeStage: 'post_sma' });
  assert.equal(pNextWeek.ok, true);
  assert.equal(pNextWeek.blessing.workBonusCharges, 2);
});

test('4. Affinity starts at Stage 3 for all NPCs & Item Gifting works (favorite +30, normal +15)', () => {
  const aff = createInitialAffinity();
  for (const id of Object.keys(NPC_REGISTRY)) {
    assert.equal(aff[id].stage, 3, `${id} should start at Stage 3`);
    assert.equal(aff[id].xp, 30);
  }

  let inv = createInventory();
  inv = addItem(inv, 'coklat_batang', 2).inventory;
  inv = addItem(inv, 'air_mineral', 1).inventory;

  // Favorite item to Budi (+30 XP -> 60 XP)
  const g1 = giveItemToNPC(aff, inv, 'npc_budi', 'coklat_batang', 1, ITEMS_MAP);
  assert.equal(g1.ok, true);
  assert.equal(g1.isFavorite, true);
  assert.equal(g1.xpGained, 30);
  assert.equal(g1.affinity.npc_budi.xp, 60);

  // Daily gift limit to same NPC
  const g2 = giveItemToNPC(g1.affinity, g1.inventory, 'npc_budi', 'coklat_batang', 1, ITEMS_MAP);
  assert.equal(g2.ok, false);

  // Normal item to Budi on next day (+15 XP)
  const g3 = giveItemToNPC(g1.affinity, g1.inventory, 'npc_budi', 'air_mineral', 2, ITEMS_MAP);
  assert.equal(g3.ok, true);
  assert.equal(g3.isFavorite, false);
  assert.equal(g3.xpGained, 15);
});

test('5. Life Stage Gate blocks Post-SMA buildings during SMA and unlocks after graduation', () => {
  const smaState = { lifeStage: createLifeStageState() };
  assert.equal(smaState.lifeStage.age, 17);
  assert.equal(canAccessLocation(smaState, 'masjid').allowed, true);
  assert.equal(canAccessLocation(smaState, 'gym').allowed, true);

  const gateKampus = canAccessLocation(smaState, 'kampus');
  assert.equal(gateKampus.allowed, false);
  assert.equal(gateKampus.reason, POST_SMA_GATE_MESSAGE);

  const grad = graduateToPostSMA(smaState.lifeStage, createCharacterStats('membaca'), { day: 15, month: 2 });
  assert.equal(grad.stage, 'post_sma');
  assert.equal(grad.age, 18);
  assert.equal(canAccessLocation({ lifeStage: grad }, 'kampus').allowed, true);
  assert.equal(canAccessLocation({ lifeStage: grad }, 'apartemen').allowed, true);
});

test('6. Housing Kos vs Apartemen & Career Stat Gating', () => {
  const opts = getPostSmaHousingOptions();
  assert.equal(opts.length, 3);
  const kos = getHousingInfo('kos_sederhana');
  const apt = getHousingInfo('apartemen_studio');
  assert.ok(apt.monthlyRent > kos.monthlyRent);
  assert.ok(apt.statBonusRate > kos.statBonusRate);
  assert.ok(getEffectiveMaxEnergy({ kekuatan: 50 }, 'apartemen_studio') > getEffectiveMaxEnergy({ kekuatan: 15 }, 'kos_sederhana'));

  const smartStats = { kekuatan: 20, kecerdasan: 60, komunikasi: 40, kerjaTim: 30, penampilan: 35, finansial: 45 };
  assert.equal(getBestCollegeTier(smartStats).id, 'beasiswa_penuh');
  const analis = FULL_TIME_JOBS.find(j => j.id === 'kerja_analis');
  assert.equal(meetsRequirements(smartStats, analis.requirements).met, true);
});

test('7. Schema v3 -> v4 migration preserves data & enforces fixed Ayah/Ibu names', () => {
  const legacyV3 = {
    schemaVersion: 3,
    character: { name: 'Raka', gender: 'm', fatherName: 'Pak Custom', motherName: 'Bu Custom' },
    ledger: createLedger(),
    clock: { day: 5, month: 1, timeOfDay: 480 }
  };
  const v = validateSave(legacyV3);
  assert.equal(v.valid, true, v.errors.join('; '));
  const migrated = migrateSave(legacyV3);
  assert.equal(migrated.schemaVersion, SCHEMA_VERSION);
  assert.equal(migrated.character.fatherName, 'Ayah');
  assert.equal(migrated.character.motherName, 'Ibu');
  assert.equal(migrated.lifeStage.age, 17);
  assert.equal(migrated.affinity.npc_budi.stage, 3);
  assert.equal(migrated.stats.kecerdasan, 15);
});

test('8. NPC Schedule Engine guarantees ZERO duplicate NPCs across all 14 maps for all 7 days x 1440 minutes', () => {
  const allMaps = Object.keys(MAP_LABELS);
  // Exhaustive check across 7 days (Senin-Minggu) every 5 minutes (2016 timepoints)
  for (let day = 1; day <= 7; day++) {
    for (let min = 0; min < 1440; min += 5) {
      const seen = new Map();
      for (const mapId of allMaps) {
        const list = getNPCsAtMap(mapId, { day, timeOfDay: min });
        for (const npc of list) {
          assert.equal(
            seen.has(npc.id),
            false,
            `DUPLICATE NPC ${npc.id} at Day ${day} ${Math.floor(min/60)}:${min%60} on BOTH ${seen.get(npc.id)} and ${mapId}!`
          );
          seen.set(npc.id, mapId);
        }
      }
    }
  }

  // Specific realistic checks: Budi & Rani on Monday morning (09:00) MUST be at school, NOT town_hub!
  assert.equal(getNpcLocation('npc_budi', { day: 1, timeOfDay: 9 * 60 }).mapId, 'school');
  assert.equal(getNpcLocation('npc_rani', { day: 1, timeOfDay: 9 * 60 }).mapId, 'school');
  const hubMorning = getNPCsAtMap('town_hub', { day: 1, timeOfDay: 9 * 60 }).map(n => n.id);
  assert.equal(hubMorning.includes('npc_budi'), false);
  assert.equal(hubMorning.includes('npc_rani'), false);

  // After school (15:00) -> town_hub; Evening (18:00) -> game_center
  assert.equal(getNpcLocation('npc_budi', { day: 1, timeOfDay: 15 * 60 }).mapId, 'town_hub');
  assert.equal(getNpcLocation('npc_budi', { day: 1, timeOfDay: 18 * 60 }).mapId, 'game_center');
  assert.equal(getNpcLocation('npc_rani', { day: 1, timeOfDay: 18 * 60 }).mapId, 'game_center');
  // Ayah at work on Monday 10:00 -> kantor (not home!)
  assert.equal(getNpcLocation('npc_ayah', { day: 1, timeOfDay: 10 * 60 }).mapId, 'kantor');
  assert.equal(getNpcLocation('npc_ayah', { day: 1, timeOfDay: 19 * 60 }).mapId, 'home');
  // v9.5 3 New Pusat Kota NPCs (Bu Ratna, Pak Hendra, Kak Nadia)
  assert.equal(getNpcLocation('npc_bu_ratna', { day: 1, timeOfDay: 9 * 60 }).mapId, 'hunian_kos');
  assert.equal(getNpcLocation('npc_bu_ratna', { day: 1, timeOfDay: 18 * 60 }).mapId, 'apartemen');
  assert.equal(getNpcLocation('npc_pak_hendra', { day: 1, timeOfDay: 10 * 60 }).mapId, 'kantor');
  assert.equal(getNpcLocation('npc_kak_nadia', { day: 1, timeOfDay: 10 * 60 }).mapId, 'kampus');
  assert.equal(Object.keys(NPC_SCHEDULES).length, 18);
});

test('9. Skip All Tutorial produces clean ready-to-play state & WorldAtlas covers both districts', () => {
  const initState = {
    ledger: createLedger(),
    stats: createCharacterStats('akademik'),
    flags: {},
    budget: {},
    gasoline: 60,
    energy: { current: 80, max: 100 },
    clock: { day: 1, month: 1, timeOfDay: 360, paused: true },
    missions: [
      { id: 'M1', title: 'Terima Uang Saku', completed: false },
      { id: 'M2', title: 'Susun Anggaran', completed: false },
      { id: 'M3', title: 'Isi Bensin', completed: false },
      { id: 'M4', title: 'Tabung Minimal Rp100k', completed: false }
    ],
    tutorial: { active: true, completed: false, stepIndex: 0, pausedClock: true },
    housing: { currentId: 'rumah_ortu' },
    story: { seenChapters: [], unlockedGallery: [] }
  };
  const patch = buildSkipTutorialPatch(initState);
  assert.equal(patch.tutorial.completed, true);
  assert.equal(patch.tutorial.active, false);
  assert.equal(patch.clock.paused, false);
  assert.equal(getCash(patch.ledger), 850000);
  assert.equal(getSavings(patch.ledger), 150000);
  assert.equal(runInvariants(patch.ledger).pass, true);
  assert.equal(patch.flags.received_allowance_month1, true);
  assert.ok(patch.budget.tabungan >= 100000);
  assert.equal(patch.missions.find(m => m.id === 'M1').completed, true);
  assert.equal(patch.missions.find(m => m.id === 'M2').completed, true);
  assert.equal(patch.missions.find(m => m.id === 'M4').completed, true);
  assert.equal(patch.missions.find(m => m.id === 'M3').completed, false);
  assert.ok(patch.gasoline >= 85);
  assert.ok(WORLD_AREAS.town_hub.buildings.length >= 9);
  assert.ok(WORLD_AREAS.kota_pusat.buildings.length >= 10);
  assert.ok(WORLD_AREAS.distrik_kampus.buildings.length >= 9);
  assert.equal(resolveAreaForMap('kampus'), 'distrik_kampus');
  assert.equal(resolveAreaForMap('kantor'), 'kota_pusat');
  assert.equal(resolveAreaForMap('school'), 'town_hub');
});

test('10. Ojek Online flat Rp7.000 fare works indoors & outdoors strictly within active district', () => {
  assert.equal(OJEK_FLAT_FARE, 7000);
  assert.equal(OJEK_RIDE_MINUTES, 8);

  // Indoor pickup from `home` -> resolves to Kawasan Awal (`town_hub`)
  const ctxHome = getOjekAreaContext('home');
  assert.equal(ctxHome.areaId, 'town_hub');
  assert.equal(ctxHome.isIndoor, true);
  assert.ok(ctxHome.destinations.length >= 9);
  assert.equal(ctxHome.destinations.find(d => d.id === 'home').isCurrentBuilding, true);

  let l = createLedger();
  l = addEntry(l, createAllowanceEntry(1, 1, 480)).ledger; // Rp1.000.000
  const stHome = { currentMap: 'home', ledger: l, clock: { day: 1, month: 1, timeOfDay: 480 } };

  // Ordering to SMA Negeri 1 from inside Rumah -> allowed!
  const okSchool = canOrderOjek(stHome, 'school');
  assert.equal(okSchool.ok, true);
  assert.equal(okSchool.fare, 7000);
  assert.ok(Array.isArray(okSchool.destination.dropOff));

  // Ordering to same building you're already inside (`home`) -> blocked cleanly
  assert.equal(canOrderOjek(stHome, 'home').ok, false);

  // Cross-district order (`kampus` while in `home`/Kawasan Awal) -> blocked cleanly
  assert.equal(canOrderOjek(stHome, 'kampus').ok, false);

  // Ordering inside `kantor` -> resolves to Pusat Kota (`kota_pusat`)
  const stKantor = { currentMap: 'kantor', ledger: l, clock: { day: 1, month: 1, timeOfDay: 600 } };
  const okApartemen = canOrderOjek(stKantor, 'apartemen');
  assert.equal(okApartemen.ok, true);
  assert.equal(okApartemen.fare, 7000);
  assert.equal(okApartemen.destination.areaId, 'kota_pusat');
  assert.equal(canOrderOjek(stKantor, 'school').ok, false);

  // Ordering inside `kampus` -> resolves to Distrik Kampus (`distrik_kampus`)
  const stKampus = { currentMap: 'kampus', ledger: l, clock: { day: 1, month: 1, timeOfDay: 600 } };
  const okGate = canOrderOjek(stKampus, 'gerbang_unibarox');
  assert.equal(okGate.ok, true);
  assert.equal(okGate.destination.areaId, 'distrik_kampus');
  assert.equal(canOrderOjek(stKampus, 'apartemen').ok, false);

  // Deduct flat Rp7.000 fare in double-entry ledger & verify invariants
  const exp = createOjekExpense(stHome.clock, okSchool.destination.name);
  const res = addEntry(l, exp);
  assert.equal(res.ok, true);
  assert.equal(getCash(res.ledger), 1000000 - 7000);
  assert.equal(runInvariants(res.ledger).pass, true);

  // Insufficient cash check (< Rp7.000)
  const stBroke = { currentMap: 'town_hub', ledger: createLedger(), clock: { day: 1, month: 1, timeOfDay: 480 } };
  assert.equal(canOrderOjek(stBroke, 'gym').ok, false);

  // Driver picker works cleanly
  const drv = pickOjekDriver(stHome.clock, 'school');
  assert.ok(drv.name && drv.plate);
});

test('11. First-encounter NPC visibility gates & all 5 building intro story JSONs + M/F CGs', () => {
  // Before entering School (`seenChapters: []`), Budi & Rani MUST NOT spawn on town_hub or game_center
  const morningStreet = { day: 1, timeOfDay: 390 }; // 06:30 weekday (Budi/Rani walking to school)
  const eveningArcade = { day: 1, timeOfDay: 1080 }; // 18:00 weekday (Budi/Rani at Game Center)
  assert.equal(getNpcLocation('npc_budi', morningStreet, { seenChapters: [] }), null);
  assert.equal(getNpcLocation('npc_rani', morningStreet, { seenChapters: [] }), null);
  assert.equal(getNpcLocation('npc_budi', eveningArcade, { seenChapters: [] }), null);
  assert.equal(getNpcLocation('npc_rani', eveningArcade, { seenChapters: [] }), null);
  assert.ok(formatNpcWhereabouts('npc_budi', morningStreet, { seenChapters: [] }).includes('SMA Negeri 1'));

  // Inside School at 09:00, Budi & Rani ARE present for the intro!
  const schoolMorning = { day: 1, timeOfDay: 540 };
  assert.equal(getNpcLocation('npc_budi', schoolMorning, { seenChapters: [] })?.mapId, 'school');
  assert.equal(getNpcLocation('npc_rani', schoolMorning, { seenChapters: [] })?.mapId, 'school');

  // After ch1_sekolah is seen, Budi & Rani unlock normally on town_hub & game_center!
  assert.equal(getNpcLocation('npc_budi', morningStreet, { seenChapters: ['ch1_sekolah'] })?.mapId, 'town_hub');
  assert.equal(getNpcLocation('npc_rani', eveningArcade, { seenChapters: ['ch1_sekolah'] })?.mapId, 'game_center');

  // All 5 building intro story JSONs exist and define stat completionRewards; active genuine AI CGs exist on disk
  const required = ['ch_intro_minimarket', 'ch_intro_kosmetik', 'ch_intro_spbu', 'ch_intro_gym', 'ch_intro_arcade'];
  for (const cid of required) {
    const meta = STORY_CHAPTERS.find(c => c.id === cid);
    assert.ok(meta, `Missing STORY_CHAPTERS entry: ${cid}`);
    const jPath = path.resolve('game', meta.file);
    const data = JSON.parse(fs.readFileSync(jPath, 'utf8'));
    assert.ok(data.completionRewards?.stats && Object.keys(data.completionRewards.stats).length >= 2, `Missing stat rewards in ${cid}`);
  }
  for (const cg of [
    'intro_minimarket_m.webp', 'intro_minimarket_f.webp',
    'intro_spbu_m.webp', 'intro_spbu_f.webp',
    'intro_kosmetik_m.webp', 'intro_kosmetik_f.webp',
    'intro_gym_m.webp', 'intro_gym_f.webp',
    'intro_arcade_m.webp', 'intro_arcade_f.webp'
  ]) {
    assert.ok(fs.existsSync(path.resolve('game/assets/stories', cg)), `Missing genuine AI CG: ${cg}`);
  }
});

test('12. Ambient citizens appear across Kampung Halaman, Pusat Kota & Universitas Barox by schedule (decorative only, zero dupes)', () => {
  assert.equal(AMBIENT_CITIZEN_SCHEDULES.length, 31);
  // Masjid during Dzuhur (12:30 = 750) should have praying jamaah (bapak peci, ibu mukena, pemuda koko)
  const masjidDzuhur = getAmbientCitizensAtMap('masjid', { timeOfDay: 750 });
  assert.equal(masjidDzuhur.length, 3);
  assert.ok(masjidDzuhur.every(c => c.decorative === true));
  // Masjid at 09:00 (non-prayer hour) should be empty of jamaah
  assert.equal(getAmbientCitizensAtMap('masjid', { timeOfDay: 540 }).length, 0);
  // Gym at 08:00 (480) has gym-goers
  assert.ok(getAmbientCitizensAtMap('gym', { timeOfDay: 480 }).length >= 2);
  // Mini Mart at 17:00 (1020) has shoppers
  assert.ok(getAmbientCitizensAtMap('minimarket', { timeOfDay: 1020 }).length >= 1);
  // Pusat Kota & Universitas Barox daytime (12:30 = 750) have vibrant diverse ambient citizens!
  assert.ok(getAmbientCitizensAtMap('kota_pusat', { timeOfDay: 750 }).length >= 3);
  assert.ok(getAmbientCitizensAtMap('distrik_kampus', { timeOfDay: 750 }).length >= 2);
  // Zero duplicate citizen across ALL 13 scheduled maps at any minute of the day
  const maps = [
    'town_hub', 'kota_pusat', 'distrik_kampus', 'masjid', 'minimarket', 'gym', 'toko_kosmetik',
    'spbu', 'game_center', 'kampus', 'kantor', 'hunian_kos', 'apartemen'
  ];
  for (let m = 0; m < 1440; m += 15) {
    const seen = new Set();
    for (const mid of maps) {
      for (const c of getAmbientCitizensAtMap(mid, { timeOfDay: m })) {
        assert.ok(!seen.has(c.id), `Duplicate ambient citizen ${c.id} at minute ${m}`);
        seen.add(c.id);
      }
    }
  }
});

test('13. Audio soundtrack config is active and all 21 BGM + 10 SFX MP3 files exist on disk', () => {
  const cfg = JSON.parse(fs.readFileSync(path.resolve('game/data/audio.config.json'), 'utf8'));
  assert.equal(cfg.hasAudioFiles, true);
  const trackEntries = Object.entries(cfg.tracks || {});
  const sfxEntries = Object.entries(cfg.sfx || {});
  assert.equal(trackEntries.length, 25);
  assert.equal(sfxEntries.length, 10);
  for (const [id, def] of [...trackEntries, ...sfxEntries]) {
    const fp = path.resolve('game', def.file);
    assert.ok(fs.existsSync(fp), `Missing audio file for ${id}: ${fp}`);
    assert.ok(fs.statSync(fp).size > 1000, `Audio file too small for ${id}`);
  }
});

test('14. v12.11 100% Unified Anime Chibi Pixel Cast (Player 6x4, Rider 3x2 64x64, ALL 40 NPCs 6-frame 288x64)', () => {
  const readPngSize = (rel) => {
    const buf = fs.readFileSync(path.resolve('game', rel));
    assert.equal(buf.toString('ascii', 1, 4), 'PNG', `Not a valid PNG: ${rel}`);
    return { w: buf.readUInt32BE(16), h: buf.readUInt32BE(20) };
  };
  for (const rel of ['assets/characters/char_player_m_casual.png', 'assets/characters/char_player_f_casual.png']) {
    const s = readPngSize(rel);
    assert.deepEqual(s, { w: 288, h: 256 }, `Expected 288x256 (6x4 48x64) for ${rel}, got ${s.w}x${s.h}`);
  }
  for (const rel of ['assets/characters/char_rider_m.png', 'assets/characters/char_rider_f.png']) {
    const s = readPngSize(rel);
    assert.deepEqual(s, { w: 192, h: 128 }, `Expected 192x128 (3x2 64x64) for ${rel}, got ${s.w}x${s.h}`);
  }
  const allChibi6NpcIds = [
    'npc_ibu', 'npc_ayah', 'npc_budi', 'npc_budi_v6', 'npc_siti', 'npc_penjual_kantin',
    'npc_kasir_minimarket', 'npc_penjaga_kosmetik', 'npc_petugas_spbu', 'npc_penjaga_game', 'npc_pak_anto',
    'npc_coach_tegar', 'npc_ustadz_farhan', 'npc_bu_ratna', 'npc_pak_hendra', 'npc_kak_nadia',
    'npc_siswa_1', 'npc_siswa_2', 'npc_siswa_3', 'npc_siswa_4', 'npc_siswa_5', 'npc_siswa_6',
    'npc_warga_bapak_peci', 'npc_warga_ibu_mukena', 'npc_warga_pemuda_koko',
    'npc_warga_ibu_belanja', 'npc_warga_bapak_belanja', 'npc_warga_gym_pria',
    'npc_warga_gym_wanita', 'npc_warga_remaja_gamer', 'npc_warga_mahasiswi', 'npc_warga_pekerja',
    'npc_warga_pemuda_trendy', 'npc_warga_hijab_pastel', 'npc_warga_anak_kampung', 'npc_warga_cewek_sporty',
    'npc_warga_nenek', 'npc_warga_ojol', 'npc_warga_musisi_indie', 'npc_warga_wanita_karier',
  ];
  for (const id of allChibi6NpcIds) {
    const s = readPngSize(`assets/npcs/${id}.png`);
    assert.deepEqual(s, { w: 288, h: 64 }, `Expected 288x64 (6x1 48x64 chibi) for ${id}, got ${s.w}x${s.h}`);
  }
});

test('15. v9.3 Housing bonus rounding (+10%/+15% boosts small stats) & complete activity stat coverage', () => {
  const base = createCharacterStats();
  // Belajar mandiri (+2) with Apartemen +15% MUST yield +3 (not rounded back to 2!)
  const rApt = applyStatGain(base, ACTIVITY_STAT_GAINS.belajar_mandiri, null, 0.15);
  assert.equal(rApt.appliedGains.kecerdasan, 3);
  const rKos = applyStatGain(base, ACTIVITY_STAT_GAINS.belajar_mandiri, null, 0.10);
  assert.equal(rKos.appliedGains.kecerdasan, 3);
  // Newly wired activities all grant positive stats
  for (const act of ['baca_perpus', 'konsultasi_skincare', 'tester_skincare', 'claw_machine', 'nonton_turnamen', 'isi_angin', 'pompa_angin_ban', 'fotokopi']) {
    assert.ok(ACTIVITY_STAT_GAINS[act] && Object.keys(ACTIVITY_STAT_GAINS[act]).length > 0, `Missing stat gain for ${act}`);
  }
});

test('16. v9.3 Ledger tuition, savings minuteOfDay safety & legacy category aliases', () => {
  let l = createLedger();
  l = addEntry(l, createAllowanceEntry(1, 1, 360)).ledger;
  const dep = createSavingsDepositEntry(1, 1, 150000, 480, 'Tabungan awal');
  assert.equal(typeof dep.minuteOfDay, 'number');
  assert.equal(dep.minuteOfDay, 480);
  assert.equal(dep.description, 'Tabungan awal');
  l = addEntry(l, dep).ledger;
  const tut = createTuitionEntry(1, 2, 350000, 'Beasiswa Parsial', 360);
  l = addEntry(l, tut).ledger;
  const expTr = createExpenseEntry(2, 1, 'BEBAN_TRANSPORT', 3000, 'Bus test', 480);
  assert.equal(expTr.lines[0].accountId, 'BEBAN_TRANSPORTASI');
  const expPr = createExpenseEntry(2, 1, 'BEBAN_PRIBADI', 25000, 'Skincare test', 480);
  assert.equal(expPr.lines[0].accountId, 'BEBAN_PERAWATAN_DIRI');
  l = addEntry(l, expTr).ledger;
  l = addEntry(l, expPr).ledger;
  assert.equal(runInvariants(l).pass, true);
});

test('17. v9.3 Critical Web+Android regressions stay permanently fixed (expressions WebP, zero alert/confirm, no free gas on sleep, all 4+4 jobs)', () => {
  const dlgSrc = fs.readFileSync(path.resolve('game/src/ui/dialogueBox.js'), 'utf8');
  assert.ok(dlgSrc.includes('\\.(png|webp)$'), 'dialogueBox.js must match both .png and .webp portraits');
  for (const uiFile of ['game/src/ui/shopPanel.js', 'game/src/ui/itemActionPopup.js', 'game/src/ui/settings.js']) {
    const code = fs.readFileSync(path.resolve(uiFile), 'utf8').replace(/\/\/.*$/gm, '');
    assert.equal(/\b(?:window\.)?(?:alert|confirm)\s*\(/.test(code), false, `Native alert/confirm found in ${uiFile}`);
  }
  const worldSrc = fs.readFileSync(path.resolve('game/src/game/scenes/World.js'), 'utf8');
  assert.equal(worldSrc.includes('gasoline: 100,\n              energy:'), false, 'Sleep must NOT refill gasoline to 100!');
  assert.ok(worldSrc.includes('_handleClockEvents'), 'World.js must process monthChanged/yearChanged clock events');
  const phoneSrc = fs.readFileSync(path.resolve('game/src/ui/smartphoneMenu.js'), 'utf8');
  assert.equal(phoneSrc.includes('FULL_TIME_JOBS.slice(0, 3)'), false, 'Must NOT slice off Analis Keuangan Junior!');
  assert.ok(fs.existsSync(path.resolve('game/vercel.json')), 'vercel.json must exist for static Vercel deploy');
  assert.ok(!fs.existsSync(path.resolve('game/serve.py')), 'serve.py must not sit in game root');
});

test('18. v9.5 Financial Event Engine (E01-E11) & Monthly Evaluation Report Card', () => {
  const eventsData = JSON.parse(fs.readFileSync(path.resolve('game/data/events.phase1.json'), 'utf8'));
  assert.equal(eventsData.events.length, 11);

  let engine = createEventEngine(eventsData, 12345);
  const picked = pickEvent(engine, { cash: 500000, gasoline: 15 }, 10, 1);
  assert.ok(picked && picked.id && Array.isArray(picked.choices), 'Should pick an eligible financial dilemma');
  engine = consumeEvent(engine, 'E02');
  const saved = serializeEngine(engine);
  const restored = deserializeEngine(eventsData, saved);
  assert.ok(restored.consumed.has('E02'), 'Consumed non-repeatable event must survive serialize/deserialize');

  // Monthly evaluation report card accuracy
  let l = createLedger();
  l = addEntry(l, createAllowanceEntry(1, 1, 480)).ledger;
  l = addEntry(l, createExpenseEntry(2, 1, 'jajan', 50000, 'Jajan', 600)).ledger;
  l = addEntry(l, createExpenseEntry(3, 1, 'transportasi', 30000, 'Bensin', 700)).ledger;
  l = addEntry(l, createSavingsDepositEntry(4, 1, 200000, 800)).ledger;
  const rep = evaluateMonth(l, 1);
  assert.equal(rep.income, 1000000);
  assert.equal(rep.expense, 80000);
  assert.equal(rep.netSaved, 920000);
});

test('19. v9.5 Offline Save Export/Import Code round-trip & tamper protection', () => {
  const mem = new Map();
  const prevLS = globalThis.localStorage;
  globalThis.localStorage = {
    getItem: (k) => (mem.has(k) ? mem.get(k) : null),
    setItem: (k, v) => mem.set(k, String(v)),
    removeItem: (k) => mem.delete(k)
  };
  try {
    let l = createLedger();
    l = addEntry(l, createAllowanceEntry(1, 1, 480)).ledger;
    const sample = {
      schemaVersion: SCHEMA_VERSION,
      character: { name: 'Alya', gender: 'f', fatherName: 'Ayah', motherName: 'Ibu' },
      playerName: 'Alya',
      gender: 'f',
      ledger: l,
      clock: { day: 12, month: 2, year: 1, timeOfDay: 600 },
      stats: createCharacterStats('membaca'),
      eventsResolved: 4
    };
    const exp = exportSaveCode(sample);
    assert.equal(exp.success, true);
    assert.ok(exp.code.startsWith('LJ95:'));

    const imp = importSaveCode(exp.code);
    assert.equal(imp.success, true, imp.error || '');
    assert.equal(imp.state.character.name, 'Alya');
    assert.equal(imp.state.character.gender, 'f');
    assert.equal(getCash(imp.state.ledger), 1000000);
    assert.equal(imp.state.eventsResolved, 4);

    // Reject corrupt / tampered codes cleanly
    assert.equal(importSaveCode('').success, false);
    assert.equal(importSaveCode('LJ95:!!!NOT_BASE64!!!').success, false);
    assert.equal(importSaveCode('{"__proto__":{"polluted":true},"schemaVersion":4}').success, false);
  } finally {
    if (prevLS === undefined) delete globalThis.localStorage;
    else globalThis.localStorage = prevLS;
  }
});

test('20. v9.5 All 12 interiors upgraded with brightTheme/lights & all 15 NPCs have portraits + 5 expressions', () => {
  const interiors = [
    'home', 'school', 'minimarket', 'toko_kosmetik', 'spbu', 'game_center',
    'gym', 'masjid', 'hunian_kos', 'apartemen', 'kampus', 'kantor'
  ];
  for (const id of interiors) {
    const m = JSON.parse(fs.readFileSync(path.resolve(`game/data/maps/${id}.layout.json`), 'utf8'));
    assert.equal(m.interiorTheme?.brightInterior, true, `${id} missing brightInterior theme`);
    assert.ok(Array.isArray(m.indoorLights) && m.indoorLights.length >= 3, `${id} needs >= 3 indoorLights`);
  }
  for (const postId of ['hunian_kos', 'apartemen', 'kampus', 'kantor']) {
    const m = JSON.parse(fs.readFileSync(path.resolve(`game/data/maps/${postId}.layout.json`), 'utf8'));
    assert.ok(m.furniture.length >= 18, `${postId} should have >= 18 rich furniture props, got ${m.furniture.length}`);
  }

  // All 18 canonical NPCs have base portrait .webp + 5 expressions .webp = 90 expression files!
  const npcs = Object.values(NPC_REGISTRY);
  assert.equal(npcs.length, 18);
  const exprs = ['neutral', 'happy', 'proud', 'surprised', 'thinking'];
  for (const npc of npcs) {
    assert.ok(fs.existsSync(path.resolve('game', npc.portrait)), `Missing portrait: ${npc.portrait}`);
    const base = path.basename(npc.portrait, '.webp').replace(/^portrait_/, '');
    for (const ex of exprs) {
      const exPath = path.resolve('game/assets/portraits/expressions', `${base}_${ex}.webp`);
      assert.ok(fs.existsSync(exPath), `Missing expression: ${base}_${ex}.webp`);
    }
  }
  // Confirm legacy dead files removed
  for (const dead of ['game/src/ui/statusPanel.js', 'game/src/ui/cashbook.js', 'game/src/ui/budgetPanel.js', 'game/data/dialogues/ayah.json']) {
    assert.ok(!fs.existsSync(path.resolve(dead)), `Dead legacy file should be deleted: ${dead}`);
  }
});

test('21. v10.0 All 20 story chapters (Bab 0–5, Intros, Heart Events, 3 Endings) & M/F CGs exist and are valid', () => {
  assert.equal(STORY_CHAPTERS.length, 34);
  for (const meta of STORY_CHAPTERS) {
    const jp = path.resolve('game', meta.file);
    assert.ok(fs.existsSync(jp), `Missing story JSON: ${meta.file}`);
    const data = JSON.parse(fs.readFileSync(jp, 'utf8'));
    assert.equal(data.id, meta.id, `Mismatched id in ${meta.file}`);
    assert.ok(Array.isArray(data.beats) && data.beats.length >= 4, `Chapter ${meta.id} needs >= 4 beats`);
    // Verify thumbnail & every beat image for both Male & Female
    for (const g of ['m', 'f']) {
      const thumb = meta.thumbnail.replace(/{gender}/g, g);
      assert.ok(fs.existsSync(path.resolve('game', thumb)), `Missing gallery thumbnail: ${thumb}`);
      for (const beat of data.beats) {
        if (beat.image) {
          const img = beat.image.replace(/{gender}/g, g);
          assert.ok(fs.existsSync(path.resolve('game', img)), `Missing beat CG (${meta.id}/${beat.id}): ${img}`);
        }
      }
    }
  }
});

test('22. v10.0 Life Ending Evaluator routes all 3 Endings, Special Titles & Ranks accurately', () => {
  assert.equal(Object.keys(LIFE_ENDINGS).length, 3);
  let richLedger = createLedger();
  richLedger = addEntry(richLedger, createAllowanceEntry(1, 1, 360, 1000000)).ledger;
  richLedger = addEntry(richLedger, createSalaryEntry(1, 3, 2500000, 'Gaji', 480, false)).ledger;
  richLedger = addEntry(richLedger, createSavingsDepositEntry(2, 3, 1200000, 500)).ledger;

  // Ending I: Sarjana Mandiri Berprestasi
  const academicState = {
    lifeStage: { stage: 'post_sma', age: 18, pathway: 'kuliah' },
    clock: { day: 1, month: 3 },
    ledger: richLedger,
    stats: { kekuatan: 25, kecerdasan: 62, komunikasi: 45, kerjaTim: 35, penampilan: 30, finansial: 50 },
    housing: { currentHousingId: 'kos_eksklusif', rentOverdue: false },
    career: { collegeTierId: 'beasiswa_penuh', jobId: null, shiftsCompleted: 2 },
    flags: { helped_family_motor: true, fomo_choice: 'negotiate' },
    eventsResolved: 5
  };
  assert.equal(checkEndingEligibility(academicState).eligible, true);
  const res1 = evaluateLifeEnding(academicState);
  assert.equal(res1.ending.id, 'ending_sarjana');
  assert.ok(res1.titles.some(t => t.includes('Pahlawan Keluarga')));
  assert.ok(res1.titles.some(t => t.includes('Negosiator Anti-FOMO')));
  assert.ok(['S', 'A'].includes(res1.rank));

  // Ending II: Profesional Muda Merdeka Finansial
  const proState = {
    lifeStage: { stage: 'post_sma', age: 18, pathway: 'kerja' },
    clock: { day: 1, month: 3 },
    ledger: richLedger,
    stats: { kekuatan: 35, kecerdasan: 42, komunikasi: 50, kerjaTim: 45, penampilan: 40, finansial: 55 },
    housing: { currentHousingId: 'apartemen_studio', rentOverdue: false },
    career: { collegeTierId: null, jobId: 'kerja_analis', shiftsCompleted: 6 },
    flags: { fomo_choice: 'save' },
    eventsResolved: 4
  };
  const res2 = evaluateLifeEnding(proState);
  assert.equal(res2.ending.id, 'ending_profesional');
  assert.ok(res2.titles.some(t => t.includes('Apartemen Studio')));

  // Ending III: Pejuang Mandiri & Sahabat Kota Harmoni
  const pejuangState = {
    lifeStage: { stage: 'post_sma', age: 18, pathway: null },
    clock: { day: 1, month: 3 },
    ledger: createLedger(),
    stats: createCharacterStats('olahraga'),
    housing: { currentHousingId: 'kos_sederhana', rentOverdue: false },
    career: { collegeTierId: null, jobId: null, partTimeJobId: 'sambilan_barista', shiftsCompleted: 4 },
    flags: {}
  };
  const res3 = evaluateLifeEnding(pejuangState);
  assert.equal(res3.ending.id, 'ending_pejuang');
});

test('23. v10.0 Heart Events Stage 5 registry, Graduation pacing & Ending persistence in story.js', () => {
  assert.equal(Object.keys(HEART_EVENT_BY_NPC).length, 18); // 100% ALL 18 canonical NPCs!
  assert.equal(getHeartEventChapterForNpc('npc_budi').id, 'heart_budi_s5');
  assert.equal(getHeartEventChapterForNpc('npc_ayah').id, 'heart_keluarga_s5');

  // Realistic v14.0 SMA Graduation pacing: Day 2 & Day 10 Month 1 blocked; Month 2 + avgStat>=26 (or Day 15 Month 2) unlocked!
  const earlySma = { lifeStage: createLifeStageState(), clock: { day: 2, month: 1, year: 1 }, stats: createCharacterStats() };
  assert.equal(checkGraduationEligibility(earlySma).eligible, false);
  const midMonth1 = { lifeStage: createLifeStageState(), clock: { day: 10, month: 1, year: 1 }, stats: { kekuatan: 28, kecerdasan: 28, komunikasi: 28, penampilan: 28, kerjaTim: 28, finansial: 28 } };
  assert.equal(checkGraduationEligibility(midMonth1).eligible, false);
  const month2Prepared = { lifeStage: createLifeStageState(), clock: { day: 1, month: 2, year: 1 }, stats: { kekuatan: 26, kecerdasan: 28, komunikasi: 26, penampilan: 25, kerjaTim: 26, finansial: 27 } };
  assert.equal(checkGraduationEligibility(month2Prepared).eligible, true);
  const month2Full = { lifeStage: createLifeStageState(), clock: { day: 15, month: 2, year: 1 }, stats: createCharacterStats() };
  assert.equal(checkGraduationEligibility(month2Full).eligible, true);

  // Story ending persistence
  let st = createStoryState();
  st = markChapterSeen(st, 'ending_sarjana');
  assert.equal(st.endingReached, 'ending_sarjana');
  assert.ok(st.endingsUnlocked.includes('ending_sarjana'));
  assert.ok(st.unlockedGallery.includes('ending_sarjana'));
});

test('24. v10.5 Kampung Halaman (60x40 kabupaten map, river/bridges, PKL, Alun-Alun) & Endless Post-SMA switching', () => {
  assert.equal(WORLD_AREAS.town_hub.name, 'Kampung Halaman');
  assert.equal(MAP_LABELS.town_hub, 'Kampung Halaman');

  const hub = JSON.parse(fs.readFileSync(path.resolve('game/data/maps/town_hub.layout.json'), 'utf8'));
  assert.equal(hub.displayName, 'Kampung Halaman');
  assert.equal(hub.world.widthTiles, 60);
  assert.equal(hub.world.heightTiles, 40);
  assert.equal(hub.terrain.assetId, 'terrain_plate_kampung_v10');
  assert.ok(fs.existsSync(path.resolve('game/assets/terrain/terrain_plate_kampung_v10.png')));
  assert.ok(hub.objects.length >= 17, `Expected >= 17 kabupaten buildings, got ${hub.objects.length}`);
  assert.equal(hub.colliders.length, 6, 'Should have 6 river colliders leaving 4 walkable bridges');

  // Verify every new building & PKL prop file exists on disk
  for (const rel of [
    'assets/buildings/bld_rumah_tetangga_1.png',
    'assets/buildings/bld_rumah_tetangga_2.png',
    'assets/buildings/bld_rumah_tetangga_3.png',
    'assets/buildings/bld_kos_kampung.png',
    'assets/buildings/bld_warung_kelontong.png',
    'assets/buildings/bld_pos_kamling.png',
    'assets/props/prop_gerobak_eskrim.png',
    'assets/props/prop_pkl_bakso.png',
    'assets/props/prop_pkl_angkringan.png',
    'assets/props/prop_perosotan_ayunan.png',
    'assets/props/prop_gawang_kiri.png',
    'assets/props/prop_gawang_kanan.png'
  ]) {
    assert.ok(fs.existsSync(path.resolve('game', rel)), `Missing v10.5 asset: ${rel}`);
  }

  // Verify ZERO spawns, Ojek drop-offs, or NPC town_hub spots fall inside any river collider or building footprint!
  const isBlocked = (px, py) => {
    for (const c of hub.colliders) {
      if (px >= c.x && px <= c.x + c.w && py >= c.y && py <= c.y + c.h) return `river:${c.name}`;
    }
    for (const o of hub.objects) {
      const fw = o.footprint?.w || 4;
      const fh = o.footprint?.h || 2;
      if (px >= o.x - fw / 2 && px <= o.x + fw / 2 && py >= o.y - fh && py <= o.y) return `bld:${o.id}`;
    }
    return null;
  };
  for (const [spName, sp] of Object.entries(hub.world.spawns)) {
    const hit = isBlocked(sp.x, sp.y);
    assert.equal(hit, null, `Spawn ${spName} (${sp.x},${sp.y}) collides with ${hit}!`);
  }
  for (const key of ['home', 'school', 'masjid', 'alun_alun', 'minimarket', 'toko_kosmetik', 'spbu', 'gym', 'game_center', 'kos_kampung', 'halte_awal']) {
    const [ox, oy] = OJEK_DROPOFF_COORDS[key];
    const hit = isBlocked(ox, oy);
    assert.equal(hit, null, `Ojek drop-off ${key} (${ox},${oy}) collides with ${hit}!`);
  }
  for (const [npcId, slots] of Object.entries(NPC_SCHEDULES)) {
    for (const s of slots) {
      if (s.mapId === 'town_hub') {
        const hit = isBlocked(s.x, s.y);
        assert.equal(hit, null, `NPC ${npcId} (${s.x},${s.y}) collides with ${hit}!`);
      }
    }
  }
  for (const cit of AMBIENT_CITIZEN_SCHEDULES) {
    for (const s of cit.slots) {
      if (s.mapId === 'town_hub') {
        const hit = isBlocked(s.x, s.y);
        assert.equal(hit, null, `Ambient ${cit.id} (${s.x},${s.y}) collides with ${hit}!`);
      }
    }
  }

  // Verify continuous Post-SMA job switching & resign UI exists
  const phoneSrc = fs.readFileSync(path.resolve('game/src/ui/smartphoneMenu.js'), 'utf8');
  assert.ok(phoneSrc.includes('Pindah Kerja ke Sini'), 'Post-SMA must allow switching full-time jobs freely');
  assert.ok(phoneSrc.includes('Ganti Sambilan ke Sini'), 'Post-SMA must allow switching part-time jobs freely');
  assert.ok(phoneSrc.includes('Resign'), 'Post-SMA must allow resigning/pausing a job');
});

test('25. v11.0 Citampi Stories Overhaul (4 new buildings, 12 street props, powerLines, IN markers & area banner)', () => {
  const hub = JSON.parse(fs.readFileSync(path.resolve('game/data/maps/town_hub.layout.json'), 'utf8'));
  assert.ok(hub.objects.length >= 20, `Expected >= 20 dense Citampi buildings, got ${hub.objects.length}`);
  assert.ok(hub.props.length >= 160, `Expected >= 160 street micro-details, got ${hub.props.length}`);
  assert.ok(Array.isArray(hub.powerLines) && hub.powerLines.length >= 10, 'Expected >= 10 overhead powerLines');

  const v11Assets = [
    'assets/buildings/bld_ruko_laundry.png',
    'assets/buildings/bld_bengkel_motor.png',
    'assets/buildings/bld_klinik_kampung.png',
    'assets/buildings/bld_rumah_pagar_toren.png',
    'assets/props/prop_tiang_listrik.png',
    'assets/props/prop_tong_sampah_kaleng.png',
    'assets/props/prop_ban_bekas.png',
    'assets/props/prop_pohon_kelapa.png',
    'assets/props/prop_tenda_pkl_oranye.png',
    'assets/props/prop_tenda_pkl_hijau.png',
    'assets/props/prop_tenda_pkl_biru.png',
    'assets/props/prop_gerobak_martabak.png',
    'assets/props/prop_jungkat_jungkit.png',
    'assets/props/prop_kuda_per.png',
    'assets/props/prop_pagar_kayu_panjang.png',
    'assets/props/prop_rumput_semak.png',
    'assets/props/prop_jamur_merah.png',
    'assets/props/prop_cone_jalan.png'
  ];
  for (const rel of v11Assets) {
    assert.ok(fs.existsSync(path.resolve('game', rel)), `Missing v11.0 Citampi asset: ${rel}`);
  }

  // Zero building-to-building footprint overlap in dense Citampi layout
  for (let i = 0; i < hub.objects.length; i++) {
    const a = hub.objects[i];
    const ax0 = a.x - (a.footprint?.w || 4) / 2, ax1 = a.x + (a.footprint?.w || 4) / 2;
    const ay0 = a.y - (a.footprint?.h || 2), ay1 = a.y;
    for (let j = i + 1; j < hub.objects.length; j++) {
      const b = hub.objects[j];
      const bx0 = b.x - (b.footprint?.w || 4) / 2, bx1 = b.x + (b.footprint?.w || 4) / 2;
      const by0 = b.y - (b.footprint?.h || 2), by1 = b.y;
      const overlap = ax0 < bx1 && ax1 > bx0 && ay0 < by1 && ay1 > by0;
      assert.equal(overlap, false, `Building overlap detected: ${a.id} vs ${b.id}`);
    }
  }

  // Verify engine & HUD upgrades exist
  const mmSrc = fs.readFileSync(path.resolve('game/src/game/mapManager.js'), 'utf8');
  assert.ok(mmSrc.includes('_renderPowerLines'), 'MapManager must render overhead Citampi powerLines');
  assert.ok(mmSrc.includes('_renderDoorEntryMarkers'), 'MapManager must render floating IN door markers');
  const hudSrc = fs.readFileSync(path.resolve('game/src/ui/hud.js'), 'utf8');
  assert.ok(hudSrc.includes('hud-area-banner'), 'HUD must include Citampi wooden parchment area banner');
  const cssSrc = fs.readFileSync(path.resolve('game/src/ui/tokens.css'), 'utf8');
  assert.ok(cssSrc.includes('.hud-area-banner'), 'tokens.css must style .hud-area-banner');
});

test('26. v11.1 Anti-Stuck Collision Engine, Safe NavigationGrid & Zero Spawn/Ojek Overlaps across ALL 14 Maps', () => {
  const TS = 32;
  const buildAllColliderRects = (layout) => {
    const rects = [];
    for (const c of layout.colliders || []) {
      rects.push({ name: `col:${c.name || ''}`, x: c.x * TS, y: c.y * TS, w: c.w * TS, h: c.h * TS });
    }
    for (const o of layout.objects || []) {
      const fw = (o.footprint?.w || 4) * TS;
      const fh = (o.footprint?.h || 2) * TS;
      rects.push({ name: `obj:${o.id || o.assetId}`, x: o.x * TS - fw / 2, y: o.y * TS - fh, w: fw, h: fh });
    }
    for (const p of layout.props || []) {
      if (p.walkable) continue;
      const aid = p.assetId || '';
      const px = p.x * TS + TS / 2;
      const py = p.y * TS + TS;
      let w = 0, h = 0, oy = 0;
      if (aid.includes('tree') || aid === 'prop_pohon_kelapa') { w = 24; h = 20; oy = 12; }
      else if (aid === 'prop_pohon_kota') { w = 28; h = 22; oy = 12; }
      else if (aid.includes('mobil')) { w = 84; h = 24; oy = 14; }
      else if (aid.includes('bus_kota')) { w = 152; h = 32; oy = 18; }
      else if (aid.includes('motor_')) { w = 34; h = 16; oy = 9; }
      else if (aid.includes('gerobak_') || aid.includes('pkl_') || aid.includes('tenda_pkl_')) { w = 68; h = 30; oy = 18; }
      else if (aid.includes('perosotan_')) { w = 112; h = 32; oy = 20; }
      else if (aid === 'prop_jungkat_jungkit') { w = 62; h = 16; oy = 10; }
      else if (aid === 'prop_kuda_per') { w = 24; h = 14; oy = 9; }
      else if (aid === 'prop_planter_kota') { w = 104; h = 24; oy = 14; }
      else if (aid === 'prop_bangku_kota') { w = 66; h = 20; oy = 11; }
      else if (aid === 'prop_vending_machine') { w = 36; h = 20; oy = 10; }
      else if (aid === 'prop_papan_iklan_kota') { w = 46; h = 16; oy = 9; }
      else if (aid === 'prop_bollard_kota') { w = 46; h = 14; oy = 8; }
      else if (aid === 'prop_tiang_listrik' || aid === 'prop_tiang_listrik_kota' || aid === 'prop_lampu_lalu_lintas') { w = 16; h = 14; oy = 8; }
      else if (aid === 'prop_pagar_kayu_panjang') { w = 90; h = 14; oy = 9; }
      else if (aid === 'prop_tong_sampah_kaleng' || aid === 'prop_ban_bekas' || aid === 'prop_cone_jalan') { w = 22; h = 14; oy = 8; }
      if (w > 0) rects.push({ name: `prop:${aid}@(${p.x},${p.y})`, x: px - w / 2, y: py - oy - h / 2, w, h });
    }
    for (const f of layout.furniture || []) {
      const t = f.type || '';
      const isDec = f.class_ === 'floor_decal' || f.class_ === 'wall_decor' || f.collidable === false || t.includes('karpet') || t.includes('keset');
      if (!isDec) {
        const px = f.x * TS, py = f.y * TS, fw = f.w * TS, fh = f.h * TS;
        const fpw = f.footprint?.w ? f.footprint.w * TS : (fw > 16 ? fw - 8 : fw);
        const fph = f.footprint?.h ? f.footprint.h * TS : Math.max(16, Math.floor(fh * 0.4));
        rects.push({ name: `furn:${f.id || t}`, x: px + (fw - fpw) / 2, y: py + fh - fph, w: fpw, h: fph });
      }
    }
    return rects;
  };

  // 1. Verify EVERY spawn point on ALL 19 maps is 100% clear (exact +0.5 tile offset, mounted hitbox 14x8!)
  const mapDir = path.resolve('game/data/maps');
  const mapFiles = fs.readdirSync(mapDir).filter(f => f.endsWith('.layout.json'));
  assert.equal(mapFiles.length, 19);
  const rectsByMap = {};
  for (const mf of mapFiles) {
    const layout = JSON.parse(fs.readFileSync(path.join(mapDir, mf), 'utf8'));
    const rects = buildAllColliderRects(layout);
    rectsByMap[layout.id] = rects;
    const spawns = { ...(layout.world?.spawns || {}) };
    if (layout.world?.spawn) spawns._default = layout.world.spawn;
    for (const [spName, sp] of Object.entries(spawns)) {
      const sx = (sp.x + 0.5) * TS, sy = (sp.y + 0.5) * TS;
      for (const r of rects) {
        const hit = (sx + 14 > r.x && sx - 14 < r.x + r.w && sy + 8 > r.y && sy - 8 < r.y + r.h);
        assert.equal(hit, false, `Map ${layout.id} spawn ${spName} (${sp.x},${sp.y}) collides with ${r.name}!`);
      }
    }
  }

  // 2. Verify EVERY Ojek Online drop-off across ALL 3 exterior districts is 100% clear!
  const kotaIds = new Set(['halte_kota', 'kantor', 'hunian_kos', 'apartemen', 'obj_dekor_mall', 'obj_taman_danau_umkm', 'obj_dekor_taman_air', 'obj_dekor_kafe', 'obj_dekor_bank', 'obj_dekor_menara', 'obj_dekor_bioskop', 'obj_dekor_hotel']);
  const kampusIds = new Set(['halte_kampus', 'gerbang_unibarox', 'parkir_kampus', 'taman_sungai_barox', 'tugu_unibarox', 'kampus', 'obj_kampus_fakultas', 'obj_kampus_perpus', 'obj_kampus_kantin', 'obj_kampus_auditorium']);
  for (const [destId, [ox, oy]] of Object.entries(OJEK_DROPOFF_COORDS)) {
    const targetArea = kampusIds.has(destId) ? 'distrik_kampus' : (kotaIds.has(destId) ? 'kota_pusat' : 'town_hub');
    const rects = rectsByMap[targetArea];
    const sx = (ox + 0.5) * TS, sy = (oy + 0.5) * TS;
    for (const r of rects) {
      const hit = (sx + 14 > r.x && sx - 14 < r.x + r.w && sy + 8 > r.y && sy - 8 < r.y + r.h);
      assert.equal(hit, false, `Ojek drop-off ${destId} (${ox},${oy}) on ${targetArea} collides with ${r.name}!`);
    }
  }

  // 3. Verify NavigationGrid NEVER routes final waypoint into a blocked car collider!
  const carCollider = [{ x: 160, y: 160, w: 64, h: 32 }];
  const nav = new NavigationGrid(400, 400, carCollider, 16);
  const pathToCar = nav.findPath(80, 176, 192, 176); // clicking directly inside the car!
  assert.ok(pathToCar.length >= 1, 'NavigationGrid should find a safe path beside the car');
  const lastPt = pathToCar[pathToCar.length - 1];
  const insideCar = (lastPt.x + 8 > 160 && lastPt.x - 8 < 224 && lastPt.y + 5 > 160 && lastPt.y - 5 < 192);
  assert.equal(insideCar, false, `NavigationGrid final waypoint (${lastPt.x},${lastPt.y}) landed INSIDE car collider!`);

  // 4. Verify PlayerController anti-stuck & sequential collision methods exist
  const pSrc = fs.readFileSync(path.resolve('game/src/game/player.js'), 'utf8');
  assert.ok(pSrc.includes('_moveWithCollision'), 'player.js must use sequential X-then-Y collision + corner slide');
  assert.ok(pSrc.includes('resolveSafePosition'), 'player.js must include MTV + spiral anti-stuck resolver');
  assert.ok(pSrc.includes('ensureSafePosition'), 'player.js must expose ensureSafePosition for MapManager & World');
});

test('27. v13.0 Real Calendar (Senin-Minggu, Juli-Juni, Tahun 1), Weekend School Closure, Sleeping Parents 22:00 & Pixel Bubbles/Animations', () => {
  // 1. Real Indonesian calendar format & continuous weekday rollover across 31-day Juli -> Agustus
  assert.equal(formatCalendarDate(21, 1, 1), '21 Juli Tahun 1');
  assert.equal(getMonthName(1), 'Juli');
  assert.equal(getMonthName(2), 'Agustus');
  assert.equal(getMonthName(7), 'Januari');
  assert.equal(getMonthName(12), 'Juni');
  assert.equal(getDaysInMonth(1), 31);
  assert.equal(getDaysInMonth(8), 28); // Februari

  // Start: Senin, 1 Juli Tahun 1 -> advance 31 full days -> Kamis, 1 Agustus Tahun 1 (NO weekday reset!)
  let clk = createClock();
  assert.equal(getDayOfWeek(clk), 1); // Senin
  assert.equal(formatClock(clk).calendarDate, '1 Juli Tahun 1');

  const adv31 = advanceTime(clk, 31 * 1440, 'test_month_rollover');
  assert.equal(adv31.clock.day, 1);
  assert.equal(adv31.clock.month, 2);
  assert.equal(adv31.clock.year, 1);
  assert.equal(getDayOfWeek(adv31.clock), 4); // Kamis (continuous!)
  assert.equal(formatClock(adv31.clock).calendarDate, '1 Agustus Tahun 1');

  // 2. School & Kantin MUST be closed on Saturday (6 Juli) & Sunday (7 Juli), open on Monday (1 Juli 08:00)
  const monSchool = isLocationOpen('school', { day: 1, month: 1, year: 1, timeOfDay: 8 * 60 });
  assert.equal(monSchool.open, true);
  const satSchool = isLocationOpen('school', { day: 6, month: 1, year: 1, timeOfDay: 9 * 60 });
  assert.equal(satSchool.open, false);
  assert.ok(satSchool.reason.includes('Sabtu'), `Expected Sabtu holiday reason, got: ${satSchool.reason}`);
  assert.equal(isWeekend({ day: 6, month: 1, year: 1 }), true);
  const sunSchool = isLocationOpen('school', { day: 7, month: 1, year: 1, timeOfDay: 9 * 60 });
  assert.equal(sunSchool.open, false);
  assert.ok(sunSchool.reason.includes('Minggu'), `Expected Minggu holiday reason, got: ${sunSchool.reason}`);

  // 3. Parents Ibu & Ayah sleep in master bed from 22:00 to 05:00 (awake at 06:00 & 21:00)
  const ibu22 = getNpcLocation('npc_ibu', { day: 1, month: 1, year: 1, timeOfDay: 22 * 60 + 30 });
  const ayah22 = getNpcLocation('npc_ayah', { day: 1, month: 1, year: 1, timeOfDay: 22 * 60 + 30 });
  assert.equal(ibu22.mapId, 'home');
  assert.equal(ibu22.sleeping, true);
  assert.equal(ibu22.bedSide, 'left');
  assert.equal(ayah22.mapId, 'home');
  assert.equal(ayah22.sleeping, true);
  assert.equal(ayah22.bedSide, 'right');

  const ibu03 = getNpcLocation('npc_ibu', { day: 2, month: 1, year: 1, timeOfDay: 3 * 60 });
  assert.equal(ibu03.sleeping, true);
  const ibu06 = getNpcLocation('npc_ibu', { day: 2, month: 1, year: 1, timeOfDay: 6 * 60 });
  assert.equal(ibu06.sleeping, false);

  // 4. All 6 new v13.0 pixel assets exist on disk with exact expected PNG dimensions!
  const readPng = (rel) => {
    const buf = fs.readFileSync(path.resolve('game', rel));
    assert.equal(buf.toString('ascii', 1, 4), 'PNG', `Invalid PNG: ${rel}`);
    return { w: buf.readUInt32BE(16), h: buf.readUInt32BE(20) };
  };
  assert.deepEqual(readPng('assets/ui/ui_bubble_chat.png'), { w: 112, h: 24 });
  assert.deepEqual(readPng('assets/ui/ui_bubble_sleep.png'), { w: 112, h: 24 });
  assert.deepEqual(readPng('assets/animations/anim_study_book.png'), { w: 512, h: 128 });
  assert.deepEqual(readPng('assets/animations/anim_sleep_m.png'), { w: 144, h: 160 });
  assert.deepEqual(readPng('assets/animations/anim_sleep_f.png'), { w: 144, h: 160 });
  assert.deepEqual(readPng('assets/furniture/home/furn_kasur_ortu_tidur.png'), { w: 96, h: 112 });

  // 5. Verify UI wiring: no floating NPC text nameplates, showPlayerMonologue exported, study/sleep modes active
  const npcSrc = fs.readFileSync(path.resolve('game/src/game/npc.js'), 'utf8');
  assert.ok(npcSrc.includes('ui_bubble_chat') && npcSrc.includes('ui_bubble_sleep'));
  assert.ok(npcSrc.includes('furn_kasur_ortu_tidur') && npcSrc.includes('showPlayerMonologue'));
  const dlgSrc = fs.readFileSync(path.resolve('game/src/ui/dialogueBox.js'), 'utf8');
  assert.ok(dlgSrc.includes('export function showPlayerMonologue'));
  const tsSrc = fs.readFileSync(path.resolve('game/src/ui/timeSkip.js'), 'utf8');
  assert.ok(tsSrc.includes('anim_sleep_m.png') && tsSrc.includes('anim_sleep_f.png') && tsSrc.includes('STUDY_SEQUENCE'));
});

test('28. v13.1 Mini Mart Kampung Citampi x Stardew Full Overhaul (18 AI Assets, Seamless Floor, Zero NPC/Shopper Collisions)', () => {
  const mini = JSON.parse(fs.readFileSync(path.resolve('game/data/maps/minimarket.layout.json'), 'utf8'));
  assert.equal(mini.displayName, 'Mini Mart Kampung');
  assert.equal(mini.floors[0].textureKey, 'floor_minimarket_tile');
  assert.ok(mini.furniture.length >= 24, `Expected >= 24 rich minimarket props, got ${mini.furniture.length}`);

  const requiredAssets = [
    'assets/tiles/floor_minimarket_tile.png',
    'assets/furniture/minimarket/furn_kulkas_minuman_besar.png',
    'assets/furniture/minimarket/furn_rak_roti.png',
    'assets/furniture/minimarket/furn_rak_mie_instan.png',
    'assets/furniture/minimarket/furn_rak_dinding_snack.png',
    'assets/furniture/minimarket/furn_kasir_counter.png',
    'assets/furniture/minimarket/furn_etalase_makanan_siap_saji.png',
    'assets/furniture/minimarket/furn_rak_alat_tulis.png',
    'assets/furniture/minimarket/furn_mesin_fotokopi.png',
    'assets/furniture/minimarket/furn_rak_gondola.png',
    'assets/furniture/minimarket/furn_rak_gondola_sembako.png',
    'assets/furniture/minimarket/furn_freezer_eskrim.png',
    'assets/furniture/minimarket/furn_mesin_kopi_mini.png',
    'assets/furniture/minimarket/furn_keranjang_belanja.png',
    'assets/furniture/minimarket/furn_galon_tumpuk.png',
    'assets/furniture/minimarket/furn_tempat_sampah_mini.png',
    'assets/furniture/minimarket/furn_atm_mini.png',
    'assets/furniture/minimarket/furn_poster_promo_mini.png',
    'assets/furniture/minimarket/furn_keset_minimarket.png',
  ];
  for (const rel of requiredAssets) {
    const fp = path.resolve('game', rel);
    assert.ok(fs.existsSync(fp), `Missing v13.1 minimarket asset: ${rel}`);
    assert.ok(fs.statSync(fp).size > 1500, `Minimarket asset looks too small/placeholder: ${rel}`);
  }

  // Build exact furniture colliders matching MapManager and verify EVERY NPC & ambient shopper is 100% clear!
  const TS = 32;
  const rects = [];
  for (const f of mini.furniture) {
    const isDec = f.class_ === 'floor_decal' || f.class_ === 'wall_decor' || f.collidable === false;
    if (isDec) continue;
    const px = f.x * TS, py = f.y * TS, fw = f.w * TS, fh = f.h * TS;
    const fpw = f.footprint?.w ? f.footprint.w * TS : (fw > 16 ? fw - 8 : fw);
    const fph = f.footprint?.h ? f.footprint.h * TS : Math.max(16, Math.floor(fh * 0.4));
    rects.push({ name: f.id, x: px + (fw - fpw) / 2, y: py + fh - fph, w: fpw, h: fph });
  }
  const actors = [
    { name: 'npc_kasir_mini', x: 5, y: 12 },
    { name: 'npc_ibu', x: 10, y: 8 },
    { name: 'npc_sri', x: 10, y: 11 },
    { name: 'amb_ibu_belanja', x: 14.5, y: 12.6 },
    { name: 'amb_bapak_belanja', x: 17.5, y: 10.2 },
    { name: 'amb_mahasiswi', x: 7.5, y: 6.2 },
  ];
  for (const a of actors) {
    const ax = (a.x + 0.5) * TS, ay = (a.y + 0.5) * TS;
    for (const r of rects) {
      const hit = (ax + 8 > r.x && ax - 8 < r.x + r.w && ay + 6 > r.y && ay - 6 < r.y + r.h);
      assert.equal(hit, false, `Minimarket actor ${a.name} (${a.x},${a.y}) overlaps furniture ${r.name}!`);
    }
  }
});

test('29. v14.0 Anti-Exploit Economy & Affinity (cross-month absDayKey, greet vs chat Ngobrol fix, choice cap, Post-SMA work bonus)', () => {
  // Cross-month Day 1 Juli vs Day 1 Agustus must have distinct absDayKeys!
  const kJul1 = getAbsoluteDayKey({ day: 1, month: 1, year: 1 });
  const kAgu1 = getAbsoluteDayKey({ day: 1, month: 2, year: 1 });
  assert.notEqual(kJul1, kAgu1);

  // Greeting NPC (+3) MUST NOT cap casual Ngobrol ('chat', +7) on the same day!
  let aff = createInitialAffinity();
  const rGreet = addAffinityPoints(aff, 'npc_budi', 3, { day: 1, month: 1, year: 1 }, 'greet');
  assert.equal(rGreet.capped, false);
  assert.equal(rGreet.gained, 3);
  const rChat = addAffinityPoints(rGreet.affinity, 'npc_budi', 7, { day: 1, month: 1, year: 1 }, 'chat');
  assert.equal(rChat.capped, false);
  assert.equal(rChat.gained, 7);
  // Second chat same day IS capped, but Day 1 Month 2 unlocks again!
  const rChatDup = addAffinityPoints(rChat.affinity, 'npc_budi', 7, { day: 1, month: 1, year: 1 }, 'chat');
  assert.equal(rChatDup.capped, true);
  const rChatNextMonth = addAffinityPoints(rChat.affinity, 'npc_budi', 7, { day: 1, month: 2, year: 1 }, 'chat');
  assert.equal(rChatNextMonth.capped, false);

  // Choice spam cap: 1x per NPC per day, negative story points allowed!
  const rChoice1 = addAffinityPoints(rChat.affinity, 'npc_budi', 8, { day: 1, month: 1, year: 1 }, 'choice');
  assert.equal(rChoice1.capped, false);
  const rChoice2 = addAffinityPoints(rChoice1.affinity, 'npc_budi', 8, { day: 1, month: 1, year: 1 }, 'choice');
  assert.equal(rChoice2.capped, true);
  const rNeg = addAffinityPoints(rChoice1.affinity, 'npc_budi', -5, { day: 1, month: 1, year: 1 }, 'story');
  assert.equal(rNeg.gained, -5);

  // Post-SMA Masjid +20% work shift bonus
  let bless = prayAtMasjid(createBlessingState(), 'rezeki', { day: 1, month: 1, year: 2 }, 1, { lifeStage: 'post_sma' }).blessing;
  const wb1 = consumeWorkBonus(bless, 150000);
  assert.equal(wb1.applied, true);
  assert.equal(wb1.bonusAmount, 30000);
  assert.equal(wb1.blessing.workBonusCharges, 1);
});

test('30. v14.0 Real Budget Adherence, 7-Step Tutorial & Schema v4->v5 Post-SMA M8-M13 Migration', () => {
  let l = createLedger();
  l = addEntry(l, createAllowanceEntry(1, 1, 360)).ledger;
  l = addEntry(l, createExpenseEntry(2, 1, 'jajan', 500000, 'Boros jajan', 600)).ledger; // exceeds 300k budget!
  l = addEntry(l, createSavingsDepositEntry(3, 1, 300000, 700)).ledger;
  const budget = { makan: 300000, transport: 150000, pendidikan: 150000, hiburan: 100000, tabungan: 300000 };
  const adh = evaluateBudgetAdherence(l, 1, budget);
  assert.equal(adh.hasBudget, true);
  assert.ok(adh.overBudgetCategories.includes('makan'));
  assert.ok(adh.adherenceScore < 1.0 && adh.adherenceScore > 0.5);

  // Streamlined 7-step tutorial points to Menu HP (no obsolete right-top Anggaran button, no forced cosmetics!)
  const tut = JSON.parse(fs.readFileSync(path.resolve('game/data/tutorial.phase1.json'), 'utf8'));
  assert.equal(tut.steps.length, 7);
  assert.ok(tut.steps.some(s => s.id === 'T03' && s.instruction.includes('Menu HP')));
  assert.equal(tut.steps.some(s => /kosmetik/i.test(s.title)), false);

  // Schema v4 -> v5 migration auto-populates Post-SMA missions M8-M13
  const v4PostSma = {
    schemaVersion: 4,
    character: { name: 'Raka', gender: 'm' },
    ledger: l,
    clock: { day: 1, month: 1, year: 2, timeOfDay: 480 },
    lifeStage: { stage: 'post_sma', age: 18 },
    missions: [{ id: 'M7', title: 'Lulus SMA', completed: true }]
  };
  const mig = migrateSave(v4PostSma);
  assert.equal(mig.schemaVersion, SCHEMA_VERSION);
  for (const id of ['M8', 'M9', 'M10', 'M11', 'M12', 'M13']) {
    assert.ok(mig.missions.some(m => m.id === id), `Migrated Post-SMA save missing ${id}`);
  }
});

test('31. v14.0 Graduation Clock Sync (1 Juli Tahun 2), Hybrid Monthly Base Salary & Post-SMA Budi/Rani Schedules', () => {
  const gradClock = buildGraduationClock({ day: 15, month: 2, year: 1, timeOfDay: 600 });
  assert.equal(gradClock.year, 2);
  assert.equal(gradClock.month, 1);
  assert.equal(gradClock.day, 1);
  assert.equal(formatCalendarDate(gradClock.day, gradClock.month, gradClock.year), '1 Juli Tahun 2');

  // Hybrid monthly base salary tiers (full >= 6 shifts, prorata 3..5, warning < 3)
  const fullPay = computeMonthlyBaseSalary({ jobId: 'kerja_marketing', shiftsThisMonth: REQUIRED_MONTHLY_SHIFTS });
  assert.equal(fullPay.tier, 'full');
  assert.ok(fullPay.amount > 1500000);
  const proPay = computeMonthlyBaseSalary({ jobId: 'kerja_marketing', shiftsThisMonth: 4 });
  assert.equal(proPay.tier, 'prorata');
  assert.ok(proPay.amount > 0 && proPay.amount < fullPay.amount);
  const warnPay = computeMonthlyBaseSalary({ jobId: 'kerja_marketing', shiftsThisMonth: 1 });
  assert.equal(warnPay.tier, 'warning');
  assert.equal(warnPay.amount, 0);

  // Post-SMA Budi & Rani NEVER attend SMA on Monday 09:00!
  const mon9 = { day: 1, month: 1, year: 2, timeOfDay: 9 * 60 };
  const budiPost = getNpcLocation('npc_budi', mon9, { lifeStage: 'post_sma', seenChapters: ['ch1_sekolah'] });
  const raniPost = getNpcLocation('npc_rani', mon9, { lifeStage: 'post_sma', seenChapters: ['ch1_sekolah'] });
  assert.equal(budiPost.mapId, 'kota_pusat');
  assert.equal(raniPost.mapId, 'kampus');
});

test('32. v14.0 Smartphone New Apps (Panduan & Misi), Live Peta BUKA/TUTUP & Charger Broken Integration', () => {
  const phoneSrc = fs.readFileSync(path.resolve('game/src/ui/smartphoneMenu.js'), 'utf8');
  assert.ok(phoneSrc.includes('function renderMisi()'), 'Missing renderMisi app');
  assert.ok(phoneSrc.includes('function renderPanduan()'), 'Missing renderPanduan app');
  assert.ok(phoneSrc.includes("id: 'misi'") && phoneSrc.includes("id: 'panduan'"), 'Launcher grid must include Misi & Panduan apps');
  assert.ok(phoneSrc.includes('isLocationOpen'), 'Peta Dunia must show live BUKA/TUTUP/LIBUR status');
  assert.ok(phoneSrc.includes('charger_broken') && phoneSrc.includes('Servis Charger'), 'Phone must implement charger_broken consequence & 1-tap repair');
  assert.ok(phoneSrc.includes('Lunasi Tunggakan UKT'), 'Karier app must provide 1-tap UKT overdue repayment');
  const iconSrc = fs.readFileSync(path.resolve('game/src/ui/icons.js'), 'utf8');
  assert.ok(iconSrc.includes('mission:') && iconSrc.includes('guide:'), 'icons.js must define mission & guide SVGs');
});

test('33. v14.0 Automated Anti-AI-Slop & Lore Consistency Linter across ALL 15 Dialogues & 20 Stories', () => {
  const dlgDir = path.resolve('game/data/dialogues');
  const dlgFiles = fs.readdirSync(dlgDir).filter(f => f.endsWith('.json'));
  assert.equal(dlgFiles.length, 18);

  const BANNED_SPOKEN = [
    /\bcombo\s+OP\b/i,
    /DOUBLE GAIN/i,
    /≥\s*\d+/,
    /\(\+\d+\s+[A-Za-z]/,
    /Rp3,9 juta/i,
    /Yo pagi player!/,
    /Masjid Al-Harmoni/,
    /Gym Harmoni/,
    /Mini Mart Harmoni/,
    /SPBU Harmoni/,
    /Kota Harmoni/
  ];

  let postSmaCount = 0;
  let stage5Count = 0;

  for (const df of dlgFiles) {
    const raw = fs.readFileSync(path.join(dlgDir, df), 'utf8');
    const data = JSON.parse(raw);
    const spokenLines = [];
    if (data.timeGreetings) spokenLines.push(...Object.values(data.timeGreetings));
    if (Array.isArray(data.variedChats)) spokenLines.push(...data.variedChats.map(c => typeof c === 'string' ? c : c.text));
    for (const node of Object.values(data.nodes || {})) {
      if (node.text) spokenLines.push(node.text);
      if (Array.isArray(node.textVariants)) spokenLines.push(...node.textVariants);
    }
    for (const line of spokenLines) {
      for (const rx of BANNED_SPOKEN) {
        assert.equal(rx.test(line), false, `Anti-Slop / Lore violation in ${df}: matched ${rx} in "${line}"`);
      }
    }
    if (raw.includes('"lifeStage": "post_sma"') || df.includes('ratna') || df.includes('hendra') || df.includes('nadia')) {
      postSmaCount++;
    }
    if (raw.includes('"minAffinityStage": 5')) {
      stage5Count++;
    }
    // Every dialogue must now be rich (>= 7 nodes)
    assert.ok(Object.keys(data.nodes || {}).length >= 7, `${df} too thin (${Object.keys(data.nodes || {}).length} nodes)`);
  }
  assert.equal(postSmaCount, 18, 'All 18 NPCs must support Post-SMA life stage context');
  assert.equal(stage5Count, 18, 'All 18 NPCs must have Stage 5+ personal affinity evolution');

  // Scan ALL 34 story files for stale Kampung Halaman lore names
  const stDir = path.resolve('game/data/stories');
  const stFiles = fs.readdirSync(stDir).filter(f => f.endsWith('.json'));
  assert.equal(stFiles.length, 34);
  const BANNED_STORY = [/Kota Harmoni/, /Masjid Al-Harmoni/, /Gym Harmoni/, /Mini Mart Harmoni/, /SPBU Harmoni/];
  for (const sf of stFiles) {
    const raw = fs.readFileSync(path.join(stDir, sf), 'utf8');
    for (const rx of BANNED_STORY) {
      assert.equal(rx.test(raw), false, `Stale lore leak in story ${sf}: matched ${rx}`);
    }
  }
});

test('34. v14.1 Interactive Activity Micro-Moments pool validation (4 categories, 20 scenarios, zero wiki-speak)', () => {
  let totalMoments = 0;
  for (const cat of ['study', 'work', 'gym', 'arcade']) {
    const list = ACTIVITY_MOMENTS[cat];
    assert.ok(Array.isArray(list) && list.length >= 5, `Category ${cat} needs >= 5 micro-moments`);
    totalMoments += list.length;
    for (const m of list) {
      assert.ok(m.id && m.title && m.prompt && Array.isArray(m.choices) && m.choices.length === 2);
      assert.equal(/combo OP|≥|\+\d+/i.test(m.prompt), false, `Wiki-speak in moment prompt ${m.id}`);
    }
  }
  assert.ok(totalMoments >= 20, `Expected >= 20 total micro-moments, got ${totalMoments}`);
  assert.equal(mapActivityToMomentCategory('pelajaran_sekolah'), 'study');
  assert.equal(mapActivityToMomentCategory('gym_beban'), 'gym');
  assert.equal(mapActivityToMomentCategory('main_game'), 'arcade');
  assert.equal(mapActivityToMomentCategory('kerja_penuh'), 'work');
  const picked = pickActivityMoment('pelajaran_sekolah', ['study_catatan_teman'], 0);
  assert.ok(picked && picked.id !== 'study_catatan_teman');
});

test('35. v14.1 Complete V14 Plan Verification (Base Salary messages, Graduation Summary Modal, Zero Dead Story Callbacks, 100% Lore Clean)', () => {
  // 1. Base salary messages always non-empty for full/prorata/warning
  for (const shifts of [6, 4, 1]) {
    const r = computeMonthlyBaseSalary({ jobId: 'kerja_marketing', shiftsThisMonth: shifts });
    assert.ok(typeof r.message === 'string' && r.message.length > 10, `Missing message for shifts=${shifts}`);
  }

  // 2. SMA Graduation Summary Modal exists & wired in World.js
  assert.ok(fs.existsSync(path.resolve('game/src/ui/graduationSummaryModal.js')));
  const worldSrc = fs.readFileSync(path.resolve('game/src/game/scenes/World.js'), 'utf8');
  assert.ok(worldSrc.includes('showGraduationSummaryModal'), 'World.js must show SMA Graduation Recap Modal');

  // 3. Panduan HP numbers match actual housing.js & career.js numbers accurately!
  const phoneSrc = fs.readFileSync(path.resolve('game/src/ui/smartphoneMenu.js'), 'utf8');
  assert.ok(phoneSrc.includes('Kos Sederhana (Rp500rb/bln)') && phoneSrc.includes('Rp2,3jt/bln') && phoneSrc.includes('Kecerdasan ≥ 55'));

  // 4. All Pillar 1.3 story flag callbacks are wired in dialogues!
  const budiDlg = fs.readFileSync(path.resolve('game/data/dialogues/dia_budi_school.json'), 'utf8');
  assert.ok(budiDlg.includes('fomo_save_awkward') && budiDlg.includes('budi_heart5_done') && budiDlg.includes('prolog_vision'));
  const raniDlg = fs.readFileSync(path.resolve('game/data/dialogues/dia_rani_game.json'), 'utf8');
  assert.ok(raniDlg.includes('fomo_spend_note') && raniDlg.includes('rani_heart5_done') && raniDlg.includes('prolog_vision'));
  const tegarDlg = fs.readFileSync(path.resolve('game/data/dialogues/dia_coach_gym.json'), 'utf8');
  assert.ok(tegarDlg.includes('canFreeCoachSession') && tegarDlg.includes('claim_free_coach_session'));
  const nadiaDlg = fs.readFileSync(path.resolve('game/data/dialogues/dia_nadia_kampus.json'), 'utf8');
  const hendraDlg = fs.readFileSync(path.resolve('game/data/dialogues/dia_hendra_kantor.json'), 'utf8');
  const ratnaDlg = fs.readFileSync(path.resolve('game/data/dialogues/dia_ratna_kos.json'), 'utf8');
  assert.ok(nadiaDlg.includes('post_sma_ambition') && hendraDlg.includes('post_sma_ambition') && ratnaDlg.includes('post_sma_ambition'));

  // 5. Zero stale Kampung Halaman lore labels in maps index, audio config, story.js, and characterCreate.js
  for (const rel of ['game/data/maps/index.json', 'game/data/audio.config.json', 'game/src/domain/story.js', 'game/src/ui/characterCreate.js', 'game/src/domain/ending.js']) {
    const txt = fs.readFileSync(path.resolve(rel), 'utf8');
    assert.equal(/Masjid Al-Harmoni|Gym Harmoni|Mini Mart Harmoni|SPBU Harmoni|Kota Harmoni/.test(txt), false, `Stale lore label in ${rel}`);
  }
});

test('36. v15.0 Dynamic Indonesian Tropical Weather Engine, Cozy Indoor Bonus & Visual Wiring', () => {
  assert.equal(Object.keys(WEATHER_TYPES).length, 4);
  // Day 1 Month 1 Year 1 is ALWAYS sunny for opening Prolog consistency
  assert.equal(getWeatherForDate({ day: 1, month: 1, year: 1 }, 999).id, 'cerah');
  // Deterministic per date + seed
  const wA = getWeatherForDate({ day: 14, month: 6, year: 1 }, 42);
  const wB = getWeatherForDate({ day: 14, month: 6, year: 1 }, 42);
  assert.equal(wA.id, wB.id);
  // Month end rollover in forecast (31 Juli -> 1 Agustus)
  const fcJul31 = getTomorrowForecast({ day: 31, month: 1, year: 1 }, 42);
  assert.equal(fcJul31.id, getWeatherForDate({ day: 1, month: 2, year: 1 }, 42).id);
  // Wet season has noticeably more rain days than dry season across 60 days
  let wetRain = 0, dryRain = 0;
  for (let d = 1; d <= 30; d++) {
    if (getWeatherForDate({ day: d, month: 5, year: 1 }, 77).isRainy) wetRain++;
    if (getWeatherForDate({ day: d, month: 1, year: 1 }, 77).isRainy) dryRain++;
  }
  assert.ok(wetRain >= dryRain, `Expected wet season rain (${wetRain}) >= dry season (${dryRain})`);
  // Cozy rain bonus on study & masjid prayer; zero bonus on sunny days
  assert.deepEqual(getWeatherActivityBonus('gerimis', 'pelajaran_sekolah').extraGains, { kecerdasan: 1 });
  assert.deepEqual(getWeatherActivityBonus('hujan_deras', 'doa_masjid').extraGains, { finansial: 1 });
  assert.equal(getWeatherActivityBonus('cerah', 'pelajaran_sekolah').extraGains, null);
  // Visual overlay & HUD wiring
  assert.ok(fs.existsSync(path.resolve('game/src/game/effects/weatherSystem.js')));
  const worldSrc = fs.readFileSync(path.resolve('game/src/game/scenes/World.js'), 'utf8');
  assert.ok(worldSrc.includes('WeatherSystem') && worldSrc.includes('getWeatherActivityBonus'));
  const hudSrc = fs.readFileSync(path.resolve('game/src/ui/hud.js'), 'utf8');
  assert.ok(hudSrc.includes('getWeatherForDate'));
});

test('37. v15.0 Educational Investment & Compounding Engine + Double-Entry INVESTASI Ledger Invariants', () => {
  assert.equal(INVESTMENT_INSTRUMENTS.length, 3);
  let inv = createInvestmentState();
  // Reject below minBuy
  assert.equal(buyInvestment(inv, 'deposito', 50000, 1, 1).ok, false);

  // Buy Deposito Rp200k + RDPU Rp100k + Saham Rp200k
  inv = buyInvestment(inv, 'deposito', 200000, 1, 1).investment;
  inv = buyInvestment(inv, 'rdpu', 100000, 1, 1).investment;
  inv = buyInvestment(inv, 'rdsaham', 200000, 1, 1).investment;
  assert.equal(getTotalPortfolioValue(inv), 500000);

  // Same-month early Deposito redemption charges 1% fee; RDPU charges 0% fee
  const earlyDep = sellInvestment(inv, 'deposito', 100000, 1, 1);
  assert.equal(earlyDep.ok, true);
  assert.equal(earlyDep.fee, 1000);
  assert.equal(earlyDep.netPayout, 99000);
  const rdpuSell = sellInvestment(earlyDep.investment, 'rdpu', 50000, 1, 1);
  assert.equal(rdpuSell.ok, true);
  assert.equal(rdpuSell.fee, 0);
  assert.equal(rdpuSell.netPayout, 50000);

  // Monthly settlement is idempotent & compounds positive/negative market mood cleanly
  const set1 = settleMonthlyInvestments(rdpuSell.investment, 2, 1, 42);
  assert.equal(set1.settled, true);
  assert.ok(set1.breakdown.length === 3);
  assert.ok(set1.headline.length > 15);
  assert.equal(getUnrealizedGain(set1.investment), getTotalPortfolioValue(set1.investment) - 350000);
  const setDup = settleMonthlyInvestments(set1.investment, 2, 1, 42);
  assert.equal(setDup.settled, false);

  // Double-entry ledger invariants for buy, +return, -return, and sell with early fee!
  let l = createLedger();
  l = addEntry(l, createAllowanceEntry(1, 1, 360, 1000000)).ledger;
  l = addEntry(l, createInvestmentBuyEntry(2, 1, 400000, 'Deposito & Saham', 480)).ledger;
  assert.equal(getCash(l), 600000);
  assert.equal(getInvestmentBalance(l), 400000);
  assert.equal(getNetWorth(l), 1000000);
  l = addEntry(l, createInvestmentReturnEntry(1, 2, 15000, 'Imbal hasil positif', 360)).ledger;
  assert.equal(getInvestmentBalance(l), 415000);
  l = addEntry(l, createInvestmentReturnEntry(1, 3, -5000, 'Koreksi saham', 360)).ledger;
  assert.equal(getInvestmentBalance(l), 410000);
  l = addEntry(l, createInvestmentSellEntry(2, 3, 100000, 'Deposito', 500)).ledger;
  l = addEntry(l, createExpenseEntry(2, 3, 'lainLain', 1000, 'Biaya cair awal Deposito', 500)).ledger;
  assert.equal(getInvestmentBalance(l), 310000);
  assert.equal(getCash(l), 699000);
  assert.equal(getNetWorth(l), 1009000);
  assert.equal(runInvariants(l).pass, true, 'Investment ledger failed double-entry invariants!');
  // Ending wealth evaluator counts Net Worth including Investment balance!
  const endingSrc = fs.readFileSync(path.resolve('game/src/domain/ending.js'), 'utf8');
  assert.ok(endingSrc.includes('getNetWorth'), 'ending.js must count getNetWorth including investments');
});

test('38. v15.0 Schema v5 -> v6 Migration preserves saves & initializes investment portfolio', () => {
  assert.ok(SCHEMA_VERSION >= 6);
  let l = createLedger();
  l = addEntry(l, createAllowanceEntry(1, 1, 360)).ledger;
  const v5Save = {
    schemaVersion: 5,
    character: { name: 'Nadia', gender: 'f' },
    ledger: l,
    clock: { day: 10, month: 1, year: 1, timeOfDay: 540 },
    lifeStage: { stage: 'sma', age: 17 }
  };
  const migrated = migrateSave(v5Save);
  assert.equal(migrated.schemaVersion, SCHEMA_VERSION);
  assert.ok(migrated.investment && migrated.investment.holdings?.deposito && migrated.investment.holdings?.rdpu && migrated.investment.holdings?.rdsaham);
  assert.equal(getTotalPortfolioValue(migrated.investment), 0);
  assert.equal(validateSave(migrated).valid, true);
});

test('39. v15.0 Smartphone Investasi, Galeri Kenangan 16:9, Weather Strip & Monthly Report Investment Wiring', () => {
  const phoneSrc = fs.readFileSync(path.resolve('game/src/ui/smartphoneMenu.js'), 'utf8');
  assert.ok(phoneSrc.includes('Galeri Kenangan') && phoneSrc.includes('Putar Ulang Bab'), 'Smartphone Profil must include Galeri Kenangan 16:9');
  assert.ok(phoneSrc.includes('INVESTMENT_INSTRUMENTS') && phoneSrc.includes('buyInvestment') && phoneSrc.includes('sellInvestment'), 'Smartphone Tabungan must include interactive Investasi tab');
  assert.ok(phoneSrc.includes('ph-weather-strip') && phoneSrc.includes('getTomorrowForecast'), 'Smartphone Beranda must show live weather & tomorrow forecast');
  assert.ok(phoneSrc.includes('Cuaca Tropis Dinamis') && phoneSrc.includes('Investasi & Bunga Majemuk') && phoneSrc.includes('Kerja Bantu Akhir Pekan'), 'Panduan HP must document all v15.0 features');
  const worldSrc = fs.readFileSync(path.resolve('game/src/game/scenes/World.js'), 'utf8');
  assert.ok(worldSrc.includes('settleMonthlyInvestments') && worldSrc.includes('onPlayStoryChapter: (chapterId, replayMode = false)'), 'World.js must settle monthly investments & forward replayMode');
  const repSrc = fs.readFileSync(path.resolve('game/src/ui/monthlyReportModal.js'), 'utf8');
  assert.ok(repSrc.includes('Portofolio Investasi'), 'Monthly report modal must display investment returns & market mood');
  // Hotfix v15.0.1 regression guard: HUD Menu HP button MUST pass explicit 'home' (never raw PointerEvent) & smartphone validates app IDs!
  const hudSrc = fs.readFileSync(path.resolve('game/src/ui/hud.js'), 'utf8');
  assert.ok(hudSrc.includes("onOpenSmartphone('home')"), 'HUD Menu HP click must pass explicit home string');
  assert.ok(phoneSrc.includes('VALID_PHONE_APPS'), 'smartphoneMenu must whitelist valid app IDs and default to home');
});

test('40. v15.0 Kerja Bantu Akhir Pekan (4 SMA NPCs: Rian, Bang Dodi, Mbak Maya, Pak Anto) & Anti-Exploit Cap', () => {
  const dlgSrc = fs.readFileSync(path.resolve('game/src/ui/dialogueBox.js'), 'utf8');
  assert.ok(dlgSrc.includes('canWeekendHelp') && dlgSrc.includes("case 'weekend_side_hustle':") && dlgSrc.includes('lastWeekendHelpAbsDay'));

  const weekendNpcs = [
    { file: 'dia_maya_minimarket.json', map: 'minimarket', amount: 35000 },
    { file: 'dia_doni_spbu.json', map: 'spbu', amount: 35000 },
    { file: 'dia_cindy_kosmetik.json', map: 'toko_kosmetik', amount: 30000 },
    { file: 'dia_pak_anto_hub.json', map: 'town_hub', amount: 25000 }
  ];
  for (const w of weekendNpcs) {
    const data = JSON.parse(fs.readFileSync(path.resolve('game/data/dialogues', w.file), 'utf8'));
    assert.ok(data.nodes.weekend_help_done, `${w.file} missing weekend_help_done node`);
    const ch = (data.nodes.start?.choices || []).find(c =>
      Array.isArray(c.effects) && c.effects.some(e => e.type === 'weekend_side_hustle')
    );
    assert.ok(ch, `${w.file} missing weekend_side_hustle choice`);
    assert.equal(ch.showIf?.weekend, true);
    assert.equal(ch.showIf?.canWeekendHelp, true);
    assert.ok(ch.showIf?.maps?.includes(w.map));
    assert.equal(ch.effects[0].amount, w.amount);
  }
});

test('41. v17.1 Compact Citampi Pusat Kota (96x60), 19 Individual Rukos, Zero-Jitter Camera, Stair/Fence Depth & Clean Danau UMKM', () => {
  const kota = JSON.parse(fs.readFileSync(path.resolve('game/data/maps/kota_pusat.layout.json'), 'utf8'));
  assert.equal(kota.world.widthTiles, 96);
  assert.equal(kota.world.heightTiles, 60);
  assert.equal(kota.terrain.assetId, 'terrain_plate_kota_v17');
  assert.ok(fs.existsSync(path.resolve('game/assets/terrain/terrain_plate_kota_v17.png')));
  assert.ok(kota.objects.length >= 34, `Expected >= 34 individual metropolitan structures, got ${kota.objects.length}`);
  assert.ok(!kota.objects.some(o => o.assetId === 'bld_kampus'), 'Universitas should be separated out of Pusat Kota into its own future district');
  const stairs = kota.props.filter(p => p.assetId === 'prop_tangga_trotoar');
  assert.ok(stairs.length >= 3, 'Expected >= 3 walkable elevated plaza staircases');
  assert.ok(stairs.every(s => s.floorLayer === true), 'All staircases MUST be floorLayer so player walks ON TOP of them');
  assert.ok(kota.props.filter(p => p.assetId === 'prop_pos_parkir').length === 5, 'Expected 5 dedicated walled parking lots for all 5 monumental buildings');
  assert.ok(kota.props.filter(p => p.assetId.startsWith('prop_umkm_')).length === 3, 'Expected 3 lakeside UMKM booths');
  assert.ok(Array.isArray(kota.lakeZones) && kota.lakeZones.length >= 1, 'Expected organic lake shimmer zone metadata');
  assert.ok(Array.isArray(kota.iceCreamVendorPath) && kota.iceCreamVendorPath.length >= 5, 'Expected lakeside stone walkway route for random ice-cream vendor');
  assert.ok(Array.isArray(kota.powerLines) && kota.powerLines.length >= 7, 'Expected >= 7 urban overhead powerLines');
  assert.ok(kota.world.spawns && kota.world.spawns.default && kota.world.spawns.from_kantor, 'Expected world.spawns in kota_pusat');

  // Verify ALL 19 individual shophouses, buildings, houses, lakeside/UMKM/parking props & ice-cream vendor sprite exist on disk
  for (const rel of [
    'assets/buildings/bld_kantor.png',
    'assets/buildings/bld_apartemen.png',
    'assets/buildings/bld_hunian_kos.png',
    'assets/buildings/bld_dekor_mall.png',
    'assets/buildings/bld_dekor_bank.png',
    'assets/buildings/bld_dekor_bioskop.png',
    'assets/buildings/bld_dekor_hotel.png',
    'assets/buildings/bld_dekor_menara.png',
    'assets/buildings/bld_ruko_kopi.png',
    'assets/buildings/bld_ruko_bakery.png',
    'assets/buildings/bld_ruko_ramen.png',
    'assets/buildings/bld_ruko_resto.png',
    'assets/buildings/bld_ruko_indomart.png',
    'assets/buildings/bld_ruko_apotek.png',
    'assets/buildings/bld_ruko_buku.png',
    'assets/buildings/bld_ruko_butik.png',
    'assets/buildings/bld_ruko_barber.png',
    'assets/buildings/bld_ruko_tech.png',
    'assets/buildings/bld_ruko_creative.png',
    'assets/buildings/bld_rumah_minimalis_1.png',
    'assets/buildings/bld_rumah_minimalis_2.png',
    'assets/buildings/bld_rumah_minimalis_3.png',
    'assets/buildings/bld_rumah_minimalis_4.png',
    'assets/buildings/bld_rumah_minimalis_5.png',
    'assets/buildings/bld_rumah_minimalis_6.png',
    'assets/buildings/bld_cluster_minimalis_1.png',
    'assets/buildings/bld_cluster_minimalis_2.png',
    'assets/buildings/bld_cluster_warga_1.png',
    'assets/buildings/bld_cluster_warga_2.png',
    'assets/props/prop_umkm_kopi.png',
    'assets/props/prop_umkm_kuliner.png',
    'assets/props/prop_umkm_kriya.png',
    'assets/props/prop_gerbang_taman.png',
    'assets/props/prop_dermaga_danau.png',
    'assets/props/prop_gazebo_danau.png',
    'assets/props/prop_pos_parkir.png',
    'assets/props/prop_pagar_parkir_h.png',
    'assets/props/prop_pagar_parkir_v.png',
    'assets/props/prop_mobil_topdown_1.png',
    'assets/props/prop_mobil_topdown_2.png',
    'assets/props/prop_mobil_topdown_3.png',
    'assets/props/prop_lampu_taman_klasik.png',
    'assets/props/prop_lampu_taman_ganda.png',
    'assets/props/prop_pohon_rindang_danau.png',
    'assets/props/prop_pohon_tabebuya.png',
    'assets/props/prop_teratai_danau.png',
    'assets/props/prop_batu_alang_danau.png',
    'assets/props/prop_tong_pilah_kota.png',
    'assets/props/prop_rambu_sepeda_kota.png',
    'assets/characters/npc_penjual_eskrim.png'
  ]) {
    assert.ok(fs.existsSync(path.resolve('game', rel)), `Missing v17.1 metropolitan asset: ${rel}`);
  }

  // Verify random non-interactive ice-cream vendor, zero-jitter camera & new parked scooter asset
  const ambSrc = fs.readFileSync(path.resolve('game/src/game/effects/ambientLifeSystem.js'), 'utf8');
  assert.ok(ambSrc.includes('_spawnIceCreamVendor') && ambSrc.includes('_updateIceCreamVendor') && ambSrc.includes('_spawnLakeGlints'), 'AmbientLifeSystem must wire random ice-cream vendor & lake shimmer');
  const mainSrc = fs.readFileSync(path.resolve('game/src/game/main.js'), 'utf8');
  assert.ok(mainSrc.includes('roundPixels: false'), 'main.js must disable roundPixels to prevent fractional camera scroll jitter');
  const preloadSrc = fs.readFileSync(path.resolve('game/src/game/scenes/Preload.js'), 'utf8');
  assert.ok(preloadSrc.includes("'prop_motor_parkir', 'assets/props/prop_motor_biru.png'"), 'Parked motor must use new prop_motor_biru.png asset');

  // Zero building-to-building footprint overlaps in Pusat Kota
  for (let i = 0; i < kota.objects.length; i++) {
    const a = kota.objects[i];
    const ax0 = a.x - (a.footprint?.w || 4) / 2, ax1 = a.x + (a.footprint?.w || 4) / 2;
    const ay0 = a.y - (a.footprint?.h || 2), ay1 = a.y;
    for (let j = i + 1; j < kota.objects.length; j++) {
      const b = kota.objects[j];
      const bx0 = b.x - (b.footprint?.w || 4) / 2, bx1 = b.x + (b.footprint?.w || 4) / 2;
      const by0 = b.y - (b.footprint?.h || 2), by1 = b.y;
      assert.equal(ax0 < bx1 && ax1 > bx0 && ay0 < by1 && ay1 > by0, false, `Pusat Kota building overlap: ${a.id} vs ${b.id}`);
    }
  }

  // Camera zoom, rooftop-label removal, IN door markers, zoom-aware Lighting/Weather & PromptText
  const mmSrc = fs.readFileSync(path.resolve('game/src/game/mapManager.js'), 'utf8');
  assert.ok(mmSrc.includes('setZoom(targetZoom)'), 'MapManager must apply closer Citampi gameplay camera zoom');
  assert.equal(mmSrc.includes('[Pasca-SMA]'), false, 'MapManager must NOT render cluttered dark rooftop text badges above buildings');
  const lightSrc = fs.readFileSync(path.resolve('game/src/game/effects/lightingSystem.js'), 'utf8');
  assert.ok(lightSrc.includes('cam.worldView') && lightSrc.includes('(1 / this._rtScale) / zoom'), 'LightingSystem must compensate for camera zoom');
  const weatherSrc = fs.readFileSync(path.resolve('game/src/game/effects/weatherSystem.js'), 'utf8');
  assert.ok(weatherSrc.includes('this._gfx.setScale(1 / zoom)'), 'WeatherSystem must compensate for camera zoom');
  const worldSrc = fs.readFileSync(path.resolve('game/src/game/scenes/World.js'), 'utf8');
  assert.ok(worldSrc.includes('_positionPromptText()'), 'World.js must zoom-compensate bottom interaction prompt');
  assert.ok(mmSrc.includes('updateOcclusionFade') && worldSrc.includes('updateOcclusionFade'), 'Buildings must smoothly fade semi-transparent when player walks behind them');
});

test('42. v18.0 Living World: Player & NPC Sitting, Multi-Angle Benches, Commuting/Passersby, Sealed Gaps & Zero-Vibration 720p 2x Zoom', async () => {
  // 1. Player M/F dedicated sitting spritesheets (144x64 = 3x 48x64)
  for (const rel of ['assets/characters/char_player_m_sit.png', 'assets/characters/char_player_f_sit.png']) {
    const full = path.resolve('game', rel);
    assert.ok(fs.existsSync(full), `Missing player sitting sheet: ${rel}`);
    const buf = fs.readFileSync(full);
    assert.equal(buf.readUInt32BE(16), 144, `${rel} width must be 144`);
    assert.equal(buf.readUInt32BE(20), 64, `${rel} height must be 64`);
  }

  // 2. Multi-angle benches & urban gap-filler props
  for (const rel of [
    'assets/props/prop_bangku_kota_kanan.png',
    'assets/props/prop_bangku_kota_kiri.png',
    'assets/props/prop_bangku_kota_belakang.png',
    'assets/props/prop_bangku_danau_kanan.png',
    'assets/props/prop_bangku_danau_kiri.png',
    'assets/props/prop_bangku_danau_belakang.png',
    'assets/props/prop_rak_sepeda_kota.png',
    'assets/props/prop_peta_kota_sign.png',
    'assets/props/prop_pagar_sambung.png',
    'assets/props/prop_planter_sudut.png'
  ]) {
    assert.ok(fs.existsSync(path.resolve('game', rel)), `Missing v18.0 prop: ${rel}`);
  }

  // 3. All 40 companion 10-frame NPC action sheets (480x64 = 4-Dir Walk + 3-Angle Sit) while preserving 288x64 originals!
  const actDir = path.resolve('game/assets/npcs/actions');
  const actFiles = fs.readdirSync(actDir).filter(f => f.endsWith('_act.png'));
  assert.ok(actFiles.length >= 40, `Expected >=40 NPC action sheets, got ${actFiles.length}`);
  for (const f of actFiles) {
    const buf = fs.readFileSync(path.join(actDir, f));
    assert.equal(buf.readUInt32BE(16), 480, `${f} width must be 480 (10 x 48px 4-dir walk + 3-angle sit)`);
    assert.equal(buf.readUInt32BE(20), 64, `${f} height must be 64`);
  }

  // 4. Living World dialogues: portraitless stranger bench, anime-portrait known bench & street greetings
  const { buildStrangerBenchDialogue, buildKnownNpcBenchDialogue, buildStreetGreeting } = await import('../src/domain/livingWorldDialogues.js');
  const strangerDlg = buildStrangerBenchDialogue({ id: 'warga_pemuda_trendy', assetId: 'npc_warga_pemuda_trendy' }, 0);
  assert.equal(strangerDlg.showNpcPortrait, false, 'Stranger bench dialogue MUST hide NPC portrait');
  assert.ok(strangerDlg.lines.length >= 2 && strangerDlg.lines[0].speaker === 'player', 'Stranger dialogue must include polite ask & reply');

  const budiBench = buildKnownNpcBenchDialogue('npc_budi', 'Budi', 0);
  assert.equal(budiBench.showNpcPortrait, true, 'Known NPC bench dialogue must show anime portrait');
  assert.ok(budiBench.lines[0].text.toLowerCase().includes('bud'), 'Budi bench dialogue should be tailored to Budi');

  const raniStreet = buildStreetGreeting('npc_rani', 'Rani', 0);
  assert.equal(raniStreet.showNpcPortrait, true, 'Canonical NPC street greeting must show anime portrait');
  assert.ok(raniStreet.lines.length >= 1, 'Street greeting must return flowing choice-less lines');

  // 5. Layouts: sealed building side gaps in kota_pusat + multi-angle benches in BOTH kota_pusat & town_hub
  const kota = JSON.parse(fs.readFileSync(path.resolve('game/data/maps/kota_pusat.layout.json'), 'utf8'));
  const hub = JSON.parse(fs.readFileSync(path.resolve('game/data/maps/town_hub.layout.json'), 'utf8'));
  const kotaPropIds = new Set((kota.props || []).map(p => p.assetId));
  const hubPropIds = new Set((hub.props || []).map(p => p.assetId));
  assert.ok(kotaPropIds.has('prop_pagar_sambung') && kotaPropIds.has('prop_planter_sudut') && kotaPropIds.has('prop_rak_sepeda_kota') && kotaPropIds.has('prop_peta_kota_sign'), 'kota_pusat must physically seal building side gaps with fences/planters/bikes/signs');
  assert.ok(kotaPropIds.has('prop_bangku_danau_belakang') && kotaPropIds.has('prop_bangku_danau_kiri') && kotaPropIds.has('prop_bangku_danau_kanan'), 'kota_pusat must place multi-angle lakeside benches');
  assert.ok(hubPropIds.has('prop_bangku_danau_belakang') && hubPropIds.has('prop_bangku_danau_kanan') && hubPropIds.has('prop_bangku_danau_kiri'), 'town_hub must place multi-angle park benches');

  // 6. Code integration: sitting, commuting, portraitless quick dialogue, passersby & 720p exact integer 2.0x zoom
  const mainSrc = fs.readFileSync(path.resolve('game/src/game/main.js'), 'utf8');
  const htmlSrc = fs.readFileSync(path.resolve('game/index.html'), 'utf8');
  const mmSrc = fs.readFileSync(path.resolve('game/src/game/mapManager.js'), 'utf8');
  const playerSrc = fs.readFileSync(path.resolve('game/src/game/player.js'), 'utf8');
  const npcSrc = fs.readFileSync(path.resolve('game/src/game/npc.js'), 'utf8');
  const dlgSrc = fs.readFileSync(path.resolve('game/src/ui/dialogueBox.js'), 'utf8');
  const ambSrc = fs.readFileSync(path.resolve('game/src/game/effects/ambientLifeSystem.js'), 'utf8');
  const worldSrc = fs.readFileSync(path.resolve('game/src/game/scenes/World.js'), 'utf8');

  assert.ok(mainSrc.includes('width: 1280, height: 720'), 'main.js must use 1280x720 logical framebuffer for exact integer 2.0x zoom');
  assert.ok(htmlSrc.includes('image-rendering: auto'), 'index.html must use image-rendering: auto on canvas to eliminate CSS nearest-neighbor crawling');
  assert.ok(mmSrc.includes('const targetZoom = 2.0;') && mmSrc.includes('_outdoorBenches'), 'MapManager must use exact integer 2.0x zoom & outdoor bench registry');
  assert.ok(worldSrc.includes('_onPostUpdateSnap') && worldSrc.includes("int.type === 'bench'"), 'World.js must snap camera cleanly & handle bench interactions');
  assert.ok(playerSrc.includes('sitOnBench(') && playerSrc.includes('standUp('), 'PlayerController must implement sitOnBench & standUp');
  assert.ok(npcSrc.includes('syncNPCs(') && npcSrc.includes('getBenchOccupants(') && npcSrc.includes('buildStreetGreeting'), 'NPCManager must implement natural commuting, bench occupancy & street greetings');
  assert.ok(dlgSrc.includes('export function showQuickDialogue('), 'dialogueBox.js must export portraitless-capable showQuickDialogue');
  assert.ok(ambSrc.includes('_spawnPassersby') && ambSrc.includes('_updatePassersby'), 'AmbientLifeSystem must spawn continuous decorative sidewalk passersby');
});

test('43. v19.0 Lake Ripples, HarmoniOS Telepon App (22:00 Sleep Guard), Portrait Phone & Auto-Landscape Real Zoomable World Map', async () => {
  // 1. Lake animated water ripples in AmbientLifeSystem
  const ambSrc = fs.readFileSync(path.resolve('game/src/game/effects/ambientLifeSystem.js'), 'utf8');
  assert.ok(
    ambSrc.includes('_spawnSingleLakeRipple') && ambSrc.includes('_updateLakeRipples') && ambSrc.includes('_lakeRippleGfx'),
    'AmbientLifeSystem must render random animated water ripples on Danau Harmoni'
  );

  // 2. Real full world maps exist as crisp WebP (buildings + roads + decor ONLY, zero NPCs/animals)
  for (const rel of ['assets/maps/worldmap_town_hub.webp', 'assets/maps/worldmap_kota_pusat.webp']) {
    const full = path.resolve('game', rel);
    assert.ok(fs.existsSync(full), `Missing real world map image: ${rel}`);
    const stat = fs.statSync(full);
    assert.ok(stat.size > 50_000, `World map ${rel} unexpectedly small (${stat.size} bytes)`);
  }

  // 3. Personalized Phone Call Engine + 22:00 Sleeping Guard
  const { isPhoneSleepHour, canCallNpc, buildPhoneCallDialogue } = await import('../src/domain/phoneCallDialogues.js');
  const { NPC_REGISTRY } = await import('../src/domain/affinity.js');

  assert.equal(isPhoneSleepHour({ timeOfDay: 22 * 60 }), true, '22:00 must be sleeping hour');
  assert.equal(isPhoneSleepHour({ timeOfDay: 23 * 60 + 30 }), true, '23:30 must be sleeping hour');
  assert.equal(isPhoneSleepHour({ timeOfDay: 2 * 60 }), true, '02:00 must be sleeping hour');
  assert.equal(isPhoneSleepHour({ timeOfDay: 5 * 60 }), false, '05:00 must be awake');
  assert.equal(isPhoneSleepHour({ timeOfDay: 21 * 60 + 59 }), false, '21:59 must be awake');

  // Budi locked before first school encounter, unlocked after ch1_sekolah
  assert.equal(canCallNpc('npc_budi', { story: { seenChapters: [] }, lifeStage: { stage: 'sma' } }).ok, false);
  assert.equal(canCallNpc('npc_budi', { story: { seenChapters: ['ch1_sekolah'] }, lifeStage: { stage: 'sma' } }).ok, true);

  // Calling Budi at 22:15 -> unanswered sleeping dialogue!
  const sleepCall = buildPhoneCallDialogue('npc_budi', {
    currentMap: 'home',
    clock: { day: 1, month: 1, year: 1, timeOfDay: 22 * 60 + 15 },
    story: { seenChapters: ['ch1_sekolah'] }
  });
  assert.equal(sleepCall.answered, false, 'Call at 22:15 must go unanswered');
  assert.equal(sleepCall.sleeping, true);
  assert.equal(sleepCall.showNpcPortrait, false);
  assert.ok(/tidur|molor|diangkat/i.test(sleepCall.lines[0].text), 'Unanswered call must explain NPC may be asleep');

  // Calling Budi at 10:00 weekday -> answered with live location (SMA Negeri 1)!
  const budiDayCall = buildPhoneCallDialogue('npc_budi', {
    currentMap: 'home',
    clock: { day: 1, month: 1, year: 1, timeOfDay: 10 * 60 },
    story: { seenChapters: ['ch1_sekolah'] },
    lifeStage: { stage: 'sma' }
  });
  assert.equal(budiDayCall.answered, true, 'Call at 10:00 must be answered');
  assert.equal(budiDayCall.showNpcPortrait, true);
  assert.ok(budiDayCall.lines[1].text.includes('SMA Negeri 1'), `Budi should report SMA Negeri 1, got: ${budiDayCall.lines[1].text}`);

  // Calling Ibu while player is ALSO at home -> playful same-map line!
  const ibuSameMap = buildPhoneCallDialogue('npc_ibu', {
    currentMap: 'home',
    clock: { day: 1, month: 1, year: 1, timeOfDay: 8 * 60 }
  });
  assert.equal(ibuSameMap.answered, true);
  assert.ok(ibuSameMap.lines[1].text.includes('Rumah'), 'Same-map call should playfully mention being in the same place');

  // All 15 canonical NPCs produce valid awake & sleeping phone dialogues
  for (const npcId of Object.keys(NPC_REGISTRY)) {
    const res = buildPhoneCallDialogue(npcId, {
      currentMap: 'town_hub',
      clock: { day: 1, month: 1, year: 1, timeOfDay: 11 * 60 },
      story: { seenChapters: ['ch1_sekolah'] }
    });
    assert.equal(res.answered, true, `Awake call failed for ${npcId}`);
    assert.ok(res.lines.length >= 2, `Expected multi-line phone dialogue for ${npcId}`);
  }

  // 4. Portrait Phone (9:17) + Auto-Landscape World Map + Telepon App wired in SmartphoneMenu, phoneApps & CSS
  const phoneSrc = fs.readFileSync(path.resolve('game/src/ui/smartphoneMenu.js'), 'utf8');
  const petaSrc = fs.readFileSync(path.resolve('game/src/ui/phoneApps/petaApp.js'), 'utf8');
  const cssSrc = fs.readFileSync(path.resolve('game/src/ui/tokens.css'), 'utf8');
  assert.ok(phoneSrc.includes('function renderTelepon()') && phoneSrc.includes("phoneCard.classList.toggle('is-landscape', safeAppId === 'peta')"), 'Smartphone must wire Telepon app & auto-landscape rotation for Peta Dunia');
  assert.ok(petaSrc.includes('worldmap_town_hub.webp') && petaSrc.includes('worldmap_kota_pusat.webp') && petaSrc.includes('worldmap_distrik_kampus.webp') && petaSrc.includes('pinchStartDist'), 'Peta Dunia must render zoomable real full world maps with pinch/wheel zoom');
  assert.ok(cssSrc.includes('width: 266px;') && cssSrc.includes('height: 506px;') && cssSrc.includes('.lj-phone-card.is-landscape'), 'CSS must enforce sleek 9:17 portrait phone and rotated landscape phone for Peta Dunia');
});

test('44. v20.0 Distrik Kampus — Universitas Barox (Rocky River, Swans/Ducks, Ripples, Stone Walls, Gate, Parking, Bus, Ojek & World Map)', () => {
  // 1. Layout & Terrain Integrity
  const layout = JSON.parse(fs.readFileSync(path.resolve('game/data/maps/distrik_kampus.layout.json'), 'utf8'));
  assert.equal(layout.id, 'distrik_kampus');
  assert.equal(layout.displayName, 'Universitas Barox');
  assert.equal(layout.type, 'exterior');
  assert.equal(layout.world.widthTiles, 96);
  assert.equal(layout.world.heightTiles, 72);
  assert.ok(Array.isArray(layout.riverZones) && layout.riverZones.length === 1, 'Must define horizontal rocky riverZone');
  assert.ok(layout.riverZones[0].swans >= 3 && layout.riverZones[0].ducks >= 4, 'Must spawn swimming swans & ducks');
  assert.equal(layout.riverZones[0].bridges.length, 3, 'Must have 3 river bridges');
  assert.ok(layout.objects.length >= 10, 'Must place 5 main campus buildings + south college-town rukos');
  assert.ok(layout.props.some(p => p.assetId === 'prop_gerbang_unibarox'), 'Must place UNIVERSITAS BAROX main gate');
  assert.ok(layout.props.some(p => p.assetId === 'prop_pos_satpam_kampus'), 'Must place Pos Satpam Kampus');
  assert.ok(layout.props.some(p => p.assetId === 'prop_pagar_batu_h') && layout.props.some(p => p.assetId === 'prop_pagar_batu_v'), 'Must frame map with stone perimeter walls');
  assert.ok(layout.props.some(p => p.assetId === 'prop_kanopi_parkir'), 'Must feature shaded parking canopies');
  assert.ok(layout.props.some(p => p.assetId === 'prop_jembatan_kampus_utama') && layout.props.some(p => p.assetId === 'prop_jembatan_kayu_batu'), 'Must feature main & side river bridges');
  assert.ok(layout.interactables.some(i => i.type === 'bus_stop' && i.originArea === 'distrik_kampus'), 'Must have Halte Bus Kampus');
  assert.ok(layout.interactables.some(i => i.type === 'door' && i.targetMap === 'kampus'), 'Must link Gedung Rektorat door to kampus interior');

  // 2. All 20 new v20.0 assets + terrain plate + real WebP world map exist on disk!
  const requiredFiles = [
    'assets/terrain/terrain_plate_kampus_v20.png',
    'assets/maps/worldmap_distrik_kampus.webp',
    'assets/buildings/bld_kampus_fakultas.png',
    'assets/buildings/bld_kampus_auditorium.png',
    'assets/props/prop_gerbang_unibarox.png',
    'assets/props/prop_pos_satpam_kampus.png',
    'assets/props/prop_pagar_batu_h.png',
    'assets/props/prop_pagar_batu_v.png',
    'assets/props/prop_pagar_batu_sudut.png',
    'assets/props/prop_pagar_sungai_batu.png',
    'assets/props/prop_jembatan_kampus_utama.png',
    'assets/props/prop_jembatan_kayu_batu.png',
    'assets/props/prop_pergola_kayu.png',
    'assets/props/prop_tugu_unibarox.png',
    'assets/props/prop_kanopi_parkir.png',
    'assets/props/prop_mading_kampus.png',
    'assets/props/prop_batu_sungai_1.png',
    'assets/props/prop_batu_sungai_2.png',
    'assets/props/prop_planter_kampus.png',
    'assets/props/critter_angsa.png',
    'assets/props/critter_itik.png',
    'assets/npcs/npc_satpam_kampus.png',
    'assets/npcs/actions/npc_satpam_kampus_act.png'
  ];
  for (const rel of requiredFiles) {
    const full = path.resolve('game', rel);
    assert.ok(fs.existsSync(full), `Missing v20.0 campus asset: ${rel}`);
  }
  // Verify exact spritesheet PNG dimensions for swans, ducks & 6-frame Satpam!
  const pngDims = (rel) => {
    const buf = fs.readFileSync(path.resolve('game', rel));
    return { w: buf.readUInt32BE(16), h: buf.readUInt32BE(20) };
  };
  assert.deepEqual(pngDims('assets/props/critter_angsa.png'), { w: 160, h: 36 });
  assert.deepEqual(pngDims('assets/props/critter_itik.png'), { w: 128, h: 28 });
  assert.deepEqual(pngDims('assets/npcs/npc_satpam_kampus.png'), { w: 288, h: 64 });
  assert.deepEqual(pngDims('assets/npcs/actions/npc_satpam_kampus_act.png'), { w: 480, h: 64 });

  // 3. Swimming Swans/Ducks + Natural River Ripples wired in AmbientLifeSystem
  const ambSrc = fs.readFileSync(path.resolve('game/src/game/effects/ambientLifeSystem.js'), 'utf8');
  assert.ok(ambSrc.includes('_spawnRiverLife') && ambSrc.includes('_updateRiverLife') && ambSrc.includes('critter_angsa') && ambSrc.includes('critter_itik'), 'AmbientLifeSystem must animate swimming swans/ducks & river ripples');

  // 4. World Atlas, Ojek Online, Vehicle & Campus Citizens integration
  assert.equal(resolveAreaForMap('distrik_kampus'), 'distrik_kampus');
  assert.equal(resolveAreaForMap('kampus'), 'distrik_kampus');
  assert.ok(WORLD_AREAS.distrik_kampus && WORLD_AREAS.distrik_kampus.buildings.length >= 9);
  const ojekCtx = getOjekAreaContext('distrik_kampus');
  assert.equal(ojekCtx.areaId, 'distrik_kampus');
  assert.equal(ojekCtx.isIndoor, false);
  assert.ok(ojekCtx.destinations.length >= 9, 'Ojek Online must list Universitas Barox drop-offs');
  assert.equal(canMountVehicle({ gasoline: 80 }, 'distrik_kampus').canMount, true, 'Motorcycle must be rideable in Universitas Barox');

  const kampusDayNpcs = getAmbientCitizensAtMap('distrik_kampus', { timeOfDay: 10 * 60 });
  const kampusCanon = getNPCsAtMap('distrik_kampus', { day: 1, month: 1, year: 2, timeOfDay: 10 * 60 }, { lifeStage: 'post_sma' });
  assert.ok(kampusCanon.some(n => n.id === 'npc_pak_slamet' || n.assetId === 'npc_satpam_kampus'), 'Pak Slamet (Satpam Kampus) must guard the gate');
  assert.ok(kampusDayNpcs.length >= 2, 'Universitas Barox must be lively with students & lecturers');
});

test('45. v21.0 Fase 1: 100% Unified Lore, Lazy Terrain VRAM Optimization, HarmoniOS Dock + Live Badges & Exterior Micro-Interactions', () => {
  // 1. Automated Lore Consistency Linter across ALL active src/ and data/ files!
  const forbiddenLore = /(Universitas Harmoni|Kota Harmoni|SMA Negeri 1 Harmoni|Masjid Al-Harmoni|SPBU Harmoni|Gym Harmoni)/;
  const walkFiles = (dir, ext) => {
    const out = [];
    for (const ent of fs.readdirSync(dir, { withFileTypes: true })) {
      const full = path.join(dir, ent.name);
      if (ent.isDirectory()) out.push(...walkFiles(full, ext));
      else if (ent.name.endsWith(ext) && !ent.name.startsWith('asset-briefs') && !ent.name.startsWith('furniture-catalog')) out.push(full);
    }
    return out;
  };
  const checked = [...walkFiles(path.resolve('game/src'), '.js'), ...walkFiles(path.resolve('game/data'), '.json')];
  for (const fp of checked) {
    const txt = fs.readFileSync(fp, 'utf8');
    const m = txt.match(forbiddenLore);
    assert.equal(m, null, `Legacy lore "${m?.[0]}" still found in ${path.relative(process.cwd(), fp)}`);
  }

  // 2. Dead legacy terrain bloat removed & Preload.js no longer eagerly decodes unused/giant exterior terrain plates!
  for (const dead of [
    'assets/terrain/terrain_plate_v1.png',
    'assets/terrain/terrain_plate_hub.png',
    'assets/terrain/terrain_plate_hub_v7.png',
    'assets/terrain/terrain_plate_hub_v8.png',
    'assets/terrain/terrain_plate_kota_v8.png',
    'assets/terrain/terrain_plate_kota_v16.png',
    'assets/buildings/bld_game_center_v4.png'
  ]) {
    assert.equal(fs.existsSync(path.resolve('game', dead)), false, `Dead legacy file should be deleted: ${dead}`);
  }
  const preloadSrc = fs.readFileSync(path.resolve('game/src/game/scenes/Preload.js'), 'utf8');
  assert.equal(preloadSrc.includes("this.load.image('terrain_plate_kota_v16'"), false, 'Preload must not load unused terrain_plate_kota_v16');
  assert.equal(preloadSrc.includes("this.load.image('terrain_plate_kampung_v10'"), false, 'Active exterior terrain plates must be lazy-loaded in MapManager');
  assert.equal(preloadSrc.includes("this.load.image('terrain_plate_kota_v17'"), false, 'Active exterior terrain plates must be lazy-loaded in MapManager');
  assert.equal(preloadSrc.includes("this.load.image('terrain_plate_kampus_v20'"), false, 'Active exterior terrain plates must be lazy-loaded in MapManager');

  const mmSrc = fs.readFileSync(path.resolve('game/src/game/mapManager.js'), 'utf8');
  assert.ok(mmSrc.includes('EXTERIOR_TERRAIN_PATHS') && mmSrc.includes('_ensureTerrainPlateLoaded') && mmSrc.includes('texMgr.remove'), 'MapManager must lazy-load exterior terrain plates & evict inactive plates from VRAM');

  // 3. Modularized phoneApps + HarmoniOS Bottom Dock + Live Notification Badges!
  const cleanBadges = computePhoneBadges({
    lifeStage: { stage: 'sma', age: 17 },
    clock: { day: 1, month: 1, year: 1 },
    housing: { currentHousingId: 'rumah_ortu', rentOverdue: false },
    career: {},
    affinity: {},
    story: { seenChapters: [] },
    missions: [{ id: 'M1', completed: false }]
  });
  assert.equal(cleanBadges.hudAlertCount, 0, 'Fresh day-1 state should have 0 urgent red HUD alerts');
  assert.equal(cleanBadges.perApp.misi?.text, '1');
  assert.equal(cleanBadges.perApp.misi?.tone, 'info');

  // Trigger multiple urgent alerts: overdue rent + Stage 5 Budi unseen heart + broken charger!
  const urgentBadges = computePhoneBadges({
    lifeStage: { stage: 'post_sma', age: 18 },
    clock: { day: 5, month: 2, year: 2 },
    housing: { currentHousingId: 'kos_sederhana', rentOverdue: true },
    career: { collegeTierId: 'reguler' },
    affinity: { npc_budi: { stage: 5, xp: 10 } },
    flags: { charger_broken: true },
    story: { seenChapters: [] },
    missions: []
  });
  assert.equal(urgentBadges.perApp.karier?.tone, 'urgent');
  assert.equal(urgentBadges.perApp.kontak?.tone, 'urgent');
  assert.equal(urgentBadges.perApp.setelan?.tone, 'urgent');
  assert.ok(urgentBadges.hudAlertCount >= 3, `Expected >=3 urgent alerts, got ${urgentBadges.hudAlertCount}`);

  const phoneSrc = fs.readFileSync(path.resolve('game/src/ui/smartphoneMenu.js'), 'utf8');
  const hudSrc = fs.readFileSync(path.resolve('game/src/ui/hud.js'), 'utf8');
  assert.ok(phoneSrc.includes('lj-phone-dock') && phoneSrc.includes('renderTeleponApp') && phoneSrc.includes('renderPetaApp'), 'SmartphoneMenu must use HarmoniOS Bottom Dock & extracted phoneApps modules');
  assert.ok(hudSrc.includes('hud-phone-notif-badge') && hudSrc.includes('computePhoneBadges'), 'HUD Menu HP button must display live notification badge');

  // 4. Exterior Micro-Interactions across ALL 3 districts (town_hub, kota_pusat, distrik_kampus)!
  for (const [mid, minInfo] of [['town_hub', 6], ['kota_pusat', 7], ['distrik_kampus', 7]]) {
    const lay = JSON.parse(fs.readFileSync(path.resolve(`game/data/maps/${mid}.layout.json`), 'utf8'));
    const infos = (lay.interactables || []).filter(i => i.type === 'info_sign' || i.type === 'service');
    assert.ok(infos.length >= minInfo, `${mid} must have >=${minInfo} micro-interactions, got ${infos.length}`);
  }
});

test('46. v23.0 Fase 3: 100% 15-NPC Heart Events, Stage 5/7/10 Friendship Perks, Deep Dialogues (15+ nodes), Post-SMA Schedules & Wardrobe Auto-Outfit', () => {
  // 1. ALL 15 canonical NPCs have a dedicated Stage 5 Heart Event chapter + valid JSON file!
  for (const npcId of Object.keys(NPC_REGISTRY)) {
    const ch = getHeartEventChapterForNpc(npcId);
    assert.ok(ch, `Missing Stage 5 Heart Event mapping for ${npcId}`);
    const fp = path.resolve('game', ch.file);
    assert.ok(fs.existsSync(fp), `Missing Heart Event JSON file: ${ch.file}`);
    const story = JSON.parse(fs.readFileSync(fp, 'utf8'));
    assert.ok(Array.isArray(story.beats) && story.beats.length >= 4, `${ch.id} must have >= 4 story beats`);
    assert.ok(story.beats.some(b => Array.isArray(b.choices) && b.choices.length >= 2), `${ch.id} must have a meaningful 2-choice beat`);
  }

  // 2. ALL 15 NPC dialogue files expanded to >= 15 rich nodes with 0 dangling pointers!
  const dlgDir = path.resolve('game/data/dialogues');
  const dlgFiles = fs.readdirSync(dlgDir).filter(f => f.endsWith('.json'));
  assert.equal(dlgFiles.length, 18, 'Expected 18 canonical dialogue files');
  for (const f of dlgFiles) {
    const d = JSON.parse(fs.readFileSync(path.join(dlgDir, f), 'utf8'));
    const nodes = d.nodes || {};
    assert.ok(Object.keys(nodes).length >= 15, `${f} must have >= 15 nodes, got ${Object.keys(nodes).length}`);
    for (const [nid, n] of Object.entries(nodes)) {
      if (n.next) assert.ok(nodes[n.next], `${f}:${nid} dangling next -> ${n.next}`);
      for (const c of (n.choices || [])) {
        if (c.next) assert.ok(nodes[c.next], `${f}:${nid} dangling choice.next -> ${c.next}`);
      }
    }
  }

  // 3. Permanent Friendship Perks (Stage 5, 7, 10) across Shops, Rent, Salary, Masjid, Home Meals, Gym & College!
  const aff5 = createInitialAffinity();
  for (const id of Object.keys(aff5)) aff5[id].stage = 5;
  assert.equal(getShopDiscountRate(aff5, 'minimarket').rate, 0.10);
  assert.equal(getShopDiscountRate(aff5, 'kantin_sekolah').rate, 0.10);
  assert.equal(getShopDiscountRate(aff5, 'spbu').rate, 0.10);
  assert.equal(getShopDiscountRate(aff5, 'toko_kosmetik').rate, 0.10);
  assert.equal(getShopDiscountRate(aff5, 'game_center_kafe').rate, 0.10);
  assert.equal(getShopBonusEnergy(aff5, 'kantin_sekolah'), 5);
  assert.equal(getHousingDiscountRate(aff5), 0.05);
  assert.equal(getWorkPayBonusRate(aff5), 0.10);
  assert.equal(getExtraBlessingCharges(aff5), 1);
  assert.equal(getHomeMealBonusEnergy(aff5), 10);
  assert.equal(getGymEnergyDiscount(aff5), 0.15);
  assert.equal(getCollegeBonusIntel(aff5), 1);
  assert.ok(getActiveFriendshipPerks(aff5).length >= 15);

  // Stage 7 & 10 escalation!
  const aff7 = createInitialAffinity();
  for (const id of Object.keys(aff7)) aff7[id].stage = 7;
  assert.equal(getShopDiscountRate(aff7, 'minimarket').rate, 0.15);
  assert.equal(getHousingDiscountRate(aff7), 0.10);
  assert.equal(getWorkPayBonusRate(aff7), 0.15);
  assert.ok(getMilestoneRewardForStage('npc_pak_hendra', 7)?.statGains?.finansial >= 3);
  assert.ok(getMilestoneRewardForStage('npc_kak_nadia', 10)?.statGains?.kecerdasan >= 5);

  // Masjid 4x boost charge perk with Ustadz Farhan Stage 5+
  const prayRes = prayAtMasjid(createBlessingState(), 'boost_kemampuan', { day: 3, month: 1, year: 1 }, 1, { extraCharges: 1 });
  assert.equal(prayRes.ok, true);
  assert.equal(prayRes.blessing.statBoostCharges, 4, 'Ustadz Farhan Stage 5 perk must award 4x Boost charges');

  // 4. Wardrobe & Auto-Outfit System (SMA vs Post-SMA unlock + contextual daily stat bonus without double-claim!)
  assert.equal(OUTFIT_CATALOG.length, 4);
  const wSma = normalizeWardrobe(createWardrobeState(), { stage: 'sma' });
  assert.deepEqual(wSma.unlockedOutfits.sort(), ['casual', 'seragam_sma']);
  assert.equal(equipOutfit(wSma, 'almamater_barox', { stage: 'sma' }).ok, false, 'Almamater must remain locked during SMA');

  const enterSchool = applyMapWardrobeContext(wSma, 'school', { day: 2, month: 1, year: 1 }, 'sma');
  assert.equal(enterSchool.wardrobe.currentOutfit, 'seragam_sma');
  assert.equal(enterSchool.bonusGranted, true);
  assert.equal(enterSchool.statGains.penampilan, 2);

  // Re-entering school on the SAME day must NOT double-grant bonus!
  const reEnterSchool = applyMapWardrobeContext(enterSchool.wardrobe, 'school', { day: 2, month: 1, year: 1 }, 'sma');
  assert.equal(reEnterSchool.bonusGranted, false);

  // Post-SMA unlocks Almamater Barox & Setelan Kantor automatically!
  const wPost = normalizeWardrobe(enterSchool.wardrobe, { stage: 'post_sma' });
  assert.ok(wPost.unlockedOutfits.includes('almamater_barox') && wPost.unlockedOutfits.includes('setelan_kantor'));
  const enterKampus = applyMapWardrobeContext(wPost, 'distrik_kampus', { day: 1, month: 1, year: 2 }, 'post_sma');
  assert.equal(enterKampus.wardrobe.currentOutfit, 'almamater_barox');
  assert.equal(enterKampus.bonusGranted, true);
  assert.equal(enterKampus.statGains.penampilan, 3);
  assert.equal(enterKampus.statGains.kecerdasan, 1);

  const enterKantor = applyMapWardrobeContext(enterKampus.wardrobe, 'kantor', { day: 1, month: 1, year: 2 }, 'post_sma');
  assert.equal(enterKantor.wardrobe.currentOutfit, 'setelan_kantor');
  assert.equal(enterKantor.bonusGranted, true);
  assert.equal(enterKantor.statGains.komunikasi, 1);
  assert.equal(getOutfitTextureKey('f', 'almamater_barox'), 'char_player_f_almamater');

  // Manual mode stops automatic outfit swap
  const manualW = setAutoOutfit(enterKantor.wardrobe, false, 'post_sma');
  const enterHomeManual = applyMapWardrobeContext(manualW, 'home', { day: 1, month: 1, year: 2 }, 'post_sma');
  assert.equal(enterHomeManual.wardrobe.currentOutfit, 'setelan_kantor');

  // 5. All 3 residential maps have Wardrobe interactables (`open_wardrobe`) + Schema v7 migration!
  for (const hm of ['home', 'hunian_kos', 'apartemen']) {
    const lay = JSON.parse(fs.readFileSync(path.resolve(`game/data/maps/${hm}.layout.json`), 'utf8'));
    assert.ok((lay.interactables || []).some(i => i.action === 'open_wardrobe'), `${hm} must have an open_wardrobe interactable`);
  }
  assert.ok(SCHEMA_VERSION >= 8);
  const mig = migrateSave({
    schemaVersion: 6,
    playerName: 'Raka',
    gender: 'm',
    ledger: createLedger(),
    clock: createClock(),
    lifeStage: { stage: 'post_sma', age: 18 }
  });
  assert.equal(mig.schemaVersion, SCHEMA_VERSION);
  assert.ok(mig.wardrobe && mig.wardrobe.unlockedOutfits.includes('almamater_barox'));

  // 6. Strict zero-duplication invariant for ALL 18 NPCs in Post-SMA (weekday & weekend, every 30 min)!
  for (const daySample of [1, 6]) {
    for (let min = 0; min < 1440; min += 30) {
      const seen = new Set();
      for (const mapId of Object.keys(MAP_LABELS)) {
        const list = getNPCsAtMap(mapId, { day: daySample, month: 1, year: 2, timeOfDay: min }, { lifeStage: 'post_sma' });
        for (const n of list) {
          assert.equal(seen.has(n.id), false, `Duplicate Post-SMA NPC ${n.id} at day=${daySample} min=${min} map=${mapId}`);
          seen.add(n.id);
        }
      }
    }
  }
});

test('47. Fase 2 Universitas Barox: Academics (SKS/UTS/UAS/IPK/Scholarship/UKM/Skripsi/Wisuda), 4 Interiors, 3 New NPCs & 6 Colorful/Hijab Students', () => {
  // 1. Academic lifecycle: Enroll -> SKS -> UTS -> UAS -> Scholarship Auto-Upgrade -> Skripsi -> Wisuda!
  assert.equal(CAMPUS_MAJORS.length, 3);
  assert.equal(CAMPUS_UKMS.length, 3);
  let acad = enrollUniversity(createAcademicsState(), 'teknik_informatika');
  assert.equal(acad.enrolled, true);
  assert.equal(acad.majorId, 'teknik_informatika');

  // Join UKM & record daily activity
  const uRes = joinCampusUkm(acad, 'ukm_media');
  assert.equal(uRes.ok, true);
  acad = recordUkmActivity(uRes.academics, { day: 1, month: 1, year: 2 }).academics;
  assert.equal(acad.ukmSessionsCount, 1);

  // Reach 9 SKS -> UTS ready
  const highStats = { kecerdasan: 90, komunikasi: 80, kerjaTim: 75, kekuatan: 70, penampilan: 70, finansial: 80 };
  for (let i = 0; i < 3; i++) {
    acad = recordAcademicActivity(acad, 'kuliah_kelas', highStats).academics;
  }
  assert.equal(canTakeUts(acad).ok, true);
  assert.equal(canTakeUas(acad).ok, false);
  acad = completeUts(acad, 3, 3, highStats).academics;
  assert.equal(acad.utsDoneThisSemester, true);

  // Reach 18 SKS -> UAS ready -> auto-upgrades scholarship!
  for (let i = 0; i < 3; i++) {
    acad = recordAcademicActivity(acad, 'praktikum_lab', highStats).academics;
  }
  assert.equal(canTakeUas(acad).ok, true);
  const uas1 = completeSemesterUas(acad, 3, 3, highStats, 'reguler');
  assert.ok(uas1.ips >= 3.50, `Expected high IPS, got ${uas1.ips}`);
  assert.equal(uas1.scholarship.upgraded, true);
  assert.equal(uas1.scholarship.newTierId, 'beasiswa_penuh');
  assert.equal(uas1.academics.semester, 2);

  // Simulate Semester 7-8 Skripsi & Wisuda Sarjana
  let sem8 = { ...uas1.academics, semester: 8, sksCurrentSemester: 18, utsDoneThisSemester: true, utsScoreThisSemester: 95, uasSem8Passed: true };
  assert.equal(checkWisudaEligibility(sem8).eligible, false);
  for (let i = 0; i < 5; i++) {
    const wr = workOnSkripsi(sem8, highStats);
    if (wr.ok) sem8 = wr.academics;
  }
  assert.equal(sem8.skripsiProgress, 100);
  assert.equal(checkWisudaEligibility(sem8).eligible, true);
  const wis = completeWisuda(sem8, '10 Agustus Tahun 3');
  assert.equal(wis.academics.graduated, true);
  assert.equal(wis.degreeSuffix, 'S.Kom.');
  assert.ok(wis.grantAmount >= 1500000);

  // 2. 4 new Universitas Barox interior layouts + unlocked doors on distrik_kampus
  const dk = JSON.parse(fs.readFileSync(path.resolve('game/data/maps/distrik_kampus.layout.json'), 'utf8'));
  const dkDoors = (dk.interactables || []).filter(i => i.type === 'door').map(i => i.targetMap);
  for (const mId of ['kampus_perpus', 'kampus_kantin', 'kampus_fakultas', 'kampus_auditorium']) {
    assert.ok(dkDoors.includes(mId), `distrik_kampus missing door portal to ${mId}`);
    const lay = JSON.parse(fs.readFileSync(path.resolve(`game/data/maps/${mId}.layout.json`), 'utf8'));
    assert.ok(lay.furniture && lay.furniture.length >= 6, `${mId} should be richly furnished`);
    assert.ok((lay.interactables || []).some(i => i.type === 'exit'), `${mId} must have exit portal`);
  }

  // 3. 3 new canonical NPCs + 6 colorful/hijab student spritesheets (both idle & action sheets exist!)
  for (const nk of ['npc_prof_darmawan', 'npc_alya', 'npc_mhs_blonde', 'npc_mhs_silver', 'npc_mhs_hijab_mint', 'npc_mhs_hijab_rose', 'npc_mhs_redhead', 'npc_mhs_blueboy']) {
    assert.ok(fs.existsSync(path.resolve(`game/assets/npcs/${nk}.png`)), `Missing idle sheet ${nk}.png`);
    assert.ok(fs.existsSync(path.resolve(`game/assets/npcs/actions/${nk}_act.png`)), `Missing action sheet ${nk}_act.png`);
  }
  for (const pk of ['prof_darmawan', 'alya', 'pak_slamet']) {
    assert.ok(fs.existsSync(path.resolve(`game/assets/portraits/portrait_${pk}.webp`)), `Missing portrait_${pk}.webp`);
  }
  assert.ok(fs.existsSync(path.resolve('game/assets/stories/intro_kampus_m.webp')));
  assert.ok(fs.existsSync(path.resolve('game/assets/stories/intro_kampus_f.webp')));

  // 4. Interactive colorful & hijab peer campus students have portraitless friendly dialogues
  const peerClara = AMBIENT_CITIZEN_SCHEDULES.find(c => c.id === 'kampus_clara_blonde');
  const peerSalsa = AMBIENT_CITIZEN_SCHEDULES.find(c => c.id === 'kampus_salsabila_hijab');
  assert.ok(peerClara?.interactivePeer, 'Clara (blonde) must be interactive');
  assert.ok(peerSalsa?.interactivePeer, 'Salsabila (hijab) must be interactive');
  const cDlg = buildCampusPeerDialogue(peerClara, 0);
  assert.equal(cDlg.showNpcPortrait, false);
  assert.ok(cDlg.lines[0].text.includes('Clara'));
});

test('48. Fase 4 (v25.0): Equipment, Bengkel, Klinik, Warung, UMKM Mandiri, Bank Kota & 4 Mini-Games', () => {
  // 1. Permanent Equipment & Motor Fuel Efficiency
  assert.equal(EQUIPMENT_CATALOG.length, 5);
  assert.equal(BENGKEL_SERVICES.length, 4);
  assert.equal(KLINIK_SERVICES.length, 3);
  let eq = createEquipmentState();
  assert.equal(getMotorFuelEfficiencyMultiplier(eq), 1.0);
  eq = purchaseEquipment(eq, 'laptop_pelajar').equipment;
  eq = purchaseEquipment(eq, 'buku_ekonomi').equipment;
  eq = purchaseEquipment(eq, 'sepatu_lari').equipment;
  eq = purchaseEquipment(eq, 'payung_lipat').equipment;
  eq = purchaseEquipment(eq, 'helm_sni_hemat').equipment;
  assert.equal(purchaseEquipment(eq, 'laptop_pelajar').ok, false, 'Cannot double-buy owned equipment');
  eq = applyBengkelService(eq, 'tune_up_2', { day: 1, month: 1, year: 1 }).equipment;
  const mults = getEquipmentStatMultipliers(eq);
  assert.equal(mults.kecerdasan, 1.20);
  assert.equal(mults.finansial, 1.25);
  assert.equal(mults.gymEnergyMult, 0.80);
  assert.equal(mults.rainProtected, true);
  assert.ok(getMotorFuelEfficiencyMultiplier(eq) < 0.60, 'Tune-Up Lv.2 + Helm SNI must stack fuel savings');

  // Klinik daily cooldown
  eq = applyClinicService(eq, 'vitamin_harian', { day: 2, month: 1, year: 1 });
  assert.equal(canUseClinicService(eq, 'vitamin_harian', { day: 2, month: 1, year: 1 }).ok, false);
  assert.equal(canUseClinicService(eq, 'vitamin_harian', { day: 3, month: 1, year: 1 }).ok, true);

  // 2. UMKM Taman Danau Mandiri business loop
  assert.equal(UMKM_BOOTH_TYPES.length, 3);
  let umkm = createUmkmState();
  assert.equal(canRunUmkmDay(umkm, { day: 1, month: 1, year: 1 }).ok, false);
  umkm = rentUmkmBooth(umkm, 'kopi').umkm;
  assert.equal(umkm.rented, true);
  const dayRun = runUmkmDailySession(umkm, { komunikasi: 60, finansial: 50, penampilan: 40 }, { day: 6, month: 1, year: 1 }, 'cerah', 9);
  assert.ok(dayRun.revenue >= dayRun.capital);
  assert.equal(dayRun.umkm.daysOperated, 1);
  assert.equal(canRunUmkmDay(dayRun.umkm, { day: 6, month: 1, year: 1 }).ok, false, 'Cannot run UMKM twice on same day');

  // 3. Bank Kota Deposits, Educational Loans & Credit Score
  assert.equal(DEPOSIT_PLANS.length, 3);
  assert.equal(LOAN_PRODUCTS.length, 2);
  let bank = createBankState();
  bank = openDeposit(bank, 'dep_500', 1).bank;
  const loanRes = takeLoan(bank, 'pinjaman_bunga_tinggi', 2);
  assert.ok(loanRes.totalInterest > 0, 'High-interest educational loan must calculate real interest');
  assert.ok(loanRes.bank.creditScore < 100, 'Predatory loan lowers credit score as warning');
  const settled = settleMonthlyBank(loanRes.bank, 2, 1);
  assert.equal(settled.settled, true);
  assert.ok(settled.totalInterestEarned > 0);
  assert.equal(getTotalDepositsValue(settled.bank) > 500000, true);
  assert.equal(settled.dueInstallments.length, 1);
  const paidFull = repayLoan(settled.bank, loanRes.loan.id, loanRes.loan.totalDue);
  assert.equal(paidFull.cleared, true);
  assert.equal(getTotalLoanRemaining(paidFull.bank), 0);
  const wd = withdrawDeposit(paidFull.bank, paidFull.bank.deposits[0].id);
  assert.ok(wd.payout > 500000);

  // 4. Schema v7 -> v8 migration preserves data & initializes equipment/umkm/bank
  const mig8 = migrateSave({
    schemaVersion: 7,
    playerName: 'Raka',
    gender: 'm',
    ledger: createLedger(),
    clock: createClock(),
    equipment: { owned: ['laptop_pelajar'], motorTuneLevel: 1 }
  });
  assert.equal(mig8.schemaVersion, SCHEMA_VERSION);
  assert.ok(mig8.equipment.owned.includes('laptop_pelajar'));
  assert.equal(mig8.equipment.motorTuneLevel, 1);
  assert.ok(mig8.umkm && mig8.bank);

  // 5. Interactive Kampung & Kota services upgraded in map layouts + UI modules exist
  const th = JSON.parse(fs.readFileSync(path.resolve('game/data/maps/town_hub.layout.json'), 'utf8'));
  const kp = JSON.parse(fs.readFileSync(path.resolve('game/data/maps/kota_pusat.layout.json'), 'utf8'));
  const thActions = (th.interactables || []).map(i => i.action);
  const kpActions = (kp.interactables || []).map(i => i.action);
  assert.ok(thActions.includes('open_warung') && thActions.includes('open_klinik') && thActions.includes('open_bengkel'));
  assert.ok(kpActions.includes('open_umkm_booth') && kpActions.includes('open_bank_kota'));
  assert.ok(fs.existsSync(path.resolve('game/data/items.phase2.json')));
  assert.ok(fs.existsSync(path.resolve('game/src/ui/miniGames.js')));
  assert.ok(fs.existsSync(path.resolve('game/src/ui/equipmentShopModal.js')));
});

test('49. Fase 5 (v26.0): PT Barox Promotion Ladder, Dream Home Ownership (Tunai/KPR), Annual Festivals & M14–M20', () => {
  // 1. 4-tier PT Barox Jaya promotion ladder
  assert.equal(CAREER_RANKS.length, 4);
  const highStats = { kekuatan: 60, kecerdasan: 65, komunikasi: 65, kerjaTim: 60, penampilan: 60, finansial: 65 };
  let career = { jobId: 'kerja_analis', shiftsCompleted: 25, rankLevel: 0, rankLabel: 'Junior' };
  const p1 = promoteCareerRank(career, highStats);
  assert.equal(p1.ok, true);
  assert.equal(p1.newRank.label, 'Staff');
  assert.equal(getSalaryMultiplierForRank(p1.career.rankLevel), 1.2);
  const p2 = promoteCareerRank(p1.career, highStats);
  assert.equal(p2.newRank.label, 'Senior');
  const p3 = promoteCareerRank(p2.career, highStats);
  assert.equal(p3.newRank.label, 'Manager');
  assert.equal(getSalaryMultiplierForRank(p3.career.rankLevel), 1.8);
  assert.equal(evaluatePromotionEligibility(p3.career, highStats).isMaxRank, true);

  // 2. Dream Home Ownership (Tunai & KPR) + Room Themes
  assert.equal(ROOM_THEMES.length, 4);
  const cashBuy = buyDreamHomeCash(createOwnershipState(), '5 Juli Tahun 3');
  assert.equal(cashBuy.ok, true);
  assert.equal(cashBuy.cost, DREAM_HOME_CASH_PRICE);
  assert.equal(cashBuy.ownership.owned, true);
  assert.equal(cashBuy.ownership.kprRemaining, 0);

  const kprBuy = buyDreamHomeKpr(createOwnershipState(), '5 Juli Tahun 3');
  assert.equal(kprBuy.dpCost, DREAM_HOME_KPR_DP);
  assert.ok(kprBuy.ownership.kprRemaining > 0);
  const cleared = payKprInstallment(kprBuy.ownership, kprBuy.ownership.kprRemaining);
  assert.equal(cleared.cleared, true);
  assert.equal(cleared.ownership.kprRemaining, 0);

  const thm = unlockOrApplyTheme(cashBuy.ownership, 'eksekutif_navy');
  assert.equal(thm.ok, true);
  assert.equal(thm.ownership.activeTheme, 'eksekutif_navy');
  assert.equal(getEffectiveMaxEnergy({ kekuatan: 20 }, 'rumah_impian'), 120);

  // 3. Annual Festivals (Agustus, Oktober, Ramadhan/Lebaran)
  assert.equal(ANNUAL_FESTIVALS.length, 3);
  assert.equal(getActiveFestivalForClock({ month: 2 }).id, 'hut_kampung');
  let fState = createFestivalState();
  const f1 = celebrateFestival(fState, 'hut_kampung', { month: 2, year: 1 });
  assert.equal(f1.ok, true);
  assert.equal(canCelebrateFestival(f1.festivals, 'hut_kampung', { month: 2, year: 1 }).ok, false, 'Cannot claim same festival twice in same year');
  assert.equal(canCelebrateFestival(f1.festivals, 'hut_kampung', { month: 2, year: 2 }).ok, true, 'Same festival returns next year');
  const f2 = celebrateFestival(f1.festivals, 'ramadhan_lebaran', { month: 9, year: 1 });
  assert.equal(f2.festivals.totalCelebrated, 2);

  // 4. Long-term missions M14–M20 auto-sync + Schema v9 migration
  assert.equal(ENDGAME_MISSION_DEFS.length, 7);
  const mSync = syncEndgameMissions({
    lifeStage: { stage: 'post_sma' },
    academics: { graduated: true, graduationPredicate: 'Cumlaude (Dengan Pujian)' },
    career: p3.career,
    umkm: { totalRevenue: 1200000 },
    investment: { holdings: { rdpu: { principal: 11000000, value: 11000000, monthsHeld: 2 } } },
    bank: { deposits: [] },
    festivals: f2.festivals,
    ownership: cashBuy.ownership,
    missions: []
  });
  assert.equal(mSync.missions.length, 7);
  assert.ok(mSync.missions.every(m => m.completed), 'All M14–M20 should complete when conditions are met');
  assert.equal(SCHEMA_VERSION, 9);
  const mig9 = migrateSave({
    schemaVersion: 8,
    playerName: 'Raka',
    gender: 'm',
    ledger: createLedger(),
    clock: createClock(),
    lifeStage: { stage: 'post_sma', age: 20 }
  });
  assert.equal(mig9.schemaVersion, 9);
  assert.ok(mig9.ownership && mig9.festivals);
  assert.ok(mig9.missions.some(m => m.id === 'M14') && mig9.missions.some(m => m.id === 'M20'));
  assert.ok(fs.existsSync(path.resolve('game/src/ui/endgameModal.js')));
});

test('50. Fase 6 (v27.0): Weather-Reactive NPC Umbrellas, Wet Pavement Shimmer, Procedural Ambient Soundscape & Light Traffic', () => {
  const audioSrc = fs.readFileSync(path.resolve('game/src/game/audioManager.js'), 'utf8');
  assert.ok(audioSrc.includes('updateAmbientSoundscape') && audioSrc.includes('_ensureAmbientNodes') && audioSrc.includes('_rainGain') && audioSrc.includes('_waterGain'), 'audioManager must include procedural rain & river ambient soundscape');

  const weatherSrc = fs.readFileSync(path.resolve('game/src/game/effects/weatherSystem.js'), 'utf8');
  assert.ok(weatherSrc.includes('shimmerAlpha') && weatherSrc.includes('bandY'), 'weatherSystem must render wet pavement shimmer bands');

  const npcSrc = fs.readFileSync(path.resolve('game/src/game/npc.js'), 'utf8');
  assert.ok(npcSrc.includes('_updateNpcUmbrella') && npcSrc.includes('showUmbrella'), 'npc.js must render reactive umbrellas in rain');

  const ambSrc = fs.readFileSync(path.resolve('game/src/game/effects/ambientLifeSystem.js'), 'utf8');
  assert.ok(ambSrc.includes('_spawnTraffic') && ambSrc.includes('_updateTraffic'), 'ambientLifeSystem must animate lightweight decorative traffic');

  const worldSrc = fs.readFileSync(path.resolve('game/src/game/scenes/World.js'), 'utf8');
  assert.ok(worldSrc.includes('updateAmbientSoundscape') && worldSrc.includes('rainProtected') && worldSrc.includes('this._npcManager.update(time, this._player, safeDelta, curWeather)'), 'World.js must wire ambient soundscape, rain umbrellas & Payung Lipat protection');
});

console.log(`\nALL ${passed} TESTS PASSED!`);
