# recut.py : shorten a finished video by keeping whole spoken blocks.
#   python3 -I recut.py plan|render <job>
# Each piece is (first word start, last word end) from a transcript. The words only say where to look:
# each edge is moved to the quietest 20 ms near it (level trace, 10 ms steps), and to the editor's own
# shot change when one sits inside that quiet stretch, so no frame of the shot before flashes.
# Needs in the work folder: orig/<src>.mp4, wav/<src>.wav (mono, any rate) and sc/<src>.txt (the source's own shot change
# times in seconds, one a line, e.g. from ffmpeg's scene filter at 0.3). Results go to out/<job>.mp4.
# Sound is cut and joined first, levelled to -14 LUFS, then the picture is encoded once with one seeked input a piece
# (a single input with a trim a piece made ffmpeg hold the frames between pieces in memory, and it was killed).
import sys, os, json, subprocess
import numpy as np, soundfile as sf

S = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F = os.environ.get('RECUT_WORK', S + '/work')   # holds orig/ (sources) and out/ (results)
# One job a video: the source file's name in <work>/orig (no extension) and the spoken blocks to keep, in order.
# None as an end means the end of the file. Example (replace with the job in hand):
JOBS = {
    'V1': dict(src='video_1', pieces=[(6.62, 13.24), (16.50, 20.62), (25.34, 30.12), (56.98, None)]),
}


def trace(a, sr, hop=0.01, win=0.02):
    n = int(sr * win); h = int(sr * hop)
    t = np.arange(0, len(a) - n, h)
    lv = np.array([20 * np.log10(np.sqrt(np.mean(a[i:i + n] ** 2)) + 1e-9) for i in t])
    return t / sr + win / 2, lv


def edge(tt, lv, w, side):
    # the sound edge: the quiet point nearest the words (side 'in' looks back from the first word, 'out' on from the last)
    a, b = (w - 0.30, w + 0.04) if side == 'in' else (w - 0.04, w + 0.30)
    m = (tt >= a) & (tt <= b)
    ts, ls = tt[m], lv[m]
    mn = ls.min()
    quiet = ts[ls <= mn + 4]
    dip = quiet.max() if side == 'in' else quiet.min()
    return float(dip), float(np.interp(dip, tt, lv))


def plan(job):
    J = JOBS[job]; src = J['src']
    a, sr = sf.read(f'{F}/wav/{src}.wav', dtype='float32')
    tt, lv = trace(a, sr)
    cuts = [float(x) for x in open(f'{F}/sc/{src}.txt').read().split()]
    pr = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=r_frame_rate:format=duration',
                         '-of', 'json', f'{F}/orig/{src}.mp4'], capture_output=True, text=True)
    j = json.loads(pr.stdout); num, den = j['streams'][0]['r_frame_rate'].split('/'); fps = float(num) / float(den)
    dur = float(j['format']['duration'])
    out = []; tot = 0
    for i, (s, e) in enumerate(J['pieces']):
        if s <= 0.0: t0, l0 = 0.0, 0
        else: t0, l0 = edge(tt, lv, s, 'in')
        if e is None: t1, l1 = dur, 0
        else: t1, l1 = edge(tt, lv, e, 'out')
        af0, af1 = int(round(t0 * fps)), int(round(t1 * fps))
        vf0, vf1 = af0, af1
        # the picture never shows a frame of the shot before or after: start on the editor's shot change if it comes
        # just after the sound edge, end on it if it comes just before, and hold a frame to keep the sound in sync
        for c in cuts:
            cf = int(round(c * fps))
            if s > 0 and af0 < cf <= af0 + int(0.25 * fps) and c < s + 0.15: vf0 = max(vf0, cf)
            if e is not None and af1 - int(0.25 * fps) <= cf < af1 and c > e - 0.25: vf1 = min(vf1, cf)
        out.append((af0, af1, vf0, vf1)); tot += (af1 - af0) / fps
        print(f'  {job} p{i + 1}: words {s:6.2f}-{(e if e is not None else dur):6.2f}  sound {t0:6.3f} ({l0:5.1f} dB) to {t1:6.3f} ({l1:5.1f} dB)'
              f'  frames {af0}-{af1}  hold in {vf0 - af0} out {af1 - vf1}  {(af1 - af0) / fps:5.2f}s')
    print(f'== {job} {src}: {tot:.2f}s at {fps:.3f} fps (was {dur:.2f}s)')
    return src, fps, out


def render(job, tag=''):
    """One seeked input for each piece (one input with a trim for each piece made ffmpeg hold the frames between the
    pieces in memory, and a 72 second source was killed for it). The sound is cut and levelled first, then one encode."""
    src, fps, pcs = plan(job)
    vin = f'{F}/orig/{src}.mp4'; out = f'{F}/out/{job}{tag}.mp4'; os.makedirs(F + '/out', exist_ok=True)
    n = len(pcs); wav = out[:-4] + '_a.wav'
    fa = []
    for i, (f0, f1, v0, v1) in enumerate(pcs):
        d = (f1 - f0) / fps
        fa.append(f'[0:a]atrim=start={f0 / fps:.5f}:end={f1 / fps:.5f},asetpts=PTS-STARTPTS,afade=t=in:d=0.010,afade=t=out:st={d - 0.010:.5f}:d=0.010[a{i}]')
    fa.append(''.join(f'[a{i}]' for i in range(n)) + f'concat=n={n}:v=0:a=1[a]')
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', vin, '-filter_complex', ';'.join(fa), '-map', '[a]', '-c:a', 'pcm_s24le', wav], check=True)
    # two-pass loudness to -14 LUFS, true peak -1.5
    p = subprocess.run(['ffmpeg', '-nostdin', '-i', wav, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'],
                       capture_output=True, text=True)
    m = json.loads(p.stderr[p.stderr.rindex('{'):])
    af = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}"
          f":measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,aresample=48000")
    cmd = ['ffmpeg', '-nostdin', '-v', 'error', '-y']; fv = []
    for i, (f0, f1, v0, v1) in enumerate(pcs):
        cmd += ['-ss', f'{max(0.0, (v0 - 0.5) / fps):.5f}', '-i', vin]
        pad = f',tpad=start={v0 - f0}:start_mode=clone:stop={f1 - v1}:stop_mode=clone' if (v0 > f0 or v1 < f1) else ''
        fv.append(f'[{i}:v]trim=end_frame={v1 - v0},setpts=PTS-STARTPTS{pad}[v{i}]')
    fv.append(''.join(f'[v{i}]' for i in range(n)) + f'concat=n={n}:v=1:a=0[v]'); fv.append(f'[{n}:a]{af}[a]')
    cmd += ['-i', wav, '-filter_complex', ';'.join(fv), '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-crf', '18', '-preset', 'medium',
            '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-map_metadata', '-1', '-movflags', '+faststart', '-shortest', out]
    subprocess.run(cmd, check=True); os.remove(wav)
    print('wrote', out, f'in loudness {m["input_i"]} LUFS')


if __name__ == '__main__':
    mode = sys.argv[1]
    for jb in (sys.argv[2:] or list(JOBS)):
        (plan if mode == 'plan' else render)(jb)
