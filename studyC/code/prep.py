"""Study C, step 2: clean, transliterate (ISO 15919), split speakers, geocode.

Input : data/raw/<Lang>/*.parquet  (from extract.py)
Output: data/clean.parquet  — one row per transcribed utterance
        data/districts.csv  — district centroids (mean of speakers' pincode coordinates)
Rules follow 05-studyC-preregistration.md.
"""
import os, re, glob, hashlib
import numpy as np, pandas as pd
from indic_transliteration import sanscript
from indic_transliteration.sanscript import transliterate as tr

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "data", "raw")

SCRIPTS = [  # (unicode range start, end, scheme, name)
    (0x0900, 0x097F, sanscript.DEVANAGARI, "Deva"),
    (0x0980, 0x09FF, sanscript.BENGALI, "Beng"),
    (0x0A00, 0x0A7F, sanscript.GURMUKHI, "Guru"),
    (0x0A80, 0x0AFF, sanscript.GUJARATI, "Gujr"),
    (0x0B00, 0x0B7F, sanscript.ORIYA, "Orya"),
]

TAG_RE = re.compile(r"<[^>]*>|\[[^\]]*\]|\{[^}]*\}")
PUNCT_RE = re.compile(r"[0-9०-९০-৯੦-੯૦-૯୦-୯"
                      r"।॥\.,;:!\?\"'“”‘’\-–—\(\)/\\|…_=+*&%$#@~`^]+")

def script_of(word):
    counts = {}
    for ch in word:
        o = ord(ch)
        for lo, hi, sch, name in SCRIPTS:
            if lo <= o <= hi:
                counts[name] = counts.get(name, 0) + 1
                break
    if not counts:
        return None
    return max(counts, key=counts.get)

SCHEME = {name: sch for _, _, sch, name in SCRIPTS}

def clean_and_translit(text):
    if not isinstance(text, str):
        return "", None
    t = TAG_RE.sub(" ", text)
    t = PUNCT_RE.sub(" ", t)
    out, scripts = [], []
    for w in t.split():
        s = script_of(w)
        if s is None:
            continue
        iso = tr(w, SCHEME[s], sanscript.ISO)
        iso = re.sub(r"[^a-zāīūṛṝḷḹēōṃḥṅñṭḍṇśṣṁm̐̃ẏṟṉḻ']", "", iso.lower())
        if iso:
            out.append(iso)
            scripts.append(s)
    main = max(set(scripts), key=scripts.count) if scripts else None
    return " ".join(out), main

def half_of(spk):
    return "discovery" if int(hashlib.md5(str(spk).encode()).hexdigest()[-1], 16) % 2 == 0 else "confirmation"

def main():
    files = glob.glob(os.path.join(RAW, "*", "*.parquet"))
    parts, misaligned = [], 0
    for f in files:
        d = pd.read_parquet(f)
        hf = f.replace(os.sep + "raw" + os.sep, os.sep + "hash" + os.sep)
        if os.path.exists(hf):
            h = pd.read_parquet(hf)
            if len(h) == len(d) and (h.referenceImage.values == d.referenceImage.values).all():
                d["spk"] = (d.pincode.astype(str) + "|" + d.gender.astype(str) + "|" + d["stay(years)"].astype(str)).values
                d["src_file"] = os.path.basename(os.path.dirname(f)) + "/" + os.path.basename(f)
                d["file_row"] = h.rown.values
            else:
                misaligned += 1
                continue
        else:
            continue  # no speaker key -> excluded (deviation D3)
        parts.append(d)
    df = pd.concat(parts, ignore_index=True)
    df["speakerID_orig"] = df.speakerID
    df["speakerID"] = df.spk  # speaker key used everywhere downstream (D3-revised)
    print(f"files {len(files)}, with speaker key {len(parts)}, misaligned {misaligned}")
    n_all = len(df)
    df = df[df.isTranscriptionAvailable == "Yes"].copy()
    df = df[df.transcript.notna() & (df.transcript.str.strip() != "")]
    res = df.transcript.map(clean_and_translit)
    df["iso"] = res.map(lambda x: x[0])
    df["script"] = res.map(lambda x: x[1])
    df = df[df.iso.str.len() > 0]
    df["generic"] = df.referenceImage.fillna("").str.contains("GENERIC")
    df["half"] = df.speakerID.map(half_of)
    df["pincode"] = df.pincode.astype(str).str.extract(r"(\d{6})")[0]

    geo = pd.read_csv(os.path.join(ROOT, "data", "geo", "IN.txt"), sep="\t", header=None, dtype={1: str},
                      usecols=[1, 9, 10], names=["pincode", "lat", "lon"])
    geo = geo.groupby("pincode")[["lat", "lon"]].mean().reset_index()
    df = df.merge(geo, on="pincode", how="left")
    df["dkey"] = df.state.str.strip() + "|" + df.district.str.strip()

    spk = df.drop_duplicates("speakerID")
    cent = spk.groupby("dkey").agg(state=("state", "first"), district=("district", "first"),
                                   lat=("lat", "median"), lon=("lon", "median"),
                                   n_spk=("speakerID", "nunique"),
                                   geo_hit=("lat", lambda s: s.notna().mean()))
    labels = df.groupby("dkey").language.agg(lambda s: "; ".join(f"{k}:{v}" for k, v in s.value_counts().items()))
    cent["labels"] = labels
    cent["n_utt"] = df.groupby("dkey").size()
    cent["n_utt_generic"] = df[df.generic].groupby("dkey").size()
    cent = cent.reset_index()

    keep = ["language", "speakerID", "gender", "state", "district", "dkey", "pincode", "lat", "lon",
            "generic", "half", "script", "iso", "transcript", "referenceImage", "UtteranceSequenceID", "duration",
            "speakerID_orig", "src_file", "file_row"]
    df[keep].to_parquet(os.path.join(ROOT, "data", "clean.parquet"), index=False)
    cent.to_csv(os.path.join(ROOT, "data", "districts.csv"), index=False)
    print(f"raw rows {n_all}; transcribed kept {len(df)}; generic {int(df.generic.sum())}; "
          f"speakers {df.speakerID.nunique()}; districts {len(cent)}; pincode geocoded {df.lat.notna().mean():.1%}")
    print(cent.sort_values("n_utt", ascending=False).to_string(max_rows=200))

if __name__ == "__main__":
    main()
