"""잔잔한 앰비언트 패드 BGM 합성 (저작권 걱정 없는 자체 생성).
사용: python3 -I bgm.py 길이초 out.wav"""
import sys, wave, numpy as np
dur = float(sys.argv[1]); out = sys.argv[2]; sr = 44100
n = int(dur * sr); t = np.arange(n) / sr
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
# Am - F - C - G (낮은 음역), 코드당 8초, 서로 겹치며 바뀜
chords = [[45, 52, 57, 60, 64], [41, 48, 53, 57, 60], [36, 43, 48, 52, 55], [43, 50, 55, 59, 62]]
seg = 8.0; y = np.zeros(n, np.float32)
for k in range(int(dur / seg) + 2):
    c = chords[k % 4]; t0 = (k - .5) * seg
    i0 = max(0, int(t0 * sr)); i1 = min(n, int((t0 + seg * 2) * sr))
    if i1 <= i0: continue
    tt = t[i0:i1] - t0; env = np.sin(np.pi * np.clip(tt / (seg * 2), 0, 1)) ** 2
    s = np.zeros(i1 - i0, np.float32)
    for j, m in enumerate(c):
        f = hz(m)
        for h, a in ((1, 1), (2, .25), (3, .08)):
            s += a * np.sin(2 * np.pi * f * h * tt * (1 + .0015 * np.sin(2 * np.pi * .1 * tt + j)) + j) / (j + 1.5)
    y[i0:i1] += s * env
# 부드럽게: 간단한 저역 통과 + 느린 트레몰로
from numpy.fft import rfft, irfft
Y = rfft(y); fr = np.fft.rfftfreq(n, 1 / sr); Y *= 1 / (1 + (fr / 900) ** 4); y = irfft(Y, n).astype(np.float32)
y *= .85 + .15 * np.sin(2 * np.pi * t / 11)
fade = np.minimum(1, np.minimum(t / 3, (dur - t) / 4)); y *= fade
y = y / np.abs(y).max() * .5
with wave.open(out, 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((y * 32767).astype(np.int16).tobytes())
print('ok', out)
