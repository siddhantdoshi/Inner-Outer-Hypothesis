"""Study C, C2 pilot step 1 (v2): fetch a speaker-diverse audio sample of GENERIC-image utterances for
western-region districts.

Uses the speaker keys from the hash pass (deviation D3) and row-group sizes to choose, per district, the row
groups that add the most new speakers with generic-image clips (greedy), up to TARGET_SPK speakers or
MAX_RG row groups. Clips already fetched are reused; every clip gets its speaker key via its file row.
"""
import os, glob, time
import numpy as np, pandas as pd, pyarrow.parquet as pq
from huggingface_hub import HfFileSystem

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW, HASH, AUD = (os.path.join(ROOT, "data", x) for x in ("raw", "hash", "audio"))
REPO = "datasets/ARTPARK-IISc/Vaani"
TARGET_SPK, MAX_RG = 25, 12
WEST_LABELS = ["Gujarati", "Marwari", "Rajasthani", "Shekhawati", "Jaipuri", "Harauti", "Mewari", "Mewati",
               "Bagri", "Malvi", "Bhili", "Wagdi", "Haryanvi", "Khariboli", "Punjabi", "Sindhi"]


def rows_table():
    parts = []
    for L in WEST_LABELS:
        for f in sorted(glob.glob(os.path.join(RAW, L, "*.parquet"))):
            hf = f.replace(os.sep + "raw" + os.sep, os.sep + "hash" + os.sep)
            rgf = hf[:-8] + "_rowgroups.csv"
            if not (os.path.exists(hf) and os.path.exists(rgf)):
                continue
            d = pd.read_parquet(f, columns=["state", "district", "referenceImage", "pincode", "gender", "stay(years)"])
            h = pd.read_parquet(hf, columns=["rown", "speakerImageHash"])
            rg = pd.read_csv(rgf)
            bounds = np.cumsum(rg.n.values)
            d["file"] = f"audio/{L}/" + os.path.basename(f)
            d["row"] = h.rown.values
            d["rg"] = np.searchsorted(bounds, d.row.values, side="right")
            d["rg_start"] = np.concatenate([[0], bounds])[d.rg.values]
            d["spk"] = (d.pincode.astype(str) + "|" + d.gender.astype(str) + "|" + d["stay(years)"].astype(str)).values
            d["dkey"] = d.state.str.strip() + "|" + d.district.str.strip()
            d["generic"] = d.referenceImage.fillna("").str.contains("GENERIC")
            parts.append(d[d.generic])
    return pd.concat(parts, ignore_index=True)


def main():
    fs = HfFileSystem()
    T = rows_table()
    man_path = os.path.join(AUD, "manifest.csv")
    man = pd.read_csv(man_path) if os.path.exists(man_path) else pd.DataFrame(columns=["src_file", "rg", "row"])
    # backfill speaker keys for clips fetched earlier (row = position within row group)
    key = T.set_index(["file", "rg", "row"]).spk
    if len(man) and "spk" not in man.columns:
        starts = T.drop_duplicates(["file", "rg"]).set_index(["file", "rg"]).rg_start
        man["spk"] = [key.get((f, int(g), int(starts.get((f, int(g)), 0)) + int(r)), np.nan) if r >= 0 else np.nan
                      for f, g, r in zip(man.src_file, man.rg, man.row)]
        man.to_csv(man_path, index=False)
    have = set(zip(man.src_file, man.rg.astype(int)))
    todo = []
    for dk, g in T.groupby("dkey"):
        groups = g.groupby(["file", "rg"]).spk.apply(set)
        covered = set().union(*[groups[k] for k in groups.index if k in have]) if have & set(groups.index) else set()
        chosen = [k for k in groups.index if k in have]
        while len(covered) < TARGET_SPK and len(chosen) < MAX_RG:
            gains = {k: len(v - covered) for k, v in groups.items() if k not in chosen}
            if not gains or max(gains.values()) == 0:
                break
            k = max(gains, key=gains.get)
            chosen.append(k); covered |= groups[k]
            if k not in have:
                todo.append((dk, *k))
        print(f"{dk}: {len(covered)} speakers from {len(chosen)} row groups", flush=True)
    print(f"to fetch: {len(todo)} row groups", flush=True)
    for dk, f, rg in todo:
        for attempt in range(8):
            try:
                with fs.open(f"{REPO}/{f}", "rb", block_size=8 * 2**20) as fh:
                    t = pq.ParquetFile(fh).read_row_group(int(rg), columns=["audio", "speakerID", "gender", "referenceImage",
                                                                             "language", "transcript", "duration"]).to_pandas()
                start = int(T[(T.file == f) & (T.rg == rg)].rg_start.iloc[0])
                recs = []
                for i, row in t.iterrows():
                    if "GENERIC" not in str(row.referenceImage):
                        continue
                    b = row.audio.get("bytes") if isinstance(row.audio, dict) else None
                    if not b:
                        continue
                    ddir = os.path.join(AUD, dk.replace("|", "__").replace(" ", "_")); os.makedirs(ddir, exist_ok=True)
                    fn = os.path.join(ddir, f"{os.path.basename(f)[:-8]}_rg{rg}_{i}.wav")
                    open(fn, "wb").write(b)
                    recs.append({"src_file": f, "rg": rg, "row": i, "path": fn, "dkey": dk, "lang": row.language,
                                 "speakerID": row.speakerID, "gender": row.gender, "image": row.referenceImage,
                                 "duration": row.duration, "transcript": row.transcript,
                                 "spk": key.get((f, int(rg), start + int(i)), np.nan)})
                pd.DataFrame(recs).to_csv(man_path, mode="a", header=False, index=False)
                print(time.strftime("%H:%M:%S"), dk, f, rg, len(recs), flush=True)
                break
            except Exception as e:
                print("retry", attempt, f, rg, str(e)[:150], flush=True)
                time.sleep((60 if "429" in str(e) else 10) * min(attempt + 1, 5))


if __name__ == "__main__":
    main()
