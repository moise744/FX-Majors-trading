"""Build daily (17:00 New York close) mid-ish bid closes + median spread for every USD pair on disk.
Output: data/macro_fundamental/fx_daily.pkl  {pair: DataFrame[c, spread] indexed by trading date}.
Trading day = NY-local day rolled at 17:00 (bars at/after 17:00 belong to the next trading date).
Uses only bid close (state tests are daily; cost work comes later with real spreads)."""
import os, sys, glob
import pandas as pd

ROOT = os.path.join(os.path.dirname(__file__), '..')
sys.path.insert(0, ROOT)
from engine.corpus import DOWNLOADER_DATA_DIR

OUT = os.path.join(ROOT, 'data', 'macro_fundamental', 'fx_daily.pkl')
pairs = sorted({os.path.basename(p).split('_m1_')[0] for p in glob.glob(str(DOWNLOADER_DATA_DIR / '*_m1_*.csv'))})
res = {}
for pair in pairs:
    frames = []
    for p in sorted(glob.glob(str(DOWNLOADER_DATA_DIR / f'{pair}_m1_*.csv'))):
        df = pd.read_csv(p, parse_dates=['timestamp'], usecols=['timestamp', 'close', 'spread'])
        frames.append(df)
    d = pd.concat(frames).drop_duplicates('timestamp').sort_values('timestamp')
    ts = pd.DatetimeIndex(d['timestamp'])
    ts = ts.tz_localize('UTC') if ts.tz is None else ts.tz_convert('UTC')
    ny = ts.tz_convert('America/New_York')
    td = (ny + pd.Timedelta(hours=7)).normalize().tz_localize(None)  # 17:00 rolls to next date
    d = d.assign(td=td.values)
    g = d.groupby('td')
    out = pd.DataFrame({'c': g['close'].last(), 'spread': g['spread'].median()})
    out = out[out.index.dayofweek < 5]
    res[pair.upper()] = out
    print(pair, len(out), out.index.min().date(), out.index.max().date(), flush=True)
pd.to_pickle(res, OUT)
