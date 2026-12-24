"""Study C, C2 pilot step 4: sparse autoencoder on frame-level states of one layer, then spatial
screening of its latents with the same rules as C1 (Moran's I + BH on discovery speakers,
permutation + r > 0.5 on confirmation speakers). Exports listening snippets for confirmed latents.

Usage: python c2_sae.py <layer>
"""
import os, sys, json, hashlib
import numpy as np, pandas as pd, torch, librosa, soundfile as sf

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from c1 import knn_weights, morans_I, perm_p, bh  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
C2 = os.path.join(ROOT, "data", "c2")
L = int(sys.argv[1])
OUT = os.path.join(ROOT, "results", "c2", f"sae_L{L}"); os.makedirs(OUT, exist_ok=True)
dev = "mps" if torch.backends.mps.is_available() else "cpu"
torch.manual_seed(0)
N_LAT, BS = 2048, 4096
TOPK = int(sys.argv[2][4:]) if (len(sys.argv) > 2 and sys.argv[2].startswith("topk")) else 0
L1 = 0.0 if TOPK else (float(sys.argv[2]) if len(sys.argv) > 2 else 3e-2)
EPOCHS = int(sys.argv[3]) if len(sys.argv) > 3 else 15
SWEEP = "--sweep" in sys.argv
WEST_STATES = {"Gujarat", "Rajasthan", "Haryana", "Punjab", "Chandigarh", "Delhi", "UttarPradesh", "MadhyaPradesh"}


class SAE(torch.nn.Module):
    def __init__(self, d, k):
        super().__init__()
        self.enc = torch.nn.Linear(d, k)
        self.dec = torch.nn.Linear(k, d, bias=True)
    def forward(self, x):
        z = torch.relu(self.enc(x))
        if TOPK:
            v, i = torch.topk(z, TOPK, dim=1)
            z = torch.zeros_like(z).scatter_(1, i, v)
        return self.dec(z), z


def half_of(s):
    return "discovery" if int(hashlib.md5(str(s).encode()).hexdigest()[-1], 16) % 2 == 0 else "confirmation"


