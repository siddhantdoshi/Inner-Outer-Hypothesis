"""Study C, step 1: extract metadata + transcripts (no audio) from Vaani on Hugging Face.

Reads each Parquet file of the selected language subsets with DuckDB over HTTP (only text columns),
and writes one small local Parquet per source file to data/raw/<Lang>/. Resumable: skips files done.
Auth: uses the Hugging Face login already stored on this machine (credential chain); no token is read here.
"""
import sys, os, time, json, threading, random
from concurrent.futures import ThreadPoolExecutor, as_completed
import duckdb
from huggingface_hub import HfApi

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "data", "raw")
LOG = os.path.join(ROOT, "logs", "extract.log")
REPO = "ARTPARK-IISc/Vaani"
COLS = ['language','duration','speakerID','languagesKnown','gender','state','district','pincode',
        '"stay(years)"','isTranscriptionAvailable','transcript','referenceImage','UtteranceSequenceID']

PRIMARY = ("Gujarati Marwari Rajasthani Shekhawati Jaipuri Harauti Mewari Mewati Bagri Malvi Bhili Wagdi "
           "Haryanvi Khariboli Punjabi Sindhi Bhojpuri Magahi Maithili Bajjika Angika Awadhi Bundeli Nimadi "
           "Khandeshi Urdu Odia Marathi Bengali").split()
LANGS = PRIMARY + (["Hindi"] if "--hindi" in sys.argv else [])
if os.environ.get("ONLY_LANGS"):
    LANGS = os.environ["ONLY_LANGS"].split(",")

_local = threading.local()
lock = threading.Lock()

def con():
    if not hasattr(_local, "c"):
        c = duckdb.connect()
        c.sql("INSTALL httpfs; LOAD httpfs;")
        c.sql("CREATE SECRET hf (TYPE HUGGINGFACE, PROVIDER credential_chain)")
        c.sql("SET threads=4")
        _local.c = c
    return _local.c

def log(msg):
    with lock:
        with open(LOG, "a") as f:
            f.write(time.strftime("%H:%M:%S ") + msg + "\n")

def do_file(lang, path):
    out_dir = os.path.join(RAW, lang)
    out = os.path.join(out_dir, os.path.basename(path))
    if os.path.exists(out):
        return "skip"
    for attempt in range(12):
        try:
            q = f"SELECT {', '.join(COLS)} FROM 'hf://datasets/{REPO}/{path}'"
            df = con().sql(q).df()
            os.makedirs(out_dir, exist_ok=True)
            tmp = out + ".tmp"
            df.to_parquet(tmp, index=False)
            os.replace(tmp, out)
            return f"ok {len(df)} rows, {int((df.isTranscriptionAvailable=='Yes').sum())} transcribed"
        except Exception as e:
            log(f"retry {attempt} {path}: {str(e)[:200]}")
            wait = (60 if "429" in str(e) else 10) * min(attempt + 1, 5) + random.uniform(0, 15)
            time.sleep(wait)
            if hasattr(_local, "c"):
                del _local.c
    return "FAILED"

def main():
    api = HfApi()
    jobs = []
    for L in LANGS:
        files = sorted(f.path for f in api.list_repo_tree(REPO, path_in_repo=f"audio/{L}", repo_type="dataset")
                       if f.path.endswith(".parquet"))
        if os.environ.get("MAX_FILES"):
            files = files[::max(1, len(files) // int(os.environ["MAX_FILES"]))]
        if L == "Chhattisgarhi":
            files = files[::4]
        if L == "Hindi":
            files = files[::int(os.environ.get("HINDI_STRIDE", 8))]
        jobs += [(L, p) for p in files]
    log(f"start: {len(jobs)} files across {len(LANGS)} subsets")
    done = 0
    with ThreadPoolExecutor(max_workers=int(os.environ.get('WORKERS', 3))) as ex:
        futs = {ex.submit(do_file, L, p): (L, p) for L, p in jobs}
        for fu in as_completed(futs):
            L, p = futs[fu]
            res = fu.result()
            done += 1
            if res != "skip":
                log(f"[{done}/{len(jobs)}] {p}: {res}")
    log("finished")

if __name__ == "__main__":
    main()
