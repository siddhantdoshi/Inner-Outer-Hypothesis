"""Study C, step 3 (C1): data-driven discovery of spatially structured units.

Usage: python c1.py <region>      region in {global, west, east}
Rules: 05-studyC-preregistration.md (incl. deviations D1, D2).
Outputs to results/<region>/.
"""
import os, sys, json, math
import numpy as np, pandas as pd
from scipy import sparse, stats
from scipy.cluster.hierarchy import linkage, fcluster
from sklearn.feature_extraction.text import CountVectorizer
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REGION = sys.argv[1] if (len(sys.argv) > 1 and __name__ == "__main__") else "global"
OUT = os.path.join(ROOT, "results", REGION + os.environ.get("C1_TAG", ""))
RNG = np.random.default_rng(20261121)

MIN_UTT, MIN_SPK, MIN_DIST_SPK, K_NN = 30, 10, 15, 6
WEST_STATES = {"gujarat", "rajasthan", "haryana", "punjab", "delhi", "chandigarh"}
WEST_MP_LABELS = {"Malvi", "Nimadi", "Bundeli", "Bhili", "Wagdi"}
EAST_STATES = {"bihar", "jharkhand", "westbengal", "odisha"}
EXCLUDE_LABELS = {"Urdu", "Hindi"}


# ---------------------------------------------------------------- data
def load():
    df = pd.read_parquet(os.path.join(ROOT, "data", os.environ.get("C1_IN", "clean.parquet")))
    excl = {"Urdu"} if REGION.endswith("_withhindi") else EXCLUDE_LABELS
    df = df[~df.language.isin(excl) & df.generic & df.lat.notna()].copy()
    st = df.state.str.replace(" ", "").str.lower()  # data writes e.g. 'WestBengal', 'UttarPradesh' 
    base = REGION.split("_")[0]
    if base == "west":
        dmaj = df.groupby("dkey").language.agg(lambda s: s.value_counts().index[0])
        mp_west = set(dmaj[dmaj.isin(WEST_MP_LABELS)].index)
        dlon = df.groupby("dkey").lon.median()
        up_west = set(dlon[dlon < 80.0].index)
        df = df[st.isin(WEST_STATES) | df.dkey.isin(mp_west) |
                (st == "uttarpradesh") & df.dkey.isin(up_west)]
    elif base == "east":
        dlon = df.groupby("dkey").lon.median()
        up_east = set(dlon[dlon >= 80.0].index)
        df = df[st.isin(EAST_STATES) | (st == "uttarpradesh") & df.dkey.isin(up_east)]
    return df


def analyzer(doc):
    """Units: words (w:), word-final strings 1-4 (s:), within-word char 2-3grams (c:)."""
    units = set()
    for w in doc.split():
        units.add("w:" + w)
        for k in range(1, 5):
            if len(w) > k:
                units.add("s:" + w[-k:] + "#")
        b = "#" + w + "#"
        for n in (2, 3):
            for i in range(len(b) - n + 1):
                units.add("c:" + b[i:i + n])
    return list(units)


def district_rates(X, spk, dist, districts):
    """Rate = mean over speakers of (share of that speaker's utterances containing unit)."""
    spk_codes, spk_idx = np.unique(spk, return_inverse=True)
    n_utt = np.bincount(spk_idx)
    S = sparse.csr_matrix((1.0 / n_utt[spk_idx], (spk_idx, np.arange(len(spk)))), shape=(len(spk_codes), len(spk)))
    spk_rate = S @ X                                   # speakers x units
    spk_dist = pd.Series(dist).groupby(spk_idx).first().values
    d_index = {d: i for i, d in enumerate(districts)}
    rows = np.array([d_index.get(d, -1) for d in spk_dist])
    ok = rows >= 0
    n_spk = np.bincount(rows[ok], minlength=len(districts))
    D = sparse.csr_matrix((1.0 / n_spk[rows[ok]], (rows[ok], np.where(ok)[0])), shape=(len(districts), len(spk_codes)))
    return np.asarray((D @ spk_rate).todense()), n_spk


