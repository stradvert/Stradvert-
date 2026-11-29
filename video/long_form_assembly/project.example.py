# project.py lives in the project folder (session scratch), never in this repo. It says where the footage is.
SRC = {
    'V': '/path/to/raw_vertical.mov',      # the export with the full-resolution picture of what was shot vertical
    'W': '/path/to/raw_widescreen.mp4',    # the export for the clips that were shot wide (same timeline)
}
AUDIO = '/path/to/an/'                     # master48.wav, master48_dn.wav (arnndn), master16.wav
WORDS = [
    ('/path/to/tr.json', None),            # ../raw_review/transcribe.py output for the whole raw
    # ('/path/to/redo.json', (350.3, 775.0)),   # a second pass that replaces the words inside a time range
]
ALIGN_MODEL = '/path/to/w2v'               # wav2vec2 CTC model folder for ../raw_review/align.py
LABEL = 'DRAFT 1'                          # small mark bottom right, next to the raw timecode
WPS = 2.75                                 # reading pace used to size the voiceover placeholders

# draft.py only
FACE_MODEL = '/path/to/face_detection_yunet_2023mar.onnx'
FONTS = '/path/to/project/fonts'           # montserrat-latin-{600,700,800}-normal.ttf
BEDS = {'park': (2520, 4360), 'city': (5150, 5340)}     # stretches of the raw to search for clean air (the last is the default)
COUNTER = {'after': 'S9i', 'until_vo': 'VO-24', 'labels': ('ASKED', 'REMEMBERED')}
WALL_VO = 'VO-24'                          # the voiceover line that plays over the wall of tiles
