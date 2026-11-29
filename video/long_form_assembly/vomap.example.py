# vomap.py (lives in the project folder): which part of his voiceover recording is each line, and the big type for it in his
# own words. A part is (search from, search to, first words, last words) on the recording's transcript, or (start, end) in
# seconds when a forced alignment was needed. Leave out tangents he waves off himself and anything that cannot stand on screen.
VOMAP = {
    'VO-01': dict(parts=[(8.8, 16.0, 'a year ago i flew', 'one question')],
                  ty="A year ago / I flew to *the city* / to ask strangers *one question.*"),
    'VO-02': dict(parts=[(245.62, 249.8), (252.3, 257.3)],          # two parts: a stumble between them is dropped
                  ty="First rule of street interviews: / go where people are *waiting.* / You don't go where people are *in a rush.*"),
}
