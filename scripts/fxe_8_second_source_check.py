"""FXE-8: second-source checks vs Dukascopy, 2020 (discovery data only). Data-quality check (§18, §23 rule 2), not an edge test.
(a) HistData.com EURUSD 2020 (free): clock alignment, then agreement.
(b) FXCM free weekly 1-minute candles (candledata.fxcorporate.com, bid + ask, no registration), EURUSD and USDJPY 2020:
    clock alignment by offset/shift search, close agreement, return correlations, spread comparison, and the FX_H49 gross
    5-minute streak-reversal sign on both sources (a reproduction of a known gross effect)."""
import glob, gzip, io, sys, zipfile
sys.path.insert(0, '.')
import numpy as np, pandas as pd
from engine.corpus import load_range

PIP = {'EURUSD': 1e-4, 'USDJPY': 1e-2}


def duk(sym):
    D = load_range(sym, '2020-01-01', '2020-12-31'); D = D[D.volume > 0]; D = D[~D.index.duplicated()]
    D.index = D.index.tz_convert('UTC').tz_localize(None); return D


def ret1(c): return c.diff()[c.index.to_series().diff() == pd.Timedelta(minutes=1)]


def agree(dc, hc, pip):
    j = pd.concat([ret1(dc), ret1(hc)], axis=1, join='inner').dropna()
    J = pd.concat([dc.rename('a'), hc.rename('b')], axis=1, join='inner').dropna(); d = (J.b - J.a) / pip
    return j.corr().iloc[0, 1], d, J


def streak_rev(c):
    b = c.resample('5min').last().dropna(); s = np.sign(b.diff()); run = s.groupby((s != s.shift()).cumsum()).cumcount() + 1
    ev = (run == 3) & (s != 0); fwd = b.shift(-3) - b
    return round(float((-(s * fwd)[ev] / b[ev] * 1e4).mean()), 3), int(ev.sum())


# (a) HistData
z = zipfile.ZipFile('data/second_source/histdata/EURUSD_M1_2020.zip')
H = pd.read_csv(io.BytesIO(z.read('DAT_ASCII_EURUSD_M1_2020.csv')), sep=';', header=None, names=['t', 'o', 'h', 'l', 'c', 'v'])
H['t'] = pd.to_datetime(H.t, format='%Y%m%d %H%M%S'); ndup = int(H.t.duplicated().sum()); H = H.drop_duplicates('t')
D = duk('EURUSD')
print(f'(a) HistData EURUSD 2020: {len(H):,} rows ({ndup} duplicate timestamps dropped)')
for lab, tz, add in [('fixed UTC-5 (documented)', 'UTC', 5), ('New York local', 'America/New_York', 0), ('EET server clock -7h', 'Europe/Athens', 7)]:
    idx = (H.t + pd.Timedelta(hours=add)).dt.tz_localize(tz, ambiguous='NaT', nonexistent='NaT').dt.tz_convert('UTC').dt.tz_localize(None)
    hc = pd.Series(H.c.values, index=idx); hc = hc[hc.index.notna()]; hc = hc[~hc.index.duplicated()]
    r, d, J = agree(D.close, hc, 1e-4)
    print(f'   {lab:26s} 1-min return corr {r:.3f}; |close diff| q95 {d.abs().quantile(.95):.2f} q99 {d.abs().quantile(.99):.2f} pips; overlap {len(J):,}')

# (b) FXCM
for sym in PIP:
    pip = PIP[sym]; D = duk(sym)
    F = pd.concat([pd.read_csv(gzip.open(f)) for f in sorted(glob.glob(f'data/second_source/fxcm/{sym}_2020_w*.csv.gz'))])
    F['t'] = pd.to_datetime(F.DateTime, format='%m/%d/%Y %H:%M:%S.%f'); F = F.drop_duplicates('t').set_index('t').sort_index()
    F = F[(F.index >= '2020-01-01') & (F.index < '2021-01-01')]
    print(f'\n(b) FXCM {sym} 2020: {len(F):,} minutes')
    best = None
    for sh in (-60, -1, 0, 1, 60):                               # minutes added to FXCM time
        fc = pd.Series(F.BidClose.values, index=F.index + pd.Timedelta(minutes=sh))
        r, d, J = agree(D.close, fc, pip); print(f'   shift {sh:+4d} min: 1-min return corr {r:.3f}; |bid close diff| median {d.abs().median():.2f} q99 {d.abs().quantile(.99):.2f} pips')
        if best is None or r > best[0]: best = (r, sh)
    sh = best[1]; fc = pd.Series(F.BidClose.values, index=F.index + pd.Timedelta(minutes=sh)); r, d, J = agree(D.close, fc, pip)
    for rule in ('15min', '1h', '1D'):
        a = J.resample(rule).last().dropna(); print(f'   {rule:5s} return corr {a.diff().dropna().corr().iloc[0, 1]:.4f}')
    fsp = pd.Series(((F.AskClose - F.BidClose) / pip).values, index=F.index + pd.Timedelta(minutes=sh)); dsp = D.spread / pip
    k = fsp.index.intersection(dsp.index)
    print(f'   spread median: FXCM {fsp[k].median():.2f} pips vs Dukascopy {dsp[k].median():.2f}; London-NY hours (12-16 UTC) {fsp[k][(k.hour >= 12) & (k.hour < 16)].median():.2f} vs {dsp[k][(k.hour >= 12) & (k.hour < 16)].median():.2f}')
    print(f'   FX_H49 gross 5-min streak fade (bp, n): Dukascopy {streak_rev(J.a)} | FXCM {streak_rev(J.b)}')
