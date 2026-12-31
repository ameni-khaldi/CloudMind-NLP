from collections import Counter
import csv,json,hashlib
from pathlib import Path
p=Path('hotel_reviews_100k.csv')
with p.open(encoding='utf-8-sig',newline='') as f:
    rows=csv.DictReader(f)
    counts={k:Counter() for k in rows.fieldnames}
    for r in rows:
        for k,c in counts.items():c[r[k]]+=1
report=dict(sha256=hashlib.sha256(p.read_bytes()).hexdigest(),columns={k:dict(distinct=len(c),missing=c[''],distribution=dict(c) if len(c)<20 else None) for k,c in counts.items()})
Path('audit.json').write_text(json.dumps(report,indent=2))