# ---------------------------------------------------------------- spatial stats
def knn_weights(lat, lon, k):
    la, lo = np.radians(lat), np.radians(lon)
    d = np.arccos(np.clip(np.sin(la)[:, None] * np.sin(la)[None] +
                          np.cos(la)[:, None] * np.cos(la)[None] * np.cos(lo[:, None] - lo[None]), -1, 1))
    np.fill_diagonal(d, np.inf)
    W = np.zeros_like(d)
    k = min(k, len(lat) - 1)
    nn = np.argsort(d, axis=1)[:, :k]
    for i in range(len(lat)):
        W[i, nn[i]] = 1.0 / k
    return W


def morans_I(Y, W):
    """Vectorised Moran's I with analytic z under randomisation. Y: n x m."""
    n = Y.shape[0]
    Z = Y - Y.mean(0)
    m2 = (Z ** 2).sum(0)
    m4 = (Z ** 4).sum(0)
    with np.errstate(divide="ignore", invalid="ignore"):
        I = (n / W.sum()) * (Z * (W @ Z)).sum(0) / m2
        S0 = W.sum()
        S1 = 0.5 * ((W + W.T) ** 2).sum()
        S2 = ((W.sum(0) + W.sum(1)) ** 2).sum()
        b2 = n * m4 / m2 ** 2
        EI = -1.0 / (n - 1)
        A = n * ((n ** 2 - 3 * n + 3) * S1 - n * S2 + 3 * S0 ** 2)
        B = b2 * ((n ** 2 - n) * S1 - 2 * n * S2 + 6 * S0 ** 2)
        C = (n - 1) * (n - 2) * (n - 3) * S0 ** 2
        VI = (A - B) / C - EI ** 2
        zI = (I - EI) / np.sqrt(VI)
    p = stats.norm.sf(zI)
    return I, zI, p


def perm_p(Y, W, nperm=999):
    I_obs = morans_I(Y, W)[0]
    ge = np.zeros(Y.shape[1])
    for _ in range(nperm):
        Yp = Y[RNG.permutation(Y.shape[0])]
        ge += morans_I(Yp, W)[0] >= I_obs
    return (ge + 1) / (nperm + 1)


def bh(p):
    p = np.asarray(p, float)
    m = np.isfinite(p).sum()
    order = np.argsort(np.where(np.isfinite(p), p, np.inf))
    q = np.full_like(p, np.nan)
    ranked = p[order][:m] * m / np.arange(1, m + 1)
    ranked = np.minimum.accumulate(ranked[::-1])[::-1]
    q[order[:m]] = np.minimum(ranked, 1)
    return q


def keyness(counts):
    """Monroe et al. 2008 log-odds with informative Dirichlet prior, district vs rest. counts: d x m."""
    tot_w = counts.sum(0)
    a0 = 1000.0
    alpha = a0 * (tot_w + 1) / (tot_w + 1).sum()
    n_d = counts.sum(1, keepdims=True)
    y_rest = tot_w[None] - counts
    n_rest = n_d.sum() - n_d
    l1 = np.log((counts + alpha) / (n_d + a0 - counts - alpha))
    l2 = np.log((y_rest + alpha) / (n_rest + a0 - y_rest - alpha))
    var = 1.0 / (counts + alpha) + 1.0 / (y_rest + alpha)
    return (l1 - l2) / np.sqrt(var)


