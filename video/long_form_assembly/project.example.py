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
LABEL = 'ROUGH ASSEMBLY v1, not for posting'
WPS = 2.75                                 # reading pace used to size the voiceover placeholders
