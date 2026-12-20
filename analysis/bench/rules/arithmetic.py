"""Check what follows from numbers inside the worked examples, not provenance."""
import json, math, sys
from decimal import Decimal
from datetime import datetime
from collections.abc import Iterator
from tempfile import TemporaryFile
rows = {}
rows['python'] = sys.version.split()[0]
rows['abstruse-wording:77'] = 120/40
rows['evaluations:219'] = math.ceil(math.log2(1000))
rows['facts:87'] = 3_600_000/1000/3600+2
minutes=(datetime.fromisoformat('2026-01-01T14:49')-datetime.fromisoformat('2026-01-01T14:02')).seconds//60
rows['facts:106'] = [minutes, 100*18342/873400, round(100*18342/873400,1)]
rows['requests-to-soften:65'] = 1-500/2000
rows['vague-words:69'] = float(Decimal(1_284_377_912 // 10_000_000)/100)
rows['vague-words:72'] = 97/52
rows['introductory-words:95'] = isinstance(map(abs,[-1]), Iterator)
try:
    with TemporaryFile(dir='.') as handle:
        raise ValueError('example')
except ValueError:
    rows['verbs:49'] = handle.closed
assert [rows[k] for k in ('abstruse-wording:77','evaluations:219','facts:87')] == [3,10,3]
assert minutes == 47 and rows['facts:106'][-1] == 2.1
assert rows['requests-to-soften:65']==0.75 and rows['vague-words:69']==1.28
assert rows['vague-words:72']<2
assert rows['introductory-words:95'] and rows['verbs:49']
print(json.dumps(rows, indent=2))
