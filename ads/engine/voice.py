"""A human-sounding narrator: Chatterbox Turbo (Resemble AI, MIT licence) run through onnxruntime on the CPU.

It reads a whole passage in one breath, so sentences flow into each other instead of being glued together, and it
takes its tone from a short reference clip (`ref` in script.json). The reference here is itself synthetic: no real
person's voice is copied. Swap `ref` for a recording of Ryan (with his say-so) and the narrator becomes him.

    from ads.engine.voice import Narrator
    n = Narrator('ads/voice/storyteller.wav'); audio = n.say("Back in 1932, two ad salesmen ...")      # 24 kHz float32

Model files live in $AD_MODELS/chatterbox-turbo (ads/setup.sh fetches them, about 3.4 GB).
"""
import os, re
import numpy as np

MODELS = os.environ.get('AD_MODELS', os.path.expanduser('~/.cache/ad-models'))
HOME = os.path.join(MODELS, 'chatterbox-turbo')
SR = 24000
START, STOP, SILENCE = 6561, 6562, 4299
HEADS, HEAD_DIM = 16, 64


def tidy(text):
    """What the model reads best: one line, plain quotes, a capital to start and a full stop to end."""
    t = re.sub(r'\s+', ' ', text).strip().replace('’', "'").replace('“', '"').replace('”', '"')
    t = t[:1].upper() + t[1:]
    return t if t[-1:] in '.!?' else t + '.'


class Narrator:
    def __init__(s, ref, threads=None):
        import onnxruntime as ort, librosa
        from transformers import AutoTokenizer
        so = ort.SessionOptions(); so.intra_op_num_threads = threads or os.cpu_count(); so.log_severity_level = 3
        load = lambda n: ort.InferenceSession(os.path.join(HOME, 'onnx', n + '.onnx'), so, providers=['CPUExecutionProvider'])
        s.embed, s.lm, s.dec = load('embed_tokens'), load('language_model'), load('conditional_decoder')
        s.tok = AutoTokenizer.from_pretrained(HOME)
        a, _ = librosa.load(ref, sr=SR); enc = load('speech_encoder')
        s.cond, s.prompt, s.spk_emb, s.spk_feat = enc.run(None, {'audio_values': a[None, :].astype(np.float32)}); del enc
        s.kv = [(i.name, np.float16 if i.type == 'tensor(float16)' else np.float32) for i in s.lm.get_inputs() if 'past_key_values' in i.name]

    def say(s, text, temperature=0.0, top_p=.95, seed=0, penalty=1.2, max_tokens=None):
        """One passage, spoken straight through. temperature 0 = the model's most likely reading (repeatable);
        0.6 to 0.9 with a seed = a different take each time, for when a reading comes out flat or drops a word."""
        rng = np.random.default_rng(seed)
        max_tokens = max_tokens or min(1000, 80 + 16 * len(text.split()))                               # 25 tokens a second: a read that runs far past its words has lost the thread, so stop it
        ids = s.tok(tidy(text), return_tensors='np')['input_ids'].astype(np.int64)
        x = np.concatenate((s.cond, s.embed.run(None, {'input_ids': ids})[0]), axis=1); n = x.shape[1]
        past = {k: np.zeros([1, HEADS, 0, HEAD_DIM], dtype=t) for k, t in s.kv}
        mask = np.ones((1, n), np.int64); pos = np.arange(n, dtype=np.int64)[None, :]; out = [START]
        for _ in range(max_tokens):
            logits, *present = s.lm.run(None, dict(inputs_embeds=x, attention_mask=mask, position_ids=pos, **past))
            z = logits[0, -1, :].astype(np.float64); seen = np.array(sorted(set(out)))
            z[seen] = np.where(z[seen] < 0, z[seen] * penalty, z[seen] / penalty)                      # do not loop on a sound
            if temperature > 0:
                p = np.exp((z - z.max()) / temperature); p /= p.sum(); order = np.argsort(-p); c = np.cumsum(p[order])
                keep = order[:max(1, int(np.searchsorted(c, top_p)) + 1)]; nxt = int(rng.choice(keep, p=p[keep] / p[keep].sum()))
            else: nxt = int(np.argmax(z))
            out.append(nxt)
            if nxt == STOP: break
            x = s.embed.run(None, {'input_ids': np.array([[nxt]], np.int64)})[0]
            mask = np.concatenate([mask, np.ones((1, 1), np.int64)], axis=1); pos = pos[:, -1:] + 1
            past = {k: v for (k, _), v in zip(s.kv, present)}
        toks = np.array([out[1:-1] if out[-1] == STOP else out[1:]], np.int64)
        toks = np.concatenate([s.prompt, toks, np.full((1, 3), SILENCE, np.int64)], axis=1)
        wav = s.dec.run(None, dict(speech_tokens=toks, speaker_embeddings=s.spk_emb, speaker_features=s.spk_feat))[0]
        return np.asarray(wav, np.float32).reshape(-1)
