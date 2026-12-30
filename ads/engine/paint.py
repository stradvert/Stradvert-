"""Paintings for the painted reels, made on this machine. No credits, no outside service.

  python ads/engine/paint.py get                              download the painter once (about 4.5 GB) and make it loadable
  python ads/engine/paint.py run  <jobs.json> <out_dir>       paint every job, skipping files that already exist
  python ads/engine/paint.py sheet <out_dir> <sheet.jpg> k01,k02,...   tile the candidates, one column per id

The painter is SDXL Lightning, 2 steps, in OpenVINO int8 form (rupeshs/SDXL-Lightning-2steps-openvino-int8 on
Hugging Face, licence openrail++). About 13 seconds a picture at 832x1216 on a processor, no graphics card.

jobs.json: [{"id": "k03", "p": "a line of gold coins leading away across sand", "seeds": [1, 2, 3, 4], "style": "..."}]
Each seed writes <out_dir>/<id>_<seed>.png. Paint three or four seeds, look at the sheet, copy the best one to
<ad>/keys/<id>.png.

What we learned about prompts:
  - One subject, said plainly, first. Then where it is. The style string goes last.
  - Nouns in the style string take over the picture. "rock spires" or "mushrooms" in the style gives you spires and
    mushrooms and no subject. For an object (a phone, a frame, a book) use the short OBJECT style.
  - Ask for "completely blank pure white" on anything a real screenshot will be pasted into. It will not always be
    white. That is fine: read the corners off `painted.py grid` and paste over whatever is there.
  - No faces. Hands, hoods, masks, statues, figures seen from behind, objects. Our rule is that we do not make people.
  - Labels on bottles and signs come out as fake lettering that can look like a real brand. Ask for no label, or pick
    a seed without one.
"""
import json, os, sys, time, glob

MODELS = os.environ.get('AD_MODELS', os.path.expanduser('~/.cache/ad-models'))
DIR = os.path.join(MODELS, 'sdxl-lightning-2step-int8')
REPO = 'rupeshs/SDXL-Lightning-2steps-openvino-int8'
SCENE = ('surrealist oil painting, 1970s science fiction paperback cover illustration, hazy desert, muted ochre and dusty teal palette, '
         'matte oil on canvas')
OBJECT = 'oil painting, 1970s science fiction paperback cover illustration, desert background, muted ochre and teal palette, matte oil on canvas'


def prepare(d=DIR):
    """Three fixes, each needed before openvino-genai will load this build. Safe to run twice."""
    import openvino as ov
    from openvino_tokenizers import convert_tokenizer
    from transformers import CLIPTokenizer
    p = os.path.join(d, 'model_index.json'); idx = json.load(open(p))
    if idx['_class_name'] != 'StableDiffusionXLPipeline':                     # 1. it is published as an image-to-image pipeline, which genai refuses
        idx['_class_name'] = 'StableDiffusionXLPipeline'; json.dump(idx, open(p, 'w'), indent=2)
    for sub in ('tokenizer', 'tokenizer_2'):                                  # 2. it ships without OpenVINO tokenizers
        if not os.path.exists(os.path.join(d, sub, 'openvino_tokenizer.xml')):
            tok, detok = convert_tokenizer(CLIPTokenizer.from_pretrained(os.path.join(d, sub)), with_detokenizer=True)
            ov.save_model(tok, os.path.join(d, sub, 'openvino_tokenizer.xml')); ov.save_model(detok, os.path.join(d, sub, 'openvino_detokenizer.xml'))
    x = os.path.join(d, 'text_encoder', 'openvino_model.xml'); m = ov.Core().read_model(x)   # 3. the first text encoder takes 32 bit ids, genai sends 64 bit
    if m.inputs[0].get_element_type() != ov.Type.i64:
        pp = ov.preprocess.PrePostProcessor(m); pp.input().tensor().set_element_type(ov.Type.i64); m = pp.build()
        tmp = os.path.join(d, 'text_encoder_fix'); os.makedirs(tmp, exist_ok=True); ov.save_model(m, os.path.join(tmp, 'openvino_model.xml')); del m
        for f in ('openvino_model.xml', 'openvino_model.bin'): os.replace(os.path.join(tmp, f), os.path.join(d, 'text_encoder', f))
        os.rmdir(tmp)
    print('painter ready at', d)


def get():
    from huggingface_hub import snapshot_download
    snapshot_download(REPO, local_dir=DIR); prepare()


def run(jobs, out):
    import numpy as np, openvino_genai as og
    from PIL import Image
    jobs = json.load(open(jobs)); os.makedirs(out, exist_ok=True); w = int(os.environ.get('W', 832)); h = int(os.environ.get('H', 1216))
    pipe = og.Text2ImagePipeline(DIR, 'CPU')
    for j in jobs:
        for seed in j.get('seeds', [1]):
            fn = os.path.join(out, f"{j['id']}_{seed}.png")
            if os.path.exists(fn): continue
            t = time.time(); img = pipe.generate(j['p'] + ', ' + j.get('style', SCENE), width=w, height=h, num_inference_steps=2, guidance_scale=1.0, rng_seed=seed)
            Image.fromarray(np.array(img.data[0])).save(fn); print(fn, round(time.time() - t, 1), 's', flush=True)


def sheet(d, out, ids):
    from PIL import Image, ImageDraw
    ids = ids.split(','); tw, th = 250, 365; rows = max(len(glob.glob(os.path.join(d, i + '_*.png'))) for i in ids); s = Image.new('RGB', (tw * len(ids), th * rows), 'black')
    for c, i in enumerate(ids):
        for r, f in enumerate(sorted(glob.glob(os.path.join(d, i + '_*.png')))):
            im = Image.open(f).resize((tw, th)); dr = ImageDraw.Draw(im); dr.rectangle([0, 0, 70, 16], fill=(0, 0, 0)); dr.text((4, 2), os.path.basename(f)[:-4], fill=(255, 255, 0)); s.paste(im, (c * tw, r * th))
    s.save(out, quality=86)


if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'get': get()
    elif mode == 'prepare': prepare(sys.argv[2] if len(sys.argv) > 2 else DIR)
    elif mode == 'run': run(sys.argv[2], sys.argv[3])
    elif mode == 'sheet': sheet(sys.argv[2], sys.argv[3], sys.argv[4])
