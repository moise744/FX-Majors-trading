"""Download FXCM public 1-minute bid/ask candles (second price source, RESEARCH_RULES.md §18.2) for the 7 USD majors, 2015-2023.
2024+ is NOT fetched (V2/V3 untouched). Restart-safe: existing valid files are skipped; each file is written atomically
and must decompress before it is kept. Generic client name, about 1 s between requests.
Writes data/second_source/fxcm/<PAIR>_<year>_w<week>.csv.gz and a run log fetch_log.csv (404 = week not published)."""
import gzip
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from engine.info.safeio import append_line, atomic_write_bytes

PAIRS = ["EURUSD", "USDJPY", "GBPUSD", "USDCHF", "USDCAD", "AUDUSD", "NZDUSD"]
YEARS = range(2015, 2024)
OUT = Path("data/second_source/fxcm"); OUT.mkdir(parents=True, exist_ok=True)
LOG = OUT / "fetch_log.csv"
UA = {"User-Agent": "fx-research-collector/1.0"}


def valid(p):
    try:
        with gzip.open(p) as f:
            head = f.readline()
            n = sum(1 for _ in f)
        return head.startswith(b"DateTime") and n > 0
    except Exception:
        return False


done = set()
if LOG.exists():
    for line in LOG.read_text().splitlines():
        parts = line.split(",")
        if len(parts) >= 4 and parts[3] == "404":
            done.add(tuple(parts[:3]))
n_new = n_skip = n_404 = n_fail = 0
for pair in PAIRS:
    for y in YEARS:
        for w in range(1, 54):
            p = OUT / f"{pair}_{y}_w{w}.csv.gz"
            if (p.exists() and valid(p)) or (pair, str(y), str(w)) in done:
                n_skip += 1
                continue
            url = f"https://candledata.fxcorporate.com/m1/{pair}/{y}/{w}.csv.gz"
            status = None
            for k in range(3):
                try:
                    body = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read()
                    status = 200
                    break
                except urllib.error.HTTPError as e:
                    status = e.code
                    if e.code == 404:
                        break
                except Exception:
                    status = "error"
                time.sleep(5 * (k + 1))
            if status == 200:
                tmp = p.with_suffix(".check")
                atomic_write_bytes(tmp, body)
                if valid(tmp):
                    tmp.replace(p); n_new += 1
                else:
                    tmp.unlink(); status = "bad-gzip"; n_fail += 1
            elif status == 404:
                n_404 += 1
            else:
                n_fail += 1
            append_line(LOG, f"{pair},{y},{w},{status}")
            time.sleep(1)
    print(pair, "done", flush=True)
print(f"new {n_new} skipped {n_skip} not-published {n_404} failed {n_fail}")
