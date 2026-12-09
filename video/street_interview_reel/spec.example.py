import sg as G
import al
# spec.example.py : the shape of a street interview reel. Every line below is a placeholder: put in the words that are said,
# with the seconds of the raw they are said in. Copy to <name>.py in the job's eng folder, then: python3 -I run.py <name> plan A
RAW = al.C + '/dl/raw/raw.mp4'          # the raw of the shoot
CLIP = al.C + '/dl/clip/clip.mp4'       # a clip the video builds up to (shown to a stranger on a phone in the raw)

SPEC = dict(
    name='example', src={'raw': RAW, 'clip': CLIP},
    grade=dict(black=2, white=252, sat=1.04, vig=0.10, grain=0.03),
    # the premise in his own words (said in the video), and a bracket line in lowercase. *word* is the accent, | starts a new line.
    title=("Can I *ask* you a question?", "(one stranger said yes)"),
    bw_on_no=True,                       # a no drains the colour from the rest of its shot
    segs={
        # a piece is a stretch of a source and the words said in it. who: 'r' him, 'g' a stranger. z: slow push. focus: centre of the window.
        'walkup': dict(t0=12.0, t1=16.5, text="Excuse me, can I ask you a question? No, sorry.", z=(1.0, 1.05)),
        'no2':    dict(t0=40.2, t1=42.0, who='g', text="No chance."),
        'no3':    dict(t0=77.0, t1=78.6, who='g', text="Not today."),
        'yes':    dict(t0=120.0, t1=124.0, who='g', text="Yeah, go on then.", steps=[dict(w='go', z=(1.18, 1.22), focus=(0.5, 0.38))]),
        # [18%.=eighteen percent] shows "18%." and aligns on the spoken words. {and} is said, aligned and not captioned.
        'wait':   dict(t0=250.0, t1=252.0, text="{and} Okay, we're on [18%.=eighteen percent]"),
        'ready':  dict(t0=300.0, t1=302.2, text="Ready? Here it is."),
        'react':  dict(t0=302.4, t1=309.0, who='g', text="Oh my god. That is so weird.", nocap=False),
    },
    hooks={
        # a hook is an order of the same pieces. The first frame is the cover: both people in it.
        # title_wins: the top panel in several windows (down while heads sit under it, back before the tick). A time is
        # seconds, (piece, seconds from its start) or (piece, word, seconds after the word starts).
        'A': dict(order=['walkup', 'no2', 'no3', 'yes', 'wait', 'ready', 'react'], hold=0.5,
                  title_wins=[(0.0, ('no3', 0.6)), (('yes', 'then', -0.3), ('wait', 0.0))]),
        'B': dict(order=['react', 'walkup', 'no2', 'no3', 'yes', 'ready'], hold=0.5, title=("She said *yes*", "(everyone else said no)")),
    },
    # an X or a tick lands on a word and flies into its box of the row under the title. pos keeps an ask in its real place
    # when it is shown out of order. Count only asks with an answer on camera.
    stamps=[
        dict(seg='walkup', w='sorry', kind='no', off=0.15),
        dict(seg='no2', w='chance', kind='no', off=0.15),
        dict(seg='no3', w='today', kind='no', off=0.15),
        dict(seg='yes', w='then', kind='yes', off=0.2),
    ],
    counter=dict(total=4),
    sub_steps=[dict(seg='yes', w='then', off=0.6, text='(here is what she got)')],   # the bracket line changes on a word
    gfx=[
        # the clip, hidden in big pixels as a tease, then clear and following the phone in the shot (sync = raw seconds where it starts)
        dict(seg='no3', w=(0.0, None), fn=G.pip, clip='clip', still=1.0, at=(800, 700), cw=300, pixel=26, label='COMING UP', hooks=['A']),
        dict(seg='react', w=(0.0, None), fn=G.pip, clip='clip', sync=302.9, at=(790, 720), cw=420, label='AI VIDEO'),
        dict(seg='wait', w=('18', None), fn=G.pixels, block=(92, 78)),
        dict(seg='wait', w=('18', None), fn=G.loadbar, pct=(0, 18), label='AI VIDEO', at=(540, 940), nocap=True),
    ],
    # the wait: the clip at half speed in place of the picture, big pixels over it, and a bar that fills to the number he says
    broll=[dict(seg='wait', w=('18', None), clip='clip', t0=1.0, zoom=(1.0, 1.0), speed=0.5)],
    cues=[dict(sync=302.9, src='clip', of='raw', segs=['react'], gain=-10.0)],     # the clip's clean sound over the phone's
)
