#!/usr/bin/env python3
"""
build_v85_soundtrack.py — Life Journey v8.5 Original Procedural Soundtrack & SFX Studio.

Synthesizes 19 distinct, warm, stereo, seamlessly looping BGM tracks (1 per location +
day/night + story cutscenes) and 10 tactile game SFX purely locally using NumPy,
SciPy DSP filters, Karplus-Strong acoustic guitar modeling, stereo room reverb,
seamless tail wrap-around looping, and FFmpeg MP3 mastering.
"""

import math
import subprocess
import tempfile
from pathlib import Path
import numpy as np
from scipy.signal import butter, sosfilt
from scipy.io import wavfile

SR = 44100
OUT_DIR = Path('/home/abarox/Desktop/prototipe web statis game/game/assets/audio')
OUT_DIR.mkdir(parents=True, exist_ok=True)


# ── Musical Pitch Helpers ────────────────────────────────────────────────────

NOTE_INDEX = {
    'C': 0, 'C#': 1, 'Db': 1, 'D': 2, 'D#': 3, 'Eb': 3, 'E': 4,
    'F': 5, 'F#': 6, 'Gb': 6, 'G': 7, 'G#': 8, 'Ab': 8, 'A': 9,
    'A#': 10, 'Bb': 10, 'B': 11
}


def midi(note_or_num):
    if isinstance(note_or_num, (int, float)):
        return int(note_or_num)
    s = note_or_num.strip()
    if len(s) >= 2 and s[1] in ('#', 'b'):
        name, octv = s[:2], int(s[2:])
    else:
        name, octv = s[:1], int(s[1:])
    return 12 * (octv + 1) + NOTE_INDEX[name]


def m2f(m):
    return 440.0 * (2.0 ** ((m - 69) / 12.0))


def lowpass(sig, cutoff, order=3):
    cutoff = max(60.0, min(SR * 0.45, float(cutoff)))
    sos = butter(order, cutoff, btype='low', fs=SR, output='sos')
    return sosfilt(sos, sig)


def highpass(sig, cutoff, order=2):
    cutoff = max(20.0, min(SR * 0.45, float(cutoff)))
    sos = butter(order, cutoff, btype='high', fs=SR, output='sos')
    return sosfilt(sos, sig)


def bandpass(sig, lo, hi, order=2):
    lo = max(30.0, min(SR * 0.40, float(lo)))
    hi = max(lo + 40.0, min(SR * 0.46, float(hi)))
    sos = butter(order, [lo, hi], btype='band', fs=SR, output='sos')
    return sosfilt(sos, sig)


# ── Warm Acoustic & Indie Instruments ────────────────────────────────────────

def inst_epiano(freq, dur, vel=0.7):
    """Warm Fender Rhodes electric piano with delicate bell tine & mellow decay."""
    n = int((dur + 0.55) * SR)
    t = np.arange(n, dtype=np.float32) / SR
    # Soft attack + natural Rhodes exponential decay
    atk = np.minimum(1.0, t / 0.008)
    dec_body = np.exp(-t / max(0.35, dur * 1.15))
    dec_tine = np.exp(-t / 0.095)
    # Gentle vintage tremolo
    vib = 1.0 + 0.002 * np.sin(2 * np.pi * 4.2 * t)
    ph = 2 * np.pi * freq * t * vib
    body = (
        1.00 * np.sin(ph)
        + 0.24 * np.sin(2 * ph) * np.exp(-t / 0.45)
        + 0.08 * np.sin(3 * ph) * np.exp(-t / 0.28)
    )
    tine = 0.16 * np.sin(7.0 * ph) * dec_tine
    out = (body * dec_body + tine) * atk * vel * 0.42
    # Release fade near end
    rel_start = int(dur * SR)
    if rel_start < n:
        rel_len = n - rel_start
        out[rel_start:] *= np.linspace(1.0, 0.0, rel_len, dtype=np.float32) ** 1.6
    return lowpass(out, min(4200.0, freq * 8.5), order=2)


def inst_pluck(freq, dur, vel=0.65, brightness=0.52, seed=1):
    """Karplus-Strong physical-modeling warm nylon acoustic guitar / oud pluck."""
    n = int((dur + 0.65) * SR)
    period = max(2, int(round(SR / freq)))
    rng = np.random.default_rng(seed + int(freq * 10))
    # Smoothly filtered initial noise burst (warm finger pluck, not harsh pick)
    exc = rng.uniform(-1.0, 1.0, period).astype(np.float32)
    exc = lowpass(exc, min(3600.0, freq * (3.5 + brightness * 4.5)), order=2)
    exc -= np.mean(exc)

    buf = np.zeros(n, dtype=np.float32)
    buf[:period] = exc
    decay = 0.9962 - (1.0 - brightness) * 0.0028
    # Vectorized block-by-block Karplus-Strong waveguide (fast in NumPy!)
    pos = period
    while pos < n:
        end = min(n, pos + period)
        seg = buf[pos - period:end - period]
        shifted = np.roll(seg, 1)
        shifted[0] = buf[pos - period - 1]
        buf[pos:end] = decay * (0.52 * seg + 0.48 * shifted)
        pos = end

    # Gentle release tail
    rel_start = int((dur + 0.1) * SR)
    if rel_start < n:
        buf[rel_start:] *= np.linspace(1.0, 0.0, n - rel_start, dtype=np.float32) ** 1.5
    # Warm guitar body resonance
    out = lowpass(buf, 3400.0, order=2)
    out = highpass(out, 95.0, order=1)
    peak = np.max(np.abs(out)) + 1e-6
    return (out / peak) * vel * 0.34


def inst_kalimba(freq, dur, vel=0.65):
    """Sweet Stardew-style wooden marimba / kalimba / music-box tone."""
    n = int((dur + 0.45) * SR)
    t = np.arange(n, dtype=np.float32) / SR
    atk = np.minimum(1.0, t / 0.004)
    env1 = np.exp(-t / max(0.18, min(0.55, dur * 0.95)))
    env2 = np.exp(-t / 0.045)
    ph = 2 * np.pi * freq * t
    sig = (
        1.00 * np.sin(ph) * env1
        + 0.22 * np.sin(3.98 * ph) * env2
        + 0.07 * np.sin(2.0 * ph) * env1
    )
    return sig * atk * vel * 0.36


def inst_pad(freq, dur, vel=0.45):
    """Lush stereo-ready warm string/synth pad (soft detuned saw+sine, deeply lowpassed)."""
    n = int((dur + 0.8) * SR)
    t = np.arange(n, dtype=np.float32) / SR
    atk = np.minimum(1.0, t / min(0.35, dur * 0.35))
    rel = np.ones(n, dtype=np.float32)
    rel_s = int(dur * SR)
    if rel_s < n:
        rel[rel_s:] = np.linspace(1.0, 0.0, n - rel_s, dtype=np.float32) ** 1.5
    # Warm multi-detuned chorus oscillators
    sig = np.zeros(n, dtype=np.float32)
    for det, w in [(-0.0035, 0.36), (0.0, 0.44), (0.0038, 0.36)]:
        f = freq * (1.0 + det)
        ph = 2 * np.pi * f * t
        sig += w * (np.sin(ph) + 0.35 * np.sin(2 * ph) + 0.14 * np.sin(3 * ph))
    sig = lowpass(sig, min(1450.0, freq * 3.8), order=2)
    return sig * atk * rel * vel * 0.22


def inst_bass(freq, dur, vel=0.72):
    """Warm round fingered bass (clean sub + gentle upper-harmonic warmth)."""
    n = int((dur + 0.18) * SR)
    t = np.arange(n, dtype=np.float32) / SR
    atk = np.minimum(1.0, t / 0.012)
    env = np.exp(-t / max(0.30, dur * 1.15))
    ph = 2 * np.pi * freq * t
    sig = 0.85 * np.sin(ph) + 0.32 * np.sin(2 * ph) * np.exp(-t / 0.22) + 0.08 * np.sin(3 * ph) * np.exp(-t / 0.12)
    rel_s = int(dur * SR)
    if rel_s < n:
        sig[rel_s:] *= np.linspace(1.0, 0.0, n - rel_s, dtype=np.float32)
    return lowpass(sig * atk * env * vel * 0.42, 650.0, order=2)


def inst_chip(freq, dur, vel=0.55, duty=0.25):
    """Nostalgic clean Pixel Arena arcade pulse lead (band-limited, cozy not piercing)."""
    n = int((dur + 0.08) * SR)
    t = np.arange(n, dtype=np.float32) / SR
    atk = np.minimum(1.0, t / 0.005)
    env = np.exp(-t / max(0.18, dur * 1.1))
    # Smooth band-limited pulse via harmonic summation (zero aliasing harshness!)
    sig = np.zeros(n, dtype=np.float32)
    for k in range(1, 9):
        if freq * k < 6200:
            amp = (2.0 / (k * np.pi)) * np.sin(k * np.pi * duty)
            sig += amp * np.sin(2 * np.pi * freq * k * t)
    rel_s = int(dur * SR)
    if rel_s < n:
        sig[rel_s:] *= np.linspace(1.0, 0.0, n - rel_s, dtype=np.float32)
    return lowpass(sig * atk * env * vel * 0.34, 3800.0, order=2)


def inst_synth_lead(freq, dur, vel=0.60):
    """Energetic warm gym / upbeat synth lead."""
    n = int((dur + 0.16) * SR)
    t = np.arange(n, dtype=np.float32) / SR
    atk = np.minimum(1.0, t / 0.010)
    env = np.exp(-t / max(0.25, dur * 0.95))
    sig = np.zeros(n, dtype=np.float32)
    for det in (-0.004, 0.004):
        f = freq * (1.0 + det)
        for k in range(1, 7):
            sig += (1.0 / k) * np.sin(2 * np.pi * f * k * t)
    rel_s = int(dur * SR)
    if rel_s < n:
        sig[rel_s:] *= np.linspace(1.0, 0.0, n - rel_s, dtype=np.float32)
    return lowpass(sig * atk * env * vel * 0.24, 2600.0, order=2)


