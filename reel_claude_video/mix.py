"""Place earshot SFX on the reel timeline and write soundtrack.wav (48 kHz stereo)."""
import subprocess, sys, os
import numpy as np

SR = 48000
DUR = 36.0
HERE = os.path.dirname(os.path.abspath(__file__))
SFX = os.path.join(HERE, 'sfx')


def load(name):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(SFX, name + '.wav'),
                          '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).reshape(-1, 2).copy()


track = np.zeros((int(SR * DUR), 2), np.float32)


def put(name, t, db=0.0, maxlen=None, fade=0.03):
    a = load(name)
    if maxlen:
        a = a[:int(maxlen * SR)]
        f = int(fade * SR)
        a[-f:] *= np.linspace(1, 0, f)[:, None]
    a *= 10 ** (db / 20)
    i = int(t * SR)
    j = min(len(track), i + len(a))
    track[i:j] += a[:j - i]


# music bed: pad chords per scene, crossfaded, quiet
starts = [0.0, 4.2, 8.0, 12.0, 16.0, 20.0, 24.0, 28.0, 32.0]
for k, s in enumerate(starts):
    a = load(f'pad_{k}')
    f = int(0.25 * SR)
    a[:f] *= np.linspace(0, 1, f)[:, None]
    a[-f:] *= np.linspace(1, 0, f)[:, None]
    a *= 10 ** (-17 / 20)
    i = int(max(0, s - 0.15) * SR)
    j = min(len(track), i + len(a))
    track[i:j] += a[:j - i]

# S1 chat hook
put('swoosh_in', 0.0, -6)
put('type_run', 0.7, -10, maxlen=0.6)
put('send_lift', 1.35, -8)
put('receive_drop', 1.55, -8)
put('type_run', 1.7, -14, maxlen=1.2)
put('pop_soft', 3.05, -10)
# scene transitions
for s in [4.2, 8.0, 12.0, 16.0, 20.0, 24.0, 28.0, 32.0]:
    put('send_swoosh', s - 0.05, -9)
# S2
put('kick_punch', 4.55, -6)
for k, n in enumerate(['C4', 'E4', 'G4', 'A4', 'C5']):
    put(f'pluck_{n}', 5.5 + 0.12 * k, -9)
put('pop_soft', 6.8, -12)
# tool scenes: verb slam + reveals
for s in [8.0, 12.0, 16.0, 20.0, 24.0]:
    put('kick_punch', s + 0.08, -5)
for t in [9.6, 9.85, 10.1]:
    put('next_step', t, -8)
put('type_run', 13.4, -11, maxlen=0.6)
put('success_done', 15.0, -9)
for k in range(14):
    put('hover_tone', 17.5 + 0.1 * k, -14)
put('success_rise', 18.9, -10)
put('notify_pop', 21.9, -9)
for t in [25.5, 25.75, 26.0]:
    put('next_step', t, -8)
# S8
put('pop_soft', 28.9, -9)
put('warning_pulse', 29.9, -14)
# S9
put('like_pop', 32.9, -6)
put('success_triad', 33.4, -10)

# gentle tail fade
f = int(1.0 * SR)
track[-f:] *= np.linspace(1, 0, f)[:, None]
peak = np.abs(track).max()
if peak > 0.89:
    track *= 0.89 / peak
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'soundtrack_raw.wav')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', out],
               input=track.tobytes(), check=True)
print('wrote', out, 'peak', float(np.abs(track).max()))
