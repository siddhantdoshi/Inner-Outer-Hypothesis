"""Study C, C2 pilot step 2: speech-model representations.

Mode 'pooled': mean-pooled hidden states of every layer of facebook/mms-300m for each clip
               -> data/c2/pooled.npy (n_clips x n_layers x dim, float16) + data/c2/clips.csv
Mode 'frames --layer L': frame-level states of layer L, subsampled to <= FRAMES_PER_CLIP frames per clip
               -> data/c2/frames_L{L}.npy + data/c2/frames_L{L}_index.csv (clip id, frame position)
"""
import os, sys, io
import numpy as np, pandas as pd, torch, librosa
from transformers import Wav2Vec2Model, Wav2Vec2FeatureExtractor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "data", "c2"); os.makedirs(OUT, exist_ok=True)
MODEL = "facebook/mms-300m"
MAX_SEC, FRAMES_PER_CLIP = 15, 40
WEST_STATES = {"Gujarat", "Rajasthan", "Haryana", "Punjab", "Chandigarh", "Delhi", "UttarPradesh", "MadhyaPradesh"}
dev = "mps" if torch.backends.mps.is_available() else "cpu"


def load_clips():
    m = pd.read_csv(os.path.join(ROOT, "data", "audio", "manifest.csv"))
    m = m[(m.row >= 0) & m.spk.notna()].drop_duplicates("path").reset_index(drop=True)
    return m


def main():
    mode = sys.argv[1]
    layer = int(sys.argv[sys.argv.index("--layer") + 1]) if "--layer" in sys.argv else None
    clips = load_clips()
    if mode == "frames":  # SAE pass: western districts only, first 8 s of each clip
        clips = clips[clips.dkey.str.split("|").str[0].isin(WEST_STATES)].reset_index(drop=True)
        global MAX_SEC
        MAX_SEC = 8
    fe = Wav2Vec2FeatureExtractor.from_pretrained(MODEL)
    model = Wav2Vec2Model.from_pretrained(MODEL).to(dev).eval()
    pooled, frames, fidx, ok = [], [], [], []
    rng = np.random.default_rng(0)
    for i, r in clips.iterrows():
        try:
            y, sr = librosa.load(r.path, sr=16000, mono=True, duration=MAX_SEC)
        except Exception as e:
            ok.append(False); continue
        if len(y) < 16000 * 0.5:
            ok.append(False); continue
        x = fe(y, sampling_rate=16000, return_tensors="pt").input_values.to(dev)
        with torch.no_grad():
            hs = model(x, output_hidden_states=True).hidden_states
        if mode == "pooled":
            pooled.append(torch.stack([h[0].mean(0) for h in hs]).float().cpu().numpy().astype(np.float16))
        else:
            h = hs[layer][0].float().cpu().numpy()
            sel = np.sort(rng.choice(len(h), min(FRAMES_PER_CLIP, len(h)), replace=False))
            frames.append(h[sel].astype(np.float16))
            fidx += [(i, int(s)) for s in sel]
        ok.append(True)
        if i % 200 == 0:
            print(i, len(clips), flush=True)
    clips["ok"] = ok
    if mode == "pooled":
        np.save(os.path.join(OUT, "pooled.npy"), np.stack(pooled))
        clips[clips.ok].to_csv(os.path.join(OUT, "clips.csv"), index=False)
    else:
        np.save(os.path.join(OUT, f"frames_L{layer}.npy"), np.concatenate(frames))
        pd.DataFrame(fidx, columns=["clip", "frame"]).to_csv(os.path.join(OUT, f"frames_L{layer}_index.csv"), index=False)
        clips.to_csv(os.path.join(OUT, f"clips_frames_L{layer}.csv"), index=False)


if __name__ == "__main__":
    main()
