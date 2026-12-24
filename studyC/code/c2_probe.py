"""Study C, C2 pilot step 3: layer-wise probing.

For each layer of the pooled representations, a logistic-regression probe predicts the district
(and, for comparison, gender) with speaker-grouped 5-fold CV, so test speakers are never seen in
training. Layer 0 (convolutional features) mostly carries acoustics and channel; if it already predicts
district well, recording conditions are a strong confound.
"""
import os, json
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GroupKFold
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.metrics import balanced_accuracy_score

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
C2 = os.path.join(ROOT, "data", "c2")
OUT = os.path.join(ROOT, "results", "c2"); os.makedirs(OUT, exist_ok=True)
WEST_STATES = {"Gujarat", "Rajasthan", "Haryana", "Punjab", "Chandigarh", "Delhi", "UttarPradesh", "MadhyaPradesh"}


def probe(X, y, groups):
    gkf = GroupKFold(n_splits=5)
    pred = np.empty(len(y), dtype=object)
    for tr, te in gkf.split(X, y, groups):
        clf = make_pipeline(StandardScaler(), LogisticRegression(max_iter=2000, C=0.1))
        clf.fit(X[tr], y[tr]); pred[te] = clf.predict(X[te])
    return balanced_accuracy_score(y, pred)


def main():
    P = np.load(os.path.join(C2, "pooled.npy")).astype(np.float32)
    clips = pd.read_csv(os.path.join(C2, "clips.csv"))
    inwest = clips.dkey.str.split("|").str[0].isin(WEST_STATES).values  # drop diaspora districts
    P, clips = P[inwest], clips[inwest].reset_index(drop=True)
    # keep districts with >= 8 speakers so grouped CV is meaningful
    ns = clips.groupby("dkey").spk.nunique()
    keep = clips.dkey.isin(ns[ns >= 8].index).values
    P, clips = P[keep], clips[keep].reset_index(drop=True)
    y_d, y_g, g = clips.dkey.values, clips.gender.fillna("NA").values, clips.spk.values
    rows = []
    for L in range(P.shape[1]):
        rows.append({"layer": L, "district_bal_acc": probe(P[:, L], y_d, g), "gender_bal_acc": probe(P[:, L], y_g, g)})
        print(rows[-1], flush=True)
    r = pd.DataFrame(rows)
    r["district_chance"] = 1.0 / clips.dkey.nunique()
    r.to_csv(os.path.join(OUT, "probe_by_layer.csv"), index=False)
    info = {"n_clips": int(len(clips)), "n_speakers": int(clips.spk.nunique()),
            "n_districts": int(clips.dkey.nunique()), "best_layer": int(r.district_bal_acc.idxmax()),
            "best_acc": float(r.district_bal_acc.max()), "layer0_acc": float(r.district_bal_acc.iloc[0])}
    json.dump(info, open(os.path.join(OUT, "probe_summary.json"), "w"), indent=1)
    print(info)


if __name__ == "__main__":
    main()
