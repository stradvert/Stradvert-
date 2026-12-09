# spec.example.py : one video from a call recording, in three hooks. Copy to <name>.py and fill it in.
# Every time is seconds in the recording. Every text is what is said between t0 and t1, word for word
# (wt.py prints the words of a stretch). Nothing in this file is from a real call.
import gfxlib as G
from clips import CLIPS, PHOTOS        # copy clips.example.py to clips.py
from setups import SETUPS              # copy setups.example.py to setups.py

SPEC = dict(
    name='example',                    # files: out/<name>_<hook>_<shape>.mp4
    setups=SETUPS,
    other_label='ON THE CALL',         # the other speaker is a role, never a name: their line shows on glass
    chip='FROM A SALES CALL',          # the small line at the top of the headline panel
    # frame={'A': {'win': {'v': 560}, 'off': {'v': (0, 150)}}},    # this video frames a set-up its own way
    # bub={'v': {'y': 1420}},                                       # where the other speaker's line sits
    segs={
        # word = shown and spoken      {um} = spoken, not shown      [20=twenty] = shown as one caption word
        # |    = caption break before the next word                  who='o' = the other speaker (voice disguised)
        'q':     dict(t0=100.00, t1=103.20, who='o', text="So how does the first part of it work"),
        'ans':   dict(t0=104.10, t1=110.90, text="{yeah so} we take the question | and we ask it to [20=twenty] people on the street"),
        'why':   dict(t0=118.40, t1=125.00, text="and the reason is simple, | people answer it in their own words"),
        'close': dict(t0=131.75, t1=135.30, fb=135.28, text="and that's the whole idea"),      # fa, fb: a cut point set by hand
    },
    hooks={
        # head: (statement, bracket line). *word* is the accent. |word starts a new line. A dict gives one per shape.
        'A': dict(order=['q', 'ans', 'why', 'close'], head=("The *question* comes first", "(asked on a call)"), head_t=(0.0, 4.2)),
        'B': dict(order=['why', 'q', 'ans', 'close'], gap={'why': 0.3},
                  head={'sq': ("People answer in their *own* *words*", "(why we ask strangers)"),
                        'v': ("In their |*own* *words*", "(why we ask strangers)")}, head_t=(0.0, 4.6)),
        'C': dict(order=['ans', 'why', 'close'], head=("20 strangers, one *question*", "(how a shoot runs)"), head_t=(0.0, 4.0)),
    },
    clips=CLIPS,
    broll=[
        # b-roll hangs off words: from the word that starts with w[0] to the one that starts with w[1], in piece seg.
        dict(seg='ans', w=('ask', 'street'), shots=['walk_1', 'walk_2', 'pair_1'], lead=0.03, trail=0.25, hooks=['A', 'B']),
        # In hook C these shots play while the headline is up. Each gets its own framing by shape, and the item is
        # scoped to the hook, so the files of hooks A and B do not change. (headscan.py lists these cases.)
        dict(seg='ans', w=('ask', 'street'), lead=0.03, trail=0.25, hooks=['C'], shots=[
            dict(clip='walk_1', zoom={'v': (1.2, 1.24), 'all': (1.0, 1.05)}, focus={'v': (0.5, 0.2), 'sq': (0.5, 0.36), 'all': (0.5, 0.42)}),
            'walk_2',
            dict(clip='pair_1', focus={'sq': (0.5, 0.40), 'all': (0.5, 0.45)})]),
    ],
    gfx=[
        # graphics hang off words too. marks are the words each part lands on. A number on screen is one he says.
        dict(seg='ans', w=('20', 'street'), marks=['20', 'people'], fn=G.big, parts=[('20', True), ('strangers', False)], hooks=['A', 'B']),
        # dict(seg='why', w=('reason', 'words'), marks=['simple,'], fn=G.photos, pics=[PHOTOS['old_1'], PHOTOS['old_2']]),
        # A real screenshot as a card, with a highlighter on each mark (boxes in the screenshot's own pixels):
        # dict(seg='why', w=('reason', 'words'), marks=['simple,'], fn=G.proof, img='/path/to/screenshot.png',
        #      parts=[(20, 100, 540, 300)], hl=[(0, 40, 150, 300, 190)]),
        # The same card with two of its cells added up under it (G.result). Terms are whole cents, so the total is
        # exact. marks are seconds after the item starts (floats), or words; a (piece, word) pair is a word in a
        # later piece. The highlights take the first marks in order. terms_at and land are indexes into marks: when
        # each term arrives and where the total lands (a term can share the mark of its cell's highlight).
        # until=(piece, None) keeps the card up to the end of that piece, and over holds it under the end card as
        # it arrives when the card is the last thing in the video.
        # dict(seg='why', until=('close', None), over=0.5, marks=[0.0, 0.2, 0.5, 0.8, ('close', 'whole')],
        #      fn=G.result, img='/path/to/screenshot.png', parts=[(20, 100, 540, 300)],
        #      hl=[(0, 40, 150, 300, 190), (0, 40, 220, 300, 260)],
        #      sum=dict(terms=(1234567, 7654321), cur='$', terms_at=(2, 3), land=4, sub='from the two rows above')),
    ],
)
