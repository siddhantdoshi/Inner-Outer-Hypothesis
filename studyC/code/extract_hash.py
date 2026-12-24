"""Study C, step 1b: second pass reading speakerImageHash (speaker key, deviation D3) with exact file row
numbers, plus referenceImage and UtteranceSequenceID to verify positional alignment with data/raw.
Also records row-group sizes per file (needed to map C2 audio rows). Resumable.
"""
import os, glob, time, random, threading
from concurrent.futures import ThreadPoolExecutor, as_completed
import duckdb, pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW, HASH = os.path.join(ROOT, "data", "raw"), os.path.join(ROOT, "data", "hash")
LOG = os.path.join(ROOT, "logs", "extract_hash.log")
REPO = "ARTPARK-IISc/Vaani"
_local, lock = threading.local(), threading.Lock()


def con():
    if not hasattr(_local, "c"):
        c = duckdb.connect()
        c.sql("INSTALL httpfs; LOAD httpfs; CREATE SECRET hf (TYPE HUGGINGFACE, PROVIDER credential_chain); SET threads=4")
        _local.c = c
    return _local.c


def log(m):
    with lock, open(LOG, "a") as f:
        f.write(time.strftime("%H:%M:%S ") + m + "\n")


def do(lang, fname):
    out = os.path.join(HASH, lang, fname)
    if os.path.exists(out):
        return "skip"
    url = f"hf://datasets/{REPO}/audio/{lang}/{fname}"
    for attempt in range(12):
        try:
            d = con().sql(f"SELECT file_row_number AS rown, speakerImageHash, referenceImage, UtteranceSequenceID "
                          f"FROM read_parquet('{url}', file_row_number=true) ORDER BY file_row_number").df()
            rg = con().sql(f"SELECT row_group_id, max(row_group_num_rows) AS n FROM parquet_metadata('{url}') "
                           f"GROUP BY row_group_id ORDER BY row_group_id").df()
            os.makedirs(os.path.dirname(out), exist_ok=True)
            rg.to_csv(out[:-8] + "_rowgroups.csv", index=False)
            d.to_parquet(out + ".tmp", index=False); os.replace(out + ".tmp", out)
            return f"ok {len(d)}"
        except Exception as e:
            log(f"retry {attempt} {lang}/{fname}: {str(e)[:150]}")
            time.sleep((60 if "429" in str(e) else 10) * min(attempt + 1, 5) + random.uniform(0, 15))
            if hasattr(_local, "c"):
                del _local.c
    return "FAILED"


def main():
    jobs = [(os.path.basename(os.path.dirname(f)), os.path.basename(f)) for f in sorted(glob.glob(os.path.join(RAW, "*", "*.parquet")))]
    jobs = [j for j in jobs if j[0] != "Urdu"]
    log(f"start {len(jobs)}")
    with ThreadPoolExecutor(max_workers=int(os.environ.get("WORKERS", 3))) as ex:
        futs = {ex.submit(do, *j): j for j in jobs}
        for i, fu in enumerate(as_completed(futs)):
            r = fu.result()
            if r != "skip":
                log(f"[{i+1}/{len(jobs)}] {futs[fu]}: {r}")
    log("finished")


if __name__ == "__main__":
    main()
