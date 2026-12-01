# pad.py [seconds] : run in the project folder. Writes music/pad.wav: a plain ambient pad, two soft chords that swell and give way to each
# other, dull on top, a little tape wobble and hiss. No tune, no beat. For under his lines when a library track would be too much:
# 'file:pad.wav@<seconds>' in the music plan. Made after three library picks in a row came back as cheesy.
import sys, os, wave, numpy as np, scipy.signal as ss
sr, dur = 48000, float(sys.argv[1]) if len(sys.argv) > 1 else 160.0
n = int(sr * dur)
t = np.arange(n) / sr
rng = np.random.default_rng(11)
chords = [(87.31, 130.81, 164.81, 220.0, 261.63, 329.63), (110.0, 130.81, 164.81, 196.0, 261.63, 329.63)]      # F major 7, A minor 7
seg = 9.143
wob = 1 + 0.0025 * np.sin(2 * np.pi * 0.31 * t) + 0.0012 * np.sin(2 * np.pi * 1.7 * t + 1.0)
ph = 2 * np.pi * np.cumsum(wob) / sr
L, R = np.zeros(n), np.zeros(n)
for k, ch in enumerate(chords):
    env = np.clip(1 - np.abs(((t / seg + (1 - k)) % 2) - 1), 0, 1)
    env = np.sin(env * np.pi / 2) ** 2
    for j, f in enumerate(ch):
        for det, pan in ((-0.0035, 0.35), (0.0035, 0.65)):
            v = np.sin(f * (1 + det) * ph + rng.uniform(0, 6.28)) + 0.22 * np.sin(2 * f * (1 + det) * ph) + 0.06 * np.sin(3 * f * ph)
            v *= env * (0.85 + 0.15 * np.sin(2 * np.pi * (0.07 + 0.013 * j) * t + j)) / (1 + j * 0.35)
            L += v * (1 - pan)
            R += v * pan
x = ss.sosfilt(ss.butter(2, 1500, 'lp', fs=sr, output='sos'), np.stack([L, R], axis=1), axis=0)
x = x / (np.abs(x).max() + 1e-9) * 0.5 + ss.sosfilt(ss.butter(2, [2500, 7000], 'bp', fs=sr, output='sos'), rng.standard_normal((n, 2)), axis=0) * 0.004
fade = int(2.5 * sr)
x[:fade] *= np.linspace(0, 1, fade)[:, None]
x[-fade:] *= np.linspace(1, 0, fade)[:, None]
os.makedirs('music', exist_ok=True)
w = wave.open('music/pad.wav', 'wb')
w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr)
w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())
w.close()
print('music/pad.wav', round(dur), 's')
