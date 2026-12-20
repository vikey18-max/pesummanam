"""Original procedural music beds for Pesum Manam reels. Every reel gets its own track:
the style sets the feel, the seed (script number) picks key, chords, tempo and patterns.
  motivation : fast beat (116-128 bpm), kick / clap / hats, plucked arpeggio   (self-development)
  curious    : mid tempo (96-104 bpm), marimba pattern, shaker, soft kick      (psychology)
  emotional  : slow (60-72 bpm), piano arpeggio and soft pad, no drums        (emotional)
make_music(path, seconds, style, seed)
"""
import wave
import numpy as np

SR = 44100
note = lambda m: 440.0 * 2 ** ((m - 69) / 12)
# chord progressions as scale degrees (major key); each chord = (root offset, quality)
PROGS = [[(9, "m"), (5, "M"), (0, "M"), (7, "M")], [(0, "M"), (7, "M"), (9, "m"), (5, "M")], [(5, "M"), (0, "M"), (7, "M"), (9, "m")],
         [(0, "M"), (9, "m"), (5, "M"), (7, "M")], [(9, "m"), (0, "M"), (5, "M"), (7, "M")], [(2, "m"), (7, "M"), (0, "M"), (9, "m")]]
KEYS = [60, 62, 64, 65, 67, 69, 58, 63]   # C D E F G A Bb Eb


def chord(key, c):
    r = key + c[0]; return [r, r + (4 if c[1] == "M" else 3), r + 7]


def filt(x, lo=None, hi=None):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    if lo: X *= 1 / np.sqrt(1 + (lo / np.maximum(f, 1e-6)) ** 8)
    if hi: X *= 1 / np.sqrt(1 + (f / hi) ** 8)
    return np.fft.irfft(X, len(x))


def tt(d): return np.arange(int(SR * d)) / SR


def kick(d=0.24, punch=1.0):
    t = tt(d); f = 48 + 95 * np.exp(-t * 30); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 15) * punch


def noise_hit(rng, d, lo, hi, decay, attack=0.0):
    t = tt(d); env = np.exp(-t * decay) * (np.minimum(1, t / attack) if attack else 1)
    return filt(rng.normal(0, 1, len(t)), lo, hi) * env


def pluck(f, d=0.5, bright=6):
    t = tt(d); out = np.zeros_like(t)
    for n in range(1, bright + 1): out += np.sin(2 * np.pi * f * n * t) / n * np.exp(-t * (5 + 2.2 * n))
    return out * np.minimum(1, t / 0.004)


def marimba(f, d=0.7):
    t = tt(d); return (np.sin(2 * np.pi * f * t) * np.exp(-t * 7) + 0.3 * np.sin(2 * np.pi * 4 * f * t) * np.exp(-t * 20)) * np.minimum(1, t / 0.003)


def piano(f, d=2.4):
    t = tt(d); return np.exp(-t * 2.4) * (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(4 * np.pi * f * t) + 0.1 * np.sin(6 * np.pi * f * t)) * np.minimum(1, t / 0.005)


def pad(fs, d):
    t = tt(d); env = np.minimum(1, t / (d * 0.3)) * np.minimum(1, (d - t) / (d * 0.3))
    return sum(np.sin(2 * np.pi * f * t) + 0.4 * np.sin(2 * np.pi * f * 1.003 * t) for f in fs) * env


def put(buf, x, at, g=1.0):
    i = int(at * SR)
    if i >= len(buf) or i < 0: return
    n = min(len(x), len(buf) - i); buf[i:i + n] += g * x[:n]


