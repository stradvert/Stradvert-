# clips.example.py : every b-roll source on the server and where it came from (the delivery says which Drive file
# each shot is from). Copy to clips.py. The names and paths here are placeholders.
import os
B = os.environ.get('BROLL_DIR', '/path/to/broll') + '/'


def clip(name, t0, fx=0.5, fy=0.42, src='', **k):
    """t0: the second the shot starts. focus: where the window sits, as a share of the frame. zoom: start and end."""
    d = dict(path=B + name, t0=t0, focus=(fx, fy), zoom=(1.0, 1.05), src=src, grade=dict(black=4, white=246)); d.update(k)
    return d


CLIPS = {
    'walk_1': clip('shoot_a.mp4', 27.0, src='shoot a.mp4 (its Drive folder)'),
    'walk_2': clip('shoot_a.mp4', 112.0, fy=0.40, src='shoot a.mp4 (its Drive folder)'),
    'pair_1': clip('shoot_b.mp4', 52.5, fy=0.45, src='shoot b.mp4 (its Drive folder)',
                   grade=dict(black=6, white=248, gamma=1.06, sat=0.9, temp=5)),
}

# Stills for photo cards (gfxlib.photos): the still, a crop box in its own pixels, the source to report.
PHOTOS = {
    'old_1': dict(img='/path/to/still_1.jpg', crop=(0, 44, 360, 494), src='an old clip.mp4'),
    'old_2': dict(img='/path/to/still_2.jpg', crop=(0, 50, 360, 500), src='an old clip.mp4'),
}
