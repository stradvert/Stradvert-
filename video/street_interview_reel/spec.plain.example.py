import al
# spec.plain.example.py : the plain cut of a street interview. Captions and nothing else: no title, no counter, no stamps,
# no gfx. Every piece is one take in sync with its own picture. Every line below is a placeholder: put in the words that
# are said, with the seconds of the raw they are said in. Copy to <name>.py in the job's eng folder, then:
#   python3 -I run.py <name> plan A
RAW = al.C + '/dl/raw/raw.mp4'          # the raw of the shoot
CLIP = al.C + '/dl/clip/clip.mp4'       # a clip the video builds up to, if there is one

SPEC = dict(
    name='plain', src={'raw': RAW, 'clip': CLIP}, tone_src='raw',
    grade=dict(black=2, white=252, sat=1.05, vig=0.06, grain=0.02),
    grades={'clip': dict(black=0, white=255, sat=1.0, vig=0.0, grain=0.02)},   # an inserted clip keeps its own look
    segs={
        # the walk-up is one take from the question to the answer. focus as a pair pans the window from one point to the other.
        'walkup': dict(t0=12.0, t1=18.4, text="Excuse me, can I ask you a question? No, sorry.", lead=0.12, z=(1.0, 1.10),
                       focus=((0.50, 0.45), (0.46, 0.42))),
        # a quiet one word reply is lifted on its own: lift=[(from, to, dB)] in source seconds. Measure it again after.
        'no2':    dict(t0=40.2, t1=42.0, text="Got a second? No.", lift=[(41.4, 41.9, 6.0)], z=(1.5, 1.5), focus=(0.37, 0.60)),
        'no3':    dict(t0=77.0, t1=80.5, text="Can I ask you a quick question? No?", z=(1.22, 1.28), focus=((0.55, 0.58), (0.50, 0.58))),
        'yes':    dict(t0=120.0, t1=124.3, text="Can I ask you a question for a video? Yes.", z=(1.22, 1.26), focus=(0.47, 0.40)),
        # a long take holds with slow punch-ins on a word, not with cuts. fa and fb force the cut edges (source seconds).
        'answer': dict(t0=150.9, t1=169.2, fa=151.10, fb=169.10, z=(1.10, 1.12), focus=(0.46, 0.40),
                       text="So what do you do? I'm a teacher. {and} I love it. Perfect. Where are you from? Leeds.",
                       steps=[dict(w='I', z=(1.20, 1.26), focus=(0.46, 0.38)), dict(w='Perfect', z=(1.12, 1.14), focus=(0.46, 0.40))]),
        # where a wait would be: a general question and the answers, one take
        'chat':   dict(t0=240.0, t1=254.0, text="What are you up to today? Just a bit of shopping.", fb=253.88, z=(1.12, 1.18), focus=(0.47, 0.40)),
        'ready':  dict(t0=300.0, t1=301.0, text="Here it is.", z=(1.20, 1.22), focus=(0.50, 0.32)),
        # a clip with its own captions burned in plays as the file is: nocap. Start each piece of it a frame after one of
        # the clip's own shot changes, and end before the next.
        'clip1':  dict(src='clip', t0=2.56, t1=5.06, who='g', text="The line said in the clip.", nocap=True, z=(1.0, 1.0)),
        'react':  dict(t0=310.0, t1=313.3, who='g', text="Oh, that's so cool.", z=(1.22, 1.26), focus=(0.47, 0.32)),
        'clip2':  dict(src='clip', t0=8.30, t1=9.92, who='g', text="Its last line.", nocap=True, z=(1.2, 1.2), focus=(0.50, 0.40), freeze=True),
    },
    hooks={
        'A': dict(order=['walkup', 'no2', 'no3', 'yes', 'answer', 'chat', 'ready', 'clip1', 'react', 'clip2'], hold=0.25),
    },
)
