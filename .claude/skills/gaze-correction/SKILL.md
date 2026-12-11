---
name: gaze-correction
description: Eye contact correction (moves a speaker's eyes to look at the camera, for when he reads off notes, a laptop or a prompter), from the gaze-correction-cam repo Ryan saved on 11 Dec 2026 "for another time". Saved for later, not set up. Use only when Ryan asks to fix his eye contact or make him look at the camera in a clip, and only on his own to-camera footage. Never by default, never on anyone else's face.
---

# Gaze correction (saved for later, 11 Dec 2026)

Ryan sent https://github.com/WangWilly/gaze-correction-cam and said "save this but dont stop what youre doing". So it is saved
here, and it was not used on the job in hand.

## When to use it

- Only when he asks for it on a clip: "fix my eye contact", "make me look at the camera", a to-camera piece where he reads off
  notes, a laptop or a prompter and his eyes sit below or beside the lens.
- Only on his own face, in his own to-camera footage, unless he names someone else in that message. Never on a stranger, a
  guest, a client or anyone in a street interview, and never on the other speaker of a call.
- Not on an interview answer where someone looks at him and not the lens: that is normal footage and stays as filmed.
- It changes his face with a neural network. It is an edit he asked for, not generated footage, and the reply says plainly that
  the eyes were edited and in which shots.

## What the repo has

Upstream: `WangWilly/gaze-correction-cam`, commit `a94ec59` (12 Mar 2026, "Add architecture documentation for gaze correction
system"). Licence: BSD 3-Clause, copyright 2019 Chih-Fan Hsu, the author of the research code it grew from ("Look at Me!
Correcting Eye Gaze in Live Video Communication", ACM TOMM 2019). The licence allows reuse with its notice kept, but none of its
code is copied into this public repo. Clone it into the session scratch folder when needed:

```bash
GIT_LFS_SKIP_SMUDGE=1 git clone --depth 1 https://github.com/WangWilly/gaze-correction-cam "$SCRATCH/gaze-correction-cam"
```

It is a live webcam tool. The README's main product is a macOS virtual camera app (a download on Google Drive, macOS 14 or
later) that shows up as a camera in Zoom, Teams and FaceTime. If he wants it live on his own calls, that app on his Mac is the
route, installed by him. The Python source behind it opens one OpenCV window on a webcam (`bin_single_window.py`, keys g, c, q).

How it works, frame by frame:

1. Face and eye landmarks: dlib's 68-point model (the default) or MediaPipe's face landmarker (`--backend mediapipe`), in
   `displayers/face_predictor.py`.
2. Each eye is cut out as a box around its six landmarks, resized to 64 x 48 pixels, with a 12-channel map of where the
   landmarks sit.
3. The correction angle comes from geometry (`estimate_gaze_angle` in `model_managers/gaze_corrector_v1.py`): how far away the
   eyes are from the pixel distance between them (6.3 cm between the eyes, focal length 650 px), and where the camera sits against
   the point he looks at (default `(0, -21, -1)` cm: the lens 21 cm above the screen centre). The result is a vertical and a
   horizontal angle, rounded to whole degrees.
4. A small TensorFlow warping network, one per eye (`tf_models/gaze_corrector_v1/`: an angle encoder, a coarse and a fine flow
   field, a spatial transformer and a light correction step, in the DeepWarp style), returns the warped 64 x 48 eye.
5. The eye is scaled back to its box and pasted over the frame with a 3 to 4 pixel border cut off. Only the first face found is
   corrected.

Weights are not in the repo (git-ignored). The README says to take them from the repo's GitHub Releases:
`lm_feat/shape_predictor_68_face_landmarks.dat`, the `L` and `R` checkpoints under `weights/warping_model/flx/12/`, and,
optionally, `models/face_landmarker.task`. The release asset list and sizes were not read on 11 Dec 2026 (the GitHub API was not
open to that session for this repo): read them before planning.

Needs: Python 3.12 or later, TensorFlow 2.19 or later (graph mode through `tf.compat.v1`, fine on the CPU), OpenCV, PyYAML, and
dlib (built from source with CMake) or MediaPipe. `pyobjc` in its `pyproject.toml` is for macOS only: on Linux install just what
the run needs, not its lockfile. No GPU needed: the network works on tiny eye crops, and the landmarks are the slow part.

The network was trained on the DIRL gaze set: 37 volunteers (the repo's doc says all Asian), gaze up to 40 degrees either side
and 30 degrees up or down. Expect the best results on a small correction (eyes a little under the lens). Test it on his face
before promising anything.

`docs/architecture.md` names files that are not in this commit (`flx.py`, `transformation.py`, `displayers/gaze_corrector.py`).
Trust the code over the doc.

## Webcam only: what a recorded clip needs

As it stands it works on a live webcam only. Nothing in it reads or writes a video file: `cv2.VideoCapture` gets a device
number and the result goes to a window. To run it on a clip, write a small driver in the session scratch folder (never in this
repo) that:

- reads frames from the file (OpenCV or an ffmpeg pipe), writes the corrected frames to an ffmpeg encoder at the source frame
  rate, and copies the original sound stream back in;
- imports the face predictor and `GazeCorrector` from the clone, and passes the file's real width and height as `video_size`
  (the window app takes them from the webcam);
- for the MediaPipe backend, gives `detect_for_video` timestamps from the frame number (frame / fps x 1000). The repo uses the
  wall clock, which is wrong for a file;
- smooths over time. The angle is worked out fresh on every frame and rounded to whole degrees, and the eye box follows the raw
  landmarks, so expect flicker. Smooth the landmarks and the angle across frames, and hold the angle steady through a shot;
- feathers the new eye into the frame with a soft mask instead of the hard paste;
- leaves out frames where the eyes are shut, turned away or not found, and fades the correction in and out at the edges of a
  stretch so nothing pops;
- picks his face by position whenever anyone else is in shot (the repo takes whichever face comes first);
- sets the geometry from the shoot (where the lens was against what he read), or skips it and gives one fixed vertical and
  horizontal angle per shot, set by looking at stills;
- runs from its own work folder: the corrector writes a `user_settings.db` file in the current folder.

Resolution is the big risk. Each eye goes through the network at 64 x 48 pixels and is scaled back up, so on a 1080p or 4K
close-up the eyes come back softer than the face around them. Check that first on one frame at full size: it may rule the tool
out for a close shot. A mask over the iris only, matched grain or a light sharpen may help. Test, do not assume.

## Before the first try

1. Clone into the scratch folder and read the code again before running any of it: it is outside code. Run the driver with
   `python3 -I` from outside the clone, adding the clone's path in the driver.
2. Weights: from the repo's GitHub Releases. GitHub release downloads work in the environment as it is.
3. Hosts: huggingface.co is allowed, but this repo does not use it. If the release has no `face_landmarker.task`, MediaPipe's
   own copy is on Google's storage host, and dlib's models are on dlib.net: neither is allowed in the environment. Propose the
   exact host once, with the reason, only when he has asked for the edit.
4. Licences beyond the code: the dlib 68-point landmark model is trained on the iBUG 300-W set, whose terms exclude commercial
   use, so for his channel and client work prefer the MediaPipe backend (read its model card first) or ask him. The repo states no
   licence for the gaze weights apart from the code's: say so if it comes up.
5. Install into a scratch virtual environment: `tensorflow-cpu`, `mediapipe`, `pyyaml` (OpenCV is already there). dlib only if
   the MediaPipe route fails: it builds from source and takes a while. The machine's Python was 3.13 on 11 Dec 2026: check that
   TensorFlow and MediaPipe have wheels for it, or give the run its own 3.12.
6. Memory is shared by everything in the session: do not run it next to a render.

## Checks before anything goes out

- Before and after stills of the same frames, side by side at full size, at several points of each shot (start, middle, end,
  his biggest head turn, either side of a blink). The eyes must not look uncanny: no smeared iris, no white showing where it
  should not, no seam or colour step at the box edge, no step in sharpness, both eyes looking the same way.
- Watch the corrected stretch moving and frame by frame around blinks and head turns, for flicker and jumps. A sheet of stills
  does not show flicker.
- Play it against the uncorrected shot. If it looks off at all, it does not go in: send him the before and after and let him
  decide.
- Only his face was touched: look at every frame where someone else is in shot.
- The sound is the original stream, copied (same checksum), and the frame count and length match the source.
- The reply says the eyes were edited, in which shots and with which tool, and asks him to watch it once at full size before
  posting.
