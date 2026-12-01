# add_outside.py name=file.mp4 [name=file.mp4 ...] : run in the project folder. Appends clips that are not from the trip (free-licence
# establishing shots he asked for) to the end of the timeline: a slot each in slots.json, and silence for them in the sound masters,
# so the cut list can use T('name', seconds) like any other wide clip. They carry no sound. Earlier clips keep their places.
# Convert a slice of a web video to mp4 first (ffmpeg -an -c:v libx264 -crf 15 -r 30). If a title would sit on a sign in the picture,
# crop the file itself: the engine's zoom and focus do not move wide clips. Keep the licence and the author of every file
# (fetch_slice.py writes sources.json): the description needs the credit line.
import sys, os, json, subprocess, wave
B = os.getcwd()
slots = json.load(open(B + '/slots.json'))
t = float(int(slots[-1]['start'] + slots[-1]['dur'] + 2.999))
for a in sys.argv[1:]:
    name, path = a.split('=', 1)
    assert not any(s['name'] == name for s in slots), name + ' is already on the timeline'
    path = os.path.abspath(path)
    r = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height:format=duration', '-of', 'json', path], capture_output=True, text=True)
    j = json.loads(r.stdout)
    dur = float(j['format']['duration'])
    slots.append(dict(name=name, key='outside__' + name, kind='w', path=path, start=t, dur=dur, w=j['streams'][0]['width'], h=j['streams'][0]['height'], fps=30.0, pix='yuv420p'))
    print(f'{name} at {t:.0f} s for {dur:.1f} s')
    t = float(int(t + dur + 2.999))
json.dump(slots, open(B + '/slots.json', 'w'), indent=1)
for f, sr in (('master48.wav', 48000), ('master48_dn.wav', 48000), ('master16.wav', 16000)):
    w = wave.open(f'{B}/an/{f}')
    n, data = w.getnframes(), w.readframes(w.getnframes())
    w.close()
    add = int((t + 5) * sr) - n
    if add > 0:
        w = wave.open(f'{B}/an/{f}', 'wb')
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes(data + b'\x00\x00' * add)
        w.close()
print('timeline now', round((t + 5) / 60, 1), 'minutes')
