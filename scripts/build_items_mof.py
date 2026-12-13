"""MoF foreign-exchange intervention days -> item store (SRC-31). 'Learned later' items (RESEARCH_RULES.md v6 §13.1):
the daily breakdown is published after each quarter, so first_known = 15th day after the quarter end, 17:00 JST
(conservative). They may explain past moves in dossiers but are never decision inputs."""
import csv, io, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pandas as pd
from engine.info.items import save
from engine.info.rawstore import read

m = [json.loads(l) for l in open('data/archive/manifest.jsonl')]
e = [x for x in m if x['name'] == 'mof_interventions.csv' and x['path']][-1]
rows, y, mo = [], None, None
for r in csv.reader(io.StringIO(read(e['path']).decode('shift_jis', errors='replace'))):
    if len(r) < 9 or not r[5].strip().isdigit() or not r[6].strip().replace(',', '').lstrip('-').isdigit():
        continue
    y = int(r[3]) if r[3].strip() else y
    mo = r[4].strip() or mo
    d = pd.Timestamp(f'{y}-{mo}-{int(r[5])}')
    rows.append(dict(day=d, amount=float(r[6].replace(',', '')), pair=r[8].strip()))
X = pd.DataFrame(rows)
assert X.day.is_monotonic_increasing, 'date parsing error'
q_end = X.day + pd.offsets.QuarterEnd(0)
fk = pd.to_datetime((q_end + pd.Timedelta(days=15)).dt.strftime('%Y-%m-%d') + ' 17:00').dt.tz_localize('Asia/Tokyo').dt.tz_convert('UTC')
sell_usd = X.pair.str.contains(r'US dollar \(sold\)')
item = pd.DataFrame(dict(item_id='JP.MOF.INTV.' + X.day.dt.strftime('%Y%m%d') + '.' + X.index.astype(str), src_id='SRC-31',
    source='MoF FX intervention', kind='event', region='JP', currency='JPY', period=X.day.dt.strftime('%Y-%m-%d'),
    value=X.amount * (1e8 / 1e12) * (1 if not sell_usd.all() else 1), unit='trillion yen (sign: + = yen bought / USD sold)',
    first_known=fk, publication_time_quality='conservative', scheduled_time=pd.NaT, collection_time=pd.Timestamp(e['collected_utc']),
    vintage=0, raw_ref=e['path'] + ' | ' + X.pair, parser_version='1'))
item.loc[~sell_usd, 'value'] = -item.loc[~sell_usd, 'value']
item['scheduled_time'] = pd.to_datetime(item.scheduled_time, utc=True)
save(item, 'jp_mof_interventions')
print(len(item), 'intervention days', X.day.min().date(), '->', X.day.max().date())
print(item[item.period >= '2015'][['period', 'value', 'first_known']].to_string(index=False))
