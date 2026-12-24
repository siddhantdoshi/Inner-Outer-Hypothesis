"""Study C: pre-registered confound checks for confirmed C1 units.

For a region:
  gender  : district rates from women only vs men only (generic images; districts with >= 8 of each);
            unit flagged if Pearson r < 0.5.
  images  : district rates from district-specific images vs generic images; reported (r).
  label   : (with --label) within districts having >= 8 speakers of both, rate among Hindi-labelled vs
            local-labelled speakers; descriptive.
Outputs results/<region>/confounds_units.csv and confounds_clusters.csv
"""
import os, sys
import numpy as np, pandas as pd
from sklearn.feature_extraction.text import CountVectorizer

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import c1  # noqa

ROOT = c1.ROOT
REGION = sys.argv[1]


def rates_for(df, units, districts):
    X = CountVectorizer(analyzer=c1.analyzer, binary=True, vocabulary=list(units)).fit_transform(df.iso.values).astype(float)
    R, n = c1.district_rates(X, df.speakerID.values, df.dkey.values, districts)
    return R, n


def colcorr(A, B):
    A, B = A - A.mean(0), B - B.mean(0)
    with np.errstate(invalid="ignore", divide="ignore"):
        return (A * B).sum(0) / np.sqrt((A ** 2).sum(0) * (B ** 2).sum(0))


def main():
    out = os.path.join(ROOT, "results", REGION)
    units = pd.read_csv(os.path.join(out, "units.csv"))
    conf = units[units.confirmed].unit.values
    clusters = pd.read_csv(os.path.join(out, "clusters.csv"))[["unit", "cluster", "cluster_size"]]
    c1.REGION = REGION
    allg = c1.load()                                   # generic, region, label exclusions as in C1
    full = pd.read_parquet(os.path.join(ROOT, "data", "clean.parquet"))
    full = full[full.dkey.isin(allg.dkey.unique()) & ~full.language.isin(["Urdu", "Hindi"]) & full.lat.notna()]
    res = pd.DataFrame({"unit": conf})

    # gender
    g = allg[allg.gender.isin(["Female", "Male"])]
    nsg = g.groupby(["dkey", "gender"]).speakerID.nunique().unstack(fill_value=0)
    dg = sorted(nsg[(nsg.get("Female", 0) >= 8) & (nsg.get("Male", 0) >= 8)].index)
    if len(dg) >= 5:
        Rf, _ = rates_for(g[g.gender == "Female"], conf, dg)
        Rm, _ = rates_for(g[g.gender == "Male"], conf, dg)
        res["r_gender"] = colcorr(Rf, Rm)
    res.attrs["n_districts_gender"] = len(dg)

    # specific vs generic images
    spec = full[~full.generic]
    ns_s = spec.groupby("dkey").speakerID.nunique(); ns_g = allg.groupby("dkey").speakerID.nunique()
    ds = sorted(set(ns_s[ns_s >= 15].index) & set(ns_g[ns_g >= 15].index))
    if len(ds) >= 5:
        Rs, _ = rates_for(spec, conf, ds)
        Rg, _ = rates_for(allg, conf, ds)
        res["r_images"] = colcorr(Rs, Rg)

    res["flag_gender"] = res.get("r_gender", pd.Series(np.nan, index=res.index)) < 0.5
    res = res.merge(clusters, on="unit", how="left")
    res.to_csv(os.path.join(out, "confounds_units.csv"), index=False)
    agg = res.groupby("cluster").agg(n=("unit", "size"), median_r_gender=("r_gender", "median") if "r_gender" in res else ("unit", "size"),
                                     share_flag_gender=("flag_gender", "mean"),
                                     median_r_images=("r_images", "median") if "r_images" in res else ("unit", "size"))
    agg = agg.sort_values("n", ascending=False)
    agg.to_csv(os.path.join(out, "confounds_clusters.csv"))
    print(f"region {REGION}: units {len(res)}; gender districts {len(dg)}; image districts {len(ds)}")
    print("overall median r_gender", np.nanmedian(res.get("r_gender", np.nan)), " share flagged", res.flag_gender.mean(),
          " median r_images", np.nanmedian(res.get("r_images", np.nan)))
    print(agg.head(15).round(2).to_string())


if __name__ == "__main__":
    main()
