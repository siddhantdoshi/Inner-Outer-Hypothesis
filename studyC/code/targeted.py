"""Study C companion: targeted maps for forms tied to the hand-picked features (F1–F13) and to the user's
observations. Descriptive only (not part of the pre-registered discovery test).

Rate = share of a speaker's utterances containing the form, averaged over the district's speakers.
All transcribed utterances (generic + specific images), all labels except Urdu; districts with >= 10 speakers.
Outputs: results/targeted/rates.csv, results/targeted/maps.png
"""
import os, sys
import numpy as np, pandas as pd
from sklearn.feature_extraction.text import CountVectorizer
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from c1 import district_rates  # noqa

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "results", "targeted"); os.makedirs(OUT, exist_ok=True)

FORMS = {
    "copula h- (hai)": ["w:hai", "w:haiṁ"],
    "copula chh- (Guj chē)": ["w:chē"],
    "copula chh- (Beng āchē)": ["w:āchē", "w:āchi"],
    "copula chh- (Odia achi)": ["w:achi", "w:achhi", "w:achanti"],
    "copula chh- (Mai chī/chai)": ["w:chī", "w:chai", "w:chīyē", "w:chalai"],
    "copula b- (Bhoj bā/bāṭē)": ["w:bā", "w:bāṭē", "w:bāṭā"],
    "copula Marathi āhē": ["w:āhē", "w:āhēta"],
    "neg nathī (Guj)": ["w:nathī"],
    "neg kōnī (Raj)": ["w:kōnī", "w:kōnī̃", "w:kōnīṁ"],
    "neg naikhē (Bhoj)": ["w:naikhē", "w:naikhī"],
    "participle -ēṛō/-ēṛā (Marwari)": ["s:ēṛō#", "s:ēṛā#", "s:ēṛī#", "s:yōṛō#"],
    "participle -ēlō/-ēla": ["s:ēlō#", "s:ēlā#", "s:ēlī#", "s:ēlu#"],
    "Bhojpuri -ala participle": ["s:ala#"],
    "genitive rō/rī (Raj)": ["w:rō", "w:rī", "w:rā"],
    "genitive nō/nī (Guj)": ["w:nō", "w:nī", "w:nuṁ"],
    "genitive kā/kī/kē": ["w:kā", "w:kī", "w:kē"],
    "Beng genitive -ēra": ["s:ēra#"],
    "soil māṭī": ["w:māṭī", "w:māṭi", "w:mātī"],
    "soil miṭṭī": ["w:miṭṭī", "w:miṭī"],
    "water pāṇī (ṇ)": ["w:pāṇī", "w:pāṇi"],
    "water pānī (n)": ["w:pānī", "w:pāni"],
    "boy chōrā/chōkarō": ["w:chōrā", "w:chōrō", "w:chōkarō", "w:chōkarā"],
    "inside bhītar-": ["w:bhītara", "w:bhitara", "w:bhitarē", "w:bhītarē", "w:bhētarē", "w:bhitarī"],
    "inside andar": ["w:andara", "w:aṁdara"],
    "classifier -ṭā/-ṭi (Beng)": ["s:ṭā#", "s:ṭi#"],
    "classifier gō (Bihari)": ["w:gō", "w:ēgō", "w:dugō"],
    "what kyā": ["w:kyā"],
    "what śuṁ (Guj)": ["w:śuṁ", "w:śũ"],
    "what kāī (Raj)": ["w:kāī", "w:kāīṁ", "w:kāṁī"],
}


def unit_set(doc):
    s = set()
    for w in doc.split():
        s.add("w:" + w)
        for k in range(1, 5):
            if len(w) > k:
                s.add("s:" + w[-k:] + "#")
    return list(s)


def main():
    df = pd.read_parquet(os.path.join(ROOT, "data", "clean.parquet"))
    df = df[(df.language != "Urdu") & df.lat.notna()]
    if "--no-hindi" in sys.argv:
        df = df[df.language != "Hindi"]
    ns = df.groupby("dkey").speakerID.nunique()
    districts = sorted(ns[ns >= 10].index)
    vocab = sorted({u for v in FORMS.values() for u in v})
    X = CountVectorizer(analyzer=unit_set, binary=True, vocabulary=vocab).fit_transform(df.iso.values).astype(float)
    R, nsp = district_rates(X, df.speakerID.values, df.dkey.values, districts)
    R = pd.DataFrame(R, index=districts, columns=vocab)
    out = pd.DataFrame({k: R[v].max(axis=1) for k, v in FORMS.items()})  # any-of approximated by max of members
    cent = pd.read_csv(os.path.join(ROOT, "data", "districts.csv")).set_index("dkey")
    out.insert(0, "n_speakers", nsp)
    out.insert(0, "lon", cent.loc[districts].lon.values); out.insert(0, "lat", cent.loc[districts].lat.values)
    out.insert(0, "district", [cent.loc[d, "district"] for d in districts])
    out.insert(1, "labels", [cent.loc[d, "labels"][:60] for d in districts])
    out.to_csv(os.path.join(OUT, "rates.csv"))
    keys = list(FORMS)
    nc = 5; nr = int(np.ceil(len(keys) / nc))
    fig, axes = plt.subplots(nr, nc, figsize=(nc * 3.4, nr * 3.2))
    for ax, k in zip(axes.flat, keys):
        v = out[k].values
        sc = ax.scatter(out.lon, out.lat, c=v, cmap="viridis", s=18 + 60 * (v / (v.max() or 1)), vmin=0, vmax=max(v.max(), 1e-9))
        ax.set_title(f"{k} (max {v.max():.2f})", fontsize=7); ax.set_xticks([]); ax.set_yticks([]); ax.set_xlim(68, 97); ax.set_ylim(8, 33)
    for ax in axes.flat[len(keys):]:
        ax.axis("off")
    fig.suptitle("Share of each speaker's utterances containing the form (district means). Vaani transcripts.", fontsize=10)
    fig.tight_layout(); fig.savefig(os.path.join(OUT, "maps.png"), dpi=120)
    print(out.drop(columns=["lat", "lon"]).round(3).to_string(max_cols=40, max_colwidth=22))


if __name__ == "__main__":
    main()