def make_music(path, seconds, style, seed):
    rng = np.random.default_rng(1000 + seed)
    key = KEYS[seed % len(KEYS)]; prog = PROGS[(seed * 5 + 1) % len(PROGS)]
    n = int(SR * (seconds + 0.5)); mel = np.zeros(n); drums = np.zeros(n); low = np.zeros(n)
    if style == "motivation":
        bpm = [120, 124, 116, 128, 122, 126][seed % 6]; beat = 60 / bpm; bar = 4 * beat
        arp = [[0, 1, 2, 1, 0, 2, 1, 2], [0, 2, 1, 2, 0, 1, 2, 1], [2, 1, 0, 1, 2, 0, 1, 0], [0, 1, 2, 2, 1, 0, 1, 2]][(seed // 2) % 4]
        k, clap, hat = kick(), noise_hit(rng, 0.14, 900, 4500, 28), noise_hit(rng, 0.05, 7000, None, 85)
        for b in range(int(seconds / bar) + 1):
            ch = chord(key, prog[b % 4]); t0 = b * bar; intro = b == 0
            for q in range(4):
                if not intro: put(drums, k, t0 + q * beat, 0.28)
                if q in (1, 3) and not intro: put(drums, clap, t0 + q * beat, 0.16)
            for e in range(8):
                put(drums, hat, t0 + e * beat / 2, (0.05 if e % 2 == 0 else 0.10) * (0.6 if intro else 1))
                put(mel, pluck(note(ch[arp[e]] + 12), 0.45), t0 + e * beat / 2, 0.26)
                if e % 2 == 1 and not intro: put(low, pluck(note(ch[0] - 12), 0.3, bright=3), t0 + e * beat / 2, 0.09)
            put(mel, sum(piano(note(m), 1.6) for m in ch), t0, 0.07)
    elif style == "curious":
        bpm = [100, 96, 104, 98, 102][seed % 5]; beat = 60 / bpm; bar = 4 * beat
        pat = [[0, 3, 5, 6, 8, 11, 13, 14], [0, 2, 5, 7, 8, 10, 13, 15], [0, 3, 6, 8, 11, 12, 14, 15]][(seed // 2) % 3]   # 16th-note positions
        k, shk = kick(0.2, 0.8), noise_hit(rng, 0.07, 5000, None, 40, attack=0.012)
        for b in range(int(seconds / bar) + 1):
            ch = chord(key, prog[b % 4]); t0 = b * bar; tones = ch + [ch[0] + 12, ch[1] + 12]
            for i, p in enumerate(pat):
                put(mel, marimba(note(tones[(i * 2 + b + seed) % 5] + 12)), t0 + p * beat / 4, 0.26)
            for s in range(16): put(drums, shk, t0 + s * beat / 4, 0.05 if s % 4 else 0.02)
            if b > 0:
                put(drums, k, t0, 0.35); put(drums, k, t0 + 2.5 * beat, 0.25)
            put(low, pluck(note(ch[0] - 12), 0.5, bright=2), t0, 0.22); put(low, pluck(note(ch[2] - 12), 0.4, bright=2), t0 + 2 * beat, 0.16)
    else:   # emotional
        bpm = [66, 60, 72, 63, 69][seed % 5]; beat = 60 / bpm; bar = 4 * beat
        shape = [[0, 2, 3, 1, 3, 2], [0, 1, 2, 3, 2, 1], [3, 2, 0, 1, 2, 0]][(seed // 2) % 3]
        for b in range(int(seconds / bar) + 1):
            ch = chord(key - 3, prog[b % 4]); t0 = b * bar; tones = ch + [ch[0] + 12]
            put(mel, pad([note(m - 12) for m in ch], bar + 1.2), t0, 0.022)
            for j, s in enumerate(shape): put(mel, piano(note(tones[s] + 12)), t0 + j * bar / 6, 0.11)
            if b % 2 == 1: put(mel, piano(note(tones[2] + 24), 2.0), t0 + bar * 0.5, 0.05)
    mel2 = mel.copy()
    for dl, g in [(0.09, 0.30), (0.23, 0.22), (0.41, 0.15), (0.67, 0.10)]:   # light room
        d = int(dl * SR); mel2[d:] += g * mel[:-d]
    out = filt(mel2 + drums + low, lo=32)[:int(SR * seconds)]
    t = np.arange(len(out)) / SR
    out *= np.minimum(1, np.minimum(t / 0.4, (seconds - t) / 1.4)); out /= np.max(np.abs(out)) * 1.15
    st = np.stack([out, np.roll(out, int(0.012 * SR))], 1)
    with wave.open(path, "w") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st * 32767).astype("<i2").tobytes())


if __name__ == "__main__":
    import sys
    make_music(sys.argv[1], float(sys.argv[2]), sys.argv[3], int(sys.argv[4]))
