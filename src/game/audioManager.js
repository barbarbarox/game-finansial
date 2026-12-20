/**
 * audioManager.js — Location-Aware BGM & SFX Manager (Life Journey v7).
 *
 * Designed ready-to-use for per-location BGM tracks (school, town day/night,
 * home, masjid, gym, game center, story cutscenes, etc.) with smooth crossfade
 * and localStorage settings persistence.
 *
 * Graceful fallback: if an audio file has not yet been placed in `assets/audio/`,
 * the manager stays silent with ZERO runtime or console errors.
 */

import { emit, DOMAIN_EVENTS } from '../domain/events.js';

const STORAGE_KEY = 'lj_audio_prefs_v1';

class AudioManager {
  constructor() {
    this.config = null;
    this.prefs = this._loadPrefs();
    this._currentTrackId = null;
    this._currentAudio = null;
    this._fadeTimer = null;
    this._missingFiles = new Set();
    this._unlocked = false;

    this._bindUnlockGesture();
  }

  _loadPrefs() {
    try {
      const raw = localStorage.getItem(STORAGE_KEY);
      if (raw) {
        const parsed = JSON.parse(raw);
        return {
          bgmEnabled: parsed.bgmEnabled !== false,
          sfxEnabled: parsed.sfxEnabled !== false,
          bgmVolume: typeof parsed.bgmVolume === 'number' ? Math.max(0, Math.min(1, parsed.bgmVolume)) : 0.45,
          sfxVolume: typeof parsed.sfxVolume === 'number' ? Math.max(0, Math.min(1, parsed.sfxVolume)) : 0.65
        };
      }
    } catch (_) {}
    return { bgmEnabled: true, sfxEnabled: true, bgmVolume: 0.45, sfxVolume: 0.65 };
  }

  _savePrefs() {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(this.prefs));
    } catch (_) {}
    emit(DOMAIN_EVENTS.AUDIO_SETTING_CHANGED, { ...this.prefs });
  }

  _bindUnlockGesture() {
    const unlock = () => {
      this._unlocked = true;
      if (this._currentAudio && this.prefs.bgmEnabled && this._currentAudio.paused) {
        this._currentAudio.play().catch(() => {});
      }
      window.removeEventListener('pointerdown', unlock);
      window.removeEventListener('keydown', unlock);
    };
    if (typeof window !== 'undefined') {
      window.addEventListener('pointerdown', unlock, { once: true });
      window.addEventListener('keydown', unlock, { once: true });
    }
  }

  async init() {
    if (this.config) return this.config;
    try {
      const res = await fetch('data/audio.config.json');
      if (res.ok) {
        this.config = await res.json();
      }
    } catch (_) {
      this.config = { crossfadeMs: 800, tracks: {}, sfx: {} };
    }
    return this.config;
  }

  getPrefs() {
    return { ...this.prefs };
  }

  setBgmEnabled(enabled) {
    this.prefs.bgmEnabled = Boolean(enabled);
    this._savePrefs();
    if (!this.prefs.bgmEnabled) {
      this._fadeOutAndStop(this._currentAudio, 250);
    } else if (this._currentTrackId) {
      const id = this._currentTrackId;
      this._currentTrackId = null;
      this.playTrack(id);
    }
  }

  setSfxEnabled(enabled) {
    this.prefs.sfxEnabled = Boolean(enabled);
    this._savePrefs();
  }

  setBgmVolume(vol) {
    this.prefs.bgmVolume = Math.max(0, Math.min(1, Number(vol) || 0));
    this._savePrefs();
    if (this._currentAudio && !this._currentAudio.paused) {
      this._currentAudio.volume = this.prefs.bgmVolume;
    }
  }

  /**
   * Resolve and play BGM for a given mapId and time phase ('pagi'|'siang'|'sore'|'malam').
   */
  playForLocation(mapId, timePhase = 'siang') {
    const isNight = timePhase === 'malam';
    const mapKey = isNight && this.config?.tracks?.[`${mapId}_night`]
      ? `${mapId}_night`
      : (this.config?.tracks?.[`${mapId}_day`] ? `${mapId}_day` : mapId);
    this.playTrack(mapKey);
  }

  playTrack(trackId) {
    if (!trackId || trackId === this._currentTrackId) return;
    this._currentTrackId = trackId;

    if (!this.prefs.bgmEnabled) return;
    const trackDef = this.config?.tracks?.[trackId];
    if (!trackDef?.file || this._missingFiles.has(trackDef.file)) {
      // File not supplied yet — stop previous track gently and stay silent cleanly
      this._fadeOutAndStop(this._currentAudio, 400);
      this._currentAudio = null;
      return;
    }

    const nextAudio = new Audio(trackDef.file);
    nextAudio.loop = trackDef.loop !== false;
    nextAudio.volume = 0;

    nextAudio.addEventListener('error', () => {
      this._missingFiles.add(trackDef.file);
      if (this._currentAudio === nextAudio) this._currentAudio = null;
    }, { once: true });

    const prevAudio = this._currentAudio;
    this._currentAudio = nextAudio;
    const crossfadeMs = this.config?.crossfadeMs ?? 800;

    if (prevAudio) {
      this._fadeOutAndStop(prevAudio, crossfadeMs);
    }

    nextAudio.play().then(() => {
      this._fadeIn(nextAudio, this.prefs.bgmVolume * (trackDef.volume ?? 1), crossfadeMs);
    }).catch(() => {
      // Browser autoplay policy waiting for first user gesture — will resume automatically on click/keydown
    });
  }

  playSfx(sfxId) {
    if (!this.prefs.sfxEnabled) return;
    const sfxDef = this.config?.sfx?.[sfxId];
    if (!sfxDef?.file || this._missingFiles.has(sfxDef.file)) return;
    const audio = new Audio(sfxDef.file);
    audio.volume = this.prefs.sfxVolume * (sfxDef.volume ?? 1);
    audio.addEventListener('error', () => this._missingFiles.add(sfxDef.file), { once: true });
    audio.play().catch(() => {});
  }

  stopAll() {
    this._fadeOutAndStop(this._currentAudio, 300);
    this._currentAudio = null;
    this._currentTrackId = null;
  }

  _fadeIn(audio, targetVol, durationMs) {
    if (!audio) return;
    const steps = 16;
    const interval = Math.max(16, Math.round(durationMs / steps));
    let step = 0;
    const timer = setInterval(() => {
      step++;
      if (audio !== this._currentAudio || !this.prefs.bgmEnabled) {
        clearInterval(timer);
        return;
      }
      audio.volume = Math.min(targetVol, (step / steps) * targetVol);
      if (step >= steps) clearInterval(timer);
    }, interval);
  }

  _fadeOutAndStop(audio, durationMs) {
    if (!audio) return;
    const startVol = audio.volume;
    const steps = 12;
    const interval = Math.max(16, Math.round(durationMs / steps));
    let step = 0;
    const timer = setInterval(() => {
      step++;
      audio.volume = Math.max(0, startVol * (1 - step / steps));
      if (step >= steps) {
        clearInterval(timer);
        try {
          audio.pause();
          audio.currentTime = 0;
        } catch (_) {}
      }
    }, interval);
  }
}

export const audioManager = new AudioManager();
