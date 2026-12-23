"""mdz_save.py bsbID outdir first[-last] ...: save the MDZ hOCR of canvases (once each) as outdir/<canvas>.html."""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from regpaths import WORK, REPO
import sys, os, time, urllib.request
bid, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
for a in sys.argv[3:]:
    lo, _, hi = a.partition('-')
    for c in range(int(lo), int(hi or lo) + 1):
        fn = f'{out}/{c}.html'
        if os.path.exists(fn) and os.path.getsize(fn) > 500: continue
        open(fn, 'wb').write(urllib.request.urlopen(f'https://api.digitale-sammlungen.de/ocr/{bid}/{c}', timeout=60).read())
        time.sleep(0.7)
print('saved', out)