# ---------------------------------------------------------------- main
def main():
    os.makedirs(OUT, exist_ok=True)
    df = load()
    disc, conf = df[df.half == "discovery"], df[df.half == "confirmation"]

    # districts with enough speakers in BOTH halves (so rates are comparable)
    ns_d = disc.groupby("dkey").speakerID.nunique()
    ns_c = conf.groupby("dkey").speakerID.nunique()
    districts = sorted(set(ns_d[ns_d >= MIN_DIST_SPK].index) & set(ns_c[ns_c >= MIN_DIST_SPK].index))
    cent = pd.read_csv(os.path.join(ROOT, "data", "districts.csv")).set_index("dkey").loc[districts]
    W = knn_weights(cent.lat.values, cent.lon.values, K_NN)

    # vocabulary from discovery half
    cv = CountVectorizer(analyzer=analyzer, binary=True, min_df=MIN_UTT)
    Xd = cv.fit_transform(disc.iso.values).astype(float)
    vocab = np.array(cv.get_feature_names_out())
    # speaker threshold
    spk_idx = pd.factorize(disc.speakerID)[0]
    spk_count = np.asarray((sparse.csr_matrix((np.ones(len(spk_idx)), (spk_idx, np.arange(len(spk_idx))))) @ Xd > 0).sum(0)).ravel()
    keep = spk_count >= MIN_SPK
    vocab, Xd = vocab[keep], Xd[:, keep]
    Xc = CountVectorizer(analyzer=analyzer, binary=True, vocabulary=list(vocab)).fit_transform(conf.iso.values).astype(float)

    Rd, nsd = district_rates(Xd, disc.speakerID.values, disc.dkey.values, districts)
    Rc, nsc = district_rates(Xc, conf.speakerID.values, conf.dkey.values, districts)

    var_ok = Rd.std(0) > 0
    I, zI, p = morans_I(Rd[:, var_ok], W)
    res = pd.DataFrame({"unit": vocab[var_ok], "I_disc": I, "z_disc": zI, "p_disc": p})
    res["q_disc"] = bh(res.p_disc.values)
    res["type"] = res.unit.str[0]
    res["discovered"] = res.q_disc < 0.05

    # confirmation
    idx = np.where(var_ok)[0][res.discovered.values]
    Yc = Rc[:, idx]
    okc = Yc.std(0) > 0
    pc = np.full(len(idx), np.nan); Ic = np.full(len(idx), np.nan); r_h = np.full(len(idx), np.nan)
    if okc.any():
        pc[okc] = perm_p(Yc[:, okc], W, 999)
        Ic[okc] = morans_I(Yc[:, okc], W)[0]
        A, B = Rd[:, idx][:, okc], Yc[:, okc]
        A, B = A - A.mean(0), B - B.mean(0)
        r_h[okc] = (A * B).sum(0) / np.sqrt((A ** 2).sum(0) * (B ** 2).sum(0))
    res.loc[res.discovered, "I_conf"] = Ic
    res.loc[res.discovered, "p_conf_perm"] = pc
    res.loc[res.discovered, "r_halves"] = r_h
    res["confirmed"] = res.discovered & (res.p_conf_perm < 0.05) & (res.r_halves > 0.5)

    # pooled rates & keyness for confirmed units
    allX = CountVectorizer(analyzer=analyzer, binary=True, vocabulary=list(vocab)).fit_transform(df.iso.values).astype(float)
    Rall, nsall = district_rates(allX, df.speakerID.values, df.dkey.values, districts)
    dist_counts = np.zeros((len(districts), len(vocab)))
    d_index = {d: i for i, d in enumerate(districts)}
    rows = df.dkey.map(d_index)
    okr = rows.notna().values
    M = sparse.csr_matrix((np.ones(okr.sum()), (rows[okr].astype(int).values, np.where(okr)[0])), shape=(len(districts), len(df)))
    dist_counts = np.asarray((M @ allX).todense())
    K = keyness(dist_counts)
    vpos = {u: i for i, u in enumerate(vocab)}
    dname = [f"{cent.loc[d, 'district']} ({cent.loc[d, 'state'][:3]})" for d in districts]
    top_d = []
    for u in res.unit:
        k = K[:, vpos[u]]
        o = np.argsort(-k)[:3]
        top_d.append("; ".join(f"{dname[j]} z={k[j]:.1f}" for j in o))
    res["top_districts"] = top_d
    res["overall_rate"] = [Rall[:, vpos[u]].mean() for u in res.unit]
    res.sort_values(["confirmed", "z_disc"], ascending=[False, False]).to_csv(os.path.join(OUT, "units.csv"), index=False)

    # clusters of confirmed units
    conf_units = res[res.confirmed].unit.values
    summary = {"region": REGION, "n_utterances": int(len(df)), "n_speakers": int(df.speakerID.nunique()),
               "n_districts": len(districts), "n_units_tested": int(var_ok.sum()),
               "n_discovered": int(res.discovered.sum()), "n_confirmed": int(len(conf_units)),
               "districts": dname}
    if len(conf_units) >= 2:
        Y = Rall[:, [vpos[u] for u in conf_units]]
        C = np.corrcoef(Y.T)
        Dm = np.clip(1 - C, 0, 2)
        iu = np.triu_indices(len(conf_units), 1)
        L = linkage(Dm[iu], method="average")
        cl = fcluster(L, t=0.3, criterion="distance")
        cdf = pd.DataFrame({"unit": conf_units, "cluster": cl})
        cdf = cdf.merge(res[["unit", "z_disc", "I_disc", "r_halves", "top_districts", "overall_rate"]], on="unit")
        sizes = cdf.cluster.value_counts()
        cdf["cluster_size"] = cdf.cluster.map(sizes)
        cdf = cdf.sort_values(["cluster_size", "cluster", "z_disc"], ascending=[False, True, False])
        cdf.to_csv(os.path.join(OUT, "clusters.csv"), index=False)
        summary["n_clusters"] = int(len(sizes))
        summary["cluster_sizes_top20"] = sizes.head(20).tolist()
        summary["share_in_largest_cluster"] = float(sizes.iloc[0] / len(conf_units))

        # cluster profiles (mean standardized rate per district) + examples
        prof, ex = {}, []
        Ys = (Y - Y.mean(0)) / (Y.std(0) + 1e-12)
        for c in sizes.index[:30]:
            members = cdf[cdf.cluster == c].unit.values
            j = [list(conf_units).index(u) for u in members]
            prof[int(c)] = Ys[:, j].mean(1)
            top_units = members[:8]
            d_hi = np.argsort(-prof[int(c)])[:3]
            for u in top_units[:3]:
                tok = u[2:].strip("#")
                for di in d_hi[:2]:
                    sub = df[(df.dkey == districts[di]) & df.iso.str.contains(tok, regex=False)]
                    if len(sub):
                        row = sub.sample(1, random_state=1).iloc[0]
                        ex.append({"cluster": int(c), "unit": u, "district": dname[di], "language": row.language,
                                   "iso": row.iso[:200], "original": str(row.transcript)[:200]})
        pd.DataFrame(prof, index=dname).to_csv(os.path.join(OUT, "cluster_profiles.csv"))
        pd.DataFrame(ex).to_csv(os.path.join(OUT, "cluster_examples.csv"), index=False)

        # PCA of confirmed-unit rates
        U, S, Vt = np.linalg.svd(Ys - Ys.mean(0), full_matrices=False)
        ev = S ** 2 / (S ** 2).sum()
        summary["pca_explained_top5"] = [float(x) for x in ev[:5]]
        pcs = pd.DataFrame(U[:, :3] * S[:3], index=dname, columns=["PC1", "PC2", "PC3"])
        pcs.to_csv(os.path.join(OUT, "pca_scores.csv"))
        loadings = pd.DataFrame(Vt[:3].T, index=conf_units, columns=["PC1", "PC2", "PC3"])
        loadings.to_csv(os.path.join(OUT, "pca_loadings.csv"))

        # maps
        lat, lon = cent.lat.values, cent.lon.values
        def mapplot(vals, title, fn, cmap="RdBu_r"):
            fig, ax = plt.subplots(figsize=(7, 6))
            v = np.nanmax(np.abs(vals)) or 1
            sc = ax.scatter(lon, lat, c=vals, cmap=cmap, vmin=-v, vmax=v, s=60, edgecolor="k", linewidth=0.3)
            for x, y, n in zip(lon, lat, dname):
                ax.annotate(n.split(" (")[0], (x, y), fontsize=5, alpha=0.7)
            ax.set_title(title, fontsize=9); ax.set_xlabel("lon"); ax.set_ylabel("lat")
            plt.colorbar(sc, ax=ax, shrink=0.7)
            fig.tight_layout(); fig.savefig(os.path.join(OUT, fn), dpi=130); plt.close(fig)
        for i in range(min(3, pcs.shape[1])):
            mapplot(pcs.iloc[:, i].values, f"{REGION}: PC{i+1} ({ev[i]:.0%} of variance)", f"map_PC{i+1}.png")
        for rank, c in enumerate(sizes.index[:12]):
            top = ", ".join(cdf[cdf.cluster == c].unit.values[:6])
            mapplot(prof[int(c)], f"{REGION}: cluster {c} (n={sizes[c]}): {top}", f"map_cluster_{rank+1:02d}_c{c}.png")

    with open(os.path.join(OUT, "summary.json"), "w") as f:
        json.dump(summary, f, indent=1, ensure_ascii=False)
    print(json.dumps({k: v for k, v in summary.items() if k != "districts"}, indent=1))


if __name__ == "__main__":
    main()
