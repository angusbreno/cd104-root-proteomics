"""Descriptive variability between independent pools. Python >= 3.9."""
import csv, statistics as st
from pathlib import Path
root = Path(__file__).resolve().parents[1]
out = root / 'manuscript'
with (root/'resultados/apresentacao/ampliado_unico_modelo.tsv').open(encoding='utf8') as f:
    rows = list(csv.reader(f, delimiter='\t'))
samples = rows[0][2:]
assert samples == 'B1 B3 B4 A1 A3 A4 C1 C2 C4'.split()
complete = [r for r in rows[1:] if all(r[2:]) and st.stdev(map(float, r[2:])) > 0]
assert len(complete) == 139
with (out/'pool_variation.tsv').open('w', newline='', encoding='utf8') as f:
    w = csv.writer(f, delimiter='\t', lineterminator='\n')
    w.writerow(['accession','condition','sample_1','sample_2','sample_3','sd_log2','cv_percent_linear'])
    for j in (0,3,6):
        cvs=[]
        for row in complete:
            z=list(map(float,row[j+2:j+5]))
            lin=[2**x for x in z]
            cv=100*st.stdev(lin)/st.mean(lin)
            cvs.append(cv)
            w.writerow([row[0],samples[j][0],*samples[j:j+3],st.stdev(z),cv])
        print(samples[j][0], 'CV (%) Q1, median, Q3', *[round(v,2) for v in st.quantiles(cvs,n=4,method='inclusive')])
with (root/'resultados/ampliado/analise/local/replicas_tecnicas.tsv').open() as f:
    r=[float(row['pearson']) for row in csv.DictReader(f, delimiter='\t')]
    print('Paired injections, r (min, median, max)', min(r), st.median(r), max(r))
