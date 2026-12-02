# project.example.py : settings for a long form cut from a trip that arrived as many clips. Copy to the project folder as project.py (never into this repo).
import json, os
B = os.path.dirname(os.path.abspath(__file__))
INGEST = '/path/to/the/many_clips/folder'          # dl/, info/, tr/ from video/raw_review/many_clips
SLOTS = json.load(open(B + '/slots.json')) if os.path.exists(B + '/slots.json') else []      # written by mk_timeline.py
SRC = {'V': 'many clips, see SLOTS', 'W': 'many clips, see SLOTS'}
AUDIO = B + '/an/'
WORDS = [(B + '/tr.json', None)]
ALIGN_MODEL = '/path/to/wav2vec2-ctc-onnx'         # model.onnx and vocab.json
FACE_MODEL = '/path/to/face_detection_yunet_2023mar.onnx'
FONTS = B + '/fonts'
RNNOISE = '/path/to/model.rnnn'
LABEL = 'DRAFT 1'
# the clips the cut uses: (name used in the spec, key from the ingest, kind). v vertical, g camera glasses (3:4), w wide, p a vertical clip inside a wide export.
# Add new clips at the end: the earlier ones keep their place on the timeline.
CLIPS = [('pier', 'group__clip_one', 'v'), ('street', 'group__clip_two', 'v'), ('plane', 'group__clip_three', 'w')]
MUTE = []                                           # clips used for their picture only


def at(name, sec=0.0):
    """a time inside a clip, as a time on the timeline"""
    return next(s for s in SLOTS if s['name'] == name)['start'] + sec


BEDS = {'pier': (at('pier', 0), at('pier', 60))} if SLOTS else {}        # where to look for a stretch of clean air
# one counter card per run of asks: ctr='offer_a' on the sync pieces, pos= when the cut shows them out of the order they happened
COUNTERS = {'offer_a': dict(title='Offer A', total=9, until='VO-13'), 'offer_b': dict(title='Offer B', total=12, until='VO-16')}
SCORE = [('Offer B', '"His first words"', 2, 12), ('Offer A', '"His first words"', 8, 9)]      # the scoreboard: name, what he said first, yes, asked
CARDS = {'proof': dict(strips=[(B + '/ext/account.jpg', (0, 0, 1061, 255), 1120)], y=210, type_y=778, label='A different shoot: the place',
                       video=(B + '/ext/finished_ad.mp4', 1.0), vlabel='One of the ads from that shoot',
                       # a row of cards under the strip, one for each ad he counts in the line named by 'at' (moves.py): they arrive 'lead' seconds
                       # before that line, the ones in 'dead' go dark 'die' seconds after they arrive, the rest light up at 'live'
                       tiles=dict(at='VO-27', n=12, dead=[0, 2, 3, 6, 8, 9, 11], lead=0.9, die=1.05, live=1.95, dy=34))}
PHOTOS = {}
STEPS = ['Step one', 'Step two', 'Step three']
STEP_AT = (0.16, 0.32, 0.44, 0.64)          # where in the steps line each thing is said, as parts of its length: open, sort, top three, watch (moves.py)
ADS = {'street': B + '/ext/one_of_his_ads.mp4'}          # finished ads of his own for opts 'play' (a player beside the picture) and 'feed' (a phone with a feed): moves.py
FORMULA = ('one thing ÷ another', 'what it is called')
PIPS = {}
LINK = 'stradvert.org/proof'