# ── Gentle Musical Percussion ────────────────────────────────────────────────

def drum_kick(vel=0.55, punch=1.0):
    n = int(0.24 * SR)
    t = np.arange(n, dtype=np.float32) / SR
    f = 48.0 + 95.0 * punch * np.exp(-t / 0.028)
    ph = 2 * np.pi * np.cumsum(f) / SR
    env = np.exp(-t / 0.085) * np.minimum(1.0, t / 0.003)
    return np.sin(ph) * env * vel * 0.50


def drum_brush(vel=0.35, seed=7):
    """Warm jazz/lo-fi brush snare (soft & airy, never harsh)."""
    n = int(0.14 * SR)
    t = np.arange(n, dtype=np.float32) / SR
    rng = np.random.default_rng(seed)
    noise = rng.standard_normal(n).astype(np.float32)
    noise = bandpass(noise, 1400.0, 5600.0, order=2)
    tone = np.sin(2 * np.pi * 195.0 * t) * np.exp(-t / 0.032) * 0.35
    env = np.exp(-t / 0.048) * np.minimum(1.0, t / 0.004)
    return (noise * env * 0.55 + tone) * vel * 0.42


def drum_shaker(vel=0.22, seed=19):
    n = int(0.065 * SR)
    t = np.arange(n, dtype=np.float32) / SR
    rng = np.random.default_rng(seed)
    noise = rng.standard_normal(n).astype(np.float32)
    noise = bandpass(noise, 4500.0, 9500.0, order=2)
    env = np.exp(-t / 0.022) * np.minimum(1.0, t / 0.006)
    return noise * env * vel * 0.36


def add_night_crickets(stereo_len, level=0.045, seed=99):
    """Ultra-gentle warm Indonesian evening cricket ambiance (non-intrusive)."""
    t = np.arange(stereo_len, dtype=np.float32) / SR
    out = np.zeros((stereo_len, 2), dtype=np.float32)
    rng = np.random.default_rng(seed)
    # 2 gentle distant rhythmic chirpers panned slightly L and R
    for ch, f0, rate, phase in [(0, 4120.0, 1.35, 0.2), (1, 4480.0, 1.05, 1.7)]:
        carrier = np.sin(2 * np.pi * f0 * t)
        pulse = (np.sin(2 * np.pi * 24.0 * t) > 0).astype(np.float32)
        gate = np.clip(np.sin(2 * np.pi * rate * t + phase) - 0.58, 0.0, 1.0) * 2.2
        chirp = carrier * pulse * gate * level
        out[:, ch] += lowpass(chirp, 5200.0, order=2)
    # Subtle soft night breeze
    breeze = bandpass(rng.standard_normal(stereo_len).astype(np.float32), 220.0, 620.0, order=2) * (level * 0.35)
    out[:, 0] += breeze
    out[:, 1] += np.roll(breeze, 800)
    return out


# ── Stereo Room Reverb & Seamless Loop Engine ────────────────────────────────

def apply_stereo_reverb(stereo, wet=0.22, decay=0.42):
    """Warm multi-tap stereo comb reverb for natural cozy acoustic space."""
    n = stereo.shape[0]
    out = np.zeros_like(stereo)
    taps_l = [(int(0.0297 * SR), decay), (int(0.0371 * SR), decay * 0.85), (int(0.0411 * SR), decay * 0.72), (int(0.0537 * SR), decay * 0.58)]
    taps_r = [(int(0.0313 * SR), decay), (int(0.0389 * SR), decay * 0.85), (int(0.0437 * SR), decay * 0.72), (int(0.0561 * SR), decay * 0.58)]
    for ch, taps in [(0, taps_l), (1, taps_r)]:
        x = stereo[:, ch]
        acc = np.zeros(n, dtype=np.float32)
        for d_samp, g in taps:
            # 3 feedback reflections per tap (fast vectorized)
            sig = np.zeros(n, dtype=np.float32)
            cur_g = g
            for k in range(1, 5):
                off = d_samp * k
                if off < n:
                    sig[off:] += x[:n - off] * cur_g
                cur_g *= decay * 0.75
            acc += sig
        acc = lowpass(acc / len(taps), 3600.0, order=2)
        out[:, ch] = x * (1.0 - wet * 0.45) + acc * wet
    return out


