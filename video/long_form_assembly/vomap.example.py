# vomap.py (lives in the project folder): which part of his voiceover recording is each line, and the big type for it in his
# own words. A part is (start of its first word, end of its last word) in seconds, read off vo_align.json (vo_tools.py words).
# The times only point at the words: vo_tools.py cut places each cut on the sound, in the silence either side.
# Leave out tangents he waves off himself and anything that cannot stand on screen. If he runs one line straight into the next
# with no pause, make them one line (one entry, one item in the spec with all the shots) instead of cutting between them.
VOMAP = {
    'VO-01': dict(parts=[(9.66, 15.57)],
                  ty="A year ago / I flew to *the city* / to ask strangers *one question.*"),
    'VO-02': dict(parts=[(245.73, 249.66), (252.42, 257.82)],          # two parts: a stumble between them is dropped
                  ty="First rule of street interviews: / go where people are *waiting.* / You don't go where people are *in a rush.*"),
}
