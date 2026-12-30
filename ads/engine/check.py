"""Final checks on a finished ad, run on the MP4 itself (not on the parts it was built from).

  python ads/engine/check.py <ad_dir> <mp4>

Prints: format, duration, loudness, and whether the words a speech-to-text model hears in the final audio match script.json.
Writes: <mp4 name>_sheet.jpg next to it, one frame per scene (times from out/marks.json "scenes"), for a human to look at.
Exit code 1 if the format is wrong or the heard words do not match the script.
"""
import json, os, re, subprocess, sys, difflib
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vo


def probe(mp4):
    j = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', mp4], check=True, capture_output=True, text=True).stdout)
    v = [s for s in j['streams'] if s['codec_type'] == 'video'][0]; a = [s for s in j['streams'] if s['codec_type'] == 'audio'][0]
    return dict(w=v['width'], h=v['height'], fps=v['r_frame_rate'], vcodec=v['codec_name'], acodec=a['codec_name'], sr=int(a['sample_rate']), ch=a['channels'], dur=float(j['format']['duration']), mb=os.path.getsize(mp4) / 1e6)


def loudness(mp4):
    err = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', mp4, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    tail = err[err.rfind('Summary:'):]; g = lambda k: float(re.search(k + r':\s+(-?[\d.]+)', tail).group(1))
    return g('I'), g('Peak')


def sheet(mp4, scenes, path, w=270):
    tiles = []
    for name, t in scenes.items():
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.3f}', '-i', mp4, '-frames:v', '1', '-vf', f'scale={w}:-2', '-f', 'image2pipe', '-vcodec', 'png', '-'], capture_output=True).stdout
        if not raw: continue
        import io; im = Image.open(io.BytesIO(raw)).convert('RGB'); ImageDraw.Draw(im).rectangle([0, 0, w, 20], fill=(0, 0, 0)); ImageDraw.Draw(im).text((5, 4), f'{name} {t:.1f}s', fill=(255, 255, 255)); tiles.append(im)
    if not tiles: return None
    cols = min(7, len(tiles)); rows = -(-len(tiles) // cols); H = tiles[0].height; out = Image.new('RGB', (cols * w, rows * H), (20, 20, 20))
    for i, im in enumerate(tiles): out.paste(im, ((i % cols) * w, (i // cols) * H))
    out.save(path, quality=88); return path


def main():
    ad, mp4 = sys.argv[1], sys.argv[2]; ok = True
    script = json.load(open(os.path.join(ad, 'script.json'))); marks = json.load(open(os.path.join(ad, 'out', 'marks.json')))
    p = probe(mp4); fmt = p['w'] == 1080 and p['h'] == 1920 and p['fps'] == '30/1' and p['sr'] == 48000; ok &= fmt
    print(f"format   {'OK ' if fmt else 'BAD'} {p['w']}x{p['h']} {p['fps']} {p['vcodec']}/{p['acodec']} {p['sr']} Hz x{p['ch']}  {p['dur']:.2f}s  {p['mb']:.1f} MB")
    I, pk = loudness(mp4); print(f"loudness {'OK ' if -15 <= I <= -13 else 'OFF'} {I} LUFS, peak {pk} dBFS (target -14)")
    import numpy as np
    pcm = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', mp4, '-vn', '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], check=True, capture_output=True).stdout, np.float32)
    lines = json.load(open(os.path.join(ad, 'vo', 'words.json'))).get('lines') or []; lead = marks.get('lead', 0.0); heard = []
    for L in lines:   # the finished audio, listened to one script line at a time (a whole ad in one pass can make the model lose its place)
        heard += vo.whisper_words(pcm[max(0, int((L['t0'] + lead - .12) * 16000)):int((L['t1'] + lead + .2) * 16000)].copy())
    if not lines: heard = vo.whisper_words(pcm)
    alias = script.get('heard_as', {})
    want = [t for L in script['lines'] for t in vo.norm(L['show'], alias)]; got = vo.norm(vo.joined(heard), alias)   # joined first: an alias can span two heard words
    diffs = [(tag, ' '.join(want[i1:i2]), ' '.join(got[j1:j2])) for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, want, got, autojunk=False).get_opcodes() if tag != 'equal']
    words = sum(len(L['show'].split()) for L in script['lines'])
    print(f"words    {'MATCH' if not diffs else 'DIFF '} {words} words in the script, {len(got)} tokens heard in the final audio"); ok &= not diffs
    for tag, a, b in diffs: print(f"         {tag}: script '{a}' / heard '{b}'")
    s = sheet(mp4, marks.get('scenes', {}), os.path.splitext(mp4)[0] + '_sheet.jpg')
    print('sheet   ', s or 'no scene times in marks.json'); sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