class Sequencer:
    """Polyphonic stereo sequencer with automatic seamless-loop tail wrap-around."""
    def __init__(self, bpm, bars, beats_per_bar=4):
        self.bpm = bpm
        self.bars = bars
        self.bpb = beats_per_bar
        self.beat_sec = 60.0 / bpm
        self.total_beats = bars * beats_per_bar
        self.loop_samples = int(round(self.total_beats * self.beat_sec * SR))
        # Extra tail buffer (2.5 sec) wrapped smoothly onto bar 0 after reverb!
        self.tail_samples = int(2.5 * SR)
        self.buf = np.zeros((self.loop_samples + self.tail_samples, 2), dtype=np.float32)

    def add(self, beat, mono_sig, pan=0.0):
        idx = int(round(beat * self.beat_sec * SR))
        if idx < 0 or idx >= self.buf.shape[0]:
            return
        end = min(self.buf.shape[0], idx + len(mono_sig))
        seg = mono_sig[:end - idx]
        # Constant-power stereo pan (-1 = left, 0 = center, +1 = right)
        angle = (pan + 1.0) * (math.pi / 4.0)
        self.buf[idx:end, 0] += seg * math.cos(angle)
        self.buf[idx:end, 1] += seg * math.sin(angle)

    def finalize(self, wet=0.24, decay=0.44, extra_ambient=None, target_rms=0.145):
        # 1. Apply warm stereo room reverb across full length including tail
        wet_buf = apply_stereo_reverb(self.buf, wet=wet, decay=decay)
        # 2. Fold tail smoothly onto the start of the loop for 100% seamless zero-click looping!
        loop = wet_buf[:self.loop_samples].copy()
        tail = wet_buf[self.loop_samples:self.loop_samples + min(self.tail_samples, self.loop_samples)]
        loop[:len(tail)] += tail
        if extra_ambient is not None:
            loop += extra_ambient[:self.loop_samples]
        # 3. Gentle high-pass (sub-rumble clean) + soft warm tape saturation + consistent RMS loudness
        loop[:, 0] = highpass(loop[:, 0], 32.0, order=1)
        loop[:, 1] = highpass(loop[:, 1], 32.0, order=1)
        rms = float(np.sqrt(np.mean(loop ** 2)) + 1e-6)
        loop *= (target_rms / rms)
        # Soft musical limiter (prevents digital clipping while preserving dynamics)
        loop = np.tanh(loop * 1.15) * 0.86
        # Tiny 3ms edge micro-blend for guaranteed click-free wrap
        fade = min(140, self.loop_samples // 100)
        w = np.linspace(0.0, 1.0, fade, dtype=np.float32)[:, None]
        edge_avg = 0.5 * (loop[:fade] + loop[-fade:])
        loop[:fade] = loop[:fade] * w + edge_avg * (1.0 - w)
        loop[-fade:] = loop[-fade:] * (1.0 - w) + edge_avg * w
        return loop


def save_mp3(stereo_or_mono, out_path: Path, bitrate='128k'):
    if stereo_or_mono.ndim == 1:
        stereo = np.stack([stereo_or_mono, stereo_or_mono], axis=1)
    else:
        stereo = stereo_or_mono
    pcm = np.clip(stereo * 32767.0, -32767, 32767).astype(np.int16)
    with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as tf:
        wav_path = Path(tf.name)
    try:
        wavfile.write(wav_path, SR, pcm)
        subprocess.run(
            ['ffmpeg', '-y', '-loglevel', 'error', '-i', str(wav_path),
             '-c:a', 'libmp3lame', '-b:a', bitrate, '-ar', str(SR), '-ac', '2', str(out_path)],
            check=True
        )
    finally:
        if wav_path.exists():
            wav_path.unlink()


# ── Composition Helpers ──────────────────────────────────────────────────────

def arrange_song(
    filename, bpm, chords, melody,
    lead_inst='epiano', chord_inst='epiano', arp_inst='pluck',
    pad_on=True, bass_on=True, drum_style='none',
    wet=0.25, decay=0.45, crickets=False, seed=1
):
    """
    Build a rich 8-bar stereo seamless loop from chord progressions & melodic phrases.
    - `chords`: list of 8 chord dicts: {'bass': 'C2', 'notes': ['C4','E4','G4','B4']}
    - `melody`: list of (beat, note_str, dur_beats, vel)
    """
    bars = len(chords)
    seq = Sequencer(bpm, bars, 4)
    bs = seq.beat_sec

    for bar_i, ch in enumerate(chords):
        b0 = bar_i * 4.0
        c_notes = [midi(n) for n in ch['notes']]
        bass_m = midi(ch['bass'])

        # 1. Warm stereo pad foundation
        if pad_on:
            for idx, nm in enumerate(c_notes[:3]):
                pan = -0.35 if idx == 0 else (0.35 if idx == 2 else 0.0)
                seq.add(b0, inst_pad(m2f(nm), 4.0 * bs, vel=0.38), pan=pan)

        # 2. Rhythmic accompaniment chords / acoustic guitar arpeggio
        if chord_inst == 'epiano':
            for offset, dur_b, vel in [(0.0, 2.0, 0.42), (2.5, 1.5, 0.34)]:
                for j, nm in enumerate(c_notes):
                    seq.add(b0 + offset + j * 0.02, inst_epiano(m2f(nm), dur_b * bs, vel=vel), pan=-0.22 + j * 0.14)
        elif chord_inst == 'bossa':
            for offset, dur_b, vel in [(0.0, 1.2, 0.45), (1.5, 1.2, 0.40), (3.0, 0.9, 0.38)]:
                for j, nm in enumerate(c_notes):
                    seq.add(b0 + offset + j * 0.025, inst_pluck(m2f(nm), dur_b * bs, vel=vel, brightness=0.58, seed=seed + bar_i * 11 + j), pan=-0.25 + j * 0.16)
        elif chord_inst == 'power':
            for offset in [0.0, 1.0, 2.0, 3.0]:
                for j, nm in enumerate(c_notes[:3]):
                    seq.add(b0 + offset, inst_synth_lead(m2f(nm), 0.55 * bs, vel=0.32), pan=-0.28 + j * 0.28)
        elif chord_inst == 'chip':
            # Bouncy 16th/8th retro arpeggios!
            for step in range(8):
                nm = c_notes[step % len(c_notes)]
                seq.add(b0 + step * 0.5, inst_chip(m2f(nm), 0.35 * bs, vel=0.32, duty=0.25), pan=-0.30 if step % 2 == 0 else 0.30)

        # 3. Plucked acoustic guitar / kalimba arpeggio layer
        if arp_inst == 'pluck':
            pattern = [0, 1, 2, 3, 2, 1, 2, 3]
            for step, ci in enumerate(pattern):
                nm = c_notes[ci % len(c_notes)]
                seq.add(b0 + step * 0.5, inst_pluck(m2f(nm), 0.75 * bs, vel=0.36 if step % 2 == 0 else 0.27, brightness=0.52, seed=seed + bar_i * 17 + step), pan=-0.32)
        elif arp_inst == 'kalimba':
            for step in [0.0, 1.0, 1.5, 2.5, 3.5]:
                nm = c_notes[int(step * 2) % len(c_notes)] + 12
                seq.add(b0 + step, inst_kalimba(m2f(nm), 0.7 * bs, vel=0.34), pan=0.34)
        elif arp_inst == 'oud':
            # Peaceful sparse modal pluck for Masjid
            for step, ci in [(0.0, 0), (1.5, 2), (2.5, 1), (3.5, 2)]:
                nm = c_notes[ci % len(c_notes)]
                seq.add(b0 + step, inst_pluck(m2f(nm), 1.4 * bs, vel=0.40, brightness=0.38, seed=seed + bar_i * 7 + ci), pan=-0.22)

        # 4. Warm bass line
        if bass_on:
            if drum_style in ('gym', 'arcade'):
                for step in [0.0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5]:
                    bm = bass_m + (12 if step % 1.0 == 0.5 else 0)
                    seq.add(b0 + step, inst_bass(m2f(bm), 0.42 * bs, vel=0.62 if step % 1.0 == 0 else 0.44), pan=0.0)
            elif drum_style == 'bossa':
                for step, dur_b in [(0.0, 1.4), (1.5, 0.5), (2.0, 1.4), (3.5, 0.5)]:
                    bm = bass_m + (7 if step >= 2.0 else 0)
                    seq.add(b0 + step, inst_bass(m2f(bm), dur_b * bs, vel=0.56), pan=0.0)
            else:
                seq.add(b0, inst_bass(m2f(bass_m), 2.2 * bs, vel=0.60), pan=0.0)
                seq.add(b0 + 2.5, inst_bass(m2f(bass_m + 7), 1.4 * bs, vel=0.48), pan=0.0)

        # 5. Musical Percussion
        if drum_style == 'lofi':
            seq.add(b0 + 0.0, drum_kick(0.42, 0.7), pan=0.0)
            seq.add(b0 + 2.5, drum_kick(0.32, 0.6), pan=0.0)
            seq.add(b0 + 1.0, drum_brush(0.32, seed + bar_i), pan=0.08)
            seq.add(b0 + 3.0, drum_brush(0.34, seed + bar_i + 3), pan=0.08)
            for s in range(8):
                seq.add(b0 + s * 0.5, drum_shaker(0.18 if s % 2 == 0 else 0.11, seed + s), pan=-0.18)
        elif drum_style == 'light':
            seq.add(b0 + 0.0, drum_kick(0.32, 0.6), pan=0.0)
            seq.add(b0 + 2.0, drum_kick(0.26, 0.5), pan=0.0)
            for s in [0.5, 1.5, 2.5, 3.5]:
                seq.add(b0 + s, drum_shaker(0.20, seed + int(s * 10)), pan=0.20)
        elif drum_style == 'bossa':
            seq.add(b0 + 0.0, drum_kick(0.30, 0.55), pan=0.0)
            seq.add(b0 + 1.5, drum_kick(0.24, 0.50), pan=0.0)
            seq.add(b0 + 2.0, drum_kick(0.28, 0.55), pan=0.0)
            for s in range(8):
                seq.add(b0 + s * 0.5, drum_shaker(0.19 if s in (0, 3, 6) else 0.10, seed + s), pan=0.22)
        elif drum_style == 'gym':
            for b in range(4):
                seq.add(b0 + b, drum_kick(0.62, 1.15), pan=0.0)
            seq.add(b0 + 1.0, drum_brush(0.48, seed + bar_i), pan=0.05)
            seq.add(b0 + 3.0, drum_brush(0.50, seed + bar_i + 2), pan=0.05)
            for s in range(8):
                seq.add(b0 + s * 0.5, drum_shaker(0.26 if s % 2 == 1 else 0.14, seed + s), pan=-0.16)
        elif drum_style == 'arcade':
            seq.add(b0 + 0.0, drum_kick(0.54, 1.1), pan=0.0)
            seq.add(b0 + 1.5, drum_kick(0.40, 1.0), pan=0.0)
            seq.add(b0 + 2.0, drum_kick(0.50, 1.1), pan=0.0)
            seq.add(b0 + 1.0, drum_brush(0.45, seed + bar_i), pan=0.06)
            seq.add(b0 + 3.0, drum_brush(0.48, seed + bar_i + 1), pan=0.06)
            for s in range(8):
                seq.add(b0 + s * 0.5, drum_shaker(0.20, seed + s), pan=0.18)

    # 6. Expressive Lead Melody
    for i, (beat, note_str, dur_b, vel) in enumerate(melody):
        f = m2f(midi(note_str))
        d_sec = dur_b * bs
        if lead_inst == 'epiano':
            sig = inst_epiano(f, d_sec, vel=vel)
            pan = 0.14
        elif lead_inst == 'kalimba':
            sig = inst_kalimba(f, d_sec, vel=vel)
            pan = 0.16
        elif lead_inst == 'pluck':
            sig = inst_pluck(f, d_sec, vel=vel, brightness=0.58, seed=seed + i * 13)
            pan = 0.15
        elif lead_inst == 'chip':
            sig = inst_chip(f, d_sec, vel=vel, duty=0.25)
            pan = 0.10
        elif lead_inst == 'synth':
            sig = inst_synth_lead(f, d_sec, vel=vel)
            pan = 0.12
        else:
            sig = inst_epiano(f, d_sec, vel=vel)
            pan = 0.12
        seq.add(beat, sig, pan=pan)

    amb = add_night_crickets(seq.loop_samples, level=0.042, seed=seed + 500) if crickets else None
    audio = seq.finalize(wet=wet, decay=decay, extra_ambient=amb)
    out_file = OUT_DIR / filename
    save_mp3(audio, out_file)
    dur = seq.loop_samples / SR
    kb = out_file.stat().st_size / 1024
    print(f'  BGM {filename:24s} | {bpm:3d} BPM | {dur:4.1f}s loop | {kb:5.1f} KB')


# ── Build All 19 Unique Location & Story BGM Tracks ──────────────────────────

def build_all_bgm():
    print('=== Rendering 19 Original Seamless-Loop BGM Tracks ===')

    # 1. Main Menu — Warm uplifting C Major theme (Life Journey signature motif)
    arrange_song(
        'bgm_main_menu.mp3', 96,
        chords=[
            {'bass': 'C2', 'notes': ['C4', 'E4', 'G4', 'B4']},
            {'bass': 'G2', 'notes': ['B3', 'D4', 'G4', 'A4']},
            {'bass': 'A2', 'notes': ['C4', 'E4', 'G4', 'B4']},
            {'bass': 'F2', 'notes': ['A3', 'C4', 'E4', 'G4']},
            {'bass': 'D2', 'notes': ['A3', 'C4', 'F4', 'A4']},
            {'bass': 'G2', 'notes': ['B3', 'D4', 'F4', 'A4']},
            {'bass': 'E2', 'notes': ['B3', 'D4', 'G4', 'B4']},
            {'bass': 'G2', 'notes': ['B3', 'D4', 'F4', 'G4']},
        ],
        melody=[
            (0.0, 'E5', 1.0, 0.72), (1.0, 'G5', 0.5, 0.68), (1.5, 'A5', 1.0, 0.74), (2.5, 'G5', 1.0, 0.65),
            (4.0, 'D5', 1.0, 0.68), (5.0, 'E5', 0.5, 0.64), (5.5, 'G5', 1.5, 0.72),
            (8.0, 'E5', 1.0, 0.70), (9.0, 'C5', 0.5, 0.64), (9.5, 'D5', 1.0, 0.68), (10.5, 'E5', 1.0, 0.70),
            (12.0, 'C5', 2.5, 0.68), (14.5, 'D5', 0.5, 0.60), (15.0, 'E5', 1.0, 0.66),
            (16.0, 'F5', 1.0, 0.74), (17.0, 'A5', 0.5, 0.72), (17.5, 'G5', 1.0, 0.70), (18.5, 'F5', 1.0, 0.66),
            (20.0, 'E5', 1.0, 0.68), (21.0, 'D5', 0.5, 0.64), (21.5, 'G5', 1.5, 0.74),
            (24.0, 'B5', 1.0, 0.72), (25.0, 'A5', 0.5, 0.68), (25.5, 'G5', 1.0, 0.70), (26.5, 'E5', 1.0, 0.66),
            (28.0, 'D5', 2.5, 0.68), (30.5, 'E5', 1.0, 0.62),
        ],
        lead_inst='epiano', chord_inst='epiano', arp_inst='pluck', drum_style='light', wet=0.28, seed=101
    )

    # 2. Story Warm — Heartwarming F Major slice-of-life anime piano + kalimba
    arrange_song(
        'bgm_story_warm.mp3', 84,
        chords=[
            {'bass': 'F2', 'notes': ['A3', 'C4', 'E4', 'G4']},
            {'bass': 'C2', 'notes': ['G3', 'C4', 'E4', 'G4']},
            {'bass': 'D2', 'notes': ['A3', 'C4', 'F4', 'A4']},
            {'bass': 'Bb2', 'notes': ['F3', 'Bb3', 'D4', 'F4']},
            {'bass': 'G2', 'notes': ['Bb3', 'D4', 'F4', 'A4']},
            {'bass': 'C2', 'notes': ['G3', 'Bb3', 'D4', 'E4']},
            {'bass': 'A2', 'notes': ['G3', 'C4', 'E4', 'G4']},
            {'bass': 'C2', 'notes': ['G3', 'Bb3', 'D4', 'G4']},
        ],
        melody=[
            (0.0, 'A5', 1.5, 0.68), (1.5, 'G5', 0.5, 0.62), (2.0, 'F5', 1.5, 0.66),
            (4.0, 'E5', 1.0, 0.64), (5.0, 'G5', 1.0, 0.68), (6.0, 'C5', 1.5, 0.62),
            (8.0, 'F5', 1.0, 0.68), (9.0, 'A5', 1.0, 0.72), (10.0, 'G5', 1.5, 0.66),
            (12.0, 'F5', 1.0, 0.65), (13.0, 'D5', 1.5, 0.62), (14.5, 'E5', 1.0, 0.62),
            (16.0, 'G5', 1.5, 0.70), (17.5, 'F5', 0.5, 0.64), (18.0, 'E5', 1.5, 0.66),
            (20.0, 'D5', 1.0, 0.64), (21.0, 'E5', 1.0, 0.66), (22.0, 'G5', 1.5, 0.70),
            (24.0, 'A5', 1.5, 0.72), (25.5, 'G5', 0.5, 0.66), (26.0, 'E5', 1.5, 0.64),
            (28.0, 'G5', 2.5, 0.66), (30.5, 'F5', 1.0, 0.60),
        ],
        lead_inst='epiano', chord_inst='epiano', arp_inst='kalimba', drum_style='none', wet=0.34, decay=0.50, seed=102
    )

    # 3. Story Emotional (Graduation / Future) — Bittersweet G Major / E Minor
    arrange_song(
        'bgm_story_emotional.mp3', 76,
        chords=[
            {'bass': 'E2', 'notes': ['G3', 'B3', 'D4', 'F#4']},
            {'bass': 'C2', 'notes': ['G3', 'B3', 'E4', 'G4']},
            {'bass': 'G2', 'notes': ['B3', 'D4', 'F#4', 'A4']},
            {'bass': 'D2', 'notes': ['A3', 'D4', 'F#4', 'A4']},
            {'bass': 'C2', 'notes': ['G3', 'B3', 'E4', 'G4']},
            {'bass': 'B2', 'notes': ['F#3', 'A3', 'D4', 'F#4']},
            {'bass': 'A2', 'notes': ['G3', 'C4', 'E4', 'G4']},
            {'bass': 'D2', 'notes': ['A3', 'C4', 'F#4', 'A4']},
        ],
        melody=[
            (0.0, 'B5', 1.5, 0.66), (1.5, 'A5', 0.5, 0.60), (2.0, 'G5', 2.0, 0.64),
            (4.0, 'E5', 1.0, 0.60), (5.0, 'G5', 1.0, 0.66), (6.0, 'A5', 2.0, 0.68),
            (8.0, 'B5', 1.5, 0.70), (9.5, 'D6', 0.5, 0.68), (10.0, 'B5', 1.5, 0.64),
            (12.0, 'A5', 3.0, 0.64),
            (16.0, 'G5', 1.5, 0.68), (17.5, 'F#5', 0.5, 0.62), (18.0, 'E5', 2.0, 0.64),
            (20.0, 'F#5', 1.5, 0.65), (21.5, 'G5', 0.5, 0.64), (22.0, 'A5', 2.0, 0.68),
            (24.0, 'G5', 1.5, 0.66), (25.5, 'E5', 1.0, 0.62), (26.5, 'G5', 1.5, 0.66),
            (28.0, 'F#5', 3.0, 0.64),
        ],
        lead_inst='epiano', chord_inst='epiano', arp_inst='kalimba', drum_style='none', wet=0.38, decay=0.52, seed=103
    )

    # 4. Home — Cozy warm Indonesian family acoustic guitar & kalimba (G Major)
    arrange_song(
        'bgm_home.mp3', 88,
        chords=[
            {'bass': 'G2', 'notes': ['B3', 'D4', 'G4', 'A4']},
            {'bass': 'D2', 'notes': ['A3', 'D4', 'F#4', 'A4']},
            {'bass': 'E2', 'notes': ['G3', 'B3', 'D4', 'G4']},
            {'bass': 'C2', 'notes': ['G3', 'C4', 'E4', 'G4']},
            {'bass': 'G2', 'notes': ['B3', 'D4', 'G4', 'B4']},
            {'bass': 'C2', 'notes': ['G3', 'B3', 'E4', 'G4']},
            {'bass': 'A2', 'notes': ['G3', 'C4', 'E4', 'A4']},
            {'bass': 'D2', 'notes': ['A3', 'C4', 'F#4', 'A4']},
        ],
        melody=[
            (0.0, 'D5', 1.0, 0.65), (1.0, 'G5', 1.0, 0.68), (2.0, 'F#5', 0.5, 0.62), (2.5, 'D5', 1.5, 0.64),
            (4.0, 'E5', 1.0, 0.64), (5.0, 'F#5', 1.0, 0.66), (6.0, 'D5', 1.5, 0.60),
            (8.0, 'B4', 1.0, 0.62), (9.0, 'D5', 1.0, 0.66), (10.0, 'G5', 1.5, 0.70),
            (12.0, 'E5', 1.5, 0.66), (13.5, 'D5', 0.5, 0.60), (14.0, 'C5', 1.5, 0.62),
            (16.0, 'B4', 1.0, 0.64), (17.0, 'D5', 0.5, 0.62), (17.5, 'G5', 1.5, 0.70),
            (20.0, 'A5', 1.0, 0.68), (21.0, 'G5', 1.0, 0.66), (22.0, 'E5', 1.5, 0.64),
            (24.0, 'E5', 1.0, 0.64), (25.0, 'G5', 0.5, 0.66), (25.5, 'F#5', 1.5, 0.66),
            (28.0, 'D5', 2.5, 0.64),
        ],
        lead_inst='kalimba', chord_inst='none', arp_inst='pluck', drum_style='none', wet=0.30, seed=104
    )

    # 5. Town Hub Day — Bright Stardew Valley sunny neighborhood stroll (D Major, 108 BPM)
    arrange_song(
        'bgm_town_day.mp3', 108,
        chords=[
            {'bass': 'D2', 'notes': ['A3', 'D4', 'F#4', 'A4']},
            {'bass': 'A2', 'notes': ['A3', 'C#4', 'E4', 'A4']},
            {'bass': 'B2', 'notes': ['F#3', 'B3', 'D4', 'F#4']},
            {'bass': 'G2', 'notes': ['G3', 'B3', 'D4', 'G4']},
            {'bass': 'D2', 'notes': ['A3', 'D4', 'F#4', 'A4']},
            {'bass': 'G2', 'notes': ['G3', 'B3', 'D4', 'F#4']},
            {'bass': 'E2', 'notes': ['G3', 'B3', 'E4', 'G4']},
            {'bass': 'A2', 'notes': ['G3', 'C#4', 'E4', 'A4']},
        ],
        melody=[
            (0.0, 'F#5', 0.5, 0.72), (0.5, 'A5', 0.5, 0.70), (1.0, 'B5', 1.0, 0.75), (2.0, 'A5', 1.0, 0.70), (3.0, 'F#5', 1.0, 0.68),
            (4.0, 'E5', 1.0, 0.68), (5.0, 'F#5', 0.5, 0.66), (5.5, 'A5', 1.5, 0.72),
            (8.0, 'D5', 0.5, 0.66), (8.5, 'F#5', 0.5, 0.68), (9.0, 'B5', 1.0, 0.74), (10.0, 'A5', 1.0, 0.70),
            (12.0, 'G5', 1.0, 0.70), (13.0, 'F#5', 0.5, 0.66), (13.5, 'E5', 1.5, 0.66),
            (16.0, 'F#5', 0.5, 0.72), (16.5, 'A5', 0.5, 0.72), (17.0, 'D6', 1.0, 0.76), (18.0, 'B5', 1.0, 0.72), (19.0, 'A5', 1.0, 0.68),
            (20.0, 'G5', 1.0, 0.70), (21.0, 'A5', 0.5, 0.68), (21.5, 'B5', 1.5, 0.74),
            (24.0, 'A5', 0.5, 0.70), (24.5, 'G5', 0.5, 0.68), (25.0, 'F#5', 1.0, 0.70), (26.0, 'E5', 1.0, 0.66),
            (28.0, 'E5', 1.5, 0.68), (29.5, 'F#5', 0.5, 0.66), (30.0, 'E5', 1.5, 0.64),
        ],
        lead_inst='kalimba', chord_inst='epiano', arp_inst='pluck', drum_style='light', wet=0.25, seed=105
    )

    # 6. Town Hub Night — Magical glowing-lantern night with gentle crickets (Dmaj7, 78 BPM)
    arrange_song(
        'bgm_town_night.mp3', 78,
        chords=[
            {'bass': 'D2', 'notes': ['F#3', 'A3', 'C#4', 'E4']},
            {'bass': 'G2', 'notes': ['F#3', 'B3', 'D4', 'A4']},
            {'bass': 'B2', 'notes': ['F#3', 'A3', 'D4', 'F#4']},
            {'bass': 'A2', 'notes': ['G3', 'B3', 'C#4', 'E4']},
            {'bass': 'G2', 'notes': ['F#3', 'B3', 'D4', 'F#4']},
            {'bass': 'F#2', 'notes': ['E3', 'A3', 'C#4', 'F#4']},
            {'bass': 'E2', 'notes': ['G3', 'B3', 'D4', 'F#4']},
            {'bass': 'A2', 'notes': ['G3', 'B3', 'C#4', 'E4']},
        ],
        melody=[
            (0.0, 'A5', 1.5, 0.60), (1.5, 'F#5', 1.0, 0.56), (2.5, 'E5', 1.5, 0.54),
            (4.0, 'D5', 2.0, 0.56), (6.0, 'F#5', 1.5, 0.58),
            (8.0, 'A5', 1.5, 0.62), (9.5, 'B5', 0.5, 0.58), (10.0, 'F#5', 2.0, 0.56),
            (12.0, 'E5', 2.5, 0.54),
            (16.0, 'F#5', 1.5, 0.60), (17.5, 'G5', 0.5, 0.58), (18.0, 'A5', 2.0, 0.62),
            (20.0, 'C#6', 1.5, 0.60), (21.5, 'A5', 1.5, 0.56),
            (24.0, 'G5', 1.5, 0.58), (25.5, 'F#5', 1.0, 0.55), (26.5, 'D5', 1.5, 0.54),
            (28.0, 'E5', 3.0, 0.54),
        ],
        lead_inst='kalimba', chord_inst='epiano', arp_inst='none', drum_style='none', wet=0.38, decay=0.52, crickets=True, seed=106
    )

    # 7. Pusat Kota Day — Stylish modern metropolitan jazz-pop (Eb Major, 114 BPM)
    arrange_song(
        'bgm_kota_day.mp3', 114,
        chords=[
            {'bass': 'Eb2', 'notes': ['G3', 'Bb3', 'D4', 'F4']},
            {'bass': 'C2',  'notes': ['G3', 'Bb3', 'Eb4', 'G4']},
            {'bass': 'F2',  'notes': ['Ab3', 'C4', 'Eb4', 'G4']},
            {'bass': 'Bb2', 'notes': ['Ab3', 'C4', 'D4', 'F4']},
            {'bass': 'G2',  'notes': ['Bb3', 'D4', 'F4', 'A4']},
            {'bass': 'C2',  'notes': ['Bb3', 'D4', 'Eb4', 'G4']},
            {'bass': 'Ab2', 'notes': ['G3', 'C4', 'Eb4', 'G4']},
            {'bass': 'Bb2', 'notes': ['Ab3', 'C4', 'D4', 'G4']},
        ],
        melody=[
            (0.0, 'Bb5', 0.5, 0.70), (0.5, 'G5', 0.5, 0.66), (1.0, 'F5', 1.0, 0.68), (2.0, 'G5', 1.0, 0.70), (3.0, 'Bb5', 0.5, 0.68),
            (4.0, 'G5', 1.0, 0.68), (5.0, 'Eb5', 0.5, 0.64), (5.5, 'F5', 1.5, 0.68),
            (8.0, 'Ab5', 1.0, 0.72), (9.0, 'G5', 0.5, 0.68), (9.5, 'F5', 1.0, 0.68), (10.5, 'Eb5', 1.0, 0.65),
            (12.0, 'F5', 2.0, 0.68), (14.5, 'G5', 1.0, 0.66),
            (16.0, 'Bb5', 1.0, 0.74), (17.0, 'C6', 0.5, 0.72), (17.5, 'Bb5', 1.0, 0.70), (18.5, 'G5', 1.0, 0.66),
            (20.0, 'Eb5', 1.0, 0.68), (21.0, 'F5', 0.5, 0.66), (21.5, 'G5', 1.5, 0.70),
            (24.0, 'C6', 1.0, 0.74), (25.0, 'Bb5', 0.5, 0.70), (25.5, 'Ab5', 1.0, 0.68), (26.5, 'G5', 1.0, 0.66),
            (28.0, 'F5', 2.5, 0.68),
        ],
        lead_inst='epiano', chord_inst='epiano', arp_inst='kalimba', drum_style='lofi', wet=0.26, seed=107
    )

    # 8. Pusat Kota Night — Smooth city-pop lo-fi night (C Minor9 / EbMaj7, 86 BPM)
    arrange_song(
        'bgm_kota_night.mp3', 86,
        chords=[
            {'bass': 'C2',  'notes': ['G3', 'Bb3', 'D4', 'Eb4']},
            {'bass': 'Ab2', 'notes': ['G3', 'C4', 'Eb4', 'G4']},
            {'bass': 'F2',  'notes': ['Ab3', 'C4', 'Eb4', 'G4']},
            {'bass': 'G2',  'notes': ['F3', 'B3', 'D4', 'G4']},
            {'bass': 'Eb2', 'notes': ['G3', 'Bb3', 'D4', 'F4']},
            {'bass': 'Ab2', 'notes': ['G3', 'Bb3', 'C4', 'Eb4']},
            {'bass': 'D2',  'notes': ['F3', 'Ab3', 'C4', 'F4']},
            {'bass': 'G2',  'notes': ['F3', 'Ab3', 'B3', 'D4']},
        ],
        melody=[
            (0.0, 'G5', 1.5, 0.64), (1.5, 'F5', 0.5, 0.60), (2.0, 'Eb5', 1.5, 0.62),
            (4.0, 'C5', 1.0, 0.60), (5.0, 'Eb5', 1.0, 0.64), (6.0, 'G5', 1.5, 0.66),
            (8.0, 'Ab5', 1.5, 0.66), (9.5, 'G5', 0.5, 0.62), (10.0, 'F5', 1.5, 0.62),
            (12.0, 'D5', 2.0, 0.60), (14.5, 'F5', 1.0, 0.60),
            (16.0, 'Bb5', 1.5, 0.68), (17.5, 'G5', 0.5, 0.64), (18.0, 'F5', 1.5, 0.64),
            (20.0, 'Eb5', 1.5, 0.64), (21.5, 'C5', 1.5, 0.60),
            (24.0, 'F5', 1.5, 0.64), (25.5, 'Eb5', 0.5, 0.60), (26.0, 'D5', 1.5, 0.60),
            (28.0, 'B4', 1.5, 0.58), (29.5, 'D5', 1.5, 0.60),
        ],
        lead_inst='epiano', chord_inst='epiano', arp_inst='none', drum_style='lofi', wet=0.34, crickets=True, seed=108
    )

    # 9. School — Bright youthful A Major corridor theme (104 BPM)
    arrange_song(
        'bgm_school.mp3', 104,
        chords=[
            {'bass': 'A2', 'notes': ['A3', 'C#4', 'E4', 'G#4']},
            {'bass': 'E2', 'notes': ['G#3', 'B3', 'E4', 'F#4']},
            {'bass': 'F#2','notes': ['A3', 'C#4', 'E4', 'A4']},
            {'bass': 'D2', 'notes': ['A3', 'D4', 'F#4', 'A4']},
            {'bass': 'A2', 'notes': ['A3', 'C#4', 'E4', 'A4']},
            {'bass': 'D2', 'notes': ['A3', 'C#4', 'F#4', 'A4']},
            {'bass': 'B2', 'notes': ['A3', 'D4', 'F#4', 'A4']},
            {'bass': 'E2', 'notes': ['G#3', 'B3', 'D4', 'E4']},
        ],
        melody=[
            (0.0, 'E5', 0.5, 0.70), (0.5, 'F#5', 0.5, 0.68), (1.0, 'A5', 1.0, 0.74), (2.0, 'E5', 1.5, 0.68),
            (4.0, 'B5', 1.0, 0.72), (5.0, 'A5', 0.5, 0.68), (5.5, 'G#5', 1.5, 0.70),
            (8.0, 'A5', 1.0, 0.72), (9.0, 'F#5', 0.5, 0.68), (9.5, 'E5', 1.5, 0.68),
            (12.0, 'D5', 1.0, 0.68), (13.0, 'E5', 0.5, 0.66), (13.5, 'F#5', 1.5, 0.70),
            (16.0, 'E5', 0.5, 0.70), (16.5, 'A5', 0.5, 0.72), (17.0, 'C#6', 1.0, 0.76), (18.0, 'B5', 1.0, 0.72), (19.0, 'A5', 1.0, 0.68),
            (20.0, 'F#5', 1.0, 0.70), (21.0, 'A5', 1.0, 0.72), (22.0, 'D5', 1.5, 0.66),
            (24.0, 'F#5', 1.0, 0.70), (25.0, 'A5', 0.5, 0.70), (25.5, 'G#5', 1.5, 0.70),
            (28.0, 'E5', 2.5, 0.68),
        ],
        lead_inst='epiano', chord_inst='epiano', arp_inst='pluck', drum_style='light', wet=0.24, seed=109
    )

    # 10. Minimarket — Breezy cheerful konbini shopping jingle (Bb Major, 112 BPM)
    arrange_song(
        'bgm_minimarket.mp3', 112,
        chords=[
            {'bass': 'Bb2', 'notes': ['F3', 'Bb3', 'D4', 'F4']},
            {'bass': 'G2',  'notes': ['G3', 'Bb3', 'D4', 'F4']},
            {'bass': 'C2',  'notes': ['G3', 'Bb3', 'C4', 'Eb4']},
            {'bass': 'F2',  'notes': ['A3', 'C4', 'Eb4', 'F4']},
            {'bass': 'Bb2', 'notes': ['F3', 'Bb3', 'D4', 'A4']},
            {'bass': 'Eb2', 'notes': ['G3', 'Bb3', 'D4', 'G4']},
            {'bass': 'C2',  'notes': ['G3', 'Bb3', 'Eb4', 'G4']},
            {'bass': 'F2',  'notes': ['A3', 'C4', 'Eb4', 'G4']},
        ],
        melody=[
            (0.0, 'D5', 0.5, 0.72), (0.5, 'F5', 0.5, 0.70), (1.0, 'Bb5', 1.0, 0.75), (2.0, 'A5', 0.5, 0.70), (2.5, 'G5', 1.0, 0.70),
            (4.0, 'F5', 0.5, 0.68), (4.5, 'D5', 0.5, 0.66), (5.0, 'G5', 1.5, 0.72),
            (8.0, 'Eb5', 0.5, 0.68), (8.5, 'G5', 0.5, 0.70), (9.0, 'C6', 1.0, 0.74), (10.0, 'Bb5', 1.0, 0.70),
            (12.0, 'A5', 1.0, 0.70), (13.0, 'G5', 0.5, 0.68), (13.5, 'F5', 1.5, 0.68),
            (16.0, 'F5', 0.5, 0.72), (16.5, 'Bb5', 0.5, 0.74), (17.0, 'D6', 1.0, 0.76), (18.0, 'C6', 0.5, 0.72), (18.5, 'Bb5', 1.0, 0.70),
            (20.0, 'G5', 1.0, 0.72), (21.0, 'Bb5', 1.0, 0.72), (22.0, 'Eb5', 1.5, 0.66),
            (24.0, 'G5', 0.5, 0.70), (24.5, 'A5', 0.5, 0.70), (25.0, 'Bb5', 1.0, 0.72), (26.0, 'G5', 1.0, 0.68),
            (28.0, 'F5', 2.0, 0.68), (30.5, 'G5', 0.5, 0.66), (31.0, 'A5', 0.5, 0.68),
        ],
        lead_inst='kalimba', chord_inst='bossa', arp_inst='none', drum_style='bossa', wet=0.22, seed=110
    )

    # 11. Toko Kosmetik — Chic pastel boutique bossa-nova (E Major, 100 BPM)
    arrange_song(
        'bgm_kosmetik.mp3', 100,
        chords=[
            {'bass': 'E2',  'notes': ['G#3', 'B3', 'D#4', 'F#4']},
            {'bass': 'C#2', 'notes': ['G#3', 'B3', 'E4', 'G#4']},
            {'bass': 'F#2', 'notes': ['A3', 'C#4', 'E4', 'G#4']},
            {'bass': 'B2',  'notes': ['A3', 'C#4', 'D#4', 'F#4']},
            {'bass': 'G#2', 'notes': ['B3', 'D#4', 'F#4', 'A#4']},
            {'bass': 'C#2', 'notes': ['B3', 'D#4', 'E4', 'G#4']},
            {'bass': 'A2',  'notes': ['G#3', 'C#4', 'E4', 'G#4']},
            {'bass': 'B2',  'notes': ['A3', 'C#4', 'D#4', 'F#4']},
        ],
        melody=[
            (0.0, 'G#5', 1.0, 0.66), (1.0, 'B5', 0.5, 0.68), (1.5, 'D#6', 1.0, 0.70), (2.5, 'B5', 1.0, 0.64),
            (4.0, 'G#5', 1.0, 0.64), (5.0, 'F#5', 0.5, 0.62), (5.5, 'E5', 1.5, 0.64),
            (8.0, 'A5', 1.0, 0.68), (9.0, 'G#5', 0.5, 0.64), (9.5, 'F#5', 1.5, 0.66),
            (12.0, 'D#5', 1.5, 0.62), (13.5, 'F#5', 1.5, 0.64),
            (16.0, 'B5', 1.0, 0.70), (17.0, 'A5', 0.5, 0.66), (17.5, 'G#5', 1.5, 0.68),
            (20.0, 'E5', 1.0, 0.64), (21.0, 'G#5', 1.0, 0.68), (22.0, 'B5', 1.5, 0.70),
            (24.0, 'C#6', 1.0, 0.70), (25.0, 'B5', 0.5, 0.66), (25.5, 'A5', 1.5, 0.66),
            (28.0, 'F#5', 2.5, 0.64),
        ],
        lead_inst='kalimba', chord_inst='bossa', arp_inst='none', drum_style='bossa', wet=0.30, seed=111
    )

    # 12. SPBU — Sunny road-trip acoustic breeze (G Major, 106 BPM)
    arrange_song(
        'bgm_spbu.mp3', 106,
        chords=[
            {'bass': 'G2', 'notes': ['G3', 'B3', 'D4', 'G4']},
            {'bass': 'C2', 'notes': ['G3', 'C4', 'E4', 'G4']},
            {'bass': 'D2', 'notes': ['A3', 'D4', 'F#4', 'A4']},
            {'bass': 'G2', 'notes': ['G3', 'B3', 'D4', 'A4']},
            {'bass': 'E2', 'notes': ['G3', 'B3', 'E4', 'G4']},
            {'bass': 'C2', 'notes': ['G3', 'C4', 'E4', 'A4']},
            {'bass': 'A2', 'notes': ['G3', 'C4', 'E4', 'A4']},
            {'bass': 'D2', 'notes': ['A3', 'C4', 'F#4', 'A4']},
        ],
        melody=[
            (0.0, 'B4', 0.5, 0.68), (0.5, 'D5', 0.5, 0.70), (1.0, 'G5', 1.0, 0.74), (2.0, 'F#5', 0.5, 0.68), (2.5, 'D5', 1.0, 0.68),
            (4.0, 'E5', 1.0, 0.70), (5.0, 'G5', 1.0, 0.72), (6.0, 'E5', 1.5, 0.68),
            (8.0, 'F#5', 1.0, 0.70), (9.0, 'A5', 0.5, 0.72), (9.5, 'G5', 1.5, 0.72),
            (12.0, 'D5', 2.0, 0.66), (14.5, 'E5', 1.0, 0.66),
            (16.0, 'G5', 1.0, 0.72), (17.0, 'B5', 0.5, 0.74), (17.5, 'A5', 1.0, 0.70), (18.5, 'G5', 1.0, 0.68),
            (20.0, 'E5', 1.0, 0.70), (21.0, 'G5', 1.0, 0.72), (22.0, 'C5', 1.5, 0.66),
            (24.0, 'E5', 1.0, 0.68), (25.0, 'G5', 0.5, 0.70), (25.5, 'F#5', 1.5, 0.70),
            (28.0, 'D5', 2.5, 0.66),
        ],
        lead_inst='pluck', chord_inst='bossa', arp_inst='none', drum_style='light', wet=0.22, seed=112
    )

    # 13. Game Center (Pixel Arena) — Energetic nostalgic chiptune arcade (F Major, 128 BPM)
    arrange_song(
        'bgm_game_center.mp3', 128,
        chords=[
            {'bass': 'F2',  'notes': ['F4', 'A4', 'C5', 'E5']},
            {'bass': 'C2',  'notes': ['E4', 'G4', 'C5', 'D5']},
            {'bass': 'D2',  'notes': ['F4', 'A4', 'D5', 'F5']},
            {'bass': 'Bb2', 'notes': ['F4', 'Bb4', 'D5', 'F5']},
            {'bass': 'F2',  'notes': ['F4', 'A4', 'C5', 'F5']},
            {'bass': 'G2',  'notes': ['G4', 'Bb4', 'D5', 'F5']},
            {'bass': 'C2',  'notes': ['G4', 'C5', 'E5', 'G5']},
            {'bass': 'C2',  'notes': ['G4', 'Bb4', 'C5', 'E5']},
        ],
        melody=[
            (0.0, 'C5', 0.5, 0.72), (0.5, 'F5', 0.5, 0.74), (1.0, 'A5', 0.5, 0.76), (1.5, 'G5', 0.5, 0.72), (2.0, 'F5', 1.0, 0.72), (3.0, 'C5', 0.5, 0.68),
            (4.0, 'E5', 0.5, 0.70), (4.5, 'G5', 0.5, 0.74), (5.0, 'C6', 1.0, 0.78), (6.0, 'G5', 1.0, 0.72),
            (8.0, 'A5', 0.5, 0.74), (8.5, 'Bb5', 0.5, 0.74), (9.0, 'A5', 0.5, 0.72), (9.5, 'G5', 0.5, 0.70), (10.0, 'F5', 1.0, 0.72), (11.0, 'D5', 0.5, 0.68),
            (12.0, 'F5', 0.5, 0.72), (12.5, 'G5', 0.5, 0.72), (13.0, 'Bb5', 1.0, 0.76), (14.0, 'A5', 1.0, 0.72),
            (16.0, 'C6', 0.5, 0.78), (16.5, 'A5', 0.5, 0.74), (17.0, 'F5', 0.5, 0.72), (17.5, 'A5', 0.5, 0.74), (18.0, 'C6', 1.0, 0.78), (19.0, 'A5', 0.5, 0.72),
            (20.0, 'Bb5', 0.5, 0.76), (20.5, 'A5', 0.5, 0.72), (21.0, 'G5', 1.0, 0.72), (22.0, 'F5', 1.0, 0.70),
            (24.0, 'G5', 0.5, 0.72), (24.5, 'A5', 0.5, 0.74), (25.0, 'Bb5', 0.5, 0.76), (25.5, 'C6', 1.5, 0.78),
            (28.0, 'G5', 1.0, 0.72), (29.0, 'A5', 0.5, 0.72), (29.5, 'G5', 0.5, 0.70), (30.0, 'E5', 1.5, 0.70),
        ],
        lead_inst='chip', chord_inst='chip', arp_inst='none', pad_on=False, drum_style='arcade', wet=0.14, seed=113
    )

    # 14. Gym Harmoni — Upbeat motivating workout synth & groove (A Minor, 126 BPM)
    arrange_song(
        'bgm_gym.mp3', 126,
        chords=[
            {'bass': 'A2', 'notes': ['A3', 'C4', 'E4', 'G4']},
            {'bass': 'F2', 'notes': ['A3', 'C4', 'F4', 'A4']},
            {'bass': 'C2', 'notes': ['G3', 'C4', 'E4', 'G4']},
            {'bass': 'G2', 'notes': ['G3', 'B3', 'D4', 'G4']},
            {'bass': 'A2', 'notes': ['A3', 'C4', 'E4', 'A4']},
            {'bass': 'D2', 'notes': ['A3', 'D4', 'F4', 'A4']},
            {'bass': 'F2', 'notes': ['A3', 'C4', 'F4', 'A4']},
            {'bass': 'E2', 'notes': ['G#3', 'B3', 'E4', 'G#4']},
        ],
        melody=[
            (0.0, 'A5', 0.5, 0.74), (0.5, 'A5', 0.5, 0.70), (1.0, 'C6', 1.0, 0.76), (2.0, 'B5', 0.5, 0.72), (2.5, 'A5', 1.0, 0.72),
            (4.0, 'F5', 0.5, 0.70), (4.5, 'A5', 0.5, 0.74), (5.0, 'C6', 1.0, 0.76), (6.0, 'A5', 1.0, 0.72),
            (8.0, 'G5', 0.5, 0.72), (8.5, 'E5', 0.5, 0.68), (9.0, 'G5', 1.0, 0.74), (10.0, 'C6', 1.0, 0.76),
            (12.0, 'B5', 1.0, 0.74), (13.0, 'A5', 0.5, 0.72), (13.5, 'G5', 1.5, 0.72),
            (16.0, 'A5', 0.5, 0.74), (16.5, 'C6', 0.5, 0.76), (17.0, 'E6', 1.0, 0.78), (18.0, 'D6', 0.5, 0.74), (18.5, 'C6', 1.0, 0.74),
            (20.0, 'A5', 1.0, 0.72), (21.0, 'D6', 1.0, 0.76), (22.0, 'C6', 1.0, 0.74),
            (24.0, 'A5', 0.5, 0.72), (24.5, 'C6', 0.5, 0.74), (25.0, 'A5', 1.0, 0.72), (26.0, 'F5', 1.0, 0.70),
            (28.0, 'G#5', 1.5, 0.74), (29.5, 'B5', 1.5, 0.74),
        ],
        lead_inst='synth', chord_inst='power', arp_inst='none', drum_style='gym', wet=0.18, seed=114
    )

    # 15. Masjid Al-Harmoni — Serene, peaceful contemplative Hijaz modal oud & warm pad (68 BPM, zero drums)
    arrange_song(
        'bgm_masjid.mp3', 68,
        chords=[
            {'bass': 'D2',  'notes': ['D3', 'A3', 'D4', 'F#4']},
            {'bass': 'Eb2', 'notes': ['Eb3', 'G3', 'Bb3', 'Eb4']},
            {'bass': 'D2',  'notes': ['D3', 'A3', 'D4', 'F#4']},
            {'bass': 'C2',  'notes': ['C3', 'G3', 'Bb3', 'Eb4']},
            {'bass': 'G2',  'notes': ['G3', 'Bb3', 'D4', 'G4']},
            {'bass': 'Eb2', 'notes': ['Eb3', 'G3', 'Bb3', 'D4']},
            {'bass': 'D2',  'notes': ['D3', 'A3', 'D4', 'F#4']},
            {'bass': 'A2',  'notes': ['D3', 'A3', 'C4', 'F#4']},
        ],
        melody=[
            (0.0, 'A4', 1.5, 0.56), (1.5, 'Bb4', 0.5, 0.54), (2.0, 'A4', 1.5, 0.55),
            (4.0, 'G4', 1.5, 0.54), (5.5, 'F#4', 0.5, 0.52), (6.0, 'Eb4', 1.5, 0.52),
            (8.0, 'D4', 2.0, 0.55), (10.5, 'F#4', 1.0, 0.54),
            (12.0, 'G4', 1.5, 0.56), (13.5, 'Eb4', 1.5, 0.52),
            (16.0, 'G4', 1.5, 0.58), (17.5, 'A4', 0.5, 0.56), (18.0, 'Bb4', 1.5, 0.58),
            (20.0, 'A4', 1.5, 0.56), (21.5, 'G4', 1.5, 0.54),
            (24.0, 'F#4', 1.5, 0.56), (25.5, 'Eb4', 0.5, 0.52), (26.0, 'D4', 2.0, 0.55),
            (28.5, 'F#4', 1.5, 0.52), (30.0, 'D4', 1.8, 0.52),
        ],
        lead_inst='pluck', chord_inst='none', arp_inst='oud', pad_on=True, bass_on=False, drum_style='none', wet=0.44, decay=0.56, seed=115
    )

    # 16. Universitas Harmoni — Inspiring flowing academic piano & strings (C Major, 98 BPM)
    arrange_song(
        'bgm_kampus.mp3', 98,
        chords=[
            {'bass': 'C2', 'notes': ['G3', 'B3', 'D4', 'E4']},
            {'bass': 'F2', 'notes': ['A3', 'C4', 'E4', 'G4']},
            {'bass': 'A2', 'notes': ['G3', 'B3', 'C4', 'E4']},
            {'bass': 'G2', 'notes': ['G3', 'B3', 'D4', 'A4']},
            {'bass': 'F2', 'notes': ['A3', 'C4', 'E4', 'A4']},
            {'bass': 'E2', 'notes': ['G3', 'B3', 'D4', 'G4']},
            {'bass': 'D2', 'notes': ['A3', 'C4', 'E4', 'F4']},
            {'bass': 'G2', 'notes': ['G3', 'B3', 'D4', 'F4']},
        ],
        melody=[
            (0.0, 'G5', 1.0, 0.68), (1.0, 'A5', 0.5, 0.68), (1.5, 'B5', 1.0, 0.72), (2.5, 'G5', 1.0, 0.66),
            (4.0, 'A5', 1.5, 0.70), (5.5, 'G5', 0.5, 0.66), (6.0, 'E5', 1.5, 0.66),
            (8.0, 'C5', 1.0, 0.64), (9.0, 'E5', 1.0, 0.68), (10.0, 'G5', 1.5, 0.70),
            (12.0, 'D5', 1.5, 0.66), (13.5, 'F#5', 0.5, 0.64), (14.0, 'G5', 1.5, 0.68),
            (16.0, 'A5', 1.0, 0.72), (17.0, 'C6', 0.5, 0.74), (17.5, 'B5', 1.0, 0.70), (18.5, 'A5', 1.0, 0.68),
            (20.0, 'G5', 1.5, 0.70), (21.5, 'E5', 1.5, 0.66),
            (24.0, 'F5', 1.0, 0.68), (25.0, 'E5', 0.5, 0.64), (25.5, 'D5', 1.5, 0.64),
            (28.0, 'G5', 2.5, 0.68),
        ],
        lead_inst='epiano', chord_inst='epiano', arp_inst='pluck', drum_style='light', wet=0.28, seed=116
    )

    # 17. Gedung Perkantoran — Clean focused modern office lo-fi (F Major9, 102 BPM)
    arrange_song(
        'bgm_kantor.mp3', 102,
        chords=[
            {'bass': 'F2',  'notes': ['A3', 'C4', 'E4', 'G4']},
            {'bass': 'D2',  'notes': ['A3', 'C4', 'E4', 'F4']},
            {'bass': 'G2',  'notes': ['Bb3', 'D4', 'F4', 'A4']},
            {'bass': 'C2',  'notes': ['Bb3', 'D4', 'E4', 'G4']},
            {'bass': 'A2',  'notes': ['G3', 'C4', 'E4', 'G4']},
            {'bass': 'D2',  'notes': ['F3', 'A3', 'C4', 'E4']},
            {'bass': 'Bb2', 'notes': ['A3', 'C4', 'D4', 'F4']},
            {'bass': 'C2',  'notes': ['G3', 'Bb3', 'D4', 'E4']},
        ],
        melody=[
            (0.0, 'C5', 1.0, 0.66), (1.0, 'E5', 0.5, 0.64), (1.5, 'G5', 1.5, 0.68),
            (4.0, 'F5', 1.0, 0.66), (5.0, 'E5', 0.5, 0.62), (5.5, 'C5', 1.5, 0.64),
            (8.0, 'D5', 1.0, 0.66), (9.0, 'F5', 0.5, 0.66), (9.5, 'A5', 1.5, 0.70),
            (12.0, 'G5', 2.0, 0.68), (14.5, 'E5', 1.0, 0.64),
            (16.0, 'G5', 1.0, 0.68), (17.0, 'A5', 0.5, 0.70), (17.5, 'G5', 1.0, 0.66), (18.5, 'E5', 1.0, 0.64),
            (20.0, 'F5', 1.0, 0.66), (21.0, 'D5', 1.0, 0.64), (22.0, 'C5', 1.5, 0.62),
            (24.0, 'D5', 1.0, 0.66), (25.0, 'F5', 1.0, 0.68), (26.0, 'G5', 1.5, 0.68),
            (28.0, 'E5', 2.5, 0.64),
        ],
        lead_inst='epiano', chord_inst='epiano', arp_inst='none', drum_style='lofi', wet=0.26, seed=117
    )

    # 18. Rumah Kos Harmoni — Intimate cozy indie student Kos room (C Major, 82 BPM)
    arrange_song(
        'bgm_hunian.mp3', 82,
        chords=[
            {'bass': 'C2', 'notes': ['E3', 'G3', 'B3', 'D4']},
            {'bass': 'A2', 'notes': ['E3', 'G3', 'B3', 'C4']},
            {'bass': 'F2', 'notes': ['E3', 'A3', 'C4', 'G4']},
            {'bass': 'G2', 'notes': ['D3', 'G3', 'B3', 'A4']},
            {'bass': 'E2', 'notes': ['D3', 'G3', 'B3', 'E4']},
            {'bass': 'A2', 'notes': ['E3', 'G3', 'C4', 'E4']},
            {'bass': 'D2', 'notes': ['F3', 'A3', 'C4', 'E4']},
            {'bass': 'G2', 'notes': ['F3', 'A3', 'B3', 'D4']},
        ],
        melody=[
            (0.0, 'E5', 1.5, 0.62), (1.5, 'G5', 1.0, 0.64), (2.5, 'D5', 1.5, 0.60),
            (4.0, 'C5', 1.5, 0.60), (5.5, 'B4', 1.5, 0.58),
            (8.0, 'A4', 1.0, 0.60), (9.0, 'C5', 1.0, 0.62), (10.0, 'E5', 1.5, 0.64),
            (12.0, 'D5', 2.5, 0.60),
            (16.0, 'G5', 1.5, 0.66), (17.5, 'E5', 1.0, 0.62), (18.5, 'D5', 1.5, 0.60),
            (20.0, 'C5', 1.5, 0.62), (21.5, 'E5', 1.5, 0.64),
            (24.0, 'F5', 1.5, 0.64), (25.5, 'E5', 1.0, 0.60), (26.5, 'C5', 1.5, 0.58),
            (28.0, 'D5', 2.5, 0.60),
        ],
        lead_inst='pluck', chord_inst='epiano', arp_inst='none', drum_style='none', wet=0.34, seed=118
    )

    # 19. Apartemen Studio — Sleek sunset velvet penthouse lo-fi jazz (Ab Major9, 88 BPM)
    arrange_song(
        'bgm_apartemen.mp3', 88,
        chords=[
            {'bass': 'Ab2', 'notes': ['G3', 'Bb3', 'C4', 'Eb4']},
            {'bass': 'F2',  'notes': ['G3', 'Ab3', 'C4', 'Eb4']},
            {'bass': 'Bb2', 'notes': ['Ab3', 'C4', 'Db4', 'F4']},
            {'bass': 'Eb2', 'notes': ['G3', 'Bb3', 'Db4', 'F4']},
            {'bass': 'C2',  'notes': ['G3', 'Bb3', 'Eb4', 'G4']},
            {'bass': 'F2',  'notes': ['G3', 'Ab3', 'C4', 'Eb4']},
            {'bass': 'Db2', 'notes': ['F3', 'Ab3', 'C4', 'Eb4']},
            {'bass': 'Eb2', 'notes': ['G3', 'Bb3', 'C4', 'Db4']},
        ],
        melody=[
            (0.0, 'Eb5', 1.5, 0.64), (1.5, 'G5', 0.5, 0.66), (2.0, 'Bb5', 1.5, 0.68),
            (4.0, 'Ab5', 1.0, 0.66), (5.0, 'G5', 0.5, 0.62), (5.5, 'Eb5', 1.5, 0.64),
            (8.0, 'F5', 1.5, 0.66), (9.5, 'Ab5', 0.5, 0.66), (10.0, 'G5', 1.5, 0.64),
            (12.0, 'F5', 2.0, 0.62), (14.5, 'Eb5', 1.0, 0.60),
            (16.0, 'G5', 1.5, 0.68), (17.5, 'Bb5', 0.5, 0.68), (18.0, 'C6', 1.5, 0.70),
            (20.0, 'Ab5', 1.5, 0.66), (21.5, 'Eb5', 1.5, 0.62),
            (24.0, 'F5', 1.0, 0.64), (25.0, 'G5', 0.5, 0.64), (25.5, 'Ab5', 1.5, 0.66),
            (28.0, 'G5', 2.5, 0.64),
        ],
        lead_inst='epiano', chord_inst='epiano', arp_inst='kalimba', drum_style='lofi', wet=0.32, seed=119
    )


# ── Build All 10 Crisp Tactile Game SFX ──────────────────────────────────────

def build_all_sfx():
    print('\n=== Rendering 10 Crisp Tactile Game SFX ===')

    def render_sfx(name, sig):
        peak = float(np.max(np.abs(sig)) + 1e-6)
        sig = (sig / peak) * 0.82
        p = OUT_DIR / name
        save_mp3(sig, p, bitrate='128k')
        print(f'  SFX {name:24s} | {len(sig)/SR*1000:5.0f} ms | {p.stat().st_size/1024:4.1f} KB')

    # 1. ui_click — Soft warm wooden/pastel tap
    t = np.arange(int(0.075 * SR), dtype=np.float32) / SR
    s = (np.sin(2 * np.pi * (880 * np.exp(-t * 28)) * t) * np.exp(-t / 0.014) * 0.7
         + np.sin(2 * np.pi * 1760 * t) * np.exp(-t / 0.008) * 0.3)
    render_sfx('sfx_click.mp3', s)

    # 2. stat_up — Bright ascending C5 -> E5 -> G5 -> C6 harmonic chime
    n = int(0.62 * SR)
    s = np.zeros(n, dtype=np.float32)
    for i, note in enumerate(['C5', 'E5', 'G5', 'C6']):
        tone = inst_kalimba(m2f(midi(note)), 0.28, vel=0.75)
        off = int(i * 0.075 * SR)
        end = min(n, off + len(tone))
        s[off:end] += tone[:end - off]
    render_sfx('sfx_stat_up.mp3', s)

    # 3. affinity_up — Sweet warm heart-chime F5 -> A5 -> C6 -> F6
    n = int(0.68 * SR)
    s = np.zeros(n, dtype=np.float32)
    for i, note in enumerate(['F5', 'A5', 'C6', 'F6']):
        tone = inst_epiano(m2f(midi(note)), 0.30, vel=0.72)
        off = int(i * 0.085 * SR)
        end = min(n, off + len(tone))
        s[off:end] += tone[:end - off]
    render_sfx('sfx_affinity_up.mp3', s)

    # 4. coin — Classic sparkling double metallic coin chime (B5 -> E6)
    n = int(0.48 * SR)
    s = np.zeros(n, dtype=np.float32)
    for off_s, f in [(0.0, 987.77), (0.075, 1318.51)]:
        dur = 0.32
        tt = np.arange(int(dur * SR), dtype=np.float32) / SR
        ping = (np.sin(2 * np.pi * f * tt) + 0.35 * np.sin(2 * np.pi * f * 2.0 * tt) * np.exp(-tt / 0.05)) * np.exp(-tt / 0.11)
        off = int(off_s * SR)
        end = min(n, off + len(ping))
        s[off:end] += ping[:end - off]
    render_sfx('sfx_coin.mp3', s)

    # 5. door — Soft wooden door latch + cozy step
    n = int(0.28 * SR)
    s = np.zeros(n, dtype=np.float32)
    tt = np.arange(int(0.09 * SR), dtype=np.float32) / SR
    latch1 = np.sin(2 * np.pi * (320 * np.exp(-tt * 20)) * tt) * np.exp(-tt / 0.018)
    latch2 = np.sin(2 * np.pi * (210 * np.exp(-tt * 14)) * tt) * np.exp(-tt / 0.025)
    s[:len(latch1)] += latch1 * 0.7
    s[int(0.08 * SR):int(0.08 * SR) + len(latch2)] += latch2 * 0.9
    render_sfx('sfx_door.mp3', lowpass(s, 1800.0, order=2))

    # 6. phone_open — Modern sleek pastel smartphone wake chime (E5 -> B5)
    n = int(0.36 * SR)
    s = np.zeros(n, dtype=np.float32)
    for i, note in enumerate(['E5', 'B5']):
        tone = inst_kalimba(m2f(midi(note)), 0.22, vel=0.68)
        off = int(i * 0.065 * SR)
        end = min(n, off + len(tone))
        s[off:end] += tone[:end - off]
    render_sfx('sfx_phone_open.mp3', s)

    # 7. bus_horn — Friendly warm two-tone transit bus chime (G4 -> C5 -> E5)
    n = int(0.55 * SR)
    s = np.zeros(n, dtype=np.float32)
    for i, note in enumerate(['G4', 'C5', 'E5']):
        tone = inst_epiano(m2f(midi(note)), 0.22, vel=0.72)
        off = int(i * 0.11 * SR)
        end = min(n, off + len(tone))
        s[off:end] += tone[:end - off]
    render_sfx('sfx_bus_horn.mp3', s)

    # 8. ojek_go — Snappy HarJek order confirmation bell (G5 -> D6)
    n = int(0.45 * SR)
    s = np.zeros(n, dtype=np.float32)
    for i, note in enumerate(['G5', 'B5', 'D6']):
        tone = inst_kalimba(m2f(midi(note)), 0.22, vel=0.75)
        off = int(i * 0.06 * SR)
        end = min(n, off + len(tone))
        s[off:end] += tone[:end - off]
    render_sfx('sfx_ojek_go.mp3', s)

    # 9. success — Celebratory mission / graduation fanfare triad
    n = int(0.85 * SR)
    s = np.zeros(n, dtype=np.float32)
    for i, note in enumerate(['C5', 'E5', 'G5', 'B5', 'C6']):
        tone = inst_epiano(m2f(midi(note)), 0.42, vel=0.70)
        off = int(i * 0.075 * SR)
        end = min(n, off + len(tone))
        s[off:end] += tone[:end - off]
    render_sfx('sfx_success.mp3', s)

    # 10. warning — Gentle muted low double-boop (locked gate / low cash)
    n = int(0.32 * SR)
    s = np.zeros(n, dtype=np.float32)
    for i, f in enumerate([280.0, 220.0]):
        tt = np.arange(int(0.11 * SR), dtype=np.float32) / SR
        boop = np.sin(2 * np.pi * f * tt) * np.exp(-tt / 0.038) * np.minimum(1.0, tt / 0.005)
        off = int(i * 0.115 * SR)
        end = min(n, off + len(boop))
        s[off:end] += boop[:end - off]
    render_sfx('sfx_warning.mp3', lowpass(s, 900.0, order=2))


if __name__ == '__main__':
    build_all_bgm()
    build_all_sfx()
    total_kb = sum(p.stat().st_size for p in OUT_DIR.glob('*.mp3')) / 1024
    print(f'\nDONE! Rendered 19 BGM + 10 SFX MP3s in {OUT_DIR} (Total size: {total_kb/1024:.2f} MB)')
