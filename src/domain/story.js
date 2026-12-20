/**
 * story.js — Visual Novel Story Chapter Registry & State Manager (Life Journey v7).
 * Pure domain module (zero DOM / Phaser dependencies).
 */

export const STORY_CHAPTERS = [
  {
    id: 'ch0_prolog',
    number: 'Bab 0',
    title: 'Pagi di Tahun Terakhir SMA',
    subtitle: 'Awal langkah menuju kemandirian finansial dan masa depan.',
    file: 'data/stories/ch0_prolog.json',
    trigger: 'after_character_create',
    thumbnail: 'assets/stories/ch0_scene1_room_m.png'
  },
  {
    id: 'ch1_sekolah',
    number: 'Bab 1',
    title: 'Obrolan di Koridor SMA',
    subtitle: 'Berdiskusi dengan Budi tentang cita-cita kuliah, kerja, dan melatih kemampuan.',
    file: 'data/stories/ch1_sekolah.json',
    trigger: 'first_enter_school',
    thumbnail: 'assets/stories/ch1_scene1_corridor.png'
  },
  {
    id: 'ch2_masjid',
    number: 'Bab 2',
    title: 'Teduh di Senja Hari',
    subtitle: 'Menemukan keseimbangan antara ikhtiar, syukur, dan doa di Masjid Al-Harmoni.',
    file: 'data/stories/ch2_masjid.json',
    trigger: 'first_enter_masjid',
    thumbnail: 'assets/stories/ch2_scene1_mosque_dusk.png'
  },
  {
    id: 'ch3_kelulusan',
    number: 'Bab 3',
    title: 'Gerbang Masa Depan',
    subtitle: 'Hari kelulusan SMA dan langkah pertama menuju kehidupan dewasa.',
    file: 'data/stories/ch3_kelulusan.json',
    trigger: 'graduation',
    thumbnail: 'assets/stories/ch3_scene1_graduation.png'
  }
];

export function createStoryState() {
  return {
    seenChapters: [],
    unlockedGallery: [],
    choicesMade: {}
  };
}

export function normalizeStoryState(raw) {
  const def = createStoryState();
  if (!raw || typeof raw !== 'object') return def;
  return {
    seenChapters: Array.isArray(raw.seenChapters) ? [...new Set(raw.seenChapters)] : [],
    unlockedGallery: Array.isArray(raw.unlockedGallery) ? [...new Set(raw.unlockedGallery)] : [],
    choicesMade: raw.choicesMade && typeof raw.choicesMade === 'object' ? { ...raw.choicesMade } : {}
  };
}

export function hasSeenChapter(storyState, chapterId) {
  const norm = normalizeStoryState(storyState);
  return norm.seenChapters.includes(chapterId);
}

export function markChapterSeen(storyState, chapterId) {
  const norm = normalizeStoryState(storyState);
  if (!norm.seenChapters.includes(chapterId)) {
    norm.seenChapters.push(chapterId);
  }
  if (!norm.unlockedGallery.includes(chapterId)) {
    norm.unlockedGallery.push(chapterId);
  }
  return norm;
}

export function getChapterMeta(chapterId) {
  return STORY_CHAPTERS.find(c => c.id === chapterId) || null;
}
