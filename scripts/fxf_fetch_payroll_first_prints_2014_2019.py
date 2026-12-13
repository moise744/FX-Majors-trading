"""BLS Employment Situation first prints 2014-01..2019-05 (extends the MNQ-built 2019-06+ file), same parser as
../MNQ-Futures-trading/scripts/nfp_first_print_information_state.py. Release date from the archive file name, 08:30 ET."""
import re, html, time, subprocess
import pandas as pd
links = open('data/prerelease/bls_empsit/archive_index.txt').read().split()
rows = []
for u in links:
    m = re.search(r'empsit_(\d{2})(\d{2})(\d{4})', u); rel = pd.Timestamp(f'{m.group(3)}-{m.group(1)}-{m.group(2)}')
    if not (pd.Timestamp('2014-01-01') <= rel < pd.Timestamp('2019-06-01')): continue
    t = ''
    for k in range(3):
        t = subprocess.run(['curl', '-s', '-m', '40', '-A', 'Mozilla/5.0 (Windows NT 10.0) research-contact@example.org', 'https://www.bls.gov' + u], capture_output=True, text=True, encoding='utf-8', errors='replace').stdout
        if 'Total nonfarm' in t: break
        time.sleep(5)
    t = html.unescape(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', t)))
    i = t.find('Total nonfarm payroll employment'); s = t[i:i + 260] if i >= 0 else ''
    mm = re.search(r'Total nonfarm payroll employment (\w+(?: \w+)?) (?:by )?(?:about )?([\d.,]+) (million|thousand)?', s)
    val = None; note = ''
    if mm:
        num = float(mm.group(2).replace(',', '')); num = num * 1000 if mm.group(3) == 'million' else (num / 1000 if num >= 1000 else num)
        val = -num if any(w in mm.group(1) for w in ['fell', 'declined', 'decreased', 'down']) else num
    else:
        m2 = re.search(r'\(([+-]?[\d,]+)\)', s)
        if m2: val = float(m2.group(1).replace(',', '').replace('+', '')) / 1000; note = 'parenthetical'
    rows.append(dict(release=str(rel.date()), value_k=val, note=note, sentence=s[:160]))
    time.sleep(0.5)
N = pd.DataFrame(rows); old = pd.read_csv('data/prerelease/bls_empsit/first_prints.csv')
A = pd.concat([N, old]).drop_duplicates('release').sort_values('release'); A.to_csv('data/prerelease/bls_empsit/first_prints.csv', index=False)
print('new', len(N), '| unparsed', N.value_k.isna().sum(), '| total', len(A)); print(N[N.value_k.isna()].to_string()); print(N.head(3)[['release', 'value_k']].to_string(index=False))
