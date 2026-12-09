import al
# spec.short.example.py : the plain cut made short. The same story in the same order, one short beat for each step it needs.
# Captions and nothing else, every piece in sync with its own picture. Every line below is a placeholder: put in the words
# that are said, with the seconds of the raw they are said in. Copy to <name>.py in the job's eng folder, then:
#   python3 -I run.py <name> plan A
RAW = al.C + '/dl/raw/raw.mp4'          # the raw of the shoot
CLIP = al.C + '/dl/clip/clip.mp4'       # a clip the video builds up to, if there is one

SPEC = dict(
    name='short', src={'raw': RAW, 'clip': CLIP}, tone_src='raw',
    grade=dict(black=2, white=252, sat=1.05, vig=0.06, grain=0.02),
    grades={'clip': dict(black=0, white=255, sat=1.0, vig=0.0, grain=0.02)},
    segs={
        # the hook is the one place the question is heard in full
        'walkup': dict(t0=12.0, t1=18.4, text="Excuse me, can I ask you a question for a video? No, sorry.", lead=0.12, fb=18.22, z=(1.0, 1.10),
                       focus=((0.50, 0.45), (0.46, 0.42))),
        'no2':    dict(t0=40.2, t1=42.0, text="Got a second? No.", lift=[(41.4, 41.9, 6.0)], z=(1.5, 1.5), focus=(0.37, 0.60)),
        # the yes: only the tail of the question, cut in at a dip between two words (fa), then the answer
        'yes':    dict(t0=122.6, t1=124.3, text="for a video? Yes.", fa=122.71, z=(1.22, 1.26), focus=(0.47, 0.40)),
        # a long take as its best sentences. Pieces of one take sit side by side with a clear change of zoom, so the jump
        # reads as a punch-in: wide, tight, wide.
        'ask':    dict(t0=150.9, t1=152.6, text="So what do you do?", fa=151.10, fb=152.45, z=(1.02, 1.05), focus=(0.46, 0.42)),
        'best':   dict(t0=161.5, t1=163.9, who='g', text="I'm a teacher and I love it.", fa=161.64, fb=163.80, z=(1.22, 1.26), focus=(0.46, 0.38)),
        'gag':    dict(t0=166.0, t1=169.2, text="Where are you from? Leeds. Nice.", fa=166.12, fb=169.10, lift=[(167.7, 168.0, 4.0)],
                       z=(1.10, 1.12), focus=(0.46, 0.40), steps=[dict(w='Leeds', z=(1.18, 1.22), focus=(0.45, 0.38))]),
        # where a wait would be: one general question and one answer, not the whole chat
        'chat':   dict(t0=240.0, t1=244.4, text="What are you up to today? Just a bit of shopping.", fb=244.27, z=(1.12, 1.18), focus=(0.47, 0.40)),
        'ready':  dict(t0=300.2, t1=301.0, text="Here it is.", fb=300.95, z=(1.20, 1.22), focus=(0.50, 0.32)),
        # a piece of an inserted clip starts on its line (after the clip's own shot change, on a frame with the eyes open and on
        # the camera), not on the seconds before it. gain trims a clip that sits over the street voices: measure the mix.
        'clip1':  dict(src='clip', t0=2.95, t1=5.1, who='g', text="The line said in the clip.", fa=2.95, fb=4.95, gain=-2.5, nocap=True, z=(1.0, 1.0)),
        'react':  dict(t0=311.0, t1=313.3, who='g', text="No way.", fb=313.15, z=(1.22, 1.26), focus=(0.47, 0.32)),
        'clip2':  dict(src='clip', t0=8.6, t1=10.0, who='g', text="Its last line.", fa=8.85, fb=9.92, gain=-1.5, nocap=True, z=(1.2, 1.2),
                       focus=(0.50, 0.40), freeze=True),
    },
    hooks={
        # no piece without words: in a short cut a shot nobody speaks in is dead space
        'A': dict(order=['walkup', 'no2', 'yes', 'ask', 'best', 'gag', 'chat', 'ready', 'clip1', 'react', 'clip2'], hold=0.25),
    },
)