def main():
    F = np.load(os.path.join(C2, f"frames_L{L}.npy")).astype(np.float32)
    idx = pd.read_csv(os.path.join(C2, f"frames_L{L}_index.csv"))
    clips = pd.read_csv(os.path.join(C2, f"clips_frames_L{L}.csv"))
    mu, sd = F.mean(0), F.std(0) + 1e-6
    X = torch.tensor((F - mu) / sd)
    sae = SAE(X.shape[1], N_LAT).to(dev)
    opt = torch.optim.Adam(sae.parameters(), lr=1e-3)
    for ep in range(EPOCHS):
        perm = torch.randperm(len(X)); tot = 0
        for b in range(0, len(X), BS):
            xb = X[perm[b:b + BS]].to(dev)
            xh, z = sae(xb)
            loss = ((xh - xb) ** 2).mean() + L1 * z.abs().sum(1).mean()
            opt.zero_grad(); loss.backward(); opt.step()
            with torch.no_grad():
                sae.dec.weight.data /= sae.dec.weight.data.norm(dim=0, keepdim=True) + 1e-8
            tot += loss.item() * len(xb)
        print("epoch", ep, tot / len(X), flush=True)
    with torch.no_grad():
        Z = torch.cat([sae(X[b:b + BS].to(dev))[1].cpu() for b in range(0, len(X), BS)]).numpy()
        fvu = float((((sae(X[:20000].to(dev))[0].cpu() - X[:20000]) ** 2).mean() / X[:20000].var()).item())
    active = (Z > 0)
    stats = {"frames": int(len(Z)), "mean_active_latents_per_frame": float(active.sum(1).mean()),
             "dead_latents": int((active.sum(0) == 0).sum()), "fraction_variance_unexplained": fvu}
    print(stats, flush=True)
    if SWEEP:
        return

    # per-clip activation frequency -> speaker -> district rates
    fr = pd.DataFrame(active.astype(np.float32))
    fr["clip"] = idx["clip"].values
    clip_rate = fr.groupby("clip").mean()
    meta = clips.loc[clip_rate.index, ["spk", "dkey"]].rename(columns={"spk": "speakerID"})
    meta["half"] = meta.speakerID.map(half_of)
    meta = meta[meta.dkey.str.split("|").str[0].isin(WEST_STATES)]  # drop diaspora districts
    cent = pd.read_csv(os.path.join(ROOT, "data", "districts.csv")).set_index("dkey")

    def rates(h):
        m = meta[meta.half == h]
        spk = clip_rate.loc[m.index].groupby(m.speakerID.values).mean()
        sd_ = m.groupby("speakerID").dkey.first()
        return spk.groupby(sd_.loc[spk.index].values).mean(), m.groupby("dkey").speakerID.nunique()

    Rd, nd = rates("discovery"); Rc, nc = rates("confirmation")
    ds = sorted(set(nd[nd >= 4].index) & set(nc[nc >= 4].index) & set(cent.index))
    W = knn_weights(cent.loc[ds].lat.values, cent.loc[ds].lon.values, min(6, len(ds) - 1))
    A, B = Rd.loc[ds].values, Rc.loc[ds].values
    ok = (A.std(0) > 0) & (B.std(0) > 0)
    I, z, p = morans_I(A[:, ok], W)
    res = pd.DataFrame({"latent": np.where(ok)[0], "I_disc": I, "z": z, "p": p})
    res["q"] = bh(res.p.values)
    res["discovered"] = res.q < 0.05
    disc_lat = res[res.discovered].latent.values
    if len(disc_lat):
        pc = perm_p(B[:, disc_lat], W, 999)
        a, b = A[:, disc_lat] - A[:, disc_lat].mean(0), B[:, disc_lat] - B[:, disc_lat].mean(0)
        r = (a * b).sum(0) / np.sqrt((a ** 2).sum(0) * (b ** 2).sum(0))
        res.loc[res.discovered, "p_conf_perm"] = pc
        res.loc[res.discovered, "r_halves"] = r
    res["confirmed"] = res.discovered & (res.get("p_conf_perm", 1) < 0.05) & (res.get("r_halves", 0) > 0.5)
    conf = res[res.confirmed].sort_values("z", ascending=False)
    # district profile of each confirmed latent (pooled halves)
    pooled = (Rd.loc[ds] + Rc.loc[ds]) / 2
    prof = pooled[conf.latent.values]
    prof.index = [cent.loc[d, "district"] for d in ds]
    prof.to_csv(os.path.join(OUT, "confirmed_latent_profiles.csv"))
    res.to_csv(os.path.join(OUT, "latents.csv"), index=False)
    stats.update({"n_districts": len(ds), "n_latents_tested": int(ok.sum()),
                  "n_discovered": int(res.discovered.sum()), "n_confirmed": int(res.confirmed.sum())})

    # listening snippets: for top confirmed latents, 1.0 s around the most active frames,
    # from the 2 districts where the latent is most frequent
    snip_dir = os.path.join(OUT, "snippets"); os.makedirs(snip_dir, exist_ok=True)
    rows = []
    for lat in conf.latent.values[:12]:
        top_d = pooled[lat].sort_values(ascending=False).index[:2]
        for d in top_d:
            cl_ids = meta[meta.dkey == d].index
            sel = np.isin(idx["clip"].values, cl_ids)
            act = Z[sel, lat]
            if act.max() <= 0:
                continue
            for j in np.argsort(-act)[:3]:
                cid, frame = idx["clip"].values[sel][j], idx.frame.values[sel][j]
                c = clips.loc[cid]
                t0 = max(0, frame * 0.02 - 0.5)
                y, sr = librosa.load(c.path, sr=16000, offset=t0, duration=1.0)
                fn = os.path.join(snip_dir, f"latent{lat}_{cent.loc[d,'district']}_{cid}.wav")
                sf.write(fn, y, sr)
                rows.append({"latent": lat, "district": cent.loc[d, "district"], "file": os.path.basename(fn),
                             "t_start_s": round(t0, 2), "transcript": c.transcript})
    pd.DataFrame(rows).to_csv(os.path.join(OUT, "snippets.csv"), index=False)
    json.dump(stats, open(os.path.join(OUT, "summary.json"), "w"), indent=1)
    print(stats)


if __name__ == "__main__":
    main()
