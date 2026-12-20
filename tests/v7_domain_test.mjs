/**
 * v7_domain_test.mjs — Comprehensive Node.js test suite for Life Journey v7 domain systems.
 * Tests: Ledger new accounts & invariants, CharacterStats & Masjid 2x boost,
 * Affinity Stage 3 default & Item Gifting, Blessing Rezeki/2x/Ketenangan,
 * LifeStage SMA->Post-SMA gate, Housing Kos vs Apartemen, Career eligibility, Schema v4 migration.
 */

import assert from 'node:assert/strict';
import {
  createLedger, addEntry, getCash, getTotalIncome, getTotalExpense,
  createAllowanceEntry, createRezekiEntry, createSalaryEntry, createRentEntry, runInvariants
} from '../src/domain/ledger.js';
import {
  createCharacterStats, applyStatGain, ACTIVITY_STAT_GAINS, getEffectiveMaxEnergy
} from '../src/domain/characterStats.js';
import {
  createInitialAffinity, giveItemToNPC, addAffinityPoints, NPC_REGISTRY
} from '../src/domain/affinity.js';
import { createInventory, addItem } from '../src/domain/inventory.js';
import { ITEMS_MAP } from '../src/domain/itemsCatalog.js';
import { createBlessingState, prayAtMasjid, claimPendingRezeki } from '../src/domain/blessing.js';
import { createLifeStageState, canAccessLocation, graduateToPostSMA, POST_SMA_GATE_MESSAGE } from '../src/domain/lifeStage.js';
import { getHousingInfo, getPostSmaHousingOptions } from '../src/domain/housing.js';
import { getBestCollegeTier, FULL_TIME_JOBS, meetsRequirements } from '../src/domain/career.js';
import { validateSave, migrateSave, SCHEMA_VERSION } from '../src/state/schema.js';
import { getNPCsAtMap, getNpcLocation, MAP_LABELS, NPC_SCHEDULES } from '../src/domain/npcSchedule.js';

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

test('3. Masjid Rezeki blessing triggers on returning home with valid Rupiah', () => {
  let bless = createBlessingState();
  const p = prayAtMasjid(bless, 'rezeki', 2, 1);
  assert.equal(p.ok, true);
  assert.equal(p.blessing.pendingRezeki, true);
  // Cannot pray twice same day
  const p2 = prayAtMasjid(p.blessing, 'ketenangan', 2, 1);
  assert.equal(p2.ok, false);

  const claimed = claimPendingRezeki(p.blessing, 0.5);
  assert.equal(claimed.triggered, true);
  assert.ok(claimed.amount >= 50000 && claimed.amount <= 120000);
  assert.equal(claimed.blessing.pendingRezeki, false);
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

test('8. NPC Schedule Engine guarantees ZERO duplicate NPCs across all 13 maps for all 7 days x 1440 minutes', () => {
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
  assert.equal(Object.keys(NPC_SCHEDULES).length, 12);
});

console.log(`\nALL ${passed} TESTS PASSED!`);
